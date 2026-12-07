"""Match referee event reasons and charged clocks against independently replayed PGNs."""

import argparse
from collections import Counter
import json
from pathlib import Path
import re

import chess.pgn


def audit(lane, openings):
    starts, finishes, aborts, clocks = {}, {}, {}, {}
    with (lane / "events.jsonl").open() as stream:
        for row in stream:
            event = json.loads(row)
            kind = event["event"]
            if kind == "game_started":
                starts[event["game"]] = event
                clocks[event["game"]] = []
            elif kind == "game_finished":
                finishes[event["game"]] = event
            elif kind == "game_aborted":
                aborts[event["game"]] = event["reason"]
            elif kind == "move":
                clocks[event["game"]].append(event)

    verified = set()
    reasons = Counter()
    minimum = {}
    played = Counter()
    castles = promotions = 0
    with (lane / "games.pgn").open() as stream:
        while (game := chess.pgn.read_game(stream)) is not None:
            assert not game.errors
            key = int(game.headers["GameId"])
            board = game.board()
            if board.epd(shredder=board.chess960) not in openings:
                continue
            verified.add(key)
            started = starts[key]
            ended = finishes[key]
            assert ended["result"] == game.headers["Result"], (key, ended, game.headers)
            assert started["white"] == game.headers["White"] and started["black"] == game.headers["Black"]
            assert board == chess.Board(started["start_fen"], chess960=board.chess960)
            increment = round(1000 * float(started["tc"].partition("+")[2] or 0))
            for move, record in zip(game.mainline_moves(), clocks[key], strict=True):
                assert record["legal"] and board.parse_uci(record["move"]) == move and move in board.legal_moves, record
                castles += board.is_castling(move)
                promotions += bool(move.promotion)
                board.push(move)
                name = record["engine"]
                played[name] += 1
                field = "wtime" if record["side"] == "white" else "btime"
                margin = record[field] - increment
                assert margin >= 0, record
                minimum[name] = min(margin, minimum.get(name, margin))
            reason = ended["reason"]
            assert ended["termination"] == "normal", ended
            normal = {
                "white mates": board.is_checkmate() and board.turn == chess.BLACK,
                "black mates": board.is_checkmate() and board.turn == chess.WHITE,
                "draw by insufficient mating material": board.is_insufficient_material(),
                "draw by 3-fold repetition": board.can_claim_threefold_repetition(),
                "draw by fifty moves rule": board.can_claim_fifty_moves(),
                "draw by stalemate": board.is_stalemate(),
            }
            assert normal.get(reason.lower()) and board.result(claim_draw=True) == ended["result"], (key, ended, board.fen())
            reasons[reason] += 1
    assert verified and verified <= finishes.keys()
    result = {"starts": len(starts), "finished": len(finishes), "counted": len(verified), "aborted": aborts,
              "exact_reasons": reasons, "moves": played, "minimum_pre_increment_margin_ms": minimum,
              "castles": castles, "promotions": promotions}
    if (lane / "wire.log").exists():
        total = 0
        with (lane / "wire.log").open() as stream:
            for line in stream:
                total += bool(re.search(r"\bgo\s+.*\bnodes\s+50000\b", line))
        if total:
            result["50000_node_wire_commands"] = total
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lane", type=Path)
    parser.add_argument("openings", type=Path)
    args = parser.parse_args()
    openings = set(args.openings.read_text().splitlines())
    print(json.dumps(audit(args.lane, openings), indent=2))


if __name__ == "__main__":
    main()
