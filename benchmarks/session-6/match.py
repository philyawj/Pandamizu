"""Run one strict fastchess lane, sampling only its engine subprocesses."""

import argparse
from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import resource
import signal
import subprocess
import time


def rss_children(parent):
    rows = subprocess.check_output(["ps", "-axo", "pid=,ppid=,rss="], text=True)
    return {pid: kib for pid, ppid, kib in (map(int, row.split()) for row in rows.splitlines())
            if ppid == parent}


def run(args):
    count = len(args.openings.read_text().splitlines())
    assert count > 0
    rss_children(os.getpid())  # Verify sampling access before starting any games.
    args.out.mkdir(parents=True, exist_ok=False)
    pgn = args.out / "games.pgn"
    events = args.out / "events.jsonl"
    argv = [args.runner, "-engine", f"cmd={args.candidate}", "name=Pandamizu", "option.Threads=1",
            "option.Hash=32", "option.Ponder=false", "option.Move Overhead=75",
            "-engine", f"cmd={args.opponent}", f"name={args.label}"]
    argv.extend(f"option.{setting}" for setting in args.opponent_option)
    argv.extend(["-each", f"tc={args.clock}", "timemargin=0", "restart=on"])
    if args.nodes:
        argv.append(f"nodes={args.nodes}")
    if args.chess960:
        argv.extend(["-variant", "fischerandom"])
    argv.extend(["-openings", f"file={args.openings}", "format=epd", "order=sequential", "-rounds", str(count),
                 "-repeat", "-concurrency", str(args.concurrency), "-strict", "-autosaveinterval", "2",
                 "-config", f"outname={args.out / 'run.json'}", "-pgnout", f"file={pgn}", "append=false",
                 "nodes=true", "-events", f"file={events}", "-log", f"file={args.out / 'wire.log'}",
                 "level=trace", "engine=true", "append=false"])
    argv = [str(value) for value in argv]
    pins = {str(path): sha256(path.read_bytes()).hexdigest()
            for path in (args.candidate, args.opponent, args.runner, args.openings,
                         args.openings.with_suffix(".tsv"))}
    (args.out / "plan.json").write_text(json.dumps({"argv": argv, "sha256": pins,
        "pairs": count, "rss_ceiling_mib": args.memory_limit, "GOMAXPROCS": 1}, indent=2) + "\n")
    started = time.monotonic()
    peak = sampled = 0
    issue = None
    with ((args.out / "stdout.txt").open("w") as stdout,
          (args.out / "stderr.txt").open("w") as stderr,
          (args.out / "rss.jsonl").open("w", buffering=1) as rss_log):
        process = subprocess.Popen(argv, stdout=stdout, stderr=stderr, start_new_session=True,
                                   env=dict(os.environ, GOMAXPROCS="1"))
        try:
            while process.poll() is None:
                elapsed = time.monotonic() - started
                if elapsed > args.wall_cap:
                    issue = "lane wall cap"
                    break
                sample = rss_children(process.pid)
                sampled += bool(sample)
                peak = max(peak, *sample.values()) if sample else peak
                rss_log.write(json.dumps({"seconds": elapsed, "rss_kib": sample,
                                          "load": os.getloadavg()}) + "\n")
                if peak > args.memory_limit * 1024:
                    issue = f"engine RSS exceeded {args.memory_limit} MiB"
                    break
                try:
                    process.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    pass
        finally:
            if process.poll() is None:
                os.killpg(process.pid, signal.SIGTERM)
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    os.killpg(process.pid, signal.SIGKILL)
                    process.wait()

    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    referee = resource.getrusage(resource.RUSAGE_SELF)
    counts, reasons, nodes, margins = Counter(), Counter(), Counter(), {"Pandamizu": [], args.label: []}
    if events.exists():
        with events.open() as stream:
            for row in stream:
                event = json.loads(row)
                kind = event["event"]
                counts[kind] += 1
                if kind == "game_finished":
                    reasons[event["reason"]] += 1
                if kind == "move":
                    player = event["engine"]
                    nodes[player] = max(nodes[player], event.get("nodes", 0))
                    field = "wtime" if event["side"] == "white" else "btime"
                    margins[player].append(event[field])
    result = {"exit": process.returncode, "issue": issue, "wall_seconds": time.monotonic() - started,
              "cpu_seconds": sum(usage.ru_utime + usage.ru_stime for usage in (children, referee)),
              "peak_sampled_engine_kib": peak, "samples_with_engines": sampled, "events": counts,
              "exact_reasons": reasons, "max_reported_nodes": nodes,
              "min_post_increment_ms": {name: min(values) for name, values in margins.items() if values}}
    (args.out / "execution.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result), flush=True)
    return (process.returncode != 0 or issue is not None or sampled == 0
            or counts["game_started"] != 2 * count or counts["game_finished"] != 2 * count)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for argument in ("runner", "candidate", "opponent", "openings", "out"):
        parser.add_argument(argument, type=lambda value: Path(value).resolve())
    parser.add_argument("--label", required=True)
    parser.add_argument("--opponent-option", action="append", default=[])
    parser.add_argument("--clock", default="10+0.1")
    parser.add_argument("--nodes", type=int)
    parser.add_argument("--chess960", action="store_true")
    parser.add_argument("--concurrency", type=int, choices=(1, 2), default=1)
    parser.add_argument("--memory-limit", type=int, choices=(64, 512), default=64)
    parser.add_argument("--wall-cap", type=int, required=True)
    return run(parser.parse_args())


if __name__ == "__main__":
    raise SystemExit(main())
