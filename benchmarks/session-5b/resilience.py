"""Select independent 4B king-access opportunities without candidate outputs."""
import json
from pathlib import Path
import sys

import chess

from corpus import draw, label, referee
from enrich import alternatives

ARCHIVE = Path(".local/session4b")
SOURCES = ("history-confirm", "mobility-confirm", "transfer/direct", "transfer/960",
           "transfer/nodes", "transfer/slow")
NEAR = [sum(chess.BB_SQUARES[sq] for sq in chess.SQUARES
            if chess.square_distance(sq, king) <= 2) for king in chess.SQUARES]


def negative_danger(board, mover):
    protected = 0
    for square in board.pieces(chess.PAWN, mover):
        protected |= board.attacks_mask(square)
    zone = NEAR[board.king(mover)] & ~protected
    reachable = 0
    for move in board.generate_legal_moves(to_mask=zone):
        if board.piece_type_at(move.from_square) in (chess.KNIGHT, chess.BISHOP, chess.ROOK, chess.QUEEN):
            reachable |= chess.BB_SQUARES[move.to_square]
    return -reachable.bit_count()


def main(out, prior, split):
    out.mkdir(exist_ok=True)
    excluded = set()
    for half in ("dev", "validation"):
        for row in json.loads((prior / f"{half}-natural.json").read_text()):
            excluded.add(row["family"])
        for line in (prior / f"{half}-screen.jsonl").open():
            excluded.add(json.loads(line)["family"])
    pool = draw(ARCHIVE, SOURCES, 202612054, excluded)[int(split == "validation")::2]
    (out / f"{split}-natural.json").write_text(json.dumps(pool[:120], indent=1) + "\n")
    eligible = []
    count = 0
    with referee() as engine, (out / f"{split}-screen.jsonl").open("w") as log:
        for row in pool[120:]:
            for candidate in [row, *alternatives(row, ARCHIVE, negative_danger)]:
                label(engine, candidate, negative_danger)
                count += 1
                log.write(json.dumps(candidate) + "\n")
                if "high" in candidate:
                    eligible.append(candidate)
                    break
            log.flush()
            if len(eligible) >= 60:
                break
    (out / f"{split}-enriched.json").write_text(json.dumps(eligible, indent=1) + "\n")
    print(split, "natural", len(pool[:120]), "screened", count, "enriched", len(eligible))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
