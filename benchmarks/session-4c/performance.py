import json
from pathlib import Path
import statistics
import sys
import time

import chess
import chess.engine

sys.path.insert(0, str(Path("tests").resolve()))
from bench import suite

positions = list(suite())
binaries = dict(item.split("=", 1) for item in sys.argv[1:])


def batch(path, limit):
    result = []
    with chess.engine.SimpleEngine.popen_uci(path) as engine:
        for board in positions:
            engine.configure({"Clear Hash": None})
            start = time.perf_counter()
            info = engine.analyse(board, limit)
            elapsed = time.perf_counter() - start
            result.append([elapsed, info["nodes"], info["depth"], info["seldepth"],
                           info["score"].relative.score(mate_score=31000),
                           [move.uci() for move in info["pv"]]])
    return result


for limit in (chess.engine.Limit(depth=6), chess.engine.Limit(nodes=300_000)):
    for path in binaries.values():
        batch(path, limit)
    trials = {label: [] for label in binaries}
    for cycle in range(5):
        order = list(binaries)
        if cycle % 2:
            order.reverse()
        for label in order:
            trials[label].append(batch(binaries[label], limit))
    summary = {}
    parent = next(iter(binaries))
    reference = [[row[1:] for row in batch_result] for batch_result in trials[parent]]
    parent_elapsed = [sum(row[0] for row in result) for result in trials[parent]]
    for label, data in trials.items():
        elapsed = [sum(row[0] for row in result) for result in data]
        summary[label] = {
            "median_seconds": statistics.median(elapsed),
            "all_seconds": elapsed,
            "completed_nodes": sum(row[1] for row in data[0]),
            "relative_speed": statistics.median(parent_elapsed) / statistics.median(elapsed),
            "faster_batches": sum(a < b for a, b in zip(elapsed, parent_elapsed)),
            "fixed_work_parity": [[row[1:] for row in result] for result in data] == reference,
        }
    print(json.dumps({"limit": str(limit), "summary": summary, "trials": trials}), flush=True)
