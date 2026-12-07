"""Cross-check experimental scores and output against the Release executable."""
import argparse

import chess.engine

from corpus import position
from replay import read_rows, search


def capture(binary, rows):
    results = []
    with chess.engine.SimpleEngine.popen_uci(binary) as engine:
        for style in ("Zen Replies", "Zen Lines"):
            for bias in (1, 2):
                engine.configure({"Style": style, "Zen Reply Bias": bias})
                for row in rows:
                    info = search(engine, position(row), 300_000)
                    results.append({k: v for k, v in info.items() if k != "seconds"})
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus")
    parser.add_argument("executables", nargs="+")
    args = parser.parse_args()
    natural = read_rows(args.corpus)
    rows = natural[::14][:12]
    frozen = capture(args.executables[0], rows)
    for exe in args.executables[1:]:
        assert capture(exe, rows) == frozen, exe
        print(f"{exe}: {len(frozen)} cold mode/position scores, PVs, completed depths and nodes matched")
