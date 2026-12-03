#!/usr/bin/env python3
"""Run the cold 32-position, 100k-node Neutral baseline twice."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import random
import statistics
import time

import chess

from differential import KIWI
from protocol import Pipe, replay_pv


def suite():
    rng = random.Random(2602)
    for variant in (False, True):
        plies = (12, 16, 20, 22, 28, 32, 35, 36, 39, 40, 45, 50) if not variant else (
            0, 0, 12, 18, 25, 32, 35, 40)
        for count in plies:
            while True:
                board = chess.Board.from_chess960_pos(rng.randrange(960)) if variant else chess.Board()
                for _ in range(count):
                    moves = sorted(board.legal_moves, key=chess.Move.uci)
                    if not moves:
                        break
                    board.push(rng.choice(moves))
                if not board.is_game_over(claim_draw=True) and board.ply() == count:
                    yield board
                    break
    for fen in (
        chess.STARTING_FEN,
        KIWI,
        "8/5kp1/4p2p/3pP3/3P1P2/7P/5K2/8 w - - 0 1",
        "3r2k1/5pp1/3p3p/8/3P4/3K4/1R4PP/8 b - - 0 1",
        "8/8/3k4/1p4p1/P2P2P1/8/4K3/8 b - - 0 1",
        "8/8/5k2/8/2P5/4K3/8/8 w - - 0 1",
        "4k3/7p/2b3p1/3p4/3P4/5N1P/6P1/4K3 w - - 0 1",
        "8/2p5/3p4/KP5r/1R3p1k/8/4P1P1/8 w - - 0 1",
        "8/3k4/2p1p2p/2P1Pp2/5P2/5K2/7P/8 w - - 0 1",
        "8/8/2nk4/2p2p2/2P2P2/3BK3/8/8 b - - 0 1",
        "8/1r4kp/2P3p1/8/5K2/6P1/R6P/8 w - - 0 1",
        "4k3/8/8/8/8/2p1K3/3B4/8 b - - 0 1",
    ):
        yield chess.Board(fen)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("engine")
    parser.add_argument("out", type=Path)
    parser.add_argument("--rounds", type=int, default=2)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    scores = []
    positions = list(suite())
    assert len(positions) == 32 and all(p.is_valid() for p in positions)
    with (args.out / "requests.log").open("w") as trace:
        engine = Pipe(args.engine, trace)
        try:
            for _ in range(args.rounds):
                rows = []
                for board in positions:
                    fen = board.fen(shredder=board.chess960, en_passant="fen")
                    engine.send(f"setoption name UCI_Chess960 value {str(board.chess960).lower()}")
                    engine.send("setoption name Clear Hash")
                    engine.send(f"position fen {fen}")
                    engine.send("isready")
                    engine.recv("readyok")
                    start = engine.send("go nodes 100000")
                    last = None
                    while True:
                        when, line = engine.lines.get(timeout=20)
                        if line.startswith("bestmove "):
                            elapsed = when - start
                            child = board.copy(stack=False)
                            parts = line.split()
                            child.push(child.parse_uci(parts[1]))
                            if len(parts) == 4:
                                child.parse_uci(parts[3])
                            break
                        replay_pv(board, line)
                        last = line.split()
                    assert last and int(last[8]) <= 100000
                    row = {"fen": fen, "960": board.chess960, "bestmove": line,
                           "completed": last[:5] + last[7:9] + last[11:],
                           "completed_nodes": int(last[8]), "seconds": elapsed}
                    rows.append(row)
                scores.append(rows)
        finally:
            engine.close()
    def signature(rows):
        return [{k: v for k, v in row.items() if k != "seconds"} for row in rows]

    replay = signature(scores[0])
    assert all(signature(rows) == replay for rows in scores[1:])
    data = json.dumps(replay, indent=2) + "\n"
    (args.out / "signature.json").write_text(data)
    (args.out / "timings.json").write_text(json.dumps(scores, indent=2) + "\n")
    for i, rows in enumerate(scores, 1):
        nps = [row["completed_nodes"] / row["seconds"] for row in rows]
        print(f"run {i}: {sum(r['seconds'] for r in rows):.3f} s search wall, "
              f"{statistics.median(nps):.0f} median completed-nodes / wall second, "
              f"{sum(r['completed_nodes'] for r in rows)} completed nodes")
    print(f"32-position signature SHA-256 {sha256(data.encode()).hexdigest()}")


if __name__ == "__main__":
    main()
