#include "search.hpp"

#include <cstdlib>
#include <iostream>
#include <random>

using namespace mizu;

#define CHECK(test) do { if (!(test)) { std::cerr << __LINE__ << ": " #test "\n"; std::exit(1); } } while (false)

Position from(std::string_view fen, bool variant = false) {
    auto p = Position::fromFen(fen, variant);
    CHECK(p.has_value());
    return *p;
}

Move move(const Position& p, std::string_view wire) {
    auto m = p.parseMove(wire);
    CHECK(m.has_value());
    return *m;
}

SearchResult run(Position p, int depth, Table& table, bool reference = false) {
    Limits limits;
    limits.depth = depth;
    SearchControl control(limits, Clock::now());
    return search(p, limits, control, table, {}, reference);
}

int main() {
    auto start = from(StartFen);
    CHECK(perft(start, 5) == 4865609);
    constexpr std::string_view kiwi = "r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1";
    auto complex = from(kiwi);
    CHECK(perft(complex, 4) == 4085603);

    auto pinned = from("k3r3/8/8/3pP3/8/8/8/4K3 w - d6 0 1");
    auto noEp = from("k3r3/8/8/3pP3/8/8/8/4K3 w - - 0 1");
    CHECK(pinned.state().key == noEp.state().key && !pinned.parseMove("e5d6"));
    CHECK(from("k7/8/8/3pP3/8/8/8/4K3 w - d6 0 1").state().key
        != from("k7/8/8/3pP3/8/8/8/4K3 w - - 0 1").state().key);
    CHECK(from("k7/8/8/r4pPK/8/8/8/8 w - f6 0 1").state().key
        == from("k7/8/8/r4pPK/8/8/8/8 w - - 0 1").state().key);
    CHECK(!from("k7/8/8/8/8/8/8/rR1K4 w B - 0 1", true).parseMove("d1b1"));

    std::mt19937 random(701);
    for (Position root : {start, complex, from("2kr4/8/8/8/8/8/8/5KR1 w Gd - 0 1", true)}) {
        for (int i = 0; i < 100; ++i) {
            Position position = root;
            std::vector<std::pair<Move, Undo>> steps;
            for (int ply = 0; ply < 90; ++ply) {
                auto all = position.legalMoves();
                auto tactical = position.legalMoves(Stage::Tactical);
                auto quiet = position.legalMoves(Stage::Quiet);
                CHECK(tactical.size + quiet.size == all.size);
                CHECK(position.hasLegalMove() == (all.size != 0));
                CHECK(position.verify());
                if (!all.size) break;
                Move m = all.moves[random() % all.size];
                Undo u;
                position.make(m, u);
                steps.emplace_back(m, u);
            }
            while (!steps.empty()) {
                const auto& [m, u] = steps.back();
                position.unmake(m, u);
                CHECK(position.verify());
                steps.pop_back();
            }
            CHECK(position.fen() == root.fen() && position.state() == root.state());
        }
    }

    // Two repetitions of a four-ply cycle give the mover a claim before the last move.
    auto repeat = start;
    const std::array cycle{"g1f3", "g8f6", "f3g1", "f6g8"};
    for (int ply = 0; ply < 16; ++ply) {
        if (ply == 7) CHECK(!repeat.claimable() && repeat.mayClaimByMove());
        Undo u;
        repeat.make(move(repeat, cycle[ply % 4]), u);
        if (ply == 7) CHECK(repeat.occurrences() == 3 && repeat.claimable());
        CHECK(repeat.verify());
    }
    CHECK(repeat.occurrences() == 5 && repeat.automaticDraw());
    CHECK(repeat.state().context != from(repeat.fen()).state().context);

    auto passer = from("7k/8/1P6/8/8/8/8/K7 w - - 0 1");
    auto doubled = from("7k/8/1P6/8/1P6/8/8/K7 w - - 0 1");
    auto blocked = from("7k/p7/1P6/8/8/8/8/K7 w - - 0 1");
    auto switched = from("k7/8/8/8/8/1p6/8/7K b - - 0 1");
    CHECK(passer.state().pawnMg == -2 && passer.state().pawnEg == 32);
    CHECK(doubled.state().pawnMg == -26 && doubled.state().pawnEg == 8);
    CHECK(blocked.state().pawnMg == 0 && blocked.state().pawnEg == 0);
    CHECK(passer.evaluate() == switched.evaluate());
    // The d6 pawn removes c5 from the knight's eight destinations.
    auto mobility = from("7k/8/3p4/8/4N3/8/8/K7 w - - 0 1");
    auto mobilityMirror = from("k7/8/8/4n3/8/3P4/8/7K b - - 0 1");
    const auto& evaluated = mobility.state();
    CHECK(evaluated.phase == 1);
    const int mid = evaluated.mg + evaluated.pawnMg + 7 * 5;
    const int end = evaluated.eg + evaluated.pawnEg + 7 * 3;
    CHECK(mobility.evaluate() == (mid + 23 * end) / 24);
    CHECK(mobility.evaluate() == mobilityMirror.evaluate());
    auto supported = from("r5kr/ppp2ppp/8/4N3/3P4/8/PPP2PPP/R5KR w - - 0 1");
    auto supportedMirror = from("r5kr/ppp2ppp/8/3p4/4n3/8/PPP2PPP/R5KR b - - 0 1");
    const int supportedScore = supported.evaluate(Evaluation::SupportedActivity);
    CHECK(supportedScore > supported.evaluate());
    CHECK(supportedScore == supportedMirror.evaluate(Evaluation::SupportedActivity));
    CHECK(supported.evaluate(Evaluation::StrongSupportedActivity) > supportedScore);
    CHECK(passer.evaluate() == passer.evaluate(Evaluation::StrongSupportedActivity));
    auto exposed = from("r2q2kr/ppp2ppp/8/8/8/8/PPP5/R2Q2KR w - - 0 1");
    auto exposedMirror = from("r2q2kr/ppp5/8/8/8/8/PPP2PPP/R2Q2KR b - - 0 1");
    const int defended = exposed.evaluate(Evaluation::WhiteResilience);
    CHECK(defended < exposed.evaluate());
    CHECK(defended == exposedMirror.evaluate(Evaluation::BlackResilience));
    CHECK(exposed.evaluate(Evaluation::BlackResilience) > defended);
    CHECK(passer.evaluate() == passer.evaluate(Evaluation::WhiteResilience));
    for (auto pos : {start, from("k7/8/8/3pP3/8/8/8/4K3 w - d6 42 1")}) {
        State initial = pos.state();
        std::string fen = pos.fen();
        auto before = pos.makeNull();
        CHECK(pos.occurrences() == 1 && pos.state().ep == NoSquare);
        CHECK(pos.state().key == from(pos.fen()).state().key);
        pos.unmakeNull(before);
        CHECK(pos.fen() == fen && pos.state() == initial && pos.verify());
    }
    CHECK(start.nullMaterial() && !pinned.nullMaterial());
    Table table(1);
    CHECK(run(from("7k/6Q1/5K2/8/8/8/8/8 b - - 150 1"), 2, table).line.score == -Mate);
    CHECK(run(from("7k/8/5KQ1/8/8/8/8/8 w - - 149 1"), 2, table).line.score == Mate - 1);
    CHECK(run(from("7k/5Q2/6K1/8/8/8/8/8 b - - 150 1"), 2, table).line.score == 0);
    CHECK(run(from("7k/5Q2/6K1/8/8/8/8/8 b - - 0 1"), 2, table).line.score == 0);
    // Force the terminal position to occur at a quiescence leaf.
    for (auto fen : {"7k/8/5KQ1/8/8/8/8/8 w - - 0 1", "7k/8/5KQ1/8/8/8/8/8 w - - 149 1"}) {
        auto board = from(fen);
        for (auto [wire, score] : {std::pair{"g6f7", 0}, std::pair{"g6g7", Mate - 1}}) {
            Limits leaf;
            leaf.depth = 1;
            leaf.restricted = true;
            leaf.roots = {move(board, wire)};
            SearchControl control(leaf, Clock::now());
            auto result = search(board, leaf, control, table);
            CHECK(result.line.score == score && result.line.moves[0] == leaf.roots.front());
        }
    }
    CHECK(from("7k/8/8/8/2B5/8/8/3BK3 w - - 0 1").automaticDraw());
    CHECK(!from("7k/8/8/8/8/8/8/1N1NK3 w - - 0 1").automaticDraw());
    auto winning = from("4k3/8/8/8/8/8/3Q4/4K3 w - - 0 1");
    auto mirror = from("4k3/3q4/8/8/8/8/8/4K3 b - - 0 1");
    CHECK(winning.evaluate() > 800 && winning.evaluate() == mirror.evaluate());
    CHECK(run(from("4k3/8/8/8/8/8/3Q4/4K3 b - - 99 1"), 2, table).line.score == 0);
    CHECK(run(from("4k3/8/8/8/8/8/1P1Q4/4K3 w - - 100 1"), 2, table).line.score > 0);

    auto history = from("4k1n1/8/8/8/8/8/2Q5/4K1N1 w - - 0 1");
    for (int ply = 0; ply < 7; ++ply) {
        Undo undo;
        history.make(move(history, cycle[ply % 4]), undo);
    }
    auto fresh = from(history.fen());
    CHECK(fresh.state().key == history.state().key && fresh.state().halfmove == history.state().halfmove);
    CHECK(run(history, 3, table).line.score == 0);
    CHECK(run(fresh, 3, table).line.score < -700);
    CHECK(run(history, 3, table).line.score == 0);

    for (auto p : {start, winning, history, fresh, pinned,
             from("7k/8/5KQ1/8/8/8/8/8 w - - 149 1"), from("k7/7P/8/8/8/8/8/4K3 w - - 0 1")}) {
        table.clear();
        auto fast = run(p, 3, table);
        auto plain = run(p, 3, table, true);
        CHECK(fast.line.score == plain.line.score);
        for (int i = 0; i < fast.line.length; ++i) {
            Move m = fast.line.moves[i];
            CHECK(p.parseMove(p.wire(m)) == m);
            Undo u;
            p.make(m, u);
        }
    }
    auto knightMate = from("7n/5P1k/5K1p/3B4/8/8/8/8 w - - 0 1");
    auto forced = run(knightMate, 4, table);
    CHECK(forced.line.moves[0] == move(knightMate, "f7f8n") && forced.line.score == Mate - 1);
    Limits cap;
    cap.nodes = 100000;
    SearchControl work(cap, Clock::now());
    auto fixed = search(complex, cap, work, table);
    CHECK(fixed.nodes == cap.nodes);
    CHECK(fixed.line.length > 0);

    Table helper(1);
    for (Table* shard : {&table, &helper}) {
        shard->store(complex.state(), fixed.line.moves[0], 32, 1234, Bound::Exact);
        shard->selectEvaluation(Evaluation::SupportedActivity);
        CHECK(shard->probe(complex.state()).bound == Bound::Empty);
        shard->store(complex.state(), fixed.line.moves[0], 32, 2345, Bound::Exact);
        shard->selectEvaluation(Evaluation::SupportedActivity);
        CHECK(shard->probe(complex.state()).score == 2345);
        shard->selectEvaluation(Evaluation::StrongSupportedActivity);
        CHECK(shard->probe(complex.state()).bound == Bound::Empty);
        shard->store(complex.state(), fixed.line.moves[0], 32, 3456, Bound::Exact);
        shard->selectEvaluation(Evaluation::Neutral);
        CHECK(shard->probe(complex.state()).bound == Bound::Empty);
    }
    for (auto n : {1, 2, 3, 63, 1024, 100000}) {
        cap.nodes = n;
        cap.multiPV = 3;
        SearchControl bounded(cap, Clock::now());
        auto multi = search(complex, cap, bounded, table, {}, false, &helper);
        CHECK(multi.nodes == cap.nodes && multi.line.length > 0);
    }
    Limits timed;
    timed.ponder = true;
    timed.softMs = 40;
    timed.hardMs = 120;
    const auto started = Clock::time_point(Millis(1000));
    SearchControl clock(timed, started);
    CHECK(clock.holding() && !clock.outOfTime(false, started + Millis(500)));
    CHECK(clock.hit(started + Millis(500)));
    CHECK(!clock.holding() && !clock.hit(started + Millis(501)));
    CHECK(!clock.outOfTime(true, started + Millis(539)));
    CHECK(clock.outOfTime(true, started + Millis(540)));
    CHECK(!clock.outOfTime(false, started + Millis(619)));
    CHECK(clock.outOfTime(false, started + Millis(620)));
    clock.stop();
    CHECK(clock.cancelled());
    std::cout << "position, perft, draw and search checks passed\n";
}
