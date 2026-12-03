#!/usr/bin/env python3
"""Allocate S2 pilot and later reserved four-ply families from a pinned local book."""

import argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
from io import TextIOWrapper

import chess
import chess.pgn

SEED = "pandamizu-s2-m2-20261202"
BOOK_SHA = "7e1e9dd118b4bb97d8a8b5b8a790c86e21f8509d59a27d2883767d94477be02e"


def games(stream):
    while (game := chess.pgn.read_game(stream)) is not None:
        if game.errors:
            raise ValueError(game.errors)
        yield game


def endpoints(game):
    board = game.board()
    family = None
    first = None
    for ply, move in enumerate(game.mainline_moves(), 1):
        if ply == 1:
            first = move.uci()
        board.push(move)
        if ply == 4:
            family = board.epd()
        if ply == 16:
            break
    return board.epd(), family, first


def digest(text):
    return sha256(f"{SEED}\n{text}".encode()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--exclude-epd", nargs="+", type=Path, required=True)
    parser.add_argument("--exclude-pgn", nargs="+", type=Path, required=True)
    parser.add_argument("--session3", action="store_true", help="also allocate fresh trial families")
    args = parser.parse_args()

    if sha256(args.archive.read_bytes()).hexdigest() != BOOK_SHA:
        raise ValueError("Unexpected opening archive")
    excluded_fen = set()
    for path in args.exclude_epd:
        excluded_fen.update(chess.Board(" ".join(row.split()[:4]) + " 0 1").epd()
                            for row in path.read_text().splitlines() if row.strip())
    excluded_family = set()
    for path in args.exclude_pgn:
        with path.open() as stream:
            for game in games(stream):
                end, family, _ = endpoints(game)
                excluded_fen.add(end)
                if family and game.board().epd() == chess.Board().epd():
                    excluded_family.add(family)

    candidates = []
    recovered = set()
    with ZipFile(args.archive) as archive, TextIOWrapper(archive.open("8moves_v3.pgn")) as stream:
        for game in games(stream):
            end, family, first = endpoints(game)
            if end in excluded_fen:
                recovered.add(end)
                excluded_family.add(family)
            if family:
                stratum = first if first in ("e2e4", "d2d4") else "other"
                candidates.append((end, family, stratum))
    seen_fen = excluded_fen.copy()
    seen_family = excluded_family.copy()
    groups = {"pilot": (6, 6, 4), "promotion-reserve": (20, 20, 20), "final-reserve": (20, 20, 20)}
    if args.session3:
        for trial in range(1, 7):
            groups[f"screen-{trial}"] = (10, 10, 12)
        groups["confirm-2"] = (18, 18, 24)
        # After six screens only 13 unused d4 families remain in this book.
        groups["confirm-3"] = (20, 4, 36)
        groups["confirm-4"] = (20, 4, 36)
        groups["confirm-5"] = (20, 3, 37)
        groups["confirm-6"] = (20, 2, 38)
    args.out.mkdir(parents=True, exist_ok=True)
    for lane, counts in groups.items():
        target = dict(zip(("e2e4", "d2d4", "other"), counts))
        taken = Counter()
        selected = []
        for end, family, stratum in sorted(set(candidates), key=lambda x: (digest(x[0]), x)):
            if end in seen_fen or family in seen_family or taken[stratum] == target[stratum]:
                continue
            selected.append((end, family, stratum))
            seen_fen.add(end)
            seen_family.add(family)
            taken[stratum] += 1
            if taken == target:
                break
        if taken != target:
            raise ValueError(f"{lane} could only allocate {taken}")
        (args.out / f"{lane}.epd").write_text("".join(f"{end}\n" for end, _, _ in selected))
        (args.out / f"{lane}.tsv").write_text("".join(
            f"{stratum}\t{family}\t{end}\n" for end, family, stratum in selected))
        if lane == "pilot":
            # First 12 scheduled rows for the calibration matches.
            (args.out / "anchors.epd").write_text("".join(f"{end}\n" for end, _, _ in selected[:12]))
        print(lane, dict(taken))
    print(f"excluded {len(excluded_fen)} endpoints, recovered {len(recovered)} in the book, "
          f"excluded {len(excluded_family)} four-ply families")


if __name__ == "__main__":
    main()
