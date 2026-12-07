#pragma once

#include "position.hpp"

#include <atomic>
#include <chrono>
#include <condition_variable>
#include <functional>
#include <limits>
#include <mutex>

namespace mizu {

constexpr int Mate = 31000;
constexpr int MateBand = Mate - MaxPly;
constexpr int Infinity = 32000;

enum class Bound : std::uint8_t { Empty, Exact, Lower, Upper };

struct Entry {
    Bits key = 0;
    Bits context = 0;
    int halfmove = 0;
    Move move;
    std::int16_t score = 0;
    std::uint8_t depth = 0;
    Bound bound = Bound::Empty;
    std::uint16_t generation = 0;
};

class Table {
public:
    explicit Table(unsigned mib = 32) { resize(mib); }
    Table(const Table&) = delete;
    Table& operator=(const Table&) = delete;
    bool resize(unsigned mib);
    void splitWith(Table& helper);
    void clear();
    void selectEvaluation(Evaluation evaluation);
    void nextGeneration();
    Entry probe(const State& state) const;
    void store(const State& state, Move move, int depth, int score, Bound bound);
    int hashfull() const;
    std::size_t clusters() const { return clusters_.size(); }

private:
    using Cluster = std::array<Entry, 4>;
    std::vector<Cluster> storage_;
    std::span<Cluster> clusters_;
    std::uint16_t generation_ = 0;
    Evaluation evaluation_ = Evaluation::Neutral;
};

using Clock = std::chrono::steady_clock;
using Millis = std::chrono::milliseconds;
constexpr auto UnlimitedMs = std::numeric_limits<std::int64_t>::max();

enum class RootPolicy { Neutral, Verify, Zen };

struct Limits {
    RootPolicy policy = RootPolicy::Neutral;
    Evaluation evaluation = Evaluation::Neutral;
    bool adaptive = false;
    bool replyPolicy = false;
    bool linePolicy = false;
    int replyBias = 0;
    int depth = MaxPly / 2;
    std::uint64_t nodes = std::numeric_limits<std::uint64_t>::max();
    std::int64_t softMs = UnlimitedMs;
    std::int64_t hardMs = UnlimitedMs;
    int multiPV = 1;
    bool ponder = false;
    bool infinite = false;
    bool restricted = false;
    std::vector<Move> roots;
};

class SearchControl {
public:
    SearchControl(const Limits& limits, Clock::time_point started);
    void stop();
    bool hit(Clock::time_point now);
    void waitForRelease();
    bool cancelled() const { return stopped_.load(std::memory_order_relaxed); }
    bool outOfTime(bool soft, Clock::time_point now, int softPercent = 100) const;
    std::int64_t elapsed() const;
    bool holding() const;

private:
    Clock::time_point started_;
    std::int64_t softMs_;
    std::int64_t hardMs_;
    bool infinite_;
    std::atomic<std::int64_t> chargeStart_;
    std::atomic<bool> stopped_{false};
    std::mutex mutex_;
    std::condition_variable release_;
};

struct SearchLine {
    int score = 0;
    std::array<Move, MaxPly> moves{};
    int length = 0;
    void prepend(Move move, const SearchLine& child);
};

struct Iteration {
    int depth;
    int seldepth;
    std::int64_t time;
    std::uint64_t nodes;
    int hashfull;
    SearchLine line;
    int rank = 1;
};

struct SearchResult {
    int completedDepth = 0;
    int attemptedDepth = 0;
    int verified = 0;
    int probes = 0;
    int substitutions = 0;
    std::uint64_t verificationNodes = 0;
    SearchLine line;
    std::uint64_t nodes = 0;
};

// Disabling PVS and TT provides a full-window alpha-beta test reference.
SearchResult search(Position root, const Limits& limits, SearchControl& control, Table& table,
                    const std::function<void(const Iteration&)>& report = {}, bool reference = false,
                    Table* helperTable = nullptr);

} // namespace mizu
