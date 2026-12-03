#!/usr/bin/env python3
"""Run the independent python-chess legal move and divide oracle."""

import argparse
import random
import subprocess

import chess

KIWI = "r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1"
FIXTURES = [
    ("4k3/8/8/8/8/8/8/5KR1 w G - 0 1", True),  # swap
    ("4k3/8/8/8/8/8/8/6KR w H - 0 1", True),  # stationary king
    ("4k3/8/8/8/8/8/8/4KR2 w F - 0 1", True),  # stationary rook
    ("k7/8/8/8/8/8/8/rR1K4 w B - 0 1", True),  # pinned rook
    ("4kr2/8/8/8/8/8/8/4K2R w H - 0 1", True),  # attacked transit
    ("4k3/8/8/8/8/8/8/R2K2RR w GA - 0 1", True),  # specifically entitled rook
    ("k3r3/8/8/3pP3/8/8/8/4K3 w - d6 0 1", False),
    ("k7/8/8/r4pPK/8/8/8/8 w - f6 0 1", False),
    ("k4b1r/6P1/8/8/8/8/8/4K3 w - - 0 1", False),
    ("r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1", False),
]


def perft(board, depth):
    if depth == 0:
        return 1
    if depth == 1:
        return board.legal_moves.count()
    return sum(divide(board, depth).values())


def divide(board, depth):
    out = {}
    for move in list(board.legal_moves):
        board.push(move)
        out[move.uci()] = perft(board, depth - 1)
        board.pop()
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("engine")
    args = parser.parse_args()
    rng = random.Random(701)
    legal_count = 0
    with subprocess.Popen([args.engine, "--inspect"], stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE, text=True) as engine:
        def query(board, depth=0, xfen=False):
            nonlocal legal_count
            fen = board.fen(shredder=board.chess960 and not xfen, en_passant="fen")
            engine.stdin.write(f"{int(board.chess960)} {depth} {fen}\n")
            engine.stdin.flush()
            fields = engine.stdout.readline().split()
            assert fields != ["invalid"], fen
            if depth:
                actual = {m: int(n) for m, n in (field.split(":") for field in fields)}
                expected = divide(board, depth)
                assert actual == expected, (fen, depth, expected.items() - actual.items(),
                                            actual.items() - expected.items())
                return sum(actual.values())
            legal_count += 1
            expected = {move.uci() for move in board.legal_moves}
            assert set(fields) == expected and len(fields) == len(expected), (
                fen, expected - set(fields), set(fields) - expected)

        totals = [query(chess.Board(), 5), query(chess.Board(KIWI), 4)]
        assert totals == [4865609, 4085603]
        castling_divides = 0
        for index in range(960):
            board = chess.Board.from_chess960_pos(index)
            query(board, 2)
            query(board, xfen=True)
            if index % 15 == 0:
                # Exercise both rook origins after removing the other movers.
                for rook in board.pieces(chess.ROOK, chess.WHITE):
                    cleared = chess.Board(None, chess960=True)
                    king = board.king(chess.WHITE)
                    cleared.set_piece_at(king, chess.Piece(chess.KING, chess.WHITE))
                    cleared.set_piece_at(rook, chess.Piece(chess.ROOK, chess.WHITE))
                    enemy_file = (chess.square_file(rook) + 4) % 8
                    cleared.set_piece_at(chess.square(enemy_file, 7),
                                         chess.Piece(chess.KING, chess.BLACK))
                    cleared.castling_rights = chess.BB_SQUARES[rook]
                    query(cleared, 3)
                    castling_divides += 1
        for fen, variant in FIXTURES:
            board = chess.Board(fen, chess960=variant)
            for test in (board, board.mirror()):
                query(test, 3)
        for i in range(200):
            board = chess.Board.from_chess960_pos(rng.randrange(960)) if i % 2 else chess.Board()
            for _ in range(65):
                query(board)
                moves = sorted(board.legal_moves, key=chess.Move.uci)
                if not moves:
                    break
                board.push(rng.choice(moves))
        engine.stdin.close()
        assert engine.wait(timeout=5) == 0
    assert legal_count >= 10000, legal_count
    print(f"{legal_count} legal sets, 960 start divides, {castling_divides + 20} special divides, "
          f"startpos/Kiwipete totals {totals}")


if __name__ == "__main__":
    main()
