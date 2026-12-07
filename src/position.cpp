#include "position.hpp"

#include <algorithm>
#include <bit>
#include <charconv>
#include <cstdlib>
#include <limits>
#include <sstream>

namespace mizu {
namespace {

constexpr Bits bit(int sq) { return Bits{1} << sq; }
constexpr int rank(int sq) { return sq / 8; }
constexpr int file(int sq) { return sq % 8; }
constexpr int home(Color side) { return side == White ? 0 : 56; }
constexpr int forward(Color side) { return side == White ? 8 : -8; }
constexpr int kingTarget(Color side, bool shortSide) { return home(side) + (shortSide ? 6 : 2); }
constexpr int rookTarget(Color side, bool shortSide) { return home(side) + (shortSide ? 5 : 3); }
constexpr bool inside(int f, int r) { return f >= 0 && f < 8 && r >= 0 && r < 8; }
constexpr int absInt(int x) { return x < 0 ? -x : x; }
constexpr Bits AFile = 0x0101010101010101ULL;
constexpr Bits HFile = AFile << 7;

constexpr Bits pawnAttackMask(Bits pawns, Color color) {
    const Bits adjacent = ((pawns & ~AFile) >> 1) | ((pawns & ~HFile) << 1);
    return color == White ? adjacent << 8 : adjacent >> 8;
}
int pop(Bits& bits) {
    int sq = std::countr_zero(bits);
    bits &= bits - 1;
    return sq;
}

constexpr Bits scramble(Bits key) {
    key = (key ^ (key >> 30)) * 0xbf58476d1ce4e5b9ULL;
    key = (key ^ (key >> 27)) * 0x94d049bb133111ebULL;
    return key ^ (key >> 31);
}

struct Tables {
    std::array<Bits, 64> knights{}, kings{};
    std::array<std::array<Bits, 64>, 2> pawns{};
    std::array<std::array<Bits, 64>, 8> rays{};
    std::array<std::array<Bits, 64>, 16> keys{};
    std::array<std::array<Bits, 64>, 4> rights{};
    std::array<Bits, 8> ep{};
    std::array<std::array<Bits, 64>, 2> passedMask{};
    Bits black;
    std::array<std::array<int, 64>, 16> mg{}, eg{};
    static constexpr int dx[] = {0, 1, 0, -1, 1, -1, 1, -1};
    static constexpr int dy[] = {1, 0, -1, 0, 1, 1, -1, -1};
    static constexpr int phase[] = {0, 0, 1, 1, 2, 4, 0};

    constexpr Tables() {
        Bits seed = 0x92a4ffd7ba71ac19ULL;
        auto next = [&] { return scramble(seed += 0x9e3779b97f4a7c15ULL); };
        black = next();
        for (auto& key : ep) key = next();
        for (auto& right : rights)
            for (auto& key : right) key = next();

        for (int sq = 0; sq < 64; ++sq) {
            int f = file(sq), r = rank(sq);
            for (int i = 0; i < 8; ++i) {
                int x = f + dx[i], y = r + dy[i];
                if (inside(x, y)) kings[sq] |= bit(8 * y + x);
                while (inside(x, y)) {
                    rays[i][sq] |= bit(8 * y + x);
                    x += dx[i];
                    y += dy[i];
                }
            }
            for (int x = -2; x <= 2; ++x)
                for (int y = -2; y <= 2; ++y)
                    if (absInt(x * y) == 2 && inside(f + x, r + y))
                        knights[sq] |= bit(8 * (r + y) + f + x);
            for (Color color : {White, Black}) {
                int advance = color == White ? 1 : -1;
                for (int x : {-1, 1})
                    if (inside(f + x, r + advance))
                        pawns[color][sq] |= bit(8 * (r + advance) + f + x);
                for (int y = r + advance; y >= 0 && y < 8; y += advance)
                    for (int x = f - 1; x <= f + 1; ++x)
                        if (inside(x, y)) passedMask[color][sq] |= bit(8 * y + x);
                int rr = color == White ? r : 7 - r;
                int sign = color == White ? 1 : -1;
                int center = 14 - absInt(2 * f - 7) - absInt(2 * r - 7);
                for (Type type : {Pawn, Knight, Bishop, Rook, Queen, King}) {
                    Piece p = piece(color, type);
                    keys[p][sq] = next();
                    int mid = material(type), end = mid;
                    switch (type) {
                    case Pawn:
                        mid += 3 * rr + 3 * center - (rr == 1 ? 2 * center : 0);
                        end += rr * rr * 2 + center;
                        break;
                    case Knight: mid += 5 * center - 25; end += 3 * center - 18; break;
                    case Bishop: mid += 3 * center - (rr == 0 ? 10 : 0); end += 2 * center; break;
                    case Rook: mid += 2 * rr + (rr == 6 ? 12 : 0); end += 2 * center; break;
                    case Queen: mid += center - 3 * rr; end += 2 * center; break;
                    case King:
                        mid = -4 * center - 9 * rr + (rr == 0 && (f == 2 || f >= 6) ? 24 : 0);
                        end = 5 * center;
                        break;
                    default: break;
                    }
                    mg[p][sq] = sign * mid;
                    eg[p][sq] = sign * end;
                }
            }
        }
    }
};

constexpr Tables tables;

struct SlidingLines {
    std::array<Bits, 64> files{}, rising{}, falling{};
    std::array<std::array<std::uint8_t, 64>, 8> ranks{};

    constexpr SlidingLines() {
        for (int sq = 0; sq < 64; ++sq) {
            files[sq] = tables.rays[0][sq] | tables.rays[2][sq];
            rising[sq] = tables.rays[4][sq] | tables.rays[7][sq];
            falling[sq] = tables.rays[5][sq] | tables.rays[6][sq];
        }
        // Only interior rank blockers can change reach. The edge itself
        // remains reachable when occupied, as does every first blocker.
        for (int f = 0; f < 8; ++f) {
            for (int key = 0; key < 64; ++key) {
                for (int step : {-1, 1}) {
                    for (int target = f + step; target >= 0 && target < 8; target += step) {
                        ranks[f][key] |= 1u << target;
                        if ((key << 1) & (1u << target)) break;
                    }
                }
            }
        }
    }
};

constexpr SlidingLines lines;

constexpr Bits reverseRanks(Bits board) {
#if defined(__clang__) || defined(__GNUC__)
    return __builtin_bswap64(board);
#else
    board = (board >> 32) | (board << 32);
    board = ((board & 0xffff0000ffff0000ULL) >> 16) | ((board & 0x0000ffff0000ffffULL) << 16);
    return ((board & 0xff00ff00ff00ff00ULL) >> 8) | ((board & 0x00ff00ff00ff00ffULL) << 8);
#endif
}

Bits fileOrDiagonal(Bits mask, Bits occupied, Bits origin, Bits reversedOrigin) {
    // These lines have at most one square per rank. Byte reversal flips
    // their bit order, so unsigned subtraction finds both first blockers.
    const Bits blockers = occupied & mask;
    return ((blockers - origin) ^ reverseRanks(reverseRanks(blockers) - reversedOrigin)) & mask;
}

Bits diagonal(int sq, Bits occupied) {
    const Bits origin = bit(sq);
    const Bits reversedOrigin = bit(sq ^ 56);
    return fileOrDiagonal(lines.rising[sq], occupied, origin, reversedOrigin)
         | fileOrDiagonal(lines.falling[sq], occupied, origin, reversedOrigin);
}

Bits straight(int sq, Bits occupied) {
    const int base = sq & ~7;
    const auto key = (occupied >> (base + 1)) & 63;
    return (Bits{lines.ranks[file(sq)][key]} << base)
         | fileOrDiagonal(lines.files[sq], occupied, bit(sq), bit(sq ^ 56));
}

int square(std::string_view text) {
    if (text.size() != 2 || !inside(text[0] - 'a', text[1] - '1')) return NoSquare;
    return 8 * (text[1] - '1') + text[0] - 'a';
}

std::string name(int sq) {
    return {static_cast<char>('a' + file(sq)), static_cast<char>('1' + rank(sq))};
}

constexpr std::string_view symbols = ".PNBRQK..pnbrqk";

bool number(std::string_view text, int& out, int minimum) {
    auto [end, error] = std::from_chars(text.data(), text.data() + text.size(), out);
    return error == std::errc{} && end == text.data() + text.size() && out >= minimum;
}

int increment(int count) {
    return count < std::numeric_limits<int>::max() ? count + 1 : count;
}

} // namespace

std::optional<Position> Position::fromFen(std::string_view fen, bool chess960) {
    std::istringstream input{std::string(fen)};
    std::string placement, side, rights, ep, half, full, extra;
    if (!(input >> placement >> side >> rights >> ep >> half >> full) || input >> extra)
        return std::nullopt;
    Position p;
    p.chess960_ = chess960;
    int f = 0, r = 7;
    for (char c : placement) {
        if (c == '/' && f == 8 && r > 0) {
            f = 0;
            --r;
        } else if (c >= '1' && c <= '8') {
            f += c - '0';
            if (f > 8) return std::nullopt;
        } else {
            auto index = symbols.find(c);
            if (index == symbols.npos || c == '.' || f >= 8) return std::nullopt;
            Piece man = static_cast<Piece>(index);
            if (typeOf(man) == Pawn && (r == 0 || r == 7)) return std::nullopt;
            p.put(8 * r + f++, man);
        }
    }
    if (r != 0 || f != 8 || (side != "w" && side != "b")) return std::nullopt;
    for (Color color : {White, Black})
        if (std::popcount(p.pieces_[piece(color, King)]) != 1
            || std::popcount(p.colors_[color]) > 16
            || std::popcount(p.pieces_[piece(color, Pawn)]) > 8)
            return std::nullopt;

    p.side_ = side == "w" ? White : Black;
    if (rights != "-") {
        for (char c : rights) {
            Color color = c >= 'a' && c <= 'z' ? Black : White;
            char letter = color == Black ? c - 'a' + 'A' : c;
            int k = p.king(color);
            if (rank(k) != rank(home(color))) return std::nullopt;
            int rook = NoSquare;
            if (letter == 'K' || letter == 'Q') {
                bool shortSide = letter == 'K';
                int edge = shortSide ? 7 : 0;
                int step = shortSide ? -1 : 1;
                for (int col = edge; col != file(k); col += step) {
                    if (p.at(home(color) + col) == piece(color, Rook)) {
                        rook = home(color) + col;
                        break;
                    }
                    if (!chess960) break;
                }
            } else if (chess960 && letter >= 'A' && letter <= 'H') {
                rook = home(color) + letter - 'A';
            }
            if (rook == NoSquare || rook == k || p.at(rook) != piece(color, Rook)
                || (!chess960 && file(k) != 4)) return std::nullopt;
            auto& right = p.state_.rooks[2 * color + (rook > k)];
            if (right != NoSquare) return std::nullopt;
            right = rook;
        }
    }
    if (ep != "-") {
        int target = square(ep);
        int step = forward(p.side_);
        if (target == NoSquare || rank(target) != (p.side_ == White ? 5 : 2)
            || p.at(target) || p.at(target + step)
            || p.at(target - step) != piece(opposite(p.side_), Pawn)) return std::nullopt;
        p.state_.ep = target;
    }
    if (!number(half, p.state_.halfmove, 0) || !number(full, p.state_.fullmove, 1)
        || p.attacked(p.king(opposite(p.side_)), p.side_, p.colors_[White] | p.colors_[Black]))
        return std::nullopt;
    p.state_.key ^= p.stateKey();
    p.updatePawnStructure();
    p.pushHistory(true);
    return p;
}

std::string Position::fen() const {
    std::string text;
    for (int row = 7; row >= 0; --row) {
        int empty = 0;
        for (int col = 0; col < 8; ++col) {
            Piece p = at(8 * row + col);
            if (!p) {
                ++empty;
                continue;
            }
            if (empty) text += static_cast<char>('0' + empty);
            empty = 0;
            text += symbols[p];
        }
        if (empty) text += static_cast<char>('0' + empty);
        if (row) text += '/';
    }
    text += side_ == White ? " w " : " b ";
    std::size_t start = text.size();
    for (Color color : {White, Black})
        for (bool shortSide : {true, false}) {
            int rook = state_.rooks[2 * color + shortSide];
            if (rook == NoSquare) continue;
            char c = chess960_ ? 'A' + file(rook) : shortSide ? 'K' : 'Q';
            text += static_cast<char>(c + (color == Black ? 'a' - 'A' : 0));
        }
    if (text.size() == start) text += '-';
    text += ' ';
    text += state_.ep == NoSquare ? "-" : name(state_.ep);
    return text + " " + std::to_string(state_.halfmove) + " " + std::to_string(state_.fullmove);
}

std::string Position::wire(Move move) const {
    if (!move) return "0000";
    int to = move.to();
    if (move.kind() == Castle && !chess960_) to = kingTarget(side_, to > move.from());
    std::string text = name(move.from()) + name(to);
    if (move.kind() == Promotion) text += symbols[piece(Black, move.promotion())];
    return text;
}

std::optional<Move> Position::parseMove(std::string_view text) const {
    for (Move move : legalMoves())
        if (wire(move) == text) return move;
    return std::nullopt;
}

int Position::king(Color side) const { return std::countr_zero(pieces_[piece(side, King)]); }

bool Position::attacked(int sq, Color by, Bits occupied, Bits removed) const {
    auto attackers = [&](Type type) { return pieces_[piece(by, type)] & ~removed; };
    if ((tables.pawns[opposite(by)][sq] & attackers(Pawn))
        || (tables.knights[sq] & attackers(Knight))
        || (tables.kings[sq] & attackers(King))) return true;
    Bits queens = attackers(Queen);
    Bits bishops = queens | attackers(Bishop);
    Bits rooks = queens | attackers(Rook);
    // The unobstructed rays are a cheap rejection before finding blockers.
    return (((tables.rays[4][sq] | tables.rays[5][sq] | tables.rays[6][sq] | tables.rays[7][sq])
             & bishops) && (diagonal(sq, occupied) & bishops))
        || (((tables.rays[0][sq] | tables.rays[1][sq] | tables.rays[2][sq] | tables.rays[3][sq])
             & rooks) && (straight(sq, occupied) & rooks));
}

bool Position::inCheck() const {
    return attacked(king(side_), opposite(side_), colors_[White] | colors_[Black]);
}

bool Position::legalCastle(Move move) const {
    int k = move.from(), r = move.to();
    int kt = kingTarget(side_, r > k), rt = rookTarget(side_, r > k);
    Bits occupied = colors_[White] | colors_[Black];
    Bits emptyOrigins = occupied & ~(bit(k) | bit(r));
    auto path = [](int a, int b) {
        Bits result = 0;
        for (int s = std::min(a, b); s <= std::max(a, b); ++s) result |= bit(s);
        return result;
    };
    if (emptyOrigins & (path(k, kt) | path(r, rt))) return false;
    Bits through = (path(k, kt) & ~bit(kt)) | bit(k);
    while (through)
        if (attacked(pop(through), opposite(side_), occupied & ~bit(k))) return false;
    return !attacked(kt, opposite(side_), emptyOrigins | bit(rt));
}

bool Position::legal(Move move) const {
    if (move.kind() == Castle) return legalCastle(move);
    int from = move.from(), to = move.to();
    int taken = move.kind() == EnPassant ? to - forward(side_) : to;
    int k = typeOf(at(from)) == King ? to : king(side_);
    Bits occupied = ((colors_[White] | colors_[Black]) & ~(bit(from) | bit(taken))) | bit(to);
    return !attacked(k, opposite(side_), occupied, bit(taken));
}

template <bool First> bool Position::generate(Stage stage, MoveList& out) const {
    auto add = [&](Move move) {
        if (!legal(move)) return false;
        if constexpr (!First) out.add(move);
        return First;
    };
    Bits us = colors_[side_], them = colors_[opposite(side_)];
    Bits occupied = us | them;
    Bits enemies = them & ~pieces_[piece(opposite(side_), King)];
    int step = forward(side_);
    Bits pawns = pieces_[piece(side_, Pawn)];
    while (pawns) {
        int from = pop(pawns);
        int to = from + step;
        bool promotes = rank(to) == 0 || rank(to) == 7;
        if (stage != Stage::Quiet) {
            Bits targets = tables.pawns[side_][from] & enemies;
            if (promotes && !(occupied & bit(to))) targets |= bit(to);
            while (targets) {
                int target = pop(targets);
                if (promotes) {
                    for (Type type : {Queen, Rook, Bishop, Knight})
                        if (add(Move(from, target, Promotion, type))) return true;
                } else if (add(Move(from, target))) return true;
            }
            if (state_.ep != NoSquare && (tables.pawns[side_][from] & bit(state_.ep))
                && add(Move(from, state_.ep, EnPassant))) return true;
        }
        if (stage != Stage::Tactical && !promotes && !(occupied & bit(to))) {
            if (add(Move(from, to))) return true;
            if (rank(from) == (side_ == White ? 1 : 6) && !(occupied & bit(to + step))
                && add(Move(from, to + step))) return true;
        }
    }

    Bits targets = stage == Stage::Tactical ? enemies : stage == Stage::Quiet ? ~occupied
                                                           : enemies | ~occupied;
    for (Type type : {Knight, Bishop, Rook, Queen, King}) {
        Bits men = pieces_[piece(side_, type)];
        while (men) {
            int from = pop(men);
            Bits reach = 0;
            switch (type) {
            case Knight: reach = tables.knights[from]; break;
            case Bishop: reach = diagonal(from, occupied); break;
            case Rook: reach = straight(from, occupied); break;
            case Queen: reach = diagonal(from, occupied) | straight(from, occupied); break;
            case King: reach = tables.kings[from]; break;
            default: break;
            }
            reach &= targets;
            while (reach)
                if (add(Move(from, pop(reach)))) return true;
        }
    }
    if (stage != Stage::Tactical)
        for (bool shortSide : {true, false}) {
            int rook = state_.rooks[2 * side_ + shortSide];
            if (rook != NoSquare && add(Move(king(side_), rook, Castle))) return true;
        }
    return false;
}

MoveList Position::legalMoves(Stage stage) const {
    MoveList moves;
    generate<false>(stage, moves);
    return moves;
}

bool Position::hasLegalMove(Stage stage) const {
    MoveList unused;
    return generate<true>(stage, unused);
}

int Position::effectiveEp() const {
    int ep = state_.ep;
    if (ep == NoSquare) return NoSquare;
    Bits candidates = tables.pawns[opposite(side_)][ep] & pieces_[piece(side_, Pawn)];
    while (candidates)
        if (legal(Move(pop(candidates), ep, EnPassant))) return ep;
    return NoSquare;
}

Bits Position::stateKey() const {
    Bits key = side_ == Black ? tables.black : 0;
    int ep = effectiveEp();
    if (ep != NoSquare) key ^= tables.ep[file(ep)];
    for (std::size_t i = 0; i < state_.rooks.size(); ++i)
        if (state_.rooks[i] != NoSquare) key ^= tables.rights[i][state_.rooks[i]];
    return key;
}

void Position::put(int square, Piece p) {
    board_[square] = p;
    pieces_[p] |= bit(square);
    colors_[colorOf(p)] |= bit(square);
    state_.key ^= tables.keys[p][square];
    state_.mg += tables.mg[p][square];
    state_.eg += tables.eg[p][square];
    state_.phase += Tables::phase[typeOf(p)];
}

void Position::take(int square, Piece p) {
    board_[square] = Empty;
    pieces_[p] &= ~bit(square);
    colors_[colorOf(p)] &= ~bit(square);
    state_.key ^= tables.keys[p][square];
    state_.mg -= tables.mg[p][square];
    state_.eg -= tables.eg[p][square];
    state_.phase -= Tables::phase[typeOf(p)];
}

void Position::pushHistory(bool irreversible) {
    if (irreversible) {
        state_.epoch = history_.size();
        state_.context = 0;
    }
    int occurrences = 1;
    // A legal position cannot recur in fewer than four plies.
    for (std::size_t i = history_.size(); i - state_.epoch >= 4; i -= 2) {
        std::size_t previous = i - 4;
        if (history_[previous].key == state_.key) {
            occurrences += history_[previous].occurrences;
            break;
        }
    }
    state_.context = scramble(state_.key ^ std::rotl(state_.context, 21));
    history_.push_back({state_.key, occurrences});
}

bool Position::nullMaterial() const {
    Bits pawns = pieces_[piece(side_, Pawn)];
    Bits men = colors_[side_] & ~(pawns | pieces_[piece(side_, King)]);
    return pawns && std::popcount(men) >= 2;
}

State Position::makeNull() {
    State before = state_;
    state_.key ^= stateKey();
    side_ = opposite(side_);
    state_.ep = NoSquare;
    // A search-only pass is a barrier for game history and claim accounting.
    state_.halfmove = 0;
    state_.key ^= stateKey();
    pushHistory(true);
    state_.context ^= 0x84a113e8a52cf671ULL;
    return before;
}

void Position::unmakeNull(const State& before) {
    history_.pop_back();
    side_ = opposite(side_);
    state_ = before;
}

void Position::make(Move move, Undo& undo) {
    undo = {state_};
    int from = move.from(), to = move.to();
    Piece man = at(from);
    int oldEp = effectiveEp();
    state_.key ^= stateKey();
    state_.ep = NoSquare;
    if (move.kind() == Castle) {
        Piece rook = piece(side_, Rook);
        take(from, man);
        take(to, rook);
        put(kingTarget(side_, to > from), man);
        put(rookTarget(side_, to > from), rook);
    } else {
        int captured = move.kind() == EnPassant ? to - forward(side_) : to;
        if (Piece target = at(captured)) {
            undo.captured = target;
            undo.captureSquare = captured;
            take(captured, target);
        }
        take(from, man);
        Piece placed = move.kind() == Promotion ? piece(side_, move.promotion()) : man;
        put(to, placed);
        if (typeOf(man) == Pawn && absInt(to - from) == 16) state_.ep = (from + to) / 2;
    }
    for (auto& rook : state_.rooks)
        if (rook == from || rook == undo.captureSquare) rook = NoSquare;
    if (typeOf(man) == King)
        state_.rooks[2 * side_] = state_.rooks[2 * side_ + 1] = NoSquare;

    if (typeOf(man) == Pawn || typeOf(undo.captured) == Pawn)
        updatePawnStructure();
    bool reset = typeOf(man) == Pawn || undo.captured;
    state_.halfmove = reset ? 0 : increment(state_.halfmove);
    if (side_ == Black) state_.fullmove = increment(state_.fullmove);
    side_ = opposite(side_);
    state_.key ^= stateKey();
    pushHistory(reset || oldEp != NoSquare || state_.rooks != undo.state.rooks);
}

void Position::unmake(Move move, const Undo& undo) {
    side_ = opposite(side_);
    int from = move.from(), to = move.to();
    if (move.kind() == Castle) {
        Piece man = piece(side_, King), rook = piece(side_, Rook);
        take(kingTarget(side_, to > from), man);
        take(rookTarget(side_, to > from), rook);
        put(from, man);
        put(to, rook);
    } else {
        Piece placed = at(to);
        take(to, placed);
        put(from, move.kind() == Promotion ? piece(side_, Pawn) : placed);
        if (undo.captured) put(undo.captureSquare, undo.captured);
    }
    history_.pop_back();
    state_ = undo.state;
}

bool Position::mayClaimByMove() const {
    if (state_.halfmove >= 99) return true;
    for (std::size_t i = history_.size() - 1; i > state_.epoch;) {
        if (history_[--i].occurrences >= 2) return true;
        if (i == state_.epoch) break;
        --i;
    }
    return false;
}

bool Position::automaticDraw() const {
    if (state_.halfmove >= 150 || occurrences() >= 5) return true;
    auto both = [&](Type type) { return pieces_[piece(White, type)] | pieces_[piece(Black, type)]; };
    if (both(Pawn) || both(Rook) || both(Queen)) return false;
    Bits knights = both(Knight), bishops = both(Bishop);
    if (std::popcount(knights | bishops) <= 1) return true;
    constexpr Bits light = 0x55aa55aa55aa55aaULL;
    return !knights && (!(bishops & light) || !(bishops & ~light));
}

void Position::updatePawnStructure() {
    constexpr int passedBonus[] = {0, 3, 6, 12, 22, 40, 68, 0};
    state_.pawnMg = state_.pawnEg = 0;
    for (Color color : {White, Black}) {
        const Bits friendly = pieces_[piece(color, Pawn)];
        const Bits enemy = pieces_[piece(opposite(color), Pawn)];
        const int sign = color == White ? 1 : -1;
        const Bits adjacent = ((friendly & ~AFile) >> 1) | ((friendly & ~HFile) << 1);
        Bits pawns = friendly;
        while (pawns) {
            const int sq = pop(pawns);
            const Bits ownFile = AFile << file(sq);
            const Bits ahead = tables.passedMask[color][sq];
            if (!(adjacent & ownFile)) {
                state_.pawnMg -= sign * 12;
                state_.pawnEg -= sign * 8;
            }
            if (ahead & ownFile & friendly) {
                state_.pawnMg -= sign * 12;
                state_.pawnEg -= sign * 16;
            } else if (!(ahead & enemy)) {
                const int bonus = passedBonus[color == White ? rank(sq) : 7 - rank(sq)];
                state_.pawnMg += sign * (bonus / 4);
                state_.pawnEg += sign * bonus;
            }
        }
    }
}

template <bool Supported, bool Resilience>
int Position::evaluateTerms(int weight, Color defendedSide) const {
    constexpr int midWeight[] = {0, 0, 5, 5, 3, 1};
    constexpr int endWeight[] = {0, 0, 3, 4, 4, 2};
    const Bits occupied = colors_[White] | colors_[Black];
    const Color enemyOfDefended = opposite(defendedSide);
    int mg = state_.mg + state_.pawnMg;
    int eg = state_.eg + state_.pawnEg;
    for (Color color : {White, Black}) {
        const Color enemy = opposite(color);
        const Bits pawnThreats = pawnAttackMask(pieces_[piece(enemy, Pawn)], enemy);
        const Bits area = ~(colors_[color] | pawnThreats);
        const int sign = color == White ? 1 : -1;
        Bits controlled = 0;
        Bits shared = 0;
        Bits majorReach = 0;
        if constexpr (Supported) controlled = pawnAttackMask(pieces_[piece(color, Pawn)], color);
        for (Type type : {Knight, Bishop, Rook, Queen}) {
            Bits men = pieces_[piece(color, type)];
            int mobility = 0;
            while (men) {
                const int sq = pop(men);
                Bits reach = 0;
                switch (type) {
                case Knight: reach = tables.knights[sq]; break;
                case Bishop: reach = diagonal(sq, occupied); break;
                case Rook: reach = straight(sq, occupied); break;
                case Queen: reach = diagonal(sq, occupied) | straight(sq, occupied); break;
                default: break;
                }
                mobility += std::popcount(reach & area);
                if constexpr (Supported) {
                    shared |= reach & controlled;
                    controlled |= reach;
                }
                if constexpr (Resilience) {
                    if (color == enemyOfDefended) {
                        shared |= reach & controlled;
                        controlled |= reach;
                        if (type == Rook || type == Queen) majorReach |= reach;
                    }
                }
            }
            mg += sign * midWeight[type] * mobility;
            eg += sign * endWeight[type] * mobility;
        }
        if constexpr (Resilience) {
            if (color == enemyOfDefended && (pieces_[piece(color, Queen)]
                    || std::popcount(colors_[color] & ~(pieces_[piece(color, Pawn)] | pieces_[piece(color, King)])) >= 2)) {
                const int square = king(defendedSide);
                const Bits center = Bits{1} << square;
                const Bits files = center | ((center & ~AFile) >> 1) | ((center & ~HFile) << 1);
                const Bits front = defendedSide == White ? (files << 8) | (files << 16)
                                                          : (files >> 8) | (files >> 16);
                const Bits gateways = front & ~(pieces_[piece(defendedSide, Pawn)] | pawnThreats);
                const int danger = 3 * std::popcount(gateways) + 5 * std::popcount(gateways & controlled)
                    + 3 * std::popcount(gateways & (majorReach | shared));
                mg += sign * std::min(48, danger);
            }
        }
        if constexpr (Supported) {
            // Files c–f and relative ranks four through seven.
            const Bits forwardCenter = color == White ? 0x003c3c3c3c000000ULL : 0x0000003c3c3c3c00ULL;
            const Bits activePieces = pieces_[piece(color, Knight)] | pieces_[piece(color, Bishop)]
                | pieces_[piece(color, Rook)];
            const Bits safeCenter = forwardCenter & ~pawnThreats;
            const int access = std::popcount(shared & safeCenter & ~colors_[color]);
            const int footholds = std::popcount(controlled & safeCenter & activePieces);
            mg += sign * weight * std::min(20, 2 * access + 4 * footholds);
        }
    }
    const int phase = std::min(state_.phase, 24);
    const int white = (phase * mg + (24 - phase) * eg) / 24;
    return side_ == White ? white : -white;
}

// Root-only measure of useful options. Count distinct forward routes and
// penalize blocked minors; multiple pieces reaching a square do not multiply it.
int Position::strategicAccess(Color side) const {
    const auto enemy = opposite(side);
    const Bits occupied = colors_[side] | colors_[enemy];
    const Bits pawns = pieces_[piece(side, Pawn)];
    const Bits area = ~(colors_[side] | pawnAttackMask(pieces_[piece(enemy, Pawn)], enemy));
    const Bits forwardHalf = side == White ? 0xffffffff00000000ULL : 0x00000000ffffffffULL;
    Bits reachable = 0;
    Bits rookEntries = 0;
    int bottlenecks = 0;

    for (Type type : {Knight, Bishop, Rook}) {
        Bits men = pieces_[piece(side, type)];
        while (men) {
            const int sq = pop(men);
            Bits reach = type == Knight ? tables.knights[sq]
                       : type == Bishop ? diagonal(sq, occupied) : straight(sq, occupied);
            reach &= area;
            reachable |= reach;
            if (type == Rook) {
                const Bits fileMask = AFile << file(sq);
                if (!(pawns & fileMask)) rookEntries |= reach & fileMask;
            } else {
                bottlenecks += std::max(0, 4 - std::popcount(reach));
            }
        }
    }
    return 2 * std::popcount(forwardHalf & reachable)
         + std::popcount(forwardHalf & rookEntries) - 2 * bottlenecks;
}

int Position::evaluate() const {
    return evaluateTerms<false, false>(0, White);
}

int Position::evaluate(Evaluation evaluation) const {
    if (evaluation == Evaluation::Neutral) return evaluate();
    if (evaluation == Evaluation::WhiteResilience || evaluation == Evaluation::BlackResilience)
        return evaluateTerms<false, true>(0, evaluation == Evaluation::WhiteResilience ? White : Black);
    return evaluateTerms<true, false>(evaluation == Evaluation::SupportedActivity ? 1 : 2, White);
}

bool Position::verify() const {
    auto rebuilt = fromFen(fen(), chess960_);
    if (!rebuilt || board_ != rebuilt->board_ || pieces_ != rebuilt->pieces_
        || colors_ != rebuilt->colors_ || evaluate() != rebuilt->evaluate()) return false;
    auto expected = rebuilt->state_;
    expected.epoch = state_.epoch;
    expected.context = 0;
    for (std::size_t i = state_.epoch; i < history_.size(); ++i)
        expected.context = scramble(history_[i].key ^ std::rotl(expected.context, 21));
    int repeats = 0;
    for (std::size_t i = state_.epoch; i < history_.size(); ++i)
        repeats += history_[i].key == state_.key;
    return expected == state_ && history_.back().key == state_.key && repeats == occurrences();
}

std::uint64_t perft(Position& position, int depth) {
    if (depth == 0) return 1;
    auto moves = position.legalMoves();
    if (depth == 1) return moves.size;
    std::uint64_t nodes = 0;
    for (Move move : moves) {
        Undo undo;
        position.make(move, undo);
        nodes += perft(position, depth - 1);
        position.unmake(move, undo);
    }
    return nodes;
}

} // namespace mizu
