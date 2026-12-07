"""Expand candidate-blind screening with more positions per enrichment family."""
import json
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import random
import sys

import chess
import chess.pgn

from corpus import ARCHIVE, access, label, referee


@lru_cache
def games(archive, source):
    with (archive / source / "games.pgn").open() as stream:
        return {g.headers["GameId"]: g for g in iter(lambda: chess.pgn.read_game(stream), None)}


def spread(board, feature=access):
    if (board.occupied & ~(board.pawns | board.kings)).bit_count() < 4 or board.is_check():
        return False
    mover = board.turn
    low, high = 1000, -1
    for move in list(board.legal_moves):
        if move.promotion or board.is_capture(move) or board.gives_check(move):
            continue
        board.push(move)
        score = feature(board, mover)
        board.pop()
        low, high = min(low, score), max(high, score)
        if high - low >= 2:
            return True
    return False


def alternatives(row, archive=ARCHIVE, feature=access):
    game = games(archive, row["source"])[row["game"]]
    assert game.headers["FEN"] == row["family"]
    moves = list(game.mainline_moves())
    board = game.board()
    pool = []
    for ply, move in enumerate(moves):
        if 6 <= ply <= len(moves) - 5 and ply != row["ply"] and not board.is_game_over(claim_draw=True):
            if spread(board, feature):
                pool.append(dict(source=row["source"], game=row["game"], family=row["family"], ply=ply,
                                 fen=board.fen(shredder=board.chess960), chess960=board.chess960))
        board.push(move)
    rng = random.Random(int.from_bytes(sha256(row["family"].encode()).digest()[:8]))
    rng.shuffle(pool)
    return pool[:20]


def main(out, split):
    screen = [json.loads(line) for line in (out / f"{split}-screen.jsonl").read_text().splitlines()]
    eligible = [r for r in screen if "high" in r]
    screened = 0
    with referee() as engine, (out / f"{split}-supplement.jsonl").open("w") as log:
        for row in screen:
            if "high" in row:
                continue
            for found in alternatives(row):
                label(engine, found)
                screened += 1
                log.write(json.dumps(found) + "\n")
                if "high" in found:
                    eligible.append(found)
                    break
            log.flush()
            if len(eligible) >= 60:
                break
    (out / f"{split}-enriched-full.json").write_text(json.dumps(eligible, indent=1) + "\n")
    print(split, "additional positions", screened, "enriched families", len(eligible))


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2])
