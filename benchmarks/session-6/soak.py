"""Sustain native search, play and idle transitions while checking process lifetime."""

import argparse
from collections import Counter
from contextlib import ExitStack
import json
import os
from pathlib import Path
import resource
import statistics
import subprocess
import threading
import time

import chess
import chess.engine
import chess.pgn

from native_profile import snapshot


def play(start, players, pondering, stream, game_no):
    game = chess.pgn.Game()
    game.setup(start)
    game.headers.update(Event="Offline UCI soak", Round=str(game_no), TimeControl="10+0.1")
    board = start.copy()
    node = game
    clocks = [10.0, 10.0]
    lowest = 10.0
    while (outcome := board.outcome(claim_draw=True)) is None:
        index = int(board.turn == chess.BLACK)
        setup = time.monotonic()
        time.sleep(.002)
        move = players[index].play(board, chess.engine.Limit(white_clock=clocks[0] - .004,
            black_clock=clocks[1] - .004, white_inc=.1, black_inc=.1), game=game,
            ponder=pondering[index]).move
        time.sleep(.002)
        remaining = clocks[index] - (time.monotonic() - setup)
        assert remaining > 0 and move in board.legal_moves, (game_no, board.fen(), remaining, move)
        lowest = min(lowest, remaining)
        clocks[index] = remaining + .1
        node = node.add_variation(move)
        node.set_clock(clocks[index])
        board.push(move)
    game.headers.update(Result=outcome.result(), Termination=outcome.termination.name)
    print(game, end="\n\n", file=stream, flush=True)
    return len(board.move_stack), 1000 * lowest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("engine")
    parser.add_argument("out", type=Path)
    parser.add_argument("--seconds", type=int, default=7200)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    stop_sampling = threading.Event()
    source = [None, None]
    sampler_error = []
    counts = Counter()
    stops = []
    margins = []
    def open_engine(stack):
        player = stack.enter_context(chess.engine.SimpleEngine.popen_uci(args.engine, timeout=8))
        counts["process_starts"] += 1
        return player

    def sample_rss():
        try:
            with (args.out / "rss.jsonl").open("w", buffering=1) as stream:
                while not stop_sampling.is_set():
                    readings = {}
                    for index, pid in enumerate(source):
                        if pid is not None:
                            try:
                                rss, cpu = snapshot(pid)
                            except (ValueError, OSError, subprocess.CalledProcessError):
                                if source[index] == pid:
                                    raise
                                continue
                            assert rss < 64 * 1024, (pid, rss)
                            readings[str(pid)] = {"rss_kib": rss, "cpu_s": cpu}
                    stream.write(json.dumps({"active_s": time.monotonic() - baseline_mono,
                                             "real_s": time.time() - baseline_wall,
                                             "pids": readings, "load": os.getloadavg()}) + "\n")
                    stop_sampling.wait(60)
        except BaseException as error:
            sampler_error.append(error)

    with ((args.out / "games.pgn").open("w") as pgn, (args.out / "cycles.jsonl").open("w", buffering=1) as cycles,
          ExitStack() as processes):
        anchor = open_engine(processes)
        source[0] = anchor.transport.get_pid()
        anchor.analyse(chess.Board(), chess.engine.Limit(depth=7))
        anchor.ping()
        initial_idle, initial_cpu = snapshot(source[0])
        baseline_wall = time.time()
        baseline_mono = time.monotonic()
        deadline = baseline_mono + args.seconds
        sampler = threading.Thread(target=sample_rss, daemon=True)
        sampler.start()
        try:
            for cycle in range(1, 241):
                if time.monotonic() >= deadline:
                    break
                if sampler_error:
                    raise sampler_error[0]
                # Sleep is an infrastructure event. Active test seconds exclude it.
                suspended = (time.time() - baseline_wall) - (time.monotonic() - baseline_mono)
                assert abs(suspended) < 5, f"Host suspension or clock discontinuity of {suspended:.2f}s"
                chess960 = bool(cycle % 2)
                board = chess.Board.from_chess960_pos((cycle * 37) % 960) if chess960 else chess.Board()
                fixture = object()
                with ExitStack() as helpers:
                    peer = open_engine(helpers)
                    source[1] = peer.transport.get_pid()
                    peer.configure({"Threads": 1 + int(cycle % 2), "Hash": 8 if cycle % 3 else 32})
                    peer.ping()
                    white, black = (anchor, peer) if cycle % 4 < 2 else (peer, anchor)
                    if cycle % 5 == 1:
                        counts["game_starts"] += 1
                        ponders = (cycle % 3 != 0, cycle % 3 == 0)
                        plies, margin = play(board, (white, black), ponders, pgn, counts["game_starts"])
                        margins.append(margin)
                        counts["complete_games"] += 1
                        counts["legal_plies"] += plies
                        counts["chess960_games"] += chess960
                        for player in (white, black):
                            player.ping()
                    awake_until = min(time.monotonic() + 45, deadline)
                    for index in range(3):
                        player = (anchor, peer, anchor)[index]
                        activity = max(0, (awake_until - time.monotonic()) / (3 - index))
                        multipv = 3 if cycle % 3 else 1
                        with player.analysis(board, game=fixture, multipv=multipv) as analysis:
                            time.sleep(activity)
                            began = time.monotonic()
                            analysis.stop()
                            player.ping()  # Bound cancellation by the client's response timeout.
                            assert analysis.wait().move in board.legal_moves
                            elapsed = (time.monotonic() - began) * 1000
                            assert elapsed <= 100, elapsed
                            stops.append(elapsed)
                            counts["interruptions"] += 1
                    source[1] = None
                    peer.quit()
                    assert peer.returncode.result(timeout=5) == 0
                anchor.ping()
                before = snapshot(source[0])
                time.sleep(min(5, max(0, deadline - time.monotonic())))
                after = snapshot(source[0])
                assert after[1] - before[1] <= .05, (before, after)
                cycles.write(json.dumps({"cycle": cycle, "anchor_idle_rss_kib": after[0],
                                         "idle_cpu_s": after[1] - before[1], "counts": dict(counts)}) + "\n")
        finally:
            stop_sampling.set()
            sampler.join(timeout=8)
        if sampler_error:
            raise sampler_error[0]
        final_idle, final_cpu = snapshot(source[0])
        assert final_idle <= initial_idle + 5 * 1024, (initial_idle, final_idle)
        active = time.monotonic() - baseline_mono
        assert active >= args.seconds
        anchor.quit()
        assert anchor.returncode.result(timeout=5) == 0
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    own = resource.getrusage(resource.RUSAGE_SELF)
    result = {**counts, "active_s": active, "cpu_s": usage.ru_utime + usage.ru_stime + own.ru_utime + own.ru_stime,
              "anchor_cpu_s": final_cpu - initial_cpu, "initial_idle_kib": initial_idle,
              "final_idle_kib": final_idle, "cancel_and_ready_p50_ms": statistics.median(stops),
              "cancel_and_ready_p99_ms": sorted(stops)[int(.99 * len(stops))],
              "cancel_and_ready_max_ms": max(stops),
              "minimum_game_clock_margin_ms": min(margins, default=None)}
    (args.out / "result.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
