// Isolate static evaluation from tree shape and protocol overhead.
#include "position.hpp"

#include <chrono>
#include <iostream>

int main() {
    using namespace mizu;
    std::vector<Position> positions;
    for (std::string line; std::getline(std::cin, line);) {
        if (auto position = Position::fromFen(std::string_view(line).substr(2), line[0] == '1'))
            positions.push_back(std::move(*position));
        else
            return 1;
    }
    if (positions.empty()) return 1;
    constexpr int repeats = 25000;
    using Clock = std::chrono::steady_clock;
    for (int pass = 0; pass < 6; ++pass) {
        for (int index = 0; index < 4; ++index) {
            const int mode = pass % 2 ? 3 - index : index;
            const auto start = Clock::now();
            long long checksum = 0;
            for (int n = 0; n < repeats; ++n) {
                for (const auto& board : positions) {
                    Evaluation evaluation = mode == 0 ? Evaluation::Neutral
                        : mode == 1 ? Evaluation::SupportedActivity
                        : mode == 2 ? Evaluation::StrongSupportedActivity
                        : board.side() == White ? Evaluation::WhiteResilience : Evaluation::BlackResilience;
                    checksum += board.evaluate(evaluation);
                }
            }
            const auto elapsed = std::chrono::duration<double, std::nano>(Clock::now() - start).count();
            std::cout << pass << ' ' << mode << ' ' << elapsed / (positions.size() * repeats)
                      << ' ' << checksum << '\n';
        }
    }
}
