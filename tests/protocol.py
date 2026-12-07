#!/usr/bin/env python3
"""Raw UCI lifecycle checks and one credential-free python-chess game."""

import argparse
from pathlib import Path
import queue
import random
import re
import subprocess
import threading
import time

import chess
import chess.engine
import chess.pgn


class Pipe:
    def __init__(self, engine, trace):
        self.proc = subprocess.Popen([engine], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     text=True, bufsize=1)
        self.lines = queue.Queue()
        self.trace = trace
        self.reader = threading.Thread(target=self.read, daemon=True)
        self.reader.start()

    def read(self):
        for line in self.proc.stdout:
            when = time.monotonic()
            self.trace.write(f"{when:.6f} < {line}")
            self.lines.put((when, line.strip()))

    def send(self, line):
        when = time.monotonic()
        self.trace.write(f"{when:.6f} > {line}\n")
        self.proc.stdin.write(line + "\n")
        self.proc.stdin.flush()
        return when

    def recv(self, prefix, board=None):
        deadline = time.monotonic() + 4
        while True:
            when, line = self.lines.get(timeout=max(0.01, deadline - time.monotonic()))
            if line.startswith("info ") and board:
                replay_pv(board, line)
            if line.startswith(prefix):
                return when, line
            if line.startswith("bestmove "):
                raise AssertionError(f"unexpected result before {prefix}: {line}")

    def finish(self, board, expected=None, *, clock_from=None):
        when, line = self.recv("bestmove ", board)
        fields = line.split()
        assert len(fields) in (2, 4), line
        if expected is not None:
            assert fields[1] == expected, line
        if fields[1] != "0000":
            move = board.parse_uci(fields[1])
            if len(fields) == 4:
                assert fields[2] == "ponder"
                child = board.copy(stack=False)
                child.push(move)
                child.parse_uci(fields[3])
        else:
            assert len(fields) == 2
        return when - clock_from if clock_from is not None else line

    def close(self):
        self.proc.stdin.close()
        try:
            assert self.proc.wait(timeout=5) == 0
        finally:
            if self.proc.poll() is None:
                self.proc.kill()
                self.proc.wait()
            self.reader.join(timeout=5)
            self.proc.stdout.close()


def replay_pv(board, line):
    if line.startswith("info string search_stats "):
        assert re.fullmatch(r"info string search_stats(?: \d+){7}", line), line
        return
    assert re.match(r"info depth \d+ seldepth \d+ time \d+ nodes \d+ nps \d+ "
                    r"hashfull \d+(?: multipv \d+)? score (cp|mate) -?\d+( pv |$)", line), line
    if " pv " in line:
        child = board.copy(stack=False)
        for move in line.split(" pv ", 1)[1].split():
            child.push(child.parse_uci(move))


def percentile(values, fraction):
    return sorted(values)[min(len(values) - 1, int(len(values) * fraction))] * 1000


def exercises(engine, trace, repetitions, style=None, zen_intensity=None):
    p = Pipe(engine, trace)
    normal = chess.Board()
    try:
        p.send("  uci  \r")
        p.recv("uciok")
        if style:
            p.send(f"setoption name Style value {style}")
        if zen_intensity is not None:
            p.send(f"setoption name Zen Intensity value {zen_intensity}")
        # A depleted moving side must use its own clock, even with a large
        # opponent clock/increment and a conflicting, longer movetime.
        for board, position, clocks in (
            (normal, "startpos", "wtime 75 btime 90000 winc 9000"),
            (chess.Board(chess.STARTING_FEN.replace(" w ", " b ")),
             "fen " + chess.STARTING_FEN.replace(" w ", " b "), "wtime 90000 btime 75 binc 9000"),
        ):
            p.send("position " + position)
            started = p.send("go " + clocks + " movetime 90000 movestogo 1")
            assert p.finish(board, clock_from=started) < .1
        p.send("position fen 8/8/8/2k5/8/3K4/8/8 w - - 0 1")
        p.send("go ponder depth 1")
        p.recv("info depth 0 ")
        p.send("isready")
        p.recv("readyok")
        p.send("stop")
        p.finish(normal, "0000")
        p.send("debug on")
        p.send("setoption name hASh value 128")
        p.send("isready")
        p.recv("readyok")
        p.send("setoption name Hash value 1")
        p.send("setoption name Hash value 18446744073709551616")
        p.send("setoption name Move Overhead value 0")
        p.send("setoption name Clear Hash")
        p.send("position startpos moves e2e4 e7e5")
        moved = chess.Board()
        moved.push_uci("e2e4")
        moved.push_uci("e7e5")
        p.send("position startpos moves d2d4 d7d9")
        p.send("go nodes 1 searchmoves f1c4 f1c4")
        p.finish(moved, "f1c4")
        p.send("go depth 1 searchmoves e2e4")
        p.finish(moved, "0000")
        p.send("go movetime")
        p.finish(moved, "0000")
        p.send("position fen 7k/6Q1/5K2/8/8/8/8/8 b - - 150 1")
        terminal = chess.Board("7k/6Q1/5K2/8/8/8/8/8 b - - 150 1")
        p.send("go ponder depth 1")
        _, info = p.recv("info ", terminal)
        assert "score mate 0" in info, info
        p.send("isready")
        p.recv("readyok")
        p.send("ponderhit")
        p.finish(terminal, "0000")
        p.send("go")
        p.recv("info ", terminal)
        p.send("isready")
        p.recv("readyok")
        p.send("stop")
        p.finish(terminal, "0000")
        p.send("position startpos")
        p.send("go infinite depth 1")
        p.recv("info ", normal)
        p.send("isready")
        p.recv("readyok")
        p.send("stop")
        p.finish(normal)
        p.send("go ponder depth 1 searchmoves e2e4")
        p.recv("info ", normal)
        p.send("isready")
        p.recv("readyok")
        p.send("ponderhit")
        p.finish(normal, "e2e4")
        # Hit while an iteration is active. The first completed info after receipt
        # retains the depth and cumulative node sequence of the original go.
        p.send("setoption name Clear Hash")
        p.send("go ponder wtime 9000 btime 9000 depth 12")
        _, before = p.recv("info depth 3 ", normal)
        hit = p.send("ponderhit")
        when, after = p.recv("info depth 5 ", normal)
        assert when >= hit
        assert int(after.split(" nodes ")[1].split()[0]) > int(before.split(" nodes ")[1].split()[0])
        elapsed = p.finish(normal, clock_from=hit)
        assert elapsed < 1.10, elapsed
        # A hit immediately after go still applies to the same request.
        p.send("go ponder wtime 0 btime 9000 searchmoves e2e4")
        p.send("ponderhit")
        p.finish(normal, "e2e4")
        p.send("go ponder searchmoves e2e4")
        p.send("position startpos moves d2d4")
        actual = chess.Board()
        actual.push_uci("d2d4")
        p.send("go depth 1 searchmoves d7d5")
        p.finish(normal, "e2e4")
        p.finish(actual, "d7d5")
        claim = chess.Board("4k1n1/8/8/8/8/8/2Q5/4K1N1 w - - 0 1")
        cycle = ("g1f3", "g8f6", "f3g1", "f6g8")
        history = [cycle[i % 4] for i in range(7)]
        p.send("position fen " + claim.fen() + " moves " + " ".join(history))
        for move in history:
            claim.push_uci(move)
        p.send("go depth 3 searchmoves f6g8")
        _, info = p.recv("info depth 3 ", claim)
        assert info.endswith("score cp 0 pv f6g8"), info
        assert p.finish(claim, "f6g8") == "bestmove f6g8"
        p.send("ucinewgame")
        p.send("setoption name UCI_Chess960 value true")
        variant = chess.Board("4k3/8/8/8/8/8/8/5KR1 w G - 0 1", chess960=True)
        p.send("position fen " + variant.fen(shredder=True))
        p.send("go depth 2 searchmoves f1g1")
        p.finish(variant, "f1g1")
        p.send("setoption name UCI_Chess960 value false")
        winning = chess.Board("7k/8/5KQ1/8/8/8/8/8 w - - 149 1")
        p.send("position fen " + winning.fen())
        p.send("go mate 1")
        _, info = p.recv("info depth 1 ", winning)
        assert "score mate 1" in info, info
        p.finish(winning)
        p.send("position startpos")
        p.send("debug off")
        rng = random.Random(805)
        pings, stops = [], []
        for _ in range(repetitions):
            hold, cap = rng.choice(("ponder", "infinite")), rng.choice((1, 32, 2048))
            p.send(f"go {hold} nodes {cap} searchmoves e2e4")
            ping = p.send("isready")
            pings.append(p.recv("readyok", normal)[0] - ping)
            action = rng.randrange(6)
            if action < 3:
                stop = p.send("stop")
                stops.append(p.finish(normal, "e2e4", clock_from=stop))
            elif action == 3:
                p.send("go depth 0 searchmoves g1f3")
                p.finish(normal, "e2e4")
                p.finish(normal, "g1f3")
            elif action == 4:
                p.send("setoption name Clear Hash")
                p.finish(normal, "e2e4")
            elif hold == "ponder":
                p.send("ponderhit")
                p.finish(normal, "e2e4")
            else:
                p.send("ucinewgame")
                p.finish(normal, "e2e4")
            p.send("stop")
        p.send("go ponder depth 1 searchmoves g1f3")
        p.recv("info ", normal)
        p.send("stop")
        p.finish(normal, "g1f3")
        # Compare full-window candidates with three independent restricted searches.
        p.send("setoption name MultiPV value 32")
        roots = ["g1f3", "e2e4", "d2d4"]
        for threads in (1, 2):
            p.send(f"setoption name Threads value {threads}")
            expected = {}
            for move in roots:
                p.send(f"go depth 3 searchmoves {move}")
                _, line = p.recv("info depth 3 ", normal)
                expected[move] = int(line.split("score cp ")[1].split()[0])
                p.finish(normal, move)
            p.send("go ponder depth 3 searchmoves " + " ".join(roots))
            ordered = []
            for rank in range(1, 4):
                _, line = p.recv("info depth 3 ", normal)
                assert f" multipv {rank} " in line
                move = line.split(" pv ")[1].split()[0]
                assert move not in ordered
                assert expected[move] == int(line.split("score cp ")[1].split()[0])
                ordered.append(move)
            assert [expected[m] for m in ordered] == sorted(expected.values(), reverse=True)
            p.send("ponderhit")
            p.finish(normal, ordered[0])
            for cap in (1, 7, 1234, 11111):
                p.send(f"go nodes {cap}")
                while True:
                    _, line = p.lines.get(timeout=4)
                    if line.startswith("bestmove "):
                        normal.parse_uci(line.split()[1])
                        break
                    replay_pv(normal, line)
                    assert int(line.split(" nodes ")[1].split()[0]) <= cap
        p.send("setoption name Clear Hash")
        p.send("go ponder wtime 9000 btime 9000 depth 12")
        _, before = p.recv("info depth 2 ", normal)
        hit = p.send("ponderhit")
        _, after = p.recv("info depth 4 ", normal)
        assert int(after.split(" nodes ")[1].split()[0]) > int(before.split(" nodes ")[1].split()[0])
        assert p.finish(normal, clock_from=hit) < 1.1
        p.send("setoption name UCI_Chess960 value true")
        p.send("position fen " + variant.fen(shredder=True))
        p.send("go ponder depth 3 searchmoves f1g1 f1e1")
        ranks = [p.recv("info depth 3 ", variant)[1] for _ in range(2)]
        assert {row.split(" pv ")[1].split()[0] for row in ranks} == {"f1e1", "f1g1"}
        p.send("stop")
        p.finish(variant, ranks[0].split(" pv ")[1].split()[0])
        p.send("setoption name UCI_Chess960 value false")
        p.send("position startpos")
        p.send("go infinite")
        p.recv("info depth 2 ", normal)
        p.send("setoption name Hash value 3")
        p.finish(normal)
        p.send("go infinite")
        p.recv("info depth 2 ", normal)
        p.send("setoption name Threads value 1")
        p.finish(normal)
        p.send("go ponder depth 1 searchmoves g1f3")
        p.recv("info ", normal)
        p.send("quit")
        p.finish(normal, "g1f3")
    finally:
        p.close()
    assert p.lines.empty(), list(p.lines.queue)
    eof = subprocess.run([engine], input="go ponder depth 0 searchmoves e2e4\n", text=True,
                         capture_output=True, check=True, timeout=5)
    assert [line for line in eof.stdout.splitlines() if line.startswith("bestmove ")] == ["bestmove e2e4"]
    with subprocess.Popen([engine], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as closed:
        closed.stdout.close()
        closed.stdin.write("uci\nisready\ngo depth 1\nquit\n")
        closed.stdin.close()
        assert closed.wait(timeout=5) == 0
    if repetitions:
        print(f"{repetitions} sequences ({len(stops)} explicit stops): ping p99/max {percentile(pings, .99):.2f}/"
              f"{max(pings)*1000:.2f} ms, stop p99/max {percentile(stops, .99):.2f}/"
              f"{max(stops)*1000:.2f} ms")


def local_game(engine, path, style=None, zen_intensity=None):
    # A full game from a compact endgame starts both real UCI clients with a finite clock.
    board = chess.Board("8/8/4k3/8/8/4K3/1R6/8 w - - 0 1")
    game = chess.pgn.Game()
    game.setup(board)
    game.headers.update(White="Pandamizu", Black="Pandamizu", TimeControl="3+0.05")
    node = game
    clocks = {chess.WHITE: 3.0, chess.BLACK: 3.0}
    with chess.engine.SimpleEngine.popen_uci(engine, timeout=5) as white, \
         chess.engine.SimpleEngine.popen_uci(engine, timeout=5) as black:
        for player in (white, black):
            player.configure({"Hash": 1})
            if style:
                player.configure({"Style": style})
            if zen_intensity is not None:
                player.configure({"Zen Intensity": zen_intensity})
        while not board.is_game_over(claim_draw=True):
            player = white if board.turn else black
            started = time.monotonic()
            result = player.play(board, chess.engine.Limit(
                white_clock=clocks[chess.WHITE], black_clock=clocks[chess.BLACK],
                white_inc=.05, black_inc=.05), game=game)
            elapsed = time.monotonic() - started
            assert elapsed <= clocks[board.turn], (board.fen(), elapsed)
            clocks[board.turn] += .05 - elapsed
            assert result.move in board.legal_moves
            node = node.add_variation(result.move)
            board.push(result.move)
    game.headers["Result"] = board.result(claim_draw=True)
    path.write_text(str(game) + "\n")
    print(f"local python-chess game: {board.ply()} plies, {game.headers['Result']}, "
          f"{board.outcome(claim_draw=True).termination.name}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("engine")
    ap.add_argument("out", type=Path)
    ap.add_argument("--sequences", type=int, default=1000)
    ap.add_argument("--skip-game", action="store_true")
    ap.add_argument("--style")
    ap.add_argument("--zen-intensity", type=int, choices=(1, 2))
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    with (args.out / "uci.log").open("w") as trace:
        style = args.style or ("Zen Eval" if args.zen_intensity is not None else None)
        exercises(args.engine, trace, args.sequences, style, args.zen_intensity)
    if not args.skip_game:
        local_game(args.engine, args.out / "local.pgn", style, args.zen_intensity)


if __name__ == "__main__":
    main()
