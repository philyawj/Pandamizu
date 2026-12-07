"""Assemble the compact Session 5C ledger from archived inputs and outputs."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
from statistics import median

from audit import audit, digest, verify_sources
from replay import read_rows, summarize

CONTROL_SOURCE = "02a206b81d8e11ca99d387a11b819de8dca05c04"
CONTROL_HASH = "7ce1498e11bb183277351e8deb41615a421c04129ca333c615d35e1ecb3119ca"
SIGNATURE = "01fd460943a607a8777a5ff2fb1425a8ecdf3869121320df1842b252851ce125"


def decision_results(path):
    rows = read_rows(path)
    results = {}
    for nodes in sorted({row["work"] for row in rows}):
        cohort = [row for row in rows if row["work"] == nodes]
        results[nodes] = {}
        for bias in (1, 2):
            cells = dict(frozen=summarize(cohort, bias))
            if path.name.startswith("lines-"):
                cells["same_work"] = summarize(cohort, bias, "0")
            results[nodes][bias] = cells
    return results


def quality_results(path):
    rows = read_rows(path)
    result = {}
    for work in sorted({row["work"] for row in rows}):
        result[work] = {}
        for mode in ("0", "1", "2"):
            differences = []
            mate = 0
            equal_depth = 0
            for row in rows:
                a, b = row["choices"]["frozen"], row["choices"][mode]
                if a == b or row["work"] != work:
                    continue
                pairs = list(zip(row["scores"][a], row["scores"][b]))
                if any(x["cp"] is None or y["cp"] is None for x, y in pairs):
                    mate += 1
                    continue
                differences.append([y["cp"] - x["cp"] for x, y in pairs])
                equal_depth += all(x["depth"] == y["depth"] for x, y in pairs)
            result[work][mode] = dict(comparable=len(differences), mate_involved=mate,
                                      both_depths_matched=equal_depth,
                                      median_cp=median(d[1] for d in differences) if differences else None,
                                      adverse_50=sum(max(d) < -50 for d in differences),
                                      adverse_100=sum(max(d) < -100 for d in differences),
                                      favorable_50=sum(min(d) > 50 for d in differences))
    return result


def json_lines(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.startswith("{")]


def timing(path):
    return {k: float(v) for k, v in re.findall(r"^(real|user|sys) (\d+\.\d+)$",
                                              path.read_text(), re.MULTILINE)}


def clock_summary(path):
    measures = []
    for item in json.loads(path.read_text()):
        requests = item["requests"]
        measure = {key: value for key, value in item.items() if key not in ("requests", "pings", "stops")}
        measure["responses"] = len(requests)
        measure["minimum_clock_margin_ms"] = min(r["remaining_ms"] - r["elapsed_ms"] for r in requests)
        measures.append(measure)
    return measures


def referee_summary(path):
    stats = Counter()
    for row in json_lines(path):
        trials = row["reference"]
        matched = []
        for trial in trials:
            depth = trial["requested_depth"]
            groups = [trial["unrestricted"], *trial["restricted"]]
            if not all(g and g[0]["cp"] is not None and g[0]["depth"] == depth for g in groups):
                matched.append(False)
                continue
            lead, high, low = [g[0]["cp"] for g in groups]
            stats[f"matched_depth_{depth}"] += 1
            stats[f"pair_gap_le_70_depth_{depth}"] += abs(high - low) <= 70
            within = max(lead, high, low) - min(high, low) <= 70
            stats[f"both_within_70_of_best_observed_depth_{depth}"] += within
            matched.append(within)
        stats["both_within_70_at_both_depths"] += all(matched)
        stats["positions"] += 1
    return dict(stats)


def make(out, charged_cpu, charged_host):
    artifacts = [p for p in out.glob("*") if p.is_file() and p.suffix in {".jsonl", ".log"}]
    timings = {p.name: t for p in artifacts if p.suffix == ".log" and (t := timing(p))}
    clocks = {"Lines": out / "qa/clock/samples.json", "Replies": out / "clock-replies/samples.json"}
    artifacts.extend(clocks.values())
    binaries = {
        "Replies": {"source": "7ff7a7f", "path": "replies/pandamizu"},
        "Lines": {"source": "3aaa2bf", "path": "lines/pandamizu"},
    }
    for row in binaries.values():
        row["sha256"] = digest(out / row["path"])
    assert digest(out / "frozen-build/pandamizu") == CONTROL_HASH
    assert digest(out / "qa/bench/signature.json") == SIGNATURE
    assert digest(out / "qa/release-a/pandamizu") == binaries["Lines"]["sha256"]
    print(json.dumps({
        "main": "3867bb99f51fc3f74d6afb1692939f9729ddc9de",
        "model": "GPT-6.2-Sol, High",
        "host": "Mac14,2 Apple M2 arm64, macOS 26.6.2 (25G83), AC",
        "compiler": "AppleClang 21.0.0.21000334; Release C++20, SDK 27.0, target 26.6; GCC 14.1 alternative",
        "frozen_source": CONTROL_SOURCE,
        "frozen_sha256": CONTROL_HASH,
        "signature_sha256": SIGNATURE,
        "settings": {"Threads": 1, "Hash": 32, "MultiPV": 1, "Ponder": False,
                     "Move Overhead": 75, "Time Policy": "Fixed"},
        "experiments": binaries,
        "source_assets": verify_sources(),
        "corpus": audit(out / "certified"),
        "provisional_labels_sha256": {p.name: digest(p) for p in sorted((out / "corpus").glob("*.jsonl"))},
        "decisions": {p.stem: decision_results(p) for p in sorted(out.glob("*.jsonl"))
                      if p.name.startswith(("lines-", "replies-")) and "quality" not in p.name
                      and ("certified" in p.name or "validation" in p.name)},
        "quality": {p.stem: quality_results(p) for p in sorted(out.glob("*-quality.jsonl"))},
        "second_referee": referee_summary(out / "corroborate-certified.log"),
        "mandatory": {style: {mode: sum(r[mode]["move"] == r["expected"] for r in rows)
                               for mode in ("frozen", "0", "1", "2")}
                      for style, rows in (
                          ("Replies", json_lines(out / "tactical-replies.jsonl")),
                          ("Lines", json_lines(out / "tactical-lines.log")))},
        "clock": {label: clock_summary(file) for label, file in clocks.items()},
        "performance": json_lines(out / "performance.log"),
        "runner_seconds": timings,
        "raw_sha256": {str(p.relative_to(out)): digest(p) for p in sorted(artifacts)},
        "ledger": {"game_starts": 0, "charged_cpu_hours": charged_cpu,
                   "charged_active_host_hours": charged_host,
                   "remaining": {"game_starts": 2400, "cpu_hours": 40 - charged_cpu,
                                 "active_host_hours": 30 - charged_host}},
        "direct_noninferiority_match_played": False,
        "panda_regressions_played": False,
        "session_6_reserve_opened": False,
    }, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--cpu-hours", type=float, required=True)
    parser.add_argument("--active-host-hours", type=float, required=True)
    args = parser.parse_args()
    make(args.out, args.cpu_hours, args.active_host_hours)
