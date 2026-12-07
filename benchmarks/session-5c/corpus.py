"""Candidate-blind archived positions, root alternatives and response trajectories."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import random

import chess
import chess.engine
import chess.pgn

REFEREE = Path("../Pandatran/.local/stockfish-calibration-01/engine/stockfish-19")
REFEREE_HASH = "dc2f18c34ae962dff591b66147d220ec06e61d756b93d8a4f5e04fd8e55c251f"
SOURCES = {
    "dev": ("4c/continuation-confirm", "4c/activity-confirm", "4c/king-confirm",
            "4b/transfer/960"),
    "validation": ("4/null-confirm", "4/pawn-confirm", "4/lmr-confirm",
                   "4/history-confirm", "4c/transfer/960"),
}


def draw(split):
    rng = random.Random(2026120607 + (split == "validation"))
    pools = []
    families = set()
    for source in SOURCES[split]:
        path = Path(".local/session" + source) / "games.pgn"
        with path.open() as stream:
            games = list(iter(lambda: chess.pgn.read_game(stream), None))
        rng.shuffle(games)
        pool = []
        for game in games:
            assert not game.errors, (source, game.errors)
            board = game.board()
            start = board.fen(shredder=board.chess960)
            family = board.epd(shredder=board.chess960)
            moves = list(game.mainline_moves())
            if family in families or len(moves) < 12:
                continue
            ply = rng.randrange(4, len(moves) - 6)
            prefix = []
            for move in moves[:ply]:
                prefix.append(board.uci(move))
                board.push(move)
            if board.is_game_over(claim_draw=True):
                continue
            families.add(family)
            pool.append(dict(source=source, id=game.headers.get("GameId"), start=start,
                             moves=prefix, fen=board.fen(shredder=board.chess960),
                             chess960=board.chess960, color="white" if board.turn else "black",
                             pieces=len(board.piece_map())))
        assert pool, source
        pools.append(pool)
    # Stratify by source without over-representing the smaller variant lane.
    ordinary = [row for pool in pools for row in pool if not row["chess960"]]
    variant = [row for pool in pools for row in pool if row["chess960"]]
    rng.shuffle(ordinary)
    rng.shuffle(variant)
    natural = ordinary[:148] + variant[:12]
    enriched = ordinary[148:576] + variant[12:24]
    rng.shuffle(natural)
    rng.shuffle(enriched)
    return natural, enriched


def position(row):
    board = chess.Board(row["start"], chess960=row["chess960"])
    for uci in row["moves"]:
        board.push_uci(uci)
    return board


def open_referee():
    assert sha256(REFEREE.read_bytes()).hexdigest() == REFEREE_HASH
    engine = chess.engine.SimpleEngine.popen_uci(REFEREE)
    engine.configure({"Threads": 1, "Hash": 32})
    return engine


def variations(engine, board, nodes, count, roots=None):
    return last_group(engine, board, chess.engine.Limit(nodes=nodes), count, roots)


def last_group(engine, board, limit, count, roots=None):
    """Retain the last complete unflagged group from one cold request."""
    current = {}
    complete = []
    count = min(count, len(roots) if roots is not None else board.legal_moves.count())
    if not count:
        return complete
    with engine.analysis(board, limit, multipv=count,
                         root_moves=roots, game=object()) as stream:
        for row in stream:
            if "pv" not in row or "score" not in row:
                continue
            rank = row.get("multipv", 1)
            if rank == 1:
                current.clear()
            current[rank] = row
            if (len(current) == count
                    and len({item["depth"] for item in current.values()}) == 1
                    and len({item["pv"][0] for item in current.values()}) == count
                    and not any(item.get("lowerbound") or item.get("upperbound") for item in current.values())):
                complete = []
                for rank in range(1, count + 1):
                    item = current[rank]
                    complete.append(dict(cp=item["score"].relative.score(),
                                         mate=item["score"].relative.mate(),
                                         depth=item["depth"], pv=[m.uci() for m in item["pv"]]))
    return complete


def traits(board, side):
    """Side's usable routes, coordinated penetration and open-file pressure."""
    half = sum(chess.BB_RANKS[4:]) if side else sum(chess.BB_RANKS[:4])
    own = board.occupied_co[side]
    enemy = board.occupied_co[not side]
    pawn_control = 0
    for sq in board.pieces(chess.PAWN, not side):
        pawn_control |= board.attacks_mask(sq)
    usable = ~(own | pawn_control)
    routes = []
    pressure = set()
    for sq in chess.scan_forward(own & (board.knights | board.bishops | board.rooks)):
        reach = board.attacks_mask(sq) & usable
        if board.piece_type_at(sq) != chess.ROOK:
            routes.append(min(5, reach.bit_count()))
        for to in chess.scan_forward(reach & half):
            attackers = board.attackers_mask(side, to)
            if attackers & ~chess.BB_SQUARES[sq] or (enemy & board.pawns & chess.BB_SQUARES[to]):
                pressure.add(to)
        if board.piece_type_at(sq) == chess.ROOK and not board.pawns & own & chess.BB_FILES[chess.square_file(sq)]:
            for to in chess.scan_forward(reach & half & chess.BB_FILES[chess.square_file(sq)]):
                pressure.add(to)
    isolated = sum(not any(board.pawns & own & chess.BB_FILES[f]
                           for f in (chess.square_file(sq) - 1, chess.square_file(sq) + 1)
                           if 0 <= f < 8)
                   for sq in chess.scan_forward(board.pawns & own))
    # A trade should not appear to rescue the last remaining minor.
    freedom = min(routes) if routes else 0
    return dict(freedom=freedom, pressure=min(12, len(pressure)), isolated=isolated)


def trajectories(engine, board, move):
    mover = board.turn
    board = board.copy()
    board.push_uci(move)
    budgets = []
    for nodes in (120_000, 360_000):
        lines = variations(engine, board, nodes, 2)
        if len(lines) < 2 or any(r["cp"] is None or len(r["pv"]) < 5 for r in lines):
            return []
        if lines[0]["cp"] - lines[1]["cp"] > 45:
            return []
        for row in lines:
            child = board.copy()
            row["samples"] = []
            for i, reply in enumerate(row["pv"][:5]):
                child.push_uci(reply)
                if i in (2, 4):
                    row["samples"].append([traits(child, mover), traits(child, not mover)])
        budgets.append(lines)
    return budgets


def quality(own, opposing):
    return (own["freedom"] + own["pressure"] - own["isolated"]
            - opposing["freedom"] - opposing["pressure"])


def contrast(first, second):
    if not first or not second:
        return 0
    effects = []
    for a, b in zip(first, second):
        av = [sum(quality(*s) for s in r["samples"]) / 2 for r in a]
        bv = [sum(quality(*s) for s in r["samples"]) / 2 for r in b]
        effects.append(min(av) - max(bv))
    return min(effects)


def eligible(lines):
    if not lines or lines[0]["cp"] is None or abs(lines[0]["cp"]) > 200:
        return {}
    return {r["pv"][0]: r["cp"] for r in lines
            if r["cp"] is not None and lines[0]["cp"] - r["cp"] <= 35}


def label(engine, row):
    board = position(row)
    shallow = variations(engine, board, 60_000, 4)
    row["root"] = [shallow]
    close = eligible(shallow)
    if len(close) < 2:
        return row
    deep = variations(engine, board, 240_000, 4)
    row["root"].append(deep)
    close = sorted(close.keys() & eligible(deep).keys())
    if len(close) < 2:
        return row
    branches = {move: trajectories(engine, board, move) for move in close}
    row["branches"] = branches
    contrasts = sorted((contrast(branches[a], branches[b]), a, b)
                       for a in close for b in close if a != b)
    effect, high, low = contrasts[-1]
    if effect >= 1:
        row.update(high=high, low=low, effect=effect)
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=SOURCES)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    natural, enriched = draw(args.split)
    for name, rows in (("natural", natural), ("enriched", enriched)):
        prefix = args.out / (args.split + "-" + name)
        prefix.with_suffix(".json").write_text(json.dumps(rows, indent=1) + "\n")
        count = 0
        with open_referee() as judge, prefix.with_suffix(".jsonl").open("x") as stream:
            for row in rows:
                label(judge, row)
                count += "high" in row
                stream.write(json.dumps(row) + "\n")
                stream.flush()
        print(args.split, name, len(rows), "eligible", count, flush=True)


if __name__ == "__main__":
    main()
