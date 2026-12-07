"""Draw and independently label archived decisions before running candidates."""
from hashlib import sha256
import json
from pathlib import Path
import random
import sys

import chess
import chess.engine
import chess.pgn

ARCHIVE = Path(".local/session4c")
REFEREE = Path("../Pandatran/.local/stockfish-calibration-01/engine/stockfish-19")
REFEREE_HASH = "dc2f18c34ae962dff591b66147d220ec06e61d756b93d8a4f5e04fd8e55c251f"
SOURCES = (
    "activity-confirm", "king-confirm", "continuation-confirm",
    "transfer/direct", "transfer/960", "transfer/nodes", "transfer/slow",
)


def draw(archive=ARCHIVE, sources=SOURCES, seed=202612051, excluded=()):
    rng = random.Random(seed)
    historical = json.loads(Path("benchmarks/session-5/probe.json").read_text())
    seen = {row["family"] for row in historical} | set(excluded)
    positions = set()
    rows = []
    for source in sources:
        with (archive / source / "games.pgn").open() as stream:
            games = list(iter(lambda: chess.pgn.read_game(stream), None))
        rng.shuffle(games)
        for game in games:
            assert not game.errors, game.errors
            family = game.headers["FEN"]
            moves = list(game.mainline_moves())
            if family in seen or len(moves) < 11:
                continue
            ply = rng.randrange(6, len(moves) - 4)
            board = game.board()
            for move in moves[:ply]:
                board.push(move)
            if board.is_game_over(claim_draw=True) or board.epd() in positions:
                continue
            seen.add(family)
            positions.add(board.epd())
            rows.append(dict(source=source, game=game.headers["GameId"], family=family,
                             ply=ply, fen=board.fen(shredder=board.chess960),
                             chess960=board.chess960))
    rng.shuffle(rows)
    return rows


def board_for(row):
    return chess.Board(row["fen"], chess960=row["chess960"])


def access(board, mover):
    half = (chess.BB_RANK_5 | chess.BB_RANK_6 | chess.BB_RANK_7 | chess.BB_RANK_8
            if mover else chess.BB_RANK_1 | chess.BB_RANK_2 | chess.BB_RANK_3 | chess.BB_RANK_4)
    pawn_control = 0
    for square in board.pieces(chess.PAWN, not mover):
        pawn_control |= board.attacks_mask(square)
    destinations = half & ~(board.occupied_co[mover] | pawn_control)
    return sum(min(4, (board.attacks_mask(sq) & destinations).bit_count())
               for sq in chess.scan_forward(board.occupied_co[mover] & ~(board.kings | board.pawns))
               if board.attackers_mask(mover, sq))


def measure(board, pv, feature):
    if len(pv) < 5:
        return None
    child = board.copy(stack=False)
    value = []
    for index, move in enumerate(pv[:5]):
        child.push(move)
        if index % 2 == 0:
            value.append(feature(child, board.turn))
    return value


def referee():
    assert sha256(REFEREE.read_bytes()).hexdigest() == REFEREE_HASH
    engine = chess.engine.SimpleEngine.popen_uci(REFEREE)
    engine.configure({"Threads": 1, "Hash": 32})
    return engine


def lines(engine, board, nodes, feature):
    infos = engine.analyse(board, chess.engine.Limit(nodes=nodes), multipv=4, game=object())
    raw = []
    for info in infos:
        pv = info["pv"]
        move = pv[0]
        raw.append(dict(move=move.uci(), cp=info["score"].relative.score(),
                        exact=not (info.get("lowerbound") or info.get("upperbound")),
                        quiet=not (move.promotion or board.is_capture(move) or board.gives_check(move)),
                        access=measure(board, pv, feature), pv=[m.uci() for m in pv[:7]]))
    return raw


def contrasts(raw):
    best = raw[0]["cp"]
    if not raw[0]["exact"] or best is None or abs(best) > 150:
        return set()
    close = [r for r in raw if r["quiet"] and r["exact"] and r["access"] is not None
             and r["cp"] is not None and best - r["cp"] <= 25]
    return {(a["move"], b["move"]) for a in close for b in close
            if sum(a["access"]) - sum(b["access"]) >= 6}


def label(engine, row, feature=access):
    board = board_for(row)
    initial = lines(engine, board, 100_000, feature)
    shallow = contrasts(initial)
    row["initial"] = initial
    if not shallow:
        return
    deep = lines(engine, board, 400_000, feature)
    row["deep"] = deep
    matched = shallow & contrasts(deep)
    if matched:
        by_move = {r["move"]: r for r in deep}
        high, low = min(matched, key=lambda pair: (-sum(by_move[pair[0]]["access"]), *pair))
        row.update(high=high, low=low)


def main(out):
    out.mkdir(exist_ok=True)
    rows = draw()
    with referee() as engine:
        for split, parity in (("dev", 0), ("validation", 1)):
            pool = rows[parity::2]
            (out / f"{split}-natural.json").write_text(json.dumps(pool[:120], indent=1) + "\n")
            with (out / f"{split}-screen.jsonl").open("w") as stream:
                for row in pool[120:]:
                    label(engine, row)
                    stream.write(json.dumps(row) + "\n")
                    stream.flush()
            eligible = [r for r in pool[120:] if "high" in r]
            (out / f"{split}-enriched.json").write_text(json.dumps(eligible, indent=1) + "\n")
            print(split, "natural", len(pool[:120]), "screened", len(pool[120:]),
                  "enriched", len(eligible), flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
