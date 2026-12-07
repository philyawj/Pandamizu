#!/usr/bin/env python3
"""Replay and summarize one serial paired match with a frozen opening schedule."""

import argparse
from collections import Counter, defaultdict
import json
import math
from pathlib import Path
import random
import re
import statistics

import chess
import chess.pgn


def elo(score):
    if score == 0:
        return "-inf"
    if score == 1:
        return "+inf"
    return round(400 * math.log10(score / (1 - score)), 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pgn", type=Path)
    parser.add_argument("openings", type=Path)
    parser.add_argument("--paired-prefix", action="store_true",
                        help="accept a complete opening prefix from a stopped sequential match")
    parser.add_argument("--chess960", action="store_true",
                        help="require Chess960 PGNs and compare canonical file-letter rights")
    parser.add_argument("--one-sided", action="store_true",
                        help="include the one-sided 95%% lower bound for noninferiority")
    parser.add_argument("--qualification", action="store_true",
                        help="also report two-sided 97.5%% and 98.75%% release intervals")
    args = parser.parse_args()

    def opening_key(board):
        return board.epd(shredder=args.chess960)

    def opening_board(epd):
        return chess.Board(epd + " 0 1", chess960=args.chess960)

    expected = [opening_key(opening_board(epd)) for epd in args.openings.read_text().splitlines()]
    pairs = defaultdict(dict)
    wdl = Counter()
    faults = Counter()
    terminations = Counter()
    plies = 0
    durations = []
    depths = defaultdict(list)
    with args.pgn.open() as stream:
        while (game := chess.pgn.read_game(stream)) is not None:
            assert not game.errors, game.errors
            board = game.board()
            assert board.chess960 == args.chess960, game.headers
            start = opening_key(board)
            candidate_white = game.headers["White"] == "Pandamizu"
            assert "Pandamizu" in (game.headers["White"], game.headers["Black"])
            assert start in expected and candidate_white not in pairs[start]
            if duration := game.headers.get("GameDuration"):
                seconds = 0
                for field in duration.split(":"):
                    seconds = 60 * seconds + int(field)
                durations.append(seconds)
            for node in game.mainline():
                assert node.move in board.legal_moves, (board.fen(), node.move)
                player = game.headers["White" if board.turn else "Black"]
                depth = re.search(r"(?:depth=|/)(\d+)", node.comment)
                if depth:
                    depths[player].append(int(depth[1]))
                board.push(node.move)
                plies += 1
            result = game.headers["Result"]
            termination = game.headers["Termination"]
            terminations[termination] += 1
            if re.search(r"time forfeit|forfeit|disconnect|illegal|engine error|stall|crash",
                         termination, re.IGNORECASE):
                faults[termination] += 1
            else:
                assert board.result(claim_draw=True) == result, (termination, board.fen(), result)
            points = {"1-0": 2, "1/2-1/2": 1, "0-1": 0}[result]
            if not candidate_white:
                points = 2 - points
            pairs[start][candidate_white] = points
            wdl[points] += 1
    if args.paired_prefix:
        expected = expected[:len(pairs)]
    assert expected and len(expected) == len(pairs) and set(expected) == set(pairs)
    assert all(len(pair) == 2 for pair in pairs.values())
    samples = [sum(pairs[start].values()) / 4 for start in expected]
    mean = sum(samples) / len(samples)
    # Same stratum definitions as the forward schedule. An EPD may be transposed;
    # the sibling TSV contains the allocation strata directly from opening ancestry.
    strata_path = args.openings.with_suffix(".tsv")
    if not strata_path.exists():
        strata_path = args.openings.with_name("pilot.tsv")
    strata = {opening_key(opening_board(end)): kind for kind, _, end in (
        line.split("\t") for line in strata_path.read_text().splitlines())}
    grouped = defaultdict(list)
    for start, value in zip(expected, samples):
        grouped[strata[start]].append(value)
    rng = random.Random(20261202)
    draws = sorted(sum(sum(rng.choices(pool, k=len(pool))) for pool in grouped.values()) / len(samples)
                   for _ in range(20000))
    lo, hi = draws[500], draws[19499]
    method = "stratified pairs bootstrap"
    if lo == hi:
        radius = math.sqrt(math.log(40) / (2 * len(samples)))
        lo, hi = max(0, mean - radius), min(1, mean + radius)
        method = "Hoeffding bounded pair scores"
    bins = Counter(int(sample * 4) for sample in samples)
    lower_summary = {}
    if args.one_sided:
        lower = draws[1000] if method == "stratified pairs bootstrap" else max(
            0, mean - math.sqrt(math.log(20) / (2 * len(samples))))
        lower_summary = {"score_lower95": lower, "elo_lower95": elo(lower)}
    qualification = {}
    if args.qualification:
        for confidence, cut in (("97_5", 250), ("98_75", 125)):
            low, high = draws[cut], draws[-cut - 1]
            if low == high:
                radius = math.sqrt(math.log(len(draws) / cut) / (2 * len(samples)))
                low, high = max(0, mean - radius), min(1, mean + radius)
            qualification[f"score_ci{confidence}"] = [low, high]
            qualification[f"elo_ci{confidence}"] = [elo(low), elo(high)]
    duration_summary = {} if not durations else {
        "p50_game_s": statistics.median(durations),
        "p90_game_s": sorted(durations)[int(len(durations) * .9)],
    }
    print(json.dumps({"games": 2 * len(samples), "plies": plies,
                      "wdl": [wdl[i] for i in (2, 1, 0)], "penta": [bins[i] for i in range(5)],
                      "raw_score": mean, "elo_estimate": elo(mean), "score_ci95": [lo, hi],
                      "elo_ci95": [elo(lo), elo(hi)], "interval_method": method, "faults": dict(faults),
                      "terminations": dict(terminations),
                      "median_reported_depth": {name: statistics.median(values)
                                                for name, values in depths.items()},
                      **lower_summary,
                      **qualification,
                      **duration_summary},
                     indent=2))


if __name__ == "__main__":
    main()
