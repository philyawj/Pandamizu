#!/usr/bin/env python3
"""Generate disjoint, balanced development families for promotion matches."""

import argparse
from hashlib import sha256
from io import TextIOWrapper
from pathlib import Path
import random
from zipfile import ZipFile

import chess
import chess.engine

from openings import BOOK_SHA, endpoints, games


STRATA = ("e2e4", "d2d4", "other")
V0_SHA = "58e4e3da1f15868923a9b45160a33a05d9ee52b1bb14ff8f031078e118d31c41"
START_EPD = chess.Board().epd()


def develop(board, rng):
    moves = []
    for move in sorted(board.legal_moves, key=chess.Move.uci):
        piece = board.piece_type_at(move.from_square)
        rank = chess.square_rank(move.from_square)
        if not board.turn:
            rank = 7 - rank
        if board.is_capture(move) or board.is_castling(move):
            moves.append(move)
        elif piece == chess.PAWN and rank in (1, 2) and chess.square_file(move.to_square) not in (0, 7):
            moves.append(move)
        elif piece in (chess.BISHOP, chess.KNIGHT) and rank == 0:
            moves.append(move)
    return rng.choice(moves) if moves else None


def add_pgn_exclusions(stream, families, positions):
    for game in games(stream):
        end, family, _ = endpoints(game)
        positions.add(end)
        if family and game.board().epd() == START_EPD:
            families.add(family)


def generate_block(engine, rng, size, families, positions):
    rows = []
    for _ in range(100_000):
        stratum = STRATA[len(rows) % len(STRATA)]
        board = chess.Board()
        board.push_uci(rng.choice(("c2c4", "g1f3")) if stratum == "other" else stratum)
        family = None
        for ply in range(2, 9):
            move = develop(board, rng)
            if move is None:
                break
            board.push(move)
            if ply == 4:
                family = board.epd()
                if family in families:
                    break
        end = board.epd()
        if board.ply() != 8 or end in positions or board.is_game_over():
            continue
        engine.configure({"Clear Hash": None})
        info = engine.analyse(board, chess.engine.Limit(depth=5))
        score = info["score"].white().score(mate_score=31_000)
        if abs(score) > 85:
            continue
        families.add(family)
        positions.add(end)
        rows.append((stratum, family, end, " ".join(move.uci() for move in board.move_stack), score))
        if len(rows) == size:
            rng.shuffle(rows)
            return rows
    raise ValueError(f"only generated {len(rows)} of {size} families")


def write_block(out, name, rows):
    (out / f"{name}.epd").write_text("".join(f"{row[2]}\n" for row in rows))
    (out / f"{name}.tsv").write_text("".join("\t".join(row[:3]) + "\n" for row in rows))
    (out / f"{name}.lines.tsv").write_text("".join(f"{row[3]}\t{row[4]}\n" for row in rows))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("control", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--block", action="append", required=True, metavar="NAME=PAIRS")
    parser.add_argument("--exclude-tsv", nargs="+", type=Path, required=True)
    parser.add_argument("--exclude-pgn", nargs="+", type=Path, required=True)
    parser.add_argument("--exclude-epd", nargs="+", type=Path, required=True)
    args = parser.parse_args()
    blocks = {}
    for block in args.block:
        name, sep, text = block.partition("=")
        if not sep or not name.isascii() or not name.replace("-", "").isalnum() or name in blocks:
            parser.error(f"invalid block name {block!r}")
        if not text.isdecimal() or not int(text) or int(text) % len(STRATA):
            parser.error(f"block size must be a positive multiple of {len(STRATA)}")
        blocks[name] = int(text)

    if sha256(args.archive.read_bytes()).hexdigest() != BOOK_SHA:
        raise ValueError("opening archive differs from pinned book")
    if sha256(args.control.read_bytes()).hexdigest() != V0_SHA:
        raise ValueError("evaluation control differs from frozen M2 v0")
    families = set()
    positions = set()
    with ZipFile(args.archive) as archive, TextIOWrapper(archive.open("8moves_v3.pgn")) as source:
        add_pgn_exclusions(source, families, positions)
    for pgn in args.exclude_pgn:
        with pgn.open() as source:
            add_pgn_exclusions(source, families, positions)
    for tsv in args.exclude_tsv:
        for row in tsv.read_text().splitlines():
            _, family, end = row.split("\t")
            families.add(family)
            positions.add(end)
    for epd in args.exclude_epd:
        positions.update(chess.Board(" ".join(row.split()[:4]) + " 0 1").epd()
                         for row in epd.read_text().splitlines() if row.strip())

    args.out.mkdir(parents=True, exist_ok=False)
    rng = random.Random(args.seed)
    with chess.engine.SimpleEngine.popen_uci(args.control.resolve()) as engine:
        for name, size in blocks.items():
            rows = generate_block(engine, rng, size, families, positions)
            write_block(args.out, name, rows)
            digest = sha256((args.out / f"{name}.epd").read_bytes()).hexdigest()
            print(f"{name} {size} {digest}", flush=True)


if __name__ == "__main__":
    main()
