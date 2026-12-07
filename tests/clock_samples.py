"""Exercise low-clock UCI decisions with transport delay and one CPU competitor."""

import argparse
import json
from pathlib import Path
import statistics
import subprocess
import sys
import time

import chess

from protocol import Pipe, percentile


def sample(engine, out, loaded, style, policy, zen_intensity, very_low):
    label = "loaded" if loaded else "idle"
    rows = []
    pings = []
    stops = []
    with (out / (label + ".log")).open("w") as trace:
        pipe = Pipe(engine, trace)
        try:
            pipe.send("uci")
            pipe.recv("uciok")
            pipe.send(f"setoption name Style value {style}")
            if zen_intensity is not None:
                pipe.send(f"setoption name Zen Intensity value {zen_intensity}")
            if policy:
                pipe.send(f"setoption name Time Policy value {policy}")
            for minutes, increment in ((1, 0), (1, 1), (3, 0), (3, 2), (10, 5), (30, 10)):
                for remaining in (75, 150, 500):
                    for black in (False, True):
                        board = chess.Board()
                        if black:
                            board.push_uci("d2d4")
                        pipe.send("ucinewgame")
                        pipe.send("position startpos" + (" moves d2d4" if black else ""))
                        pipe.send("isready")
                        pipe.recv("readyok")
                        white, dark = (minutes * 60000, remaining) if black else (remaining, minutes * 60000)
                        clocks = f"wtime {white} btime {dark} winc {increment * 1000} binc {increment * 1000}"
                        for pondering in (False, True):
                            if pondering:
                                pipe.send("go ponder " + clocks)
                                pipe.recv("info depth 2 ", board)
                            # Charge 10 ms on each side of the local go or hit.
                            start = time.monotonic()
                            time.sleep(.010)
                            pipe.send("ponderhit" if pondering else "go " + clocks)
                            assert pipe.finish(board) != "bestmove 0000"
                            time.sleep(.010)
                            elapsed = (time.monotonic() - start) * 1000
                            rows.append(dict(minutes=minutes, increment=increment, black=black,
                                             pondering=pondering, remaining_ms=remaining,
                                             elapsed_ms=round(elapsed, 2)))
                            assert elapsed < remaining, rows[-1]
            if very_low:
                forced = chess.Board("8/8/8/8/8/8/r1k5/K7 w - - 0 1")
                for board in (chess.Board(), forced):
                    for remaining in (10, 25, 40):
                        for pondering in (False, True):
                            pipe.send("ucinewgame")
                            pipe.send(f"position fen {board.fen()}")
                            pipe.send("isready")
                            pipe.recv("readyok")
                            clocks = f"wtime {remaining} btime 60000"
                            if pondering:
                                pipe.send("go ponder " + clocks)
                                pipe.recv("info depth 2 ", board)
                            start = time.monotonic()
                            time.sleep(.002)
                            pipe.send("ponderhit" if pondering else "go " + clocks)
                            assert pipe.finish(board) != "bestmove 0000"
                            time.sleep(.002)
                            elapsed = (time.monotonic() - start) * 1000
                            rows.append(dict(fen=board.fen(), pondering=pondering, remaining_ms=remaining,
                                             elapsed_ms=round(elapsed, 2), transport_ms=4))
                            assert elapsed < remaining, rows[-1]
            board = chess.Board()
            pipe.send("position startpos")
            for index in range(200):
                pipe.send("go ponder" if very_low and index % 2 else "go infinite")
                pipe.recv("info depth 2 ", board)
                ping = pipe.send("isready")
                pings.append(pipe.recv("readyok", board)[0] - ping)
                stop = pipe.send("stop")
                stops.append(pipe.finish(board, clock_from=stop))
            pipe.send("quit")
        finally:
            pipe.close()
    return dict(sample=label, requests=rows, pings=len(pings), stops=len(stops),
                ping_p99_ms=percentile(pings, .99), ping_max_ms=max(pings)*1000,
                stop_median_ms=statistics.median(stops)*1000,
                stop_p99_ms=percentile(stops, .99), stop_max_ms=max(stops)*1000)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("engine")
    parser.add_argument("out", type=Path)
    parser.add_argument("--style", default="Neutral")
    parser.add_argument("--policy")
    parser.add_argument("--zen-intensity", type=int, choices=(1, 2))
    parser.add_argument("--very-low", action="store_true", help="add 10–40 ms clocks and active ponder cancellation")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    results = [sample(args.engine, args.out, False, args.style, args.policy, args.zen_intensity, args.very_low)]
    with subprocess.Popen([sys.executable, "-c", "while True: pass"]) as competitor:
        try:
            results.append(sample(args.engine, args.out, True, args.style, args.policy, args.zen_intensity, args.very_low))
        finally:
            competitor.terminate()
    (args.out / "samples.json").write_text(json.dumps(results, indent=2) + "\n")
    for row in results:
        goal = 100 if row["sample"] == "loaded" else 50
        assert max(row["ping_p99_ms"], row["stop_p99_ms"]) <= goal, row["sample"]
        print(row["sample"], len(row["requests"]), "legal clock responses,",
              f"ping/stop p99 {row['ping_p99_ms']:.2f}/{row['stop_p99_ms']:.2f} ms")


if __name__ == "__main__":
    main()
