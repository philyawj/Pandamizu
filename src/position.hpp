#pragma once

#include <array>
#include <cstdint>
#include <optional>
#include <span>
#include <string>
#include <string_view>
#include <vector>

namespace mizu {

using Bits = std::uint64_t;
enum Color { White, Black };
constexpr Color opposite(Color color) { return color == White ? Black : White; }
enum Type { Empty, Pawn, Knight, Bishop, Rook, Queen, King };
using Piece = std::uint8_t;
constexpr Piece piece(Color color, Type type) { return type + 8 * color; }
constexpr Type typeOf(Piece p) { return static_cast<Type>(p & 7); }
constexpr Color colorOf(Piece p) { return static_cast<Color>(p >> 3); }
constexpr int NoSquare = 64;
constexpr int MaxPly = 128;
inline constexpr std::string_view StartFen =
    "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1";

enum MoveKind { Normal, EnPassant, Castle, Promotion };

struct Move {
    std::uint16_t bits = 0;
    constexpr Move() = default;
    constexpr Move(int from, int to, MoveKind kind = Normal, Type promote = Knight)
        : bits(from | (to << 6) | (kind << 12)
               | (kind == Promotion ? (promote - Knight) << 14 : 0)) {}
    int from() const { return bits & 63; }
    int to() const { return (bits >> 6) & 63; }
    MoveKind kind() const { return static_cast<MoveKind>((bits >> 12) & 3); }
    Type promotion() const { return static_cast<Type>(Knight + (bits >> 14)); }
    explicit operator bool() const { return bits != 0; }
    bool operator==(const Move&) const = default;
};

struct MoveList {
    std::array<Move, 512> moves{};
    std::size_t size = 0;
    void add(Move move) { moves[size++] = move; }
    auto begin() const { return moves.begin(); }
    auto end() const { return moves.begin() + size; }
};

// All = evasions or standard full list. Tactical includes all promotions.
// Quiet is the complementary stage, including castling.
enum class Stage { All, Tactical, Quiet };
enum class Evaluation { Neutral, SupportedActivity, StrongSupportedActivity, WhiteResilience, BlackResilience };

struct State {
    std::array<std::uint8_t, 4> rooks{NoSquare, NoSquare, NoSquare, NoSquare};
    int ep = NoSquare;
    int halfmove = 0;
    int fullmove = 1;
    Bits key = 0;
    Bits context = 0;
    std::size_t epoch = 0;
    int mg = 0;
    int eg = 0;
    int phase = 0;
    int pawnMg = 0;
    int pawnEg = 0;
    bool operator==(const State&) const = default;
};

struct Undo {
    State state;
    Piece captured = Empty;
    int captureSquare = NoSquare;
};

class Position {
public:
    static std::optional<Position> fromFen(std::string_view fen, bool chess960 = false);
    std::string fen() const;
    std::string wire(Move move) const;
    std::optional<Move> parseMove(std::string_view wire) const;
    MoveList legalMoves(Stage stage = Stage::All) const;
    bool hasLegalMove(Stage stage = Stage::All) const;
    void make(Move move, Undo& undo);
    void unmake(Move move, const Undo& undo);
    State makeNull();
    void unmakeNull(const State& before);
    bool nullMaterial() const;
    void reserveSearchHistory() { history_.reserve(history_.size() + MaxPly + 1); }

    Color side() const { return side_; }
    bool chess960() const { return chess960_; }
    Piece at(int square) const { return board_[square]; }
    const State& state() const { return state_; }
    bool inCheck() const;
    int evaluate() const;
    int strategicAccess(Color side) const;
    int evaluate(Evaluation evaluation) const;
    int occurrences() const { return history_.back().occurrences; }
    bool mayClaimByMove() const;
    bool claimable() const { return state_.halfmove >= 100 || occurrences() >= 3; }
    bool automaticDraw() const;
    bool verify() const;

private:
    template <bool Supported, bool Resilience> int evaluateTerms(int weight, Color defendedSide) const;

    struct HistoryEntry {
        Bits key;
        int occurrences;
        bool operator==(const HistoryEntry&) const = default;
    };

    template <bool First> bool generate(Stage stage, MoveList& result) const;
    int king(Color side) const;
    bool attacked(int square, Color by, Bits occupied, Bits removed = 0) const;
    bool legal(Move move) const;
    bool legalCastle(Move move) const;
    int effectiveEp() const;
    Bits stateKey() const;
    void updatePawnStructure();
    void put(int square, Piece p);
    void take(int square, Piece p);
    void pushHistory(bool irreversible);

    std::array<Piece, 64> board_{};
    std::array<Bits, 16> pieces_{};
    std::array<Bits, 2> colors_{};
    Color side_ = White;
    bool chess960_ = false;
    State state_;
    std::vector<HistoryEntry> history_;
};

std::uint64_t perft(Position& position, int depth);
constexpr int material(Type type) {
    constexpr int values[] = {0, 100, 320, 335, 500, 950, 20000};
    return values[type];
}

} // namespace mizu
