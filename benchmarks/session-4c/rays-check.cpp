#include "position.cpp"
#include <iostream>

namespace mizu {
Bits walk(int square, Bits occupied, int first) {
    Bits out = 0;
    for (int dir = first; dir < first + 4; ++dir) {
        int f = file(square) + Tables::dx[dir];
        int r = rank(square) + Tables::dy[dir];
        for (; inside(f, r); f += Tables::dx[dir], r += Tables::dy[dir]) {
            const Bits target = bit(r * 8 + f);
            out |= target;
            if (occupied & target) break;
        }
    }
    return out;
}

int check() {
    int cases = 0;
    for (int square = 0; square < 64; ++square) {
        for (int first : {0, 4}) {
            const Bits relevant = walk(square, 0, first);
            const auto attack = first == 0 ? straight : diagonal;
            Bits subset = 0;
            do {
                for (Bits other : {Bits{0}, ~relevant}) {
                    const Bits occupied = subset | other;
                    if (attack(square, occupied) != walk(square, occupied, first)) {
                        std::cerr << "failed " << square << ' ' << first << ' ' << occupied << '\n';
                        return 1;
                    }
                    ++cases;
                }
                subset = (subset - relevant) & relevant;
            } while (subset);
        }
    }
    std::cout << cases << " sliding-attack cases matched geometric walk\n";
    return 0;
}
}
int main() { return mizu::check(); }
