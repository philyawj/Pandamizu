"""Complete a candidate-blind enrichment sweep with independent opening families."""
import argparse
import json
from pathlib import Path
import random

import chess.pgn

from contrast import robust
from corpus import label, open_referee
from replay import read_rows


def source_games(sources):
    for source in sorted(sources):
        with (Path(".local/session" + source) / "games.pgn").open() as stream:
            while game := chess.pgn.read_game(stream):
                assert not game.errors, (source, game.errors)
                board = game.board()
                key = (source, game.headers.get("GameId"), board.fen(shredder=board.chess960))
                yield key, game


def extend(first_pass, out, reuse=None):
    rng = random.Random(2026120617)
    pool = read_rows(first_pass)
    existing = {r["start"] for r in pool if robust(r)}
    unlabelled = {(r["source"], r["id"], r["start"]): r for r in pool if r["start"] not in existing}
    games = {key: game for key, game in source_games({r["source"] for r in pool}) if key in unlabelled}
    assert games.keys() == unlabelled.keys()
    tasks = []
    for key, row in unlabelled.items():
        game = games[key]
        mainline = list(game.mainline_moves())
        choices = [ply for ply in range(4, len(mainline) - 6) if ply != len(row["moves"])]
        for ply in rng.sample(choices, min(2, len(choices))):
            tasks.append((key, ply))
    rng.shuffle(tasks)
    cached = {(r["start"], tuple(r["moves"])): r for r in read_rows(reuse)} if reuse else {}
    n = 0
    reused = 0
    with open_referee() as judge, out.open("x") as stream:
        for key, ply in tasks:
            if len(existing) >= 100:
                break
            source, game_id, start = key
            if start in existing:
                continue
            game = games[key]
            board = game.board()
            moves = []
            for i, move in enumerate(game.mainline_moves()):
                if i == ply:
                    break
                moves.append(board.uci(move))
                board.push(move)
            if board.is_game_over(claim_draw=True):
                continue
            row = dict(source=source, id=game_id, start=start, moves=moves,
                       fen=board.fen(shredder=board.chess960), chess960=board.chess960,
                       color="white" if board.turn else "black", pieces=len(board.piece_map()))
            cache_key = start, tuple(moves)
            if cache_key in cached:
                row = cached[cache_key]
                reused += 1
            else:
                label(judge, row)
            if robust(row):
                existing.add(start)
            stream.write(json.dumps(row) + "\n")
            stream.flush()
            n += 1
    print(f"Screened {n} additional positions ({reused} reused), "
          f"{len(existing)}/{len(pool)} enriched families total.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("first_pass", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--reuse", type=Path)
    args = parser.parse_args()
    extend(args.first_pass, args.out, args.reuse)
