"""Assemble the compact checkpoint ledger from immutable local evidence."""
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

ROOT = Path(".local/session5b")


def sha(path):
    with path.open("rb") as stream:
        digest = sha256()
        for block in iter(lambda: stream.read(65536), b""):
            digest.update(block)
        return digest.hexdigest()


def log_results(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.startswith("{")]


def times(log):
    data = {}
    for key, value in re.findall(r"^(real|user|sys) (\d+\.\d+)$", log.read_text(), re.M):
        data[key] = data.get(key, 0) + float(value)
    return data


def main(host, cpu):
    out = ROOT
    historical = json.loads(Path("benchmarks/session-4c-manifest.json").read_text())
    experiments = {
        "r1": {"source": "a70095f", "binary": out / "release/pandamizu"},
        "r2": {"source": "f0b40ac", "binary": out / "resilience/pandamizu"},
    }
    for data in experiments.values():
        data["binary_sha256"] = sha(data["binary"])
        data["binary"] = str(data["binary"])

    inputs = [out / "archives.log", out / "determinism.log", out / "corpus.log",
              out / "enrich-dev.log", out / "enrich-validation.log",
              out / "r2-corpus-dev.log", out / "r2-corpus-validation.log", out / "qa.log",
              out / "final-qa.log", out / "performance.log", out / "performance-initial.log",
              out / "evaluation.log", out / "evaluation-replay.log",
              out / "tactical.jsonl", out / "tactical.log", out / "gcc.log",
              out / "quality.jsonl", out / "audit-preflight.json",
              out / "final-qa/clock-defense/samples.json"]
    for directory in ("corpus", "corpus-r2", "families"):
        inputs.extend(sorted((out / directory).glob("*")))
    inputs.extend(sorted(out.glob("*natural*.jsonl")))
    inputs.extend(sorted(out.glob("*enriched*.jsonl")))
    summaries = {log.stem: log_results(log) for log in sorted(out.glob("*.log"))
                 if "natural" in log.stem or "enriched" in log.stem}
    timings = {log.stem: timing for log in sorted(out.glob("*.log")) if (timing := times(log))}
    samples = {}
    families = set()
    for corpus, enriched in (("corpus", "enriched-full"), ("corpus-r2", "enriched")):
        for split in ("dev", "validation"):
            for kind in ("natural", enriched):
                name = f"{corpus}/{split}-{kind}.json"
                rows = json.loads((out / name).read_text())
                selected = {row["family"] for row in rows}
                assert len(selected) == len(rows) and not families & selected, name
                families.update(selected)
                samples[name] = {"positions": len(rows), "chess960": sum(row["chess960"] for row in rows)}
    assert sha(out / "frozen-build/pandamizu") == historical["selection"]["sha256"]
    assert sha(out / "final-qa/bench/signature.json") == historical["signature_sha256"]
    assert sha(out / "final-qa/release-a/pandamizu") == experiments["r2"]["binary_sha256"]
    print(json.dumps({
        "base": "17cc6dd",
        "session_model": "GPT-6.2-Sol, High",
        "host": historical["host"],
        "toolchain": historical["toolchain"],
        "compiler": historical["compiler"],
        "control_source": historical["frozen_source"],
        "control_binary_sha256": historical["selection"]["sha256"],
        "neutral_signature_sha256": historical["signature_sha256"],
        "settings": dict(historical["settings"], **{"Time Policy": "Fixed"}),
        "opponents": historical["opponent_digests_relative_to_project_parent"],
        "experiments": experiments,
        "corpora": samples,
        "decision_summaries": {k: v for k, v in summaries.items() if v},
        "performance": log_results(out / "performance.log"),
        "runtime_seconds": timings,
        "artifacts": {str(path.relative_to(out)): sha(path) for path in inputs},
        "ledger": {
            "tournament_starts": 0,
            "cpu_hours_charged": cpu,
            "active_host_hours_charged": host,
            "remaining": {"starts": 2400, "cpu_hours": 40 - cpu, "active_host_hours": 30 - host},
        },
        "independent_512_pair_match_played": False,
        "session_6_reserve_opened": False,
    }, indent=2))


if __name__ == "__main__":
    main(*map(float, sys.argv[1:]))
