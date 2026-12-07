"""Second referee quality check on deterministic development contrasts."""
import argparse
import json
from pathlib import Path
import random

import chess.engine

from contrast import robust
from corpus import last_group, open_referee, position, variations
from replay import read_rows

ARASAN = Path(".local/session2/arasan-26.1").resolve()


def run(source, legacy_nodes):
    rng = random.Random(2026120626)
    pairs = [(row, match) for row in read_rows(source)
             if not row["chess960"] and (match := robust(row))]
    with chess.engine.SimpleEngine.popen_uci(ARASAN / "arasanx-64-neon", cwd=ARASAN) as judge:
        judge.configure({"Hash": 32, "Threads": 1, "OwnBook": False, "Use tablebases": False,
                         "Position learning": False, "UCI_LimitStrength": False})
        for row, match in rng.sample(pairs, min(24, len(pairs))):
            board = position(row)
            roots = [board.parse_uci(match[key]) for key in ("high", "low")]
            reference = []
            for limit in ((chess.engine.Limit(nodes=n) for n in (200_000, 600_000)) if legacy_nodes
                          else (chess.engine.Limit(depth=d) for d in (8, 10))):
                restricted = [last_group(judge, board, limit, 1, roots=[move]) for move in roots]
                reference.append(dict(nodes=limit.nodes, requested_depth=limit.depth, restricted=restricted,
                                      unrestricted=last_group(judge, board, limit, 1)))
            print(json.dumps(dict(fen=row["fen"], label=match, reference=reference)), flush=True)


def exact_cases(source):
    cases = json.loads(source.read_text())
    with (open_referee() as stockfish,
          chess.engine.SimpleEngine.popen_uci(ARASAN / "arasanx-64-neon", cwd=ARASAN) as arasan):
        arasan.configure({"Hash": 32, "Threads": 1, "OwnBook": False, "Use tablebases": False,
                          "Position learning": False, "UCI_LimitStrength": False})
        for case in cases:
            board = position(case["fixture"])
            scores = {}
            for uci in sorted(case["referee"]):
                root = [board.parse_uci(uci)]
                scores[uci] = {"stockfish_3_2m": variations(stockfish, board, 3_200_000, 1, root)}
                if not board.chess960:
                    scores[uci]["arasan_depth_12"] = last_group(
                        arasan, board, chess.engine.Limit(depth=12), 1, root)
            print(json.dumps(dict(fen=board.fen(shredder=board.chess960),
                                  nodes=case["nodes"], profile=case["profile"], scores=scores)),
                  flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--legacy-nodes", action="store_true")
    parser.add_argument("--adverse", action="store_true")
    args = parser.parse_args()
    if args.adverse:
        exact_cases(args.source)
    else:
        run(args.source, args.legacy_nodes)
