"""Diagnose objective root coverage before applying any Zen preference."""
import argparse
import json
from pathlib import Path

import chess.engine

from contrast import robust
from corpus import last_group, position
from replay import FROZEN, read_rows, search


def main(source):
    with chess.engine.SimpleEngine.popen_uci(FROZEN) as engine:
        for row in read_rows(source):
            label = robust(row)
            if not label:
                continue
            board = position(row)
            for nodes in (300_000, 1_000_000):
                objective = search(engine, board, nodes)
                forced = {}
                for move in sorted(set([label["high"], label["low"], objective["move"]])):
                    limit = chess.engine.Limit(depth=objective["depth"])
                    forced[move] = last_group(engine, board, limit, 1, [board.parse_uci(move)])
                print(json.dumps(dict(fen=row["fen"], nodes=nodes, label=label, objective=objective,
                                      forced=forced)), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    main(parser.parse_args().source)
