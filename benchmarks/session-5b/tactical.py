"""Supplement the rule fixtures with frozen Session 5 tactical decisions."""
import json
from pathlib import Path
import sys

import chess
import chess.engine

from corpus import board_for, referee
from decisions import choice, quality, settings


def forced_sets(judge, board):
    mandatory = []
    for nodes in (100_000, 400_000):
        lines = judge.analyse(board, chess.engine.Limit(nodes=nodes), multipv=3, game=object())
        if len(lines) == 1:
            mandatory.append(lines[0]["pv"][0].uci())
            continue
        first, second = lines[:2]
        score = first["score"].relative
        if any(i.get("lowerbound") or i.get("upperbound") for i in (first, second)):
            return None
        # A positive mate here also requires a clear margin to the next move.
        gap = score.score(mate_score=31000) - second["score"].relative.score(mate_score=31000)
        mandatory.append(first["pv"][0].uci() if gap >= 100 else None)
    return mandatory[0] if mandatory[0] == mandatory[1] else None


def main(binary, out):
    source = Path("benchmarks/session-5/probe.json")
    rows = [r for r in json.loads(source.read_text()) if r["stratum"] == "tactical"]
    with referee() as judge, chess.engine.SimpleEngine.popen_uci(binary) as engine, out.open("x") as log:
        for row in rows:
            board = board_for(row)
            mandatory = forced_sets(judge, board)
            choices = {}
            for mode in range(4):
                engine.configure(settings(mode))
                choices[mode] = choice(engine, board, 300_000)
            moves = {a["move"] for a in choices.values()}
            evidence = quality(judge, board, moves) if len(moves) > 1 else {}
            log.write(json.dumps(dict(row, mandatory=mandatory, choices=choices, quality=evidence)) + "\n")
            log.flush()


if __name__ == "__main__":
    main(sys.argv[1], Path(sys.argv[2]))
