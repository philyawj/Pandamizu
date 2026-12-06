"""Summarize independently verified quality losses and checking-reply changes."""
from collections import Counter
import json
from pathlib import Path
import statistics
import sys

import chess

from corpus import board_for


def describe(row, old, new):
    board = board_for(row)
    moves = [board.parse_uci(m) for m in (old, new)]
    return {"fen": row["fen"], "source": row["source"], "game": row["game"], "ply": row["ply"],
            "neutral": board.san(moves[0]), "zen": board.san(moves[1])}


def summarize(rows, mode):
    change = Counter()
    exposure = Counter()
    gaps = []
    matched_depth_gaps = []
    outliers = []
    for row in rows:
        old = row["choices"]["0"]["move"]
        new = row["choices"][mode]["move"]
        if old == new:
            continue
        change["different_moves"] += 1
        quality = row["quality"]
        x = [quality[old][depth] for depth in ("100000", "400000")]
        y = [quality[new][depth] for depth in ("100000", "400000")]
        if not all(entry["exact"] for entry in (*x, *y)):
            change["bound_or_incomplete"] += 1
            continue
        if any(entry["cp"] is None for entry in (*x, *y)):
            change["mate_scores"] += 1
            if x[1]["mate"] and x[1]["mate"] > 0 and not (y[1]["mate"] and y[1]["mate"] > 0):
                outliers.append(dict(describe(row, old, new), reason="lost referee mate",
                                     neutral_ref=x, zen_ref=y))
            continue
        low, high = [b["cp"] - a["cp"] for a, b in zip(x, y)]
        gaps.append(high)
        if x[1]["depth"] == y[1]["depth"]:
            matched_depth_gaps.append(high)
        change["persistent_adverse_over_50"] += low < -50 and high < -50
        change["persistent_favorable_over_50"] += low > 50 and high > 50
        if abs(low) > 50 and abs(high) > 50 and low * high > 0:
            outliers.append(dict(describe(row, old, new), delta=[low, high], neutral_ref=x, zen_ref=y))
        if max(abs(low), abs(high)) <= 25:
            if x[0]["checks"] == x[1]["checks"] and y[0]["checks"] == y[1]["checks"]:
                exposure["verified_comparable_changes"] += 1
                exposure["fewer_checking_replies"] += x[1]["checks"] and not y[1]["checks"]
                exposure["more_checking_replies"] += y[1]["checks"] and not x[1]["checks"]
    return dict(mode=int(mode), exact_cp_changes=len(gaps), counts=change,
                mean_delta=statistics.mean(gaps) if gaps else None,
                median_delta=statistics.median(gaps) if gaps else None,
                matched_depth_changes=len(matched_depth_gaps),
                matched_depth_median=statistics.median(matched_depth_gaps) if matched_depth_gaps else None,
                exposure=exposure, outliers=outliers)


if __name__ == "__main__":
    for path in map(Path, sys.argv[1:]):
        records = [json.loads(line) for line in path.open()]
        for budget in sorted({r["budget"] for r in records}):
            rows = [row for row in records if row["budget"] == budget]
            for mode in sorted(set(rows[0]["choices"]) - {"0"}):
                print(json.dumps(dict(file=path.name, budget=budget, **summarize(rows, mode))))
