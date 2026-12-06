import subprocess
import sys

import chess

fixtures = [
    ("7k/8/8/4N3/3P4/8/8/K7 w - - 0 1", (12, 13)),
    ("7k/8/3p4/4N3/3P4/8/8/K7 w - - 0 1", (0, 0)),
    ("8/8/7k/8/8/1BB5/8/K7 w - - 0 1", (29, 30)),
    ("8/8/7k/8/8/1B1B4/8/K7 w - - 0 1", (0, 0)),
]
boards = [chess.Board(fen) for fen, _ in fixtures]
positions = boards + [board.mirror() for board in boards]
requests = "".join(f"0 {board.fen()}\n" for board in positions)
scores = [list(map(int, subprocess.check_output([binary], input=requests, text=True).splitlines()))
          for binary in sys.argv[1:3]]
for label, series in zip(("parent", "activity"), scores):
    if series[:4] != series[4:]:
        raise ValueError(f"{label}: mirror mismatch: {series}")
for (fen, (low, high)), before, after in zip(fixtures, *scores):
    if not low <= after - before <= high:
        raise ValueError(f"evaluation delta outside expected tapered band for {fen}: {after - before}")
    print(fen, before, after, after - before)
