"""Recheck changed choices with the last completed exact referee iteration."""
import json
from pathlib import Path
import sys

from corpus import board_for, referee
from decisions import quality


def main(source, out):
    cache = {}
    with referee() as judge, out.open("x") as log:
        for line in source.open():
            row = json.loads(line)
            moves = sorted({r["move"] for r in row["choices"].values()})
            if len(moves) > 1:
                key = (row["fen"], row["chess960"], *moves)
                if key not in cache:
                    cache[key] = quality(judge, board_for(row), moves, completed=True)
                row["quality"] = cache[key]
            log.write(json.dumps(row) + "\n")
            log.flush()


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
