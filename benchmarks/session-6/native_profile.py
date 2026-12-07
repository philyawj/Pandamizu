"""Measure one native candidate configuration without changing the engine."""

import argparse
import json
import os
import resource
import statistics
import subprocess
import sys
import time
from pathlib import Path

import chess
import chess.engine

sys.path.insert(0, str(Path("tests").resolve()))
from protocol import Pipe


def snapshot(pid):
    rss, stamp = subprocess.check_output(["ps", "-p", str(pid), "-o", "rss=,time="], text=True).split()
    seconds = 0.0
    for part in stamp.split(":"):
        seconds = 60 * seconds + float(part)
    return int(rss), seconds


def peak_rss(args):
    with open(os.devnull, "w") as trace:
        pipe = Pipe(args.engine, trace)
        try:
            pipe.send(f"setoption name Threads value {args.threads}")
            pipe.send(f"setoption name Hash value {args.hash}")
            pipe.send("go movetime 1575")
            assert pipe.finish(chess.Board()) != "bestmove 0000"
            pipe.send("quit")
        finally:
            pipe.close()
    return resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("engine")
    parser.add_argument("threads", type=int, choices=(1, 2))
    parser.add_argument("hash", type=int, choices=(1, 8, 32, 64, 128))
    parser.add_argument("--idle", action="store_true", help="measure ten idle seconds and ten parked-ponder seconds")
    parser.add_argument("--peak-rss", action="store_true", help="measure lifetime RSS of a single direct subprocess")
    args = parser.parse_args()
    if args.peak_rss:
        print(json.dumps({"threads": args.threads, "hash_mib": args.hash,
                          "peak_rss_macos_bytes": peak_rss(args)}))
        return
    rows = []
    board = chess.Board()
    with chess.engine.SimpleEngine.popen_uci(args.engine) as engine:
        pid = engine.transport.get_pid()
        engine.configure({"Threads": args.threads, "Hash": args.hash})
        engine.ping()
        initial = snapshot(pid)
        for name, limit in (("depth", chess.engine.Limit(depth=8)),
                            ("nodes", chess.engine.Limit(nodes=1_000_000)),
                            ("timed", chess.engine.Limit(time=1.575))):
            for multipv in (1, 3):
                for _ in range(3):
                    engine.configure({"Clear Hash": None})
                    engine.ping()
                    cpu = snapshot(pid)[1]
                    started = time.monotonic()
                    result = engine.analyse(board, limit, multipv=multipv, game=object())
                    duration = time.monotonic() - started
                    rss, after = snapshot(pid)
                    info = result[0]
                    rows.append({"name": name, "multipv": multipv, "elapsed_s": duration,
                                 "cpu_s": after - cpu, "rss_after_kib": rss,
                                 "depth": info["depth"], "completed_nodes": info["nodes"],
                                 "reported_nps": info["nps"]})

        idle = {}
        if args.idle:
            cpu = snapshot(pid)[1]
            time.sleep(10)
            idle["idle_10s_cpu_s"] = snapshot(pid)[1] - cpu
            # A capped explicit ponder must park on its held result until stop.
            # Use an independent pipe through the established raw protocol fixture.
            with open(os.devnull, "w") as trace:
                pipe = Pipe(args.engine, trace)
                try:
                    pipe.send(f"setoption name Threads value {args.threads}")
                    pipe.send(f"setoption name Hash value {args.hash}")
                    pipe.send("go ponder depth 2")
                    pipe.recv("info depth 2 ", board)
                    pipe.send("isready")
                    pipe.recv("readyok", board)
                    cpu = snapshot(pipe.proc.pid)[1]
                    time.sleep(10)
                    idle["parked_10s_cpu_s"] = snapshot(pipe.proc.pid)[1] - cpu
                    sent = pipe.send("stop")
                    idle["parked_stop_ms"] = 1000 * pipe.finish(board, clock_from=sent)
                    pipe.send("quit")
                finally:
                    pipe.close()
        final_idle = snapshot(pid)
    samples = [initial[0], final_idle[0]] + [row["rss_after_kib"] for row in rows]
    print(json.dumps({"threads": args.threads, "hash_mib": args.hash, "initial_idle_rss_kib": initial[0],
                      "final_idle_rss_kib": final_idle[0], "peak_sampled_rss_kib": max(samples),
                      "rows": rows, "median_timed_1pv_nps": statistics.median(
                          row["reported_nps"] for row in rows if row["name"] == "timed" and row["multipv"] == 1),
                      "load": os.getloadavg(), **idle}))


if __name__ == "__main__":
    main()
