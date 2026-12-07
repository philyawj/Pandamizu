"""Measure fixed-node CPU/wall cost and peak resident memory on the same workload."""
from collections import defaultdict
import json
from pathlib import Path
import resource
import statistics
import subprocess
import sys
import time

import chess
import chess.engine

from decisions import settings

sys.path.insert(0, str(Path("tests").resolve()))
from bench import suite


def one_batch(binary, mode):
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    elapsed = 0.0
    completed_nodes = 0
    with chess.engine.SimpleEngine.popen_uci(binary) as engine:
        engine.configure({"Threads": 1, "Hash": 32, **settings(mode)})
        for board in suite():
            engine.configure({"Clear Hash": None})
            start = time.perf_counter()
            info = engine.analyse(board, chess.engine.Limit(nodes=300_000))
            elapsed += time.perf_counter() - start
            completed_nodes += info["nodes"]
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu = after.ru_utime + after.ru_stime - before.ru_utime - before.ru_stime
    return [elapsed, cpu, completed_nodes]


def rss(binary, mode, threads):
    with chess.engine.SimpleEngine.popen_uci(binary) as engine:
        engine.configure({"Threads": threads, "Hash": 32, **settings(mode)})
        engine.analyse(chess.Board(), chess.engine.Limit(time=0.75))
        engine.quit()
    return resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss


def main():
    binary = sys.argv[1]
    if len(sys.argv) == 4:
        print(rss(binary, int(sys.argv[2]), int(sys.argv[3])))
        return
    frozen = sys.argv[2] if len(sys.argv) == 3 else ".local/session4c/final/release-a/pandamizu"
    engines = {"frozen": (frozen, 0), "neutral": (binary, 0), "activity1": (binary, 1),
               "activity2": (binary, 2), "defense": (binary, 3)}
    samples = defaultdict(list)
    for cycle in range(6):
        for label in (engines if cycle % 2 == 0 else reversed(engines)):
            result = one_batch(*engines[label])
            if cycle:
                samples[label].append(result)
    for label, values in samples.items():
        medians = [statistics.median(series) for series in zip(*values)]
        engine, mode = engines[label]
        memory = [int(subprocess.check_output([sys.executable, __file__, engine, str(mode), str(n)]))
                  for n in (1, 2)]
        assert all(0 < value < 64 * 1024 * 1024 for value in memory), memory
        print(json.dumps(dict(profile=label, samples=values, median_wall_s=medians[0], median_cpu_s=medians[1],
                              completed_nodes_per_batch=medians[2],
                              completed_nodes_per_wall_s=statistics.median(n / w for w, _, n in values),
                              rss_bytes=memory)), flush=True)


if __name__ == "__main__":
    main()
