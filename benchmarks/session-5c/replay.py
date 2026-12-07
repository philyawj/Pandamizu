"""Matched fixed-work candidate replay and independent tactical checks."""
import argparse
from collections import Counter
import json
from math import comb, log, sqrt
from pathlib import Path
import random
from statistics import mean
import time

import chess
import chess.engine

from contrast import robust
from corpus import open_referee, position, variations

FROZEN = ".local/session5c/frozen-build/pandamizu"
PROFILE = "Zen Replies"


def read_rows(path):
    with Path(path).open() as stream:
        return [json.loads(line) for line in stream if line.strip()]


def search(engine, board, nodes):
    start = time.monotonic()
    result = engine.analyse(board, chess.engine.Limit(nodes=nodes), game=object())
    pv = result.get("pv", [])
    child = board.copy()
    for move in pv:
        assert child.is_legal(move), (child.fen(), move)
        child.push(move)
    score = result["score"].relative
    return dict(move=pv[0].uci() if pv else None, score=str(score), depth=result["depth"],
                nodes=result["nodes"], pv=[m.uci() for m in pv],
                seconds=time.monotonic() - start)


def paired_interval(data, key=lambda row: row["source"]):
    """Whole-family draws, preserving source allocation."""
    grouped = {}
    for row, value in data:
        grouped.setdefault(key(row), []).append(value)
    n = len(data)
    if not n:
        return None
    values = [value for _, value in data]
    if sum(v != 0 for v in values) >= 6:
        rng = random.Random(202612067)
        samples = sorted(sum(sum(rng.choices(v, k=len(v))) for v in grouped.values()) / n
                         for _ in range(20_000))
        if samples[500] != samples[19499]:
            return [samples[500], samples[19499]]
    width = sqrt(2 * log(40) / n)
    return [max(-1, mean(values) - width), min(1, mean(values) + width)]


def wilson(count, n):
    if n == 0:
        return None
    p = count / n
    z = 1.959963984540054
    denom = 1 + z * z / n
    middle = (p + z * z / (2 * n)) / denom
    half = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return [middle - half, middle + half]


def summarize(rows, bias, control="frozen"):
    comparisons = [(row, row["choices"][control], row["choices"][str(bias)]) for row in rows]
    changed = [(r, f, c) for r, f, c in comparisons if f["move"] != c["move"]]
    moves = [(r, int(c["move"] == r["label"]["high"]) - int(f["move"] == r["label"]["high"]))
             for r, f, c in comparisons if r.get("label")]
    counts = Counter(v for _, v in moves)
    discordant = counts[1] + counts[-1]
    signed_p = min(1, 2 * sum(comb(discordant, i) for i in range(min(counts[1], counts[-1]) + 1))
                   / 2 ** discordant)
    outside = [sum(row.get("label") is not None and choice["move"] not in row.get("branches", {})
                   for row, *choices in comparisons for choice in choices[i:i + 1])
               for i in range(2)]
    direct = Counter()
    for row, baseline, chosen in changed:
        label = row.get("label")
        if not label:
            continue
        pair = baseline["move"], chosen["move"]
        if pair == (label["low"], label["high"]):
            direct["toward"] += 1
        if pair == (label["high"], label["low"]):
            direct["away"] += 1
    return dict(n=len(rows), changed=len(changed), change_interval=wilson(len(changed), len(rows)),
                paired_toward=direct["toward"], paired_away=direct["away"],
                same_depth_changes=sum(f["depth"] == c["depth"] for _, f, c in changed),
                eligible=len(moves), favorable=counts[1], reverse=counts[-1],
                effect=mean(v for _, v in moves) if moves else None,
                interval=paired_interval(moves), p=signed_p, outside=outside)


def replay(binary, source, out, budgets, enriched, style):
    entries = read_rows(source)
    with (chess.engine.SimpleEngine.popen_uci(FROZEN) as frozen,
          chess.engine.SimpleEngine.popen_uci(binary) as candidate,
          out.open("x") as stream):
        for nodes in budgets:
            results = []
            for row in entries:
                label = robust(row)
                if enriched and not label:
                    continue
                board = position(row)
                control = search(frozen, board, nodes)
                choices = {"frozen": control}
                for bias in (0, 1, 2):
                    candidate.configure({"Style": style, "Zen Reply Bias": bias})
                    choices[str(bias)] = search(candidate, board, nodes)
                if style == PROFILE:
                    for key in ("move", "score", "depth", "nodes", "pv"):
                        assert choices["0"][key] == control[key], (row["fen"], nodes, key, choices)
                else:
                    for bias in (1, 2):
                        for key in ("depth", "nodes"):
                            assert choices["0"][key] == choices[str(bias)][key], (row["fen"], nodes, key, choices)
                result = dict(row, label=label, choices=choices, work=nodes)
                results.append(result)
                stream.write(json.dumps(result) + "\n")
            stream.flush()
            for bias in (1, 2):
                print(json.dumps(dict(nodes=nodes, bias=bias, **summarize(results, bias))), flush=True)
                if style != PROFILE:
                    print(json.dumps(dict(nodes=nodes, bias=bias, baseline="0",
                                          **summarize(results, bias, "0"))), flush=True)


def tactical(binary, style):
    path = Path(".local/session5b/tactical.jsonl")
    rows = read_rows(path)
    with (chess.engine.SimpleEngine.popen_uci(FROZEN) as frozen,
          chess.engine.SimpleEngine.popen_uci(binary) as candidate):
        for row in rows:
            expected = row.get("mandatory")
            if not expected:
                continue
            board = chess.Board(row["fen"], chess960=row["chess960"])
            summary = {"fen": row["fen"], "expected": expected,
                       "frozen": search(frozen, board, 300_000)}
            for bias in (0, 1, 2):
                candidate.configure({"Style": style, "Zen Reply Bias": bias})
                summary[str(bias)] = search(candidate, board, 300_000)
            print(json.dumps(summary), flush=True)


def objective_quality(source, out):
    with open_referee() as judge, out.open("x") as stream:
        cache = {}
        for row in read_rows(source):
            board = position(row)
            choices = {cell["move"] for cell in row["choices"].values()}
            if len(choices) < 2 or None in choices:
                continue
            scores = {}
            for uci in sorted(choices):
                key = (row["start"], tuple(row["moves"]), uci)
                if key not in cache:
                    move = board.parse_uci(uci)
                    cache[key] = [variations(judge, board, n, 1, roots=[move])[0]
                                  for n in (200_000, 800_000)]
                scores[uci] = cache[key]
            stream.write(json.dumps(dict(fen=row["fen"], work=row["work"],
                                         choices={key: val["move"] for key, val in row["choices"].items()},
                                         scores=scores)) + "\n")
            stream.flush()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    run = sub.add_parser("replay")
    run.add_argument("binary")
    run.add_argument("source")
    run.add_argument("out", type=Path)
    run.add_argument("--nodes", type=int, nargs="+", default=(100_000, 300_000, 1_000_000))
    run.add_argument("--enriched", action="store_true")
    run.add_argument("--style", default=PROFILE)
    safety = sub.add_parser("tactical")
    safety.add_argument("binary")
    safety.add_argument("--style", default=PROFILE)
    verify = sub.add_parser("quality")
    verify.add_argument("source")
    verify.add_argument("out", type=Path)
    args = parser.parse_args()
    if args.command == "replay":
        replay(args.binary, args.source, args.out, args.nodes, args.enriched, args.style)
    elif args.command == "tactical":
        tactical(args.binary, args.style)
    else:
        objective_quality(args.source, args.out)


if __name__ == "__main__":
    main()
