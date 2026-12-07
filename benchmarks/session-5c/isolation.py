"""Exercise experimental work at depth before returning to frozen Neutral."""
import argparse
import io
from pathlib import Path
import sys

import chess
import chess.engine

from replay import FROZEN, search

sys.path.insert(0, str(Path("tests").resolve()))
from protocol import Pipe


def verify(binary, style):
    boards = [chess.Board(), chess.Board.from_chess960_pos(99)]
    with (chess.engine.SimpleEngine.popen_uci(binary) as candidate,
          chess.engine.SimpleEngine.popen_uci(FROZEN) as frozen):
        for board in boards:
            cold = search(frozen, board, 300_000)
            game = object()
            for bias in (1, 2):
                candidate.configure({"Style": style, "Zen Reply Bias": bias})
                work = candidate.analyse(board, chess.engine.Limit(nodes=300_000), game=game)
                assert work["depth"] >= 5
                candidate.configure({"Style": "Neutral"})
                neutral = candidate.analyse(board, chess.engine.Limit(nodes=300_000), game=game)
                assert [m.uci() for m in neutral["pv"]] == cold["pv"]
                assert (neutral["depth"], neutral["nodes"], str(neutral["score"].relative)) == (
                    cold["depth"], cold["nodes"], cold["score"])

    trace = io.StringIO()
    pipe = Pipe(binary, trace)
    try:
        pipe.send(f"setoption name Style value {style}")
        pipe.send("go depth 20")
        pipe.recv("info depth 5 ", boards[0])
        pipe.send("setoption name Style value Neutral")
        pipe.finish(boards[0])
        pipe.send("go depth 3 searchmoves e2e4")
        pipe.finish(boards[0], "e2e4")
        pipe.send("quit")
    finally:
        pipe.close()
    assert pipe.lines.empty(), trace.getvalue()
    print(style, "four depth-five-or-deeper warm returns matched and active switch drained once")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary")
    args = parser.parse_args()
    for style in ("Zen Replies", "Zen Lines"):
        verify(args.binary, style)
