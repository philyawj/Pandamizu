"""Alternate warmed fixed-node batches, and measure peak RSS in fresh processes."""
from collections import defaultdict
import json
from pathlib import Path
import resource
from statistics import median
import subprocess
import sys
import time

import chess
import chess.engine

from replay import FROZEN

sys.path.insert(0, str(Path("tests").resolve()))
from bench import suite


def options(style, bias, threads=1):
    selected = {"Threads": threads, "Hash": 32, "Style": style}
    if style != "Neutral":
        selected["Zen Reply Bias"] = bias
    return selected


def rusage():
    r = resource.getrusage(resource.RUSAGE_CHILDREN)
    return r.ru_utime + r.ru_stime


def batch(binary, style, bias):
    cpu = rusage()
    elapsed = 0.0
    nodes = 0
    depth = 0
    with chess.engine.SimpleEngine.popen_uci(binary) as engine:
        engine.configure(options(style, bias))
        for board in suite():
            start = time.monotonic()
            info = engine.analyse(board, chess.engine.Limit(nodes=300_000), game=object())
            elapsed += time.monotonic() - start
            nodes += info["nodes"]
            depth += info["depth"]
    return [elapsed, rusage() - cpu, nodes, depth]


def memory(binary, style, bias, threads):
    with chess.engine.SimpleEngine.popen_uci(binary) as engine:
        engine.configure(options(style, bias, threads))
        engine.analyse(chess.Board(), chess.engine.Limit(time=0.75))
        engine.quit()
    print(resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)


def main(binary):
    profiles = {"frozen": (FROZEN, "Neutral", 0), "neutral": (binary, "Neutral", 0)}
    for style in ("Zen Replies", "Zen Lines"):
        for bias in (0, 1, 2):
            profiles[f"{style}/{bias}"] = (binary, style, bias)
    measures = defaultdict(list)
    for cycle in range(6):
        for name in (profiles if cycle % 2 == 0 else reversed(profiles)):
            sample = batch(*profiles[name])
            if cycle:
                measures[name].append(sample)
    for name, rows in measures.items():
        wall, cpu, nodes, depth = map(median, zip(*rows))
        engine, style, bias = profiles[name]
        rss = [int(subprocess.check_output([sys.executable, __file__, engine, style, str(bias), str(t)]))
               for t in (1, 2)]
        assert all(0 < size < 64 * 1024 * 1024 for size in rss), rss
        print(json.dumps(dict(profile=name, wall_seconds=wall, cpu_seconds=cpu, completed_nodes=nodes,
                              depth_sum=depth, nodes_per_second=median(r[2] / r[0] for r in rows),
                              rss_bytes=rss, samples=rows)), flush=True)


if __name__ == "__main__":
    if len(sys.argv) == 2:
        main(sys.argv[1])
    else:
        memory(sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
