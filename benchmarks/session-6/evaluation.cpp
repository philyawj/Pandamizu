// Benchmark the released evaluator outside search and UCI.
#include "position.hpp"

#include <chrono>
#include <iostream>

int main() {
    std::vector<mizu::Position> positions;
    for (std::string line; std::getline(std::cin, line);) {
        if (line.size() < 3) return 1;
        auto position = mizu::Position::fromFen(std::string_view(line).substr(2), line[0] == '1');
        if (!position) return 1;
        positions.push_back(std::move(*position));
    }
    if (positions.empty()) return 1;

    constexpr int repeats = 100000;
    for (int pass = 0; pass < 6; ++pass) {
        long long checksum = 0;
        const auto start = std::chrono::steady_clock::now();
        for (int repetition = 0; repetition < repeats; ++repetition) {
            for (const auto& board : positions) checksum += board.evaluate();
        }
        const auto elapsed = std::chrono::duration<double, std::nano>(std::chrono::steady_clock::now() - start);
        std::cout << elapsed.count() / (repeats * positions.size()) << ' ' << checksum << '\n';
    }
}
