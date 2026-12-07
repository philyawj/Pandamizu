#include "search.hpp"

#include <algorithm>
#include <charconv>
#include <csignal>
#include <iostream>
#include <memory>
#include <sstream>
#include <thread>

namespace mizu {
namespace {

std::vector<std::string> words(const std::string& text) {
    std::istringstream input(text);
    std::vector<std::string> out;
    for (std::string word; input >> word;) out.push_back(std::move(word));
    return out;
}

std::string join(std::span<const std::string> tokens) {
    std::string text;
    for (const auto& token : tokens) {
        if (!text.empty()) text += ' ';
        text += token;
    }
    return text;
}

std::string lower(std::string name) {
    for (char& c : name)
        if (c >= 'A' && c <= 'Z') c += 'a' - 'A';
    return name;
}

std::optional<std::uint64_t> numeric(std::string_view text) {
    std::uint64_t value;
    auto [end, error] = std::from_chars(text.data(), text.data() + text.size(), value);
    if (error != std::errc{} || end != text.data() + text.size()) return std::nullopt;
    return value;
}

std::string pvText(Position root, const SearchLine& line) {
    std::string result;
    root.reserveSearchHistory();
    for (int i = 0; i < line.length; ++i) {
        Move move = line.moves[i];
        result += ' ';
        result += root.wire(move);
        Undo undo;
        root.make(move, undo);
        // Referees may adjudicate claims immediately. Keep the displayed PV
        // through the claim position while search still considers playing on.
        if (root.claimable()) break;
    }
    return result;
}

class Controller {
public:
    void run();
    ~Controller() { drain(); }

private:
    void emit(const std::string& text);
    void emit(std::uint64_t id, const std::string& text);
    void diagnose(const char* text);
    void position(std::span<const std::string> tokens);
    void setOption(std::span<const std::string> tokens);
    void go(std::span<const std::string> tokens);
    void drain();

    bool chess960_ = false;
    bool debug_ = false;
    RootPolicy policy_ = RootPolicy::Neutral;
    bool replyPolicy_ = false;
    bool linePolicy_ = false;
    int replyBias_ = 1;
    bool zenEval_ = false;
    bool zenDefense_ = false;
    int zenIntensity_ = 1;
    bool adaptive_ = false;
    int overhead_ = 75;
    int multiPV_ = 1;
    unsigned hash_ = 32;
    unsigned threads_ = 1;
    Table helperTable_{0};
    void resizeTables();
    Position board_ = *Position::fromFen(StartFen);
    Table table_;
    std::mutex output_;
    std::uint64_t generation_ = 0;
    std::shared_ptr<SearchControl> control_;
    std::thread worker_;
};

void Controller::emit(const std::string& text) {
    std::lock_guard guard(output_);
    std::cout << text << '\n' << std::flush;
}

void Controller::emit(std::uint64_t id, const std::string& text) {
    std::lock_guard guard(output_);
    if (id == generation_) std::cout << text << '\n' << std::flush;
}

void Controller::diagnose(const char* text) {
    if (debug_) std::cerr << "Pandamizu: " << text << '\n';
}

void Controller::drain() {
    if (worker_.joinable()) {
        control_->stop();
        worker_.join();
        control_.reset();
    }
}

void Controller::position(std::span<const std::string> tokens) {
    if (tokens.empty()) return diagnose("missing position");
    std::optional<Position> candidate;
    std::size_t start = 0;
    if (tokens.front() == "startpos") {
        candidate = Position::fromFen(StartFen, chess960_);
        start = 1;
    } else if (tokens.front() == "fen" && tokens.size() >= 7) {
        candidate = Position::fromFen(join(tokens.subspan(1, 6)), chess960_);
        start = 7;
    }
    if (!candidate) return diagnose("invalid FEN or position");
    if (start < tokens.size()) {
        if (tokens[start++] != "moves") return diagnose("expected moves");
        for (; start < tokens.size(); ++start) {
            auto move = candidate->parseMove(tokens[start]);
            if (!move) return diagnose("illegal position move");
            Undo undo;
            candidate->make(*move, undo);
        }
    }
    drain();
    board_ = std::move(*candidate);
}

void Controller::resizeTables() {
    helperTable_.resize(0);
    if (!table_.resize(hash_))
        std::cerr << "Pandamizu: Hash allocation failed, continuing without hash storage\n";
    if (threads_ == 2) table_.splitWith(helperTable_);
}

void Controller::setOption(std::span<const std::string> tokens) {
    if (tokens.empty() || lower(tokens.front()) != "name") return diagnose("expected option name");
    tokens = tokens.subspan(1);
    auto split = std::find_if(tokens.begin(), tokens.end(), [](const auto& s) { return lower(s) == "value"; });
    const auto name = lower(join(tokens.first(split - tokens.begin())));
    const auto value = split == tokens.end() ? "" : lower(join(tokens.subspan(split - tokens.begin() + 1)));
    auto n = numeric(value);
    if (name == "hash" && n && *n >= 1 && *n <= 128) {
        drain();
        hash_ = static_cast<unsigned>(*n);
        resizeTables();
    } else if (name == "threads" && n && *n >= 1 && *n <= 2) {
        drain();
        threads_ = static_cast<unsigned>(*n);
        resizeTables();
    } else if (name == "multipv" && n && *n >= 1 && *n <= 32) {
        drain();
        multiPV_ = static_cast<int>(*n);
    } else if (name == "clear hash" && split == tokens.end()) {
        drain();
        table_.clear();
        helperTable_.clear();
    } else if (name == "uci_chess960" && (value == "true" || value == "false")) {
        drain();
        if (chess960_ != (value == "true")) {
            chess960_ = value == "true";
            board_ = *Position::fromFen(StartFen, chess960_);
            table_.clear();
            helperTable_.clear();
        }
    } else if (name == "move overhead" && n && *n <= 5000) {
        overhead_ = static_cast<int>(*n);
    } else if (name == "ponder" && (value == "true" || value == "false")) {
        // Pondering itself is initiated by the GUI with an explicit go ponder.
    } else if (name == "style" && (value == "neutral" || value == "verify" || value == "zen"
                                   || value == "zen eval" || value == "zen defense"
                                   || value == "zen replies" || value == "zen lines")) {
        drain();
        if (replyPolicy_ != (value == "zen replies") || linePolicy_ != (value == "zen lines")) {
            table_.clear();
            helperTable_.clear();
        }
        replyPolicy_ = value == "zen replies";
        linePolicy_ = value == "zen lines";
        zenEval_ = value == "zen eval";
        zenDefense_ = value == "zen defense";
        policy_ = value == "zen" ? RootPolicy::Zen : value == "verify" ? RootPolicy::Verify : RootPolicy::Neutral;
    } else if (name == "zen reply bias" && n && *n <= 2) {
        drain();
        if ((replyPolicy_ || linePolicy_) && replyBias_ != static_cast<int>(*n)) {
            table_.clear();
            helperTable_.clear();
        }
        replyBias_ = static_cast<int>(*n);
    } else if (name == "zen intensity" && n && (*n == 1 || *n == 2)) {
        drain();
        zenIntensity_ = static_cast<int>(*n);
    } else if (name == "time policy" && (value == "fixed" || value == "adaptive")) {
        drain();
        adaptive_ = value == "adaptive";
    } else {
        diagnose("unknown option or invalid value");
    }
}

bool keyword(std::string_view word) {
    constexpr std::string_view names[] = {"wtime", "btime", "winc", "binc", "movestogo", "movetime",
        "depth", "nodes", "mate", "infinite", "ponder", "searchmoves"};
    return std::find(std::begin(names), std::end(names), word) != std::end(names);
}

void Controller::go(std::span<const std::string> tokens) {
    auto started = Clock::now();
    drain();

    Limits limits;
    limits.multiPV = multiPV_;
    limits.policy = policy_;
    limits.replyPolicy = replyPolicy_;
    limits.linePolicy = linePolicy_;
    limits.replyBias = replyBias_;
    if (zenEval_) limits.evaluation = zenIntensity_ == 1 ? Evaluation::SupportedActivity
                                                       : Evaluation::StrongSupportedActivity;
    if (zenDefense_) limits.evaluation = board_.side() == White ? Evaluation::WhiteResilience
                                                               : Evaluation::BlackResilience;
    std::optional<std::int64_t> time, moveTime;
    std::int64_t increment = 0;
    std::int64_t movesToGo = 30;
    const auto ownTime = board_.side() == White ? "wtime" : "btime";
    const auto ownInc = board_.side() == White ? "winc" : "binc";

    bool invalid = false;
    bool workLimited = false;
    for (std::size_t i = 0; i < tokens.size();) {
        const auto& word = tokens[i++];
        if (word == "ponder") limits.ponder = true;
        else if (word == "infinite") limits.infinite = true;
        else if (word == "searchmoves") {
            limits.restricted = true;
            auto start = i;
            while (i < tokens.size() && !keyword(tokens[i])) {
                auto move = board_.parseMove(tokens[i++]);
                if (!move) invalid = true;
                else if (std::find(limits.roots.begin(), limits.roots.end(), *move) == limits.roots.end())
                    limits.roots.push_back(*move);
            }
            if (start == i) invalid = true;
        } else if (keyword(word)) {
            auto n = i < tokens.size() ? numeric(tokens[i]) : std::nullopt;
            if (!n) {
                invalid = true;
                continue;
            }
            ++i;
            // Keep arithmetic well inside signed milliseconds, even for pathological input.
            auto v = static_cast<std::int64_t>(std::min(*n, std::uint64_t{1} << 50));
            if (word == ownTime) time = v;
            else if (word == ownInc) increment = v;
            else if (word == "movestogo") movesToGo = std::clamp<std::int64_t>(v, 1, 100);
            else if (word == "movetime") moveTime = v;
            else if (word == "nodes" || word == "depth" || word == "mate") {
                workLimited = true;
                if (word == "nodes") limits.nodes = std::min(limits.nodes, *n);
                else {
                    if (word == "mate") {
                        limits.replyPolicy = false;
                        limits.linePolicy = false;
                    }
                    auto depth = word == "depth" ? v : std::max<std::int64_t>(0, 2 * v - 1);
                    limits.depth = static_cast<int>(std::min<std::int64_t>(limits.depth, depth));
                }
            }
        }
    }
    if (invalid) {
        diagnose("invalid go limit or root move");
        limits.restricted = true;
        limits.roots.clear();
    } else if (!limits.ponder && !workLimited && !time && !moveTime) {
        limits.infinite = true;
    }
    limits.adaptive = adaptive_ && time && !moveTime;
    if (time) {
        auto usable = std::max<std::int64_t>(0, *time - overhead_);
        limits.softMs = std::min(usable, usable / movesToGo + 3 * increment / 4);
        limits.hardMs = std::min(usable, 3 * limits.softMs);
    }
    if (moveTime) {
        auto usable = std::max<std::int64_t>(0, *moveTime - overhead_);
        limits.softMs = std::min(limits.softMs, usable);
        limits.hardMs = std::min(limits.hardMs, usable);
    }

    std::uint64_t id;
    {
        std::lock_guard guard(output_);
        id = ++generation_;
    }
    control_ = std::make_shared<SearchControl>(limits, started);
    worker_ = std::thread([this, id, diagnostics = debug_, limits = std::move(limits), control = control_, root = board_] {
        auto report = [&](const Iteration& info) {
            std::ostringstream out;
            out << "info depth " << info.depth << " seldepth " << info.seldepth
                << " time " << info.time << " nodes " << info.nodes << " nps "
                << static_cast<std::uint64_t>(1000.0 * info.nodes / std::max<std::int64_t>(1, info.time))
                << " hashfull " << info.hashfull;
            if (limits.multiPV > 1) out << " multipv " << info.rank;
            out << " score ";
            int score = info.line.score;
            if (std::abs(score) >= MateBand) {
                int distance = (Mate - std::abs(score) + 1) / 2;
                out << "mate " << (score < 0 ? -distance : distance);
            } else out << "cp " << score;
            if (info.line.length) out << " pv" << pvText(root, info.line);
            emit(id, out.str());
        };
        auto result = search(root, limits, *control, table_, report, false, threads_ == 2 ? &helperTable_ : nullptr);
        if (diagnostics) {
            std::ostringstream stats;
            stats << "info string search_stats " << result.nodes << ' ' << result.completedDepth
                  << ' ' << result.attemptedDepth << ' ' << result.probes << ' ' << result.verified
                  << ' ' << result.verificationNodes << ' ' << result.substitutions;
            emit(id, stats.str());
        }
        control->waitForRelease();
        const auto& line = result.line;
        std::string output = "bestmove " + root.wire(line.moves[0]);
        if (line.length > 1) {
            Position reply = root;
            Undo undo;
            reply.make(line.moves[0], undo);
            auto legal = reply.legalMoves();
            if (!reply.claimable() && std::find(legal.begin(), legal.end(), line.moves[1]) != legal.end())
                output += " ponder " + reply.wire(line.moves[1]);
        }
        emit(id, output);
    });
}

void Controller::run() {
    for (std::string line; std::getline(std::cin, line);) {
        const auto tokens = words(line);
        if (tokens.empty()) continue;
        const auto& command = tokens.front();
        auto tail = std::span(tokens).subspan(1);
        if (command == "uci") {
            emit("id name Pandamizu\nid author philyawj and contributors\n"
                 "option name Threads type spin default 1 min 1 max 2\n"
                 "option name MultiPV type spin default 1 min 1 max 32\n"
                 "option name Hash type spin default 32 min 1 max 128\n"
                 "option name Clear Hash type button\n"
                 "option name Ponder type check default false\n"
                 "option name UCI_Chess960 type check default false\n"
                 "option name Move Overhead type spin default 75 min 0 max 5000\n"
                 "option name Style type combo default Neutral var Neutral var Zen var Verify var Zen Eval var Zen Defense var Zen Replies var Zen Lines\n"
                 "option name Zen Reply Bias type spin default 1 min 0 max 2\n"
                 "option name Zen Intensity type spin default 1 min 1 max 2\n"
                 "option name Time Policy type combo default Fixed var Fixed var Adaptive\nuciok");
        } else if (command == "isready") emit("readyok");
        else if (command == "setoption") setOption(tail);
        else if (command == "ucinewgame") {
            drain();
            board_ = *Position::fromFen(StartFen, chess960_);
            table_.clear();
            helperTable_.clear();
        } else if (command == "position") position(tail);
        else if (command == "go") go(tail);
        else if (command == "stop") drain();
        else if (command == "ponderhit" && control_) control_->hit(Clock::now());
        else if (command == "debug" && tail.size() == 1) debug_ = tail.front() == "on";
        else if (command == "quit") break;
    }
    drain();
}

void inspect() {
    // Offline oracle interface: variant (0/1), divide depth (0 for legal set), then six FEN fields.
    for (std::string line; std::getline(std::cin, line);) {
        auto tokens = words(line);
        auto depth = tokens.size() >= 2 ? numeric(tokens[1]) : std::nullopt;
        auto pos = tokens.size() == 8 && depth && *depth <= 6
            ? Position::fromFen(join(std::span(tokens).subspan(2)), tokens[0] == "1") : std::nullopt;
        if (!pos || !pos->verify()) {
            std::cout << "invalid\n" << std::flush;
            continue;
        }
        auto legal = pos->legalMoves();
        for (Move move : legal) {
            std::cout << pos->wire(move);
            if (*depth) {
                Undo undo;
                pos->make(move, undo);
                std::cout << ':' << perft(*pos, static_cast<int>(*depth) - 1);
                pos->unmake(move, undo);
            }
            std::cout << ' ';
        }
        std::cout << '\n' << std::flush;
    }
}

} // namespace
} // namespace mizu

int main(int argc, char** argv) {
#ifdef SIGPIPE
    std::signal(SIGPIPE, SIG_IGN);
#endif
    if (argc == 2 && std::string_view(argv[1]) == "--inspect") {
        mizu::inspect();
        return 0;
    }
    if (argc != 1) return 2;
    mizu::Controller().run();
}
