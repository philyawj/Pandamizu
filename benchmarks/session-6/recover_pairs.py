"""Preserve complete pairs after an independently verified referee interruption."""

import argparse
from collections import defaultdict
from pathlib import Path

import chess.pgn


def split(openings, pgn, out):
    pairs = defaultdict(dict)
    with pgn.open() as stream:
        while (game := chess.pgn.read_game(stream)) is not None:
            assert not game.errors
            epd = game.board().epd()
            candidate_white = game.headers["White"] == "Pandamizu"
            assert candidate_white not in pairs[epd]
            pairs[epd][candidate_white] = game
    expected = openings.read_text().splitlines()
    assert set(pairs) <= set(expected)
    complete = [epd for epd in expected if len(pairs[epd]) == 2]
    remaining = [epd for epd in expected if len(pairs[epd]) != 2]
    out.mkdir(parents=True, exist_ok=False)
    with (out / "preserved.pgn").open("x") as stream:
        for epd in complete:
            for game in pairs[epd].values():
                print(game, end="\n\n", file=stream)
    ancestry = dict((row.split("\t")[2], row)
                    for row in openings.with_suffix(".tsv").read_text().splitlines())
    for label, rows in (("preserved", complete), ("remaining", remaining)):
        (out / f"{label}.epd").write_text("".join(f"{epd}\n" for epd in rows))
        (out / f"{label}.tsv").write_text("".join(f"{ancestry[epd]}\n" for epd in rows))
    print(f"Preserved {len(complete)} complete pairs. Replay {len(remaining)} pairs, including "
          f"{sum(len(pairs[epd]) for epd in remaining)} old unmatched games.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("openings", type=Path)
    parser.add_argument("pgn", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    split(args.openings, args.pgn, args.out)
