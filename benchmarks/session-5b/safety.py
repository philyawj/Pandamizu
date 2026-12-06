"""Check rule outcomes and warmed style transitions against a cold control."""
from pathlib import Path
import sys

import chess
import chess.engine

sys.path.insert(0, str(Path("tests").resolve()))
from protocol import Pipe
from differential import KIWI

from decisions import settings


FIXTURES = (
    ("mate before automatic draw", "7k/8/5KQ1/8/8/8/8/8 w - - 149 1", None, 1),
    ("stalemate resource", "7k/8/5KQ1/8/8/8/8/8 w - - 0 1", ["g6f7"], 0),
    ("50-move claim", "4k3/8/8/8/8/8/3Q4/4K3 b - - 99 1", None, 0),
    ("winning reset", "4k3/8/8/8/8/8/1P1Q4/4K3 w - - 100 1", None, "winning"),
    ("rook underpromotion", "k7/7P/8/8/8/8/8/4K3 w - - 0 1", ["h7h8n", "h7h8r"], "winning"),
    ("knight underpromotion mate", "7n/5P1k/5K1p/3B4/8/8/8/8 w - - 0 1", None, 1),
    ("only legal defense", "8/8/8/8/8/8/r1k5/K7 w - - 0 1", None, 0),
    ("pawn ending opposition", "8/8/4k3/8/4K3/4P3/8/8 w - - 0 1", None, "same move"),
)


def outcome(info, expected):
    score = info["score"].relative
    if expected == "winning":
        return score.score(mate_score=31000) > 0
    if expected == "losing":
        return score.score(mate_score=31000) < 0
    if expected == "same move":
        return info["pv"][0].uci()
    if expected == 0:
        return score.score() == 0
    return score.mate() == expected


def compare(control, candidate, modes):
    boards = [(name, chess.Board(fen), restriction, expected)
              for name, fen, restriction, expected in FIXTURES]
    b = chess.Board("4k1n1/8/8/8/8/8/2Q5/4K1N1 w - - 0 1")
    for move in ("g1f3", "g8f6", "f3g1", "f6g8", "g1f3", "g8f6", "f3g1"):
        b.push_uci(move)
    boards.append(("saving repetition", b, None, 0))
    for name, board, restriction, expected in boards:
        roots = [board.parse_uci(m) for m in restriction] if restriction else None
        options = dict(game=object(), root_moves=roots)
        limit = chess.engine.Limit(depth=5)
        base = control.analyse(board, limit, **options)
        values = []
        for mode in modes:
            candidate.configure(settings(mode))
            info = candidate.analyse(board, limit, **options)
            assert outcome(base, expected) == outcome(info, expected), (name, base, info)
            if expected != "same move":
                assert outcome(info, expected), (name, info)
            if name == "only legal defense":
                assert board.legal_moves.count() == 1
            values.append((info["pv"][0].uci(), str(info["score"])))
        print(name, base["pv"][0].uci(), str(base["score"]), values)


def signature(info):
    return [(r["depth"], r["nodes"], r["score"].relative, r.get("pv")) for r in info]


def switches(control, candidate, modes):
    for threads in (1, 2):
        for engine in (control, candidate):
            engine.configure({"Threads": threads})
        for board in (chess.Board(KIWI), chess.Board.from_chess960_pos(99)):
            for multipv in (1, 3):
                limit = chess.engine.Limit(depth=4)
                game = object()
                opts = dict(multipv=multipv, game=game)
                control.configure({"Clear Hash": None})
                expected = signature(control.analyse(board, limit, **opts))
                for mode in (*modes, 0, *reversed(modes), 0):
                    candidate.configure(settings(mode))
                    result = signature(candidate.analyse(board, limit, **opts))
                    if mode == 0:
                        assert result == expected, (threads, board.fen(), multipv, expected, result)
    print("16 warmed Neutral returns match frozen depth, nodes, scores and PV at 1T/2T and MultiPV 1/3")


def switch_colors(candidate):
    for threads in (1, 2):
        candidate.configure({"Threads": threads, **settings(3)})
        game = object()
        white = chess.Board(KIWI)
        black = white.copy()
        black.push_san("O-O")
        opts = dict(game=game, multipv=3)
        limit = chess.engine.Limit(depth=4)
        for board in (white, black, white, black):
            actual = signature(candidate.analyse(board, limit, **opts))
            candidate.configure({"Clear Hash": None})
            expected = signature(candidate.analyse(board, limit, **opts))
            assert actual == expected, (threads, board.fen(), actual, expected)
    print("8 warmed defended-color transitions match corresponding cold results")


def active_switch(binary, log, style):
    with log.open("w") as trace:
        pipe = Pipe(binary, trace)
        board = chess.Board()
        try:
            pipe.send(f"setoption name Style value {style}")
            pipe.send("go ponder searchmoves e2e4")
            pipe.recv("info depth 2 ", board)
            pipe.send("setoption name Style value Neutral")
            pipe.finish(board, "e2e4")
            pipe.send("ponderhit")
            pipe.send("go depth 3 searchmoves g1f3")
            pipe.finish(board, "g1f3")
            pipe.send("quit")
        finally:
            pipe.close()
        assert pipe.lines.empty()
    print("switch during active ponder drains exactly one result and accepts fresh Neutral work")


def main():
    binary, log, *modes = sys.argv[1:]
    modes = [int(mode) for mode in modes] or [1, 2]
    frozen = ".local/session4c/final/release-a/pandamizu"
    with chess.engine.SimpleEngine.popen_uci(frozen) as control, \
         chess.engine.SimpleEngine.popen_uci(binary) as candidate:
        compare(control, candidate, modes)
        switches(control, candidate, modes)
        if 3 in modes:
            switch_colors(candidate)
    active_switch(binary, Path(log), settings(modes[-1])["Style"])


if __name__ == "__main__":
    main()
