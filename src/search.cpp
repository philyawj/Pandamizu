#include "search.hpp"

#include <algorithm>
#include <bit>
#include <cstdlib>
#include <new>
#include <thread>
#include <memory>

namespace mizu {
namespace {

std::int64_t tick(Clock::time_point now) {
    return std::chrono::duration_cast<Millis>(now.time_since_epoch()).count();
}
constexpr auto Pondering = std::numeric_limits<std::int64_t>::min();

bool matches(const Entry& entry, const State& state) {
    return entry.context == state.context && entry.halfmove == state.halfmove;
}

int packScore(int score, int ply) {
    if (score >= MateBand) return score + ply;
    if (score <= -MateBand) return score - ply;
    return score;
}

int unpackScore(int score, int ply) {
    if (score >= MateBand) return score - ply;
    if (score <= -MateBand) return score + ply;
    return score;
}

using QuietHistory = std::array<std::array<int, 64>, 16>;

struct OrderedMoves {
    MoveList list;
    MoveList deferred;
    std::array<int, 512> priority;
    std::size_t next = 0;

    void reset(const Position& p, const MoveList& moves, Move hint = {}, const QuietHistory* history = nullptr) {
        list = moves;
        next = 0;
        for (std::size_t i = 0; i < list.size; ++i) {
            Move move = list.moves[i];
            Type victim = move.kind() == EnPassant ? Pawn
                : move.kind() == Castle ? Empty : typeOf(p.at(move.to()));
            int order = victim != Empty
                ? 4000 + 12 * material(victim) - material(typeOf(p.at(move.from())))/8 : 0;
            if (victim != Empty && material(typeOf(p.at(move.from()))) > material(victim)
                && p.exchange(move) < 0) order -= 20000;
            if (move.kind() == Promotion) order += 4000 + 4 * material(move.promotion());
            if (history) order += (*history)[p.at(move.from())][move.to()];
            if (move == hint) order += 50000;
            priority[i] = order;
        }
    }

    Move pick() {
        if (next == list.size) return {};
        std::size_t best = next;
        for (std::size_t i = next + 1; i < list.size; ++i)
            if (priority[i] > priority[best]) best = i;
        std::swap(priority[best], priority[next]);
        std::swap(list.moves[best], list.moves[next]);
        return list.moves[next++];
    }
};

class Search {
public:
    Search(Position root, const Limits& limits, SearchControl& control, Table& table, bool reference)
        : board_(std::move(root)), limits_(limits), control_(control), table_(table), reference_(reference) {
        board_.reserveSearchHistory();
    }

    SearchResult run(const std::function<void(const Iteration&)>& report, Table* helperTable);

private:
    bool enter(int ply);
    SearchResult ranked(const MoveList& roots, const std::function<void(const Iteration&)>& report,
                        Table* helperTable);
    int visit(int depth, int ply, int alpha, int beta);
    int quiescence(int ply, int alpha, int beta);
    bool quietClaim();
    int branch(Move move, int depth, int ply, int alpha, int beta, bool scout, bool reduce = false);

    Position board_;
    const Limits& limits_;
    SearchControl& control_;
    Table& table_;
    bool reference_;
    QuietHistory history_{};
    bool aborted_ = false;
    bool nullAllowed_ = true;
    std::uint64_t nodes_ = 0;
    int seldepth_ = 0;
    std::atomic<std::uint64_t>* remaining_ = nullptr;
    std::array<SearchLine, MaxPly> pv_{};
    // One move picker per ply, allocated once per search. Keeping these buffers
    // off the worker stack also leaves room for deep quiescence on macOS.
    std::vector<OrderedMoves> ordered_{MaxPly};
};

bool Search::enter(int ply) {
    if (control_.cancelled() || nodes_ >= limits_.nodes
        || (!(nodes_ & 63) && control_.outOfTime(false, Clock::now()))) {
        aborted_ = true;
        return false;
    }
    if (remaining_) {
        auto available = remaining_->load(std::memory_order_relaxed);
        while (available && !remaining_->compare_exchange_weak(available, available - 1,
                                                               std::memory_order_relaxed)) {}
        if (!available) {
            aborted_ = true;
            return false;
        }
    }
    ++nodes_;
    seldepth_ = std::max(seldepth_, ply);
    pv_[ply].length = 0;
    return true;
}

bool Search::quietClaim() {
    if (!board_.mayClaimByMove()) return false;
    for (Move move : board_.legalMoves(Stage::Quiet)) {
        Undo undo;
        board_.make(move, undo);
        bool claim = board_.claimable();
        board_.unmake(move, undo);
        if (claim) return true;
    }
    return false;
}

int Search::branch(Move move, int depth, int ply, int alpha, int beta, bool scout, bool reduce) {
    Undo undo;
    board_.make(move, undo);
    // The mover may claim before playing a qualifying intended move.
    bool claim = board_.claimable();
    int score;
    if (scout && !reference_) {
        bool shallow = reduce && !claim && !board_.inCheck();
        score = -visit(depth - int(shallow), ply + 1, -alpha - 1, -alpha);
        if (shallow && score > alpha && !aborted_)
            score = -visit(depth, ply + 1, -alpha - 1, -alpha);
        if (claim) score = std::max(score, 0);
        if (score > alpha && score < beta && !aborted_)
            score = -visit(depth, ply + 1, -beta, -alpha);
    } else {
        score = -visit(depth, ply + 1, -beta, -alpha);
    }
    board_.unmake(move, undo);
    return claim ? std::max(score, 0) : score;
}

int Search::quiescence(int ply, int alpha, int beta) {
    if (!enter(ply)) return 0;
    bool check = board_.inCheck();
    // An early exit avoids constructing the noisy list on stand-pat cutoffs.
    if (!board_.hasLegalMove()) return check ? -Mate + ply : 0;
    if (board_.automaticDraw()) return 0;
    int best = check ? -Infinity : board_.evaluate();
    if (best < 0 && (board_.claimable() || (!check && quietClaim()))) best = 0;
    if (ply == MaxPly - 1) return std::max(best, board_.evaluate());
    if (best >= beta) return best;
    alpha = std::max(alpha, best);
    auto& moves = ordered_[ply];
    moves.reset(board_, board_.legalMoves(check ? Stage::All : Stage::Tactical));
    while (Move move = moves.pick()) {
        int score = branch(move, 0, ply, alpha, beta, false);
        if (aborted_) return 0;
        if (score > best) best = score;
        if (score > alpha) {
            pv_[ply].prepend(move, pv_[ply + 1]);
            alpha = score;
        }
        if (score >= beta) break;
    }
    return best;
}

int Search::visit(int depth, int ply, int alpha, int beta) {
    if (depth <= 0 || ply == MaxPly - 1) return quiescence(ply, alpha, beta);
    if (!enter(ply)) return 0;

    const State& state = board_.state();
    Entry entry = reference_ ? Entry{} : table_.probe(state);
    if (beta == alpha + 1 && entry.bound != Bound::Empty
        && entry.depth >= depth && matches(entry, state)) {
        int score = unpackScore(entry.score, ply);
        if (entry.bound == Bound::Exact || (entry.bound == Bound::Lower && score >= beta)
            || (entry.bound == Bound::Upper && score <= alpha)) return score;
    }

    auto tactical = board_.legalMoves(Stage::Tactical);
    if (!tactical.size && !board_.hasLegalMove(Stage::Quiet))
        return board_.inCheck() ? -Mate + ply : 0;
    if (board_.automaticDraw()) return 0;
    if (!reference_ && nullAllowed_ && depth >= 4 && beta == alpha + 1
        && std::abs(beta) < MateBand - 1 && board_.nullMaterial() && !board_.inCheck()
        && state.halfmove < 80 && !board_.mayClaimByMove() && board_.evaluate() >= beta) {
        nullAllowed_ = false;
        State before = board_.makeNull();
        int score = -visit(depth - 3, ply + 1, -beta, 1 - beta);
        board_.unmakeNull(before);
        if (!aborted_ && score >= beta && depth >= 6)
            score = visit(depth - 1, ply, alpha, beta);
        nullAllowed_ = true;
        if (aborted_) return 0;
        if (score >= beta) return beta;
    }
    const int originalAlpha = alpha;
    int best = board_.claimable() ? 0 : -Infinity;
    if (best >= beta) return best;
    alpha = std::max(alpha, best);

    Move bestMove;
    int searched = 0;
    const bool reduceLate = !reference_ && depth >= 3 && beta == alpha + 1
        && std::abs(alpha) < MateBand - 1 && !board_.inCheck() && !board_.mayClaimByMove();
    auto play = [&](Move move) {
        bool reduce = reduceLate && searched >= 4 && move.kind() == Normal && !board_.at(move.to());
        int score = branch(move, depth - 1, ply, alpha, beta, searched != 0, reduce);
        ++searched;
        if (aborted_) return false;
        if (score > best) {
            best = score;
            bestMove = move;
        }
        if (score > alpha) {
            pv_[ply].prepend(move, pv_[ply + 1]);
            alpha = score;
        }
        if (score >= beta && !reference_ && (move.kind() == Castle
            || (move.kind() == Normal && !board_.at(move.to())))) {
            int& weight = history_[board_.at(move.from())][move.to()];
            const int bonus = std::min(256, depth * depth);
            weight += bonus - bonus * weight / 4096;
        }
        return score < beta;
    };

    Move hint;
    MoveList quiet;
    bool quietGenerated = false;
    // Validate the hash move within its own stage before using it as the lead.
    if (entry.move) {
        bool noisy = entry.move.kind() == Promotion || entry.move.kind() == EnPassant
            || (entry.move.kind() != Castle && board_.at(entry.move.to()));
        if (!noisy) {
            quiet = board_.legalMoves(Stage::Quiet);
            quietGenerated = true;
        }
        const auto& list = noisy ? tactical : quiet;
        if (std::find(list.begin(), list.end(), entry.move) != list.end()) hint = entry.move;
    }

    auto& deferred = ordered_[ply].deferred;
    deferred.size = 0;
    bool more = !hint || play(hint);
    for (Stage stage : {Stage::Tactical, Stage::Quiet}) {
        if (!more) break;
        if (stage == Stage::Quiet && !quietGenerated) quiet = board_.legalMoves(stage);
        auto& moves = ordered_[ply];
        moves.reset(board_, stage == Stage::Tactical ? tactical : quiet, {},
                    stage == Stage::Quiet && !reference_ ? &history_ : nullptr);
        while (Move move = moves.pick()) {
            if (move == hint) continue;
            if (stage == Stage::Tactical && moves.priority[moves.next - 1] < 0) {
                deferred.add(move);
                continue;
            }
            more = play(move);
            if (!more) break;
        }
    }
    for (Move move : deferred) {
        if (!more) break;
        more = play(move);
    }
    if (!reference_ && !aborted_) {
        Bound bound = best >= beta ? Bound::Lower : best <= originalAlpha ? Bound::Upper : Bound::Exact;
        table_.store(state, bestMove, depth, packScore(best, ply), bound);
    }
    return best;
}

// Full-window root scores can be ranked across independent workers. No worker
// reads another worker's board, PV, history or table during a subtree search.
SearchResult Search::ranked(const MoveList& roots, const std::function<void(const Iteration&)>& report,
                            Table* helperTable) {
    std::unique_ptr<Search> helper;
    std::atomic<std::uint64_t> remaining(limits_.nodes);
    if (helperTable && roots.size > 1) {
        helperTable->nextGeneration();
        helper = std::make_unique<Search>(board_, limits_, control_, *helperTable, reference_);
        if (limits_.nodes != std::numeric_limits<std::uint64_t>::max())
            remaining_ = helper->remaining_ = &remaining;
    }
    SearchResult result;
    result.line.moves[0] = roots.moves[0];
    result.line.length = 1;
    std::vector<SearchLine> lines(roots.size);
    for (int depth = 1; depth <= limits_.depth; ++depth) {
        if (!enter(0)) break;
        auto evaluateRoots = [&](Search& worker, std::size_t first, std::size_t stride) {
            for (auto i = first; i < roots.size; i += stride) {
                const Move move = roots.moves[i];
                int score = worker.branch(move, depth - 1, 0, -Infinity, Infinity, false);
                if (worker.aborted_) break;
                lines[i].prepend(move, worker.pv_[1]);
                lines[i].score = score;
            }
        };
        if (helper) {
            std::jthread thread;
            try {
                thread = std::jthread(evaluateRoots, std::ref(*helper), 1, 2);
            } catch (const std::system_error&) {
                // A host thread limit can force serial execution of this partition.
                evaluateRoots(*helper, 1, 2);
            }
            evaluateRoots(*this, 0, 2);
        } else {
            evaluateRoots(*this, 0, 1);
        }
        result.nodes = nodes_ + (helper ? helper->nodes_ : 0);
        if (aborted_ || (helper && helper->aborted_)) break;
        std::stable_sort(lines.begin(), lines.end(), [](const SearchLine& a, const SearchLine& b) {
            return a.score > b.score;
        });
        result.line = lines.front();
        int count = std::min<int>(limits_.multiPV, lines.size());
        auto elapsed = control_.elapsed();
        int occupancy = table_.hashfull();
        if (helper && helperTable->clusters()) {
            auto total = table_.clusters() + helperTable->clusters();
            occupancy = static_cast<int>((occupancy * table_.clusters()
                + helperTable->hashfull() * helperTable->clusters()) / total);
        }
        for (int i = 0; i < count; ++i) {
            auto line = lines[i];
            if (board_.claimable()) line.score = std::max(0, line.score);
            if (i == 0) result.line = line;
            if (report) report({depth, std::max(seldepth_, helper ? helper->seldepth_ : 0),
                                elapsed, result.nodes, occupancy, line, i + 1});
        }
        if (control_.outOfTime(true, Clock::now())) break;
    }
    return result;
}

SearchResult Search::run(const std::function<void(const Iteration&)>& report, Table* helperTable) {
    MoveList legal = board_.legalMoves();
    MoveList roots;
    for (Move move : legal)
        if (!limits_.restricted || std::find(limits_.roots.begin(), limits_.roots.end(), move)
            != limits_.roots.end()) roots.add(move);

    SearchResult result;
    if (roots.size) {
        result.line.moves[0] = roots.moves[0];
        result.line.length = 1;
    }
    auto publish = [&](int depth) {
        if (report) report({depth, seldepth_, control_.elapsed(), nodes_, table_.hashfull(), result.line});
    };
    if (!roots.size || board_.automaticDraw()) {
        result.line.length = 0;
        result.line.moves[0] = {};
        if (!legal.size && board_.inCheck()) result.line.score = -Mate;
        publish(0);
        return result;
    }

    if (limits_.multiPV > 1 || helperTable) return ranked(roots, report, helperTable);

    for (int depth = 1; depth <= limits_.depth; ++depth) {
        if (!enter(0)) break;
        int margin = !reference_ && depth >= 4 ? 36 : 2 * Infinity;
        SearchLine line;
        while (true) {
            const int low = std::max(-Infinity, result.line.score - margin);
            const int high = std::min(Infinity, result.line.score + margin);
            auto& picker = ordered_[0];
            picker.reset(board_, roots, result.line.moves[0]);
            line = {};
            line.score = -Infinity;
            while (Move move = picker.pick()) {
                int alpha = std::max(low, line.score);
                int score = branch(move, depth - 1, 0, alpha, high, line.length != 0);
                if (aborted_) break;
                if (score > line.score) {
                    line.prepend(move, pv_[1]);
                    line.score = score;
                }
                if (score >= high) break;
            }
            if (aborted_ || (line.score > low && line.score < high)) break;
            margin = std::min(2 * Infinity, 2 * margin);
        }
        if (aborted_) break;
        if (board_.claimable()) line.score = std::max(line.score, 0);
        result.line = line;
        publish(depth);
        if (std::abs(line.score) >= MateBand || control_.outOfTime(true, Clock::now())) break;
    }
    result.nodes = nodes_;
    return result;
}

} // namespace

static_assert(sizeof(Entry) == 32);

bool Table::resize(unsigned mib) {
    std::size_t count = std::bit_floor(std::size_t{mib} * 1024 * 1024 / sizeof(Cluster));
    if (count == storage_.size()) {
        clusters_ = storage_;
        clear();
        return true;
    }
    // An empty table remains a valid search fallback if allocation fails.
    clusters_ = {};
    std::vector<Cluster>().swap(storage_);
    try {
        storage_.resize(count);
        clusters_ = storage_;
    } catch (const std::bad_alloc&) {
        return false;
    }
    generation_ = 0;
    return true;
}

// The controller drains both workers and detaches helper before resizing
// this allocation. Each worker can then mutate only its own cluster range.
void Table::splitWith(Table& helper) {
    const auto half = clusters_.size() / 2;
    helper.clusters_ = clusters_.subspan(half);
    helper.generation_ = generation_;
    clusters_ = clusters_.first(half);
}

void Table::clear() {
    std::fill(clusters_.begin(), clusters_.end(), Cluster{});
    generation_ = 0;
}

void Table::nextGeneration() {
    if (++generation_ == 0) {
        clear();
        generation_ = 1;
    }
}

Entry Table::probe(const State& state) const {
    if (clusters_.empty()) return {};
    Entry hint;
    for (const Entry& entry : clusters_[state.key & (clusters_.size() - 1)]) {
        if (entry.bound == Bound::Empty || entry.key != state.key) continue;
        if (matches(entry, state)) return entry;
        if (entry.move && (!hint.move || entry.depth > hint.depth)) hint = entry;
    }
    return hint;
}

void Table::store(const State& state, Move move, int depth, int score, Bound bound) {
    if (clusters_.empty()) return;
    auto& cluster = clusters_[state.key & (clusters_.size() - 1)];
    auto quality = [&](const Entry& entry) {
        return entry.bound == Bound::Empty ? -1000
            : entry.depth - (entry.generation == generation_ ? 0 : 128);
    };
    Entry* replacement = &cluster.front();
    for (Entry& entry : cluster) {
        if (entry.bound != Bound::Empty && entry.key == state.key && matches(entry, state)) {
            if (entry.depth > depth && entry.generation == generation_) return;
            replacement = &entry;
            break;
        }
        if (quality(entry) < quality(*replacement)) replacement = &entry;
    }
    *replacement = {state.key, state.context, state.halfmove, move, static_cast<std::int16_t>(score),
                    static_cast<std::uint8_t>(depth), bound, generation_};
}

int Table::hashfull() const {
    std::size_t count = std::min<std::size_t>(250, clusters_.size());
    int used = 0;
    for (std::size_t i = 0; i < count; ++i)
        for (const Entry& entry : clusters_[i])
            used += entry.bound != Bound::Empty && entry.generation == generation_;
    return count ? used * 250 / count : 0;
}

SearchControl::SearchControl(const Limits& limits, Clock::time_point started)
    : started_(started), softMs_(limits.softMs), hardMs_(limits.hardMs), infinite_(limits.infinite),
      chargeStart_(limits.ponder ? Pondering : tick(started)) {}

void SearchControl::stop() {
    {
        std::lock_guard lock(mutex_);
        stopped_.store(true, std::memory_order_relaxed);
    }
    release_.notify_all();
}

bool SearchControl::hit(Clock::time_point now) {
    {
        std::lock_guard lock(mutex_);
        if (chargeStart_.load(std::memory_order_relaxed) != Pondering || cancelled()) return false;
        chargeStart_.store(tick(now), std::memory_order_relaxed);
    }
    release_.notify_all();
    return true;
}

bool SearchControl::holding() const {
    return infinite_ || chargeStart_.load(std::memory_order_relaxed) == Pondering;
}

void SearchControl::waitForRelease() {
    std::unique_lock lock(mutex_);
    release_.wait(lock, [&] { return cancelled() || !holding(); });
}

bool SearchControl::outOfTime(bool soft, Clock::time_point now) const {
    auto start = chargeStart_.load(std::memory_order_relaxed);
    auto budget = soft ? softMs_ : hardMs_;
    return start != Pondering && budget != UnlimitedMs && tick(now) - start >= budget;
}

std::int64_t SearchControl::elapsed() const {
    return std::chrono::duration_cast<Millis>(Clock::now() - started_).count();
}

void SearchLine::prepend(Move move, const SearchLine& child) {
    moves[0] = move;
    int count = std::min(child.length, MaxPly - 1);
    std::copy_n(child.moves.begin(), count, moves.begin() + 1);
    length = count + 1;
}

SearchResult search(Position root, const Limits& limits, SearchControl& control, Table& table,
                    const std::function<void(const Iteration&)>& report, bool reference, Table* helperTable) {
    table.nextGeneration();
    return Search(std::move(root), limits, control, table, reference).run(report, helperTable);
}

} // namespace mizu
