"""Replay frozen decisions and historical rule, mandatory and adverse fixtures."""

import json
from pathlib import Path
import sys

import chess
import chess.engine

sys.path.insert(0, str(Path("benchmarks/session-5b").resolve()))
from safety import FIXTURES, outcome


def exact(info):
    return info["depth"], info["seldepth"], info["nodes"], info["score"], info["pv"]


def cold(engine, board, limit, **options):
    info = engine.analyse(board, limit, game=object(), **options)
    for row in info if isinstance(info, list) else (info,):
        check = board.copy(stack=False)
        for move in row["pv"]:
            assert move in check.legal_moves, (check.fen(), move)
            check.push(move)
    return info


def board_for(row):
    board = chess.Board(row.get("start", row["fen"]), chess960=row["chess960"])
    for move in row.get("moves", []):
        board.push_uci(move)
    assert board == chess.Board(row["fen"], chess960=row["chess960"])
    return board


def main(control, candidate):
    probes = json.loads(Path("benchmarks/session-5/probe.json").read_text())
    adverse = json.loads(Path("benchmarks/session-5c/adverse-cases.json").read_text())
    archive = Path(".local/session5b/tactical.jsonl")
    if not archive.exists():
        raise ValueError(f"Missing archived mandatory decisions: {archive}")
    tactical = [row for line in archive.read_text().splitlines()
                if (row := json.loads(line))["mandatory"] and row["mandatory"] == row["choices"]["0"]["move"]]
    assert len(tactical) == 15
    with (chess.engine.SimpleEngine.popen_uci(control) as parent,
          chess.engine.SimpleEngine.popen_uci(candidate) as child):
        for pos in probes:
            board = board_for(pos)
            limit = chess.engine.Limit(nodes=100_000)
            assert exact(cold(child, board, limit)) == exact(cold(parent, board, limit)), pos
        print(f"{len(probes)} historical position signatures reproduce")
        for row in tactical:
            board = board_for(row)
            info = cold(child, board, chess.engine.Limit(nodes=300_000))
            assert info["pv"][0].uci() == row["mandatory"], row
        print(f"{len(tactical)} mandatory decisions passed")
        for row in adverse:
            board = board_for(row["fixture"])
            limit = chess.engine.Limit(nodes=row["nodes"])
            info = cold(child, board, limit)
            assert exact(info) == exact(cold(parent, board, limit)), row
            print("adverse", row["fixture"]["source"], row["fixture"]["id"], row["nodes"], info["pv"][0].uci())

        boards = [(name, chess.Board(fen), restriction, expected) for name, fen, restriction, expected in FIXTURES]
        repetition = chess.Board("4k1n1/8/8/8/8/8/2Q5/4K1N1 w - - 0 1")
        for move in "g1f3 g8f6 f3g1 f6g8 g1f3 g8f6 f3g1".split():
            repetition.push_uci(move)
        boards.append(("saving repetition", repetition, None, 0))
        for name, board, restriction, expected in boards:
            roots = [board.parse_uci(move) for move in restriction] if restriction else None
            limit = chess.engine.Limit(depth=5)
            result = cold(child, board, limit, root_moves=roots)
            assert exact(result) == exact(cold(parent, board, limit, root_moves=roots)), name
            assert outcome(result, expected), name
            if name == "only legal defense":
                assert board.legal_moves.count() == 1
            print("rule", name, result["pv"][0].uci(), result["score"])

        perpetual = chess.Board("4Q1k1/rr6/8/8/8/8/4K3/q7 b - - 1 1")
        for move in "g8h7 e8h5 h7g8 h5e8 g8h7 e8h5 h7g8".split():
            perpetual.push_uci(move)
        assert perpetual.can_claim_threefold_repetition() and not perpetual.is_repetition(3)
        limit = chess.engine.Limit(depth=5)
        result = cold(child, perpetual, limit)
        assert exact(result) == exact(cold(parent, perpetual, limit)) and outcome(result, 0)
        move = result["pv"][0]
        assert move.uci() == "h5e8" and perpetual.gives_check(move)
        perpetual.push(move)
        assert perpetual.is_repetition(3)
        print("rule saving perpetual check", move.uci(), result["score"])

        for threads in (1, 2):
            for hash_size in (1, 32, 64, 128):
                for engine in (parent, child):
                    engine.configure({"Threads": threads, "Hash": hash_size})
                for board in (chess.Board(), chess.Board.from_chess960_pos(99)):
                    limit = chess.engine.Limit(depth=4)
                    assert list(map(exact, cold(child, board, limit, multipv=3))) == list(
                        map(exact, cold(parent, board, limit, multipv=3))), (threads, hash_size, board.fen())
        print("16 equal-depth MultiPV signatures at 1T/2T, Hash=1/32/64/128 and both variants")


if __name__ == "__main__":
    main(*sys.argv[1:])
