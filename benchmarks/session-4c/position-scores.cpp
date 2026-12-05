#include "position.hpp"
#include <iostream>
#include <string>

int main() {
    for (std::string row; std::getline(std::cin, row);) {
        auto board = mizu::Position::fromFen(std::string_view(row).substr(2), row[0] == '1');
        if (!board || !board->verify()) return 1;
        std::cout << board->evaluate() << '\n';
    }
}
