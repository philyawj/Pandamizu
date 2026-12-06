"""Compare cold fixed-work decisions and score changes with an independent referee."""
import argparse
from collections import Counter
from contextlib import ExitStack
import json
import math
from pathlib import Path
import random
import statistics
import time

import chess
import chess.engine

from corpus import board_for, referee


def settings(mode):
    if mode == 3:
        return {"Style": "Zen Defense"}
    return {"Style": "Neutral"} if not mode else {"Style": "Zen Eval", "Zen Intensity": mode}


def choice(engine, board, nodes):
    start = time.perf_counter()
    info = engine.analyse(board, chess.engine.Limit(nodes=nodes), game=object())
    elapsed = time.perf_counter() - start
    pv = info["pv"]
    child = board.copy(stack=False)
    for move in pv:
        assert move in child.legal_moves, (child.fen(), move)
        child.push(move)
    return dict(move=pv[0].uci(), depth=info["depth"], nodes=info["nodes"], seconds=elapsed,
                score=info["score"].relative.score(mate_score=31000), pv=[m.uci() for m in pv])


def exact_iteration(engine, board, limit, roots):
    exact = {}
    with engine.analysis(board, limit, root_moves=roots, game=object()) as analysis:
        for info in analysis:
            if ("score" in info and info.get("pv")
                    and not (info.get("lowerbound") or info.get("upperbound"))):
                exact = info
    if not exact:
        raise ValueError(f"No exact iteration at {limit.nodes} nodes for {board.fen()}")
    return exact


def quality(engine, board, moves, *, completed=False):
    limits = (100_000, 400_000)
    evidence = {}
    for name, roots in [("best", None)] + [(m, [board.parse_uci(m)]) for m in sorted(moves)]:
        evidence[name] = {}
        for nodes in limits:
            limit = chess.engine.Limit(nodes=nodes)
            info = (exact_iteration(engine, board, limit, roots) if completed
                    else engine.analyse(board, limit, root_moves=roots, game=object()))
            pv = info["pv"]
            child = board.copy(stack=False)
            child.push(pv[0])
            evidence[name][nodes] = dict(cp=info["score"].relative.score(),
                                         mate=info["score"].relative.mate(),
                                         exact=not (info.get("lowerbound") or info.get("upperbound")),
                                         checks=len(pv) > 1 and child.gives_check(pv[1]),
                                         depth=info["depth"], pv=[m.uci() for m in pv[:7]])
    return evidence


def wilson(successes, n):
    if not n:
        return None
    p = successes / n
    z = 1.95996398454
    denominator = 1 + z * z / n
    midpoint = p + z * z / (2 * n)
    width = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [max(0, (midpoint - width) / denominator), min(1, (midpoint + width) / denominator)]


def summarize(data, modes, budgets):
    for nodes in budgets:
        rows = [row for row in data if row["budget"] == nodes]
        for mode in modes:
            base = [r["choices"][0] for r in rows]
            style = [r["choices"][mode] for r in rows]
            n = len(rows)
            if not n:
                continue
            changes = [i for i, (a, b) in enumerate(zip(base, style)) if a["move"] != b["move"]]
            groups = Counter()
            group_counts = Counter()
            for i, r in enumerate(rows):
                board = board_for(r)
                phase = sum(w * len(board.pieces(t, c)) for c in chess.COLORS
                            for t, w in ((2, 1), (3, 1), (4, 2), (5, 4)))
                band = "early" if phase >= 17 else "middle" if phase >= 9 else "late"
                groups[band] += i in changes
                group_counts[band] += 1
            result = dict(mode=mode, nodes=nodes, n=n, changed=len(changes), wilson95=wilson(len(changes), n),
                          equal_depth=sum(base[i]["depth"] == style[i]["depth"] for i in changes),
                          same_depth_total=sum(a["depth"] == b["depth"] for a, b in zip(base, style)),
                          phases={group: [groups[group], count] for group, count in sorted(group_counts.items())},
                          wall_ratio=statistics.median(b["seconds"] / a["seconds"] for a,b in zip(base,style)))
            if "high" in rows[0]:
                difference = [int(b["move"] == r["high"]) - int(a["move"] == r["high"])
                              for a, b, r in zip(base, style, rows)]
                wins, losses = difference.count(1), difference.count(-1)
                discordant = wins + losses
                p = min(1, 2 * sum(math.comb(discordant, k) for k in range(min(wins, losses) + 1))
                        / (2 ** discordant))
                rng = random.Random(20261205)
                draws = sorted(sum(rng.choices(difference, k=n)) / n for _ in range(20_000))
                lo, hi = draws[500], draws[19499]
                if lo == hi:
                    radius = math.sqrt(2 * math.log(40) / n)
                    lo, hi = max(-1, lo - radius), min(1, hi + radius)
                result.update(base_high=sum(a["move"] == r["high"] for a, r in zip(base, rows)),
                              zen_high=sum(b["move"] == r["high"] for b, r in zip(style, rows)),
                              favorable=wins, reverse=losses, exact_p=p, delta_ci95=[lo, hi],
                              outside=[sum(a["move"] not in {v["move"] for v in r["deep"]}
                                           for a, r in zip(choices, rows)) for choices in (base, style)])
            print(json.dumps(result), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("engine")
    parser.add_argument("corpus", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--modes", nargs="+", type=int, choices=(1, 2, 3), default=[1, 2])
    parser.add_argument("--nodes", nargs="+", type=int, default=[100_000, 300_000])
    parser.add_argument("--referee", action="store_true")
    args = parser.parse_args()
    rows = json.loads(args.corpus.read_text())
    rng = random.Random(202612052)
    modes = [0, *args.modes]
    data = []
    with ExitStack() as stack, args.out.open("x") as stream:
        engines = {mode: stack.enter_context(chess.engine.SimpleEngine.popen_uci(args.engine))
                   for mode in modes}
        for mode, engine in engines.items():
            engine.configure({"Threads": 1, "Hash": 32, **settings(mode)})
        judge = stack.enter_context(referee()) if args.referee else None
        for row in rows:
            board = board_for(row)
            evaluated = []
            for nodes in args.nodes:
                choices = {mode: choice(engines[mode], board, nodes)
                           for mode in rng.sample(modes, k=len(modes))}
                evaluated.append(dict(row, budget=nodes, choices=choices))
            if judge:
                moves = {line["move"] for r in evaluated for line in r["choices"].values()}
                if len(moves) > 1:
                    evidence = quality(judge, board, moves)
                    for r in evaluated:
                        r["quality"] = evidence
            for r in evaluated:
                data.append(r)
                stream.write(json.dumps(r) + "\n")
    summarize(data, args.modes, args.nodes)


if __name__ == "__main__":
    main()
