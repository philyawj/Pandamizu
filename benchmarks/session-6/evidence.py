"""Collect the release audits and immutable local evidence identities."""

from hashlib import file_digest
import json
from pathlib import Path
import sys


def read(path):
    return json.loads(path.read_text())


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def summarize(root):
    output = {"local_root": str(root), "candidate": read(Path("benchmarks/session-6/freeze.json")),
              "schedule_sha256": digest(root / "schedule/schedule.json"), "lanes": {}}
    starts = 0
    cpu = 0.0
    active = 0.0
    for execution in sorted(root.glob("**/execution.json")):
        lane = execution.parent
        result = read(execution)
        starts += result["events"].get("game_started", 0)
        cpu += result["cpu_seconds"]
        active += result["wall_seconds"]
        audit = lane / "audit.json"
        event_audit = lane / "event-audit.json"
        output["lanes"][str(lane.relative_to(root))] = {"execution": result, "plan_sha256": digest(lane / "plan.json"),
            "audit": read(audit) if audit.exists() else None,
            "event_audit": read(event_audit) if event_audit.exists() else None,
            "artifacts": {name: digest(lane / name) for name in (
                "events.jsonl", "games.pgn", "wire.log", "rss.jsonl", "stderr.txt") if (lane / name).exists()}}

    for name in ("stockfish", "arasan", "chess960-anchor-stockfish"):
        lane = root / name
        if (lane / "audit.json").exists():
            audit = read(lane / "audit.json")
            referee = json.loads("{" + (root / f"{name}.stdout").read_text().rsplit("\n{", 1)[1])
            config = read(lane / "config.json")
            starts += audit["games"]
            cpu += referee["cpu_seconds"]
            active += referee["wall_seconds"]
            output["lanes"][name] = {"execution": referee, "audit": audit,
                "configuration": {field: config[field] for field in
                    ("label", "pairs", "options", "event", "clock", "chess960") if field in config},
                "artifacts": {item: digest(lane / item) for item in ("games.pgn", "wire.log", "timings.jsonl")}}

    recovery = root / "recovery-fish"
    if (recovery / "combined-audit.json").exists():
        output["pandafish_combined"] = {"audit": read(recovery / "combined-audit.json"),
                                        "pgn_sha256": digest(recovery / "combined.pgn")}

    soak = root / "soak/result.json"
    if soak.exists():
        results = read(soak)
        starts += results["game_starts"]
        cpu += results["cpu_s"]
        active += results["active_s"]
        output["soak"] = {"results": results, "rss_sha256": digest(soak.parent / "rss.jsonl"),
                          "pgn_sha256": digest(soak.parent / "games.pgn")}

    output["fixed_work"] = [row["summary"] for row in map(json.loads, (root / "timing-equivalence.jsonl").open())]
    output["qualification_artifacts"] = {str(path.relative_to(root)): digest(path) for path in (
        root / "clock-safety/samples.json", root / "native-qa/clock-safety/samples.json",
        root / "native-qa/profiles.jsonl", root / "native-qa/evaluation.txt", root / "native-qa/attack-oracle.txt",
        root / "native-qa/peak-rss.jsonl", root / "native-qa/regressions.log",
        root / "native-qa/cold-linux-rebuilds.sha256", recovery / "suspension.txt",
        root / "native-qa/fallback/result.txt", root / "native-qa/rollback/wrapper-games/games.pgn",
        root / "regressions.log", root / "wrapper.log", root / "wrapper-games/games.pgn",
        root / "qa-Debug.log", root / "qa-address,undefined.log", root / "qa-thread.log") if path.exists()}
    output["metered_tournament_and_soak"] = {"starts": starts, "cpu_hours": cpu / 3600, "active_hours": active / 3600}
    additional_wall = additional_cpu = 0.0
    if soak.exists():
        # The follow-up log starts with time(1) for the independent native QA.
        native_wall, native_user, native_system = (float(line.split()[1]) for line in
            (root / "native-followup.log").read_text().splitlines()[:3])
        rss_wall, rss_user, rss_system = (float(line.split()[1]) for line in
            (root / "native-qa/peak-rss.time").read_text().splitlines())
        additional_wall = (native_wall + rss_wall) / 3600
        additional_cpu = (native_user + native_system + rss_user + rss_system) / 3600
    output["ancillary"] = {"integration_games": 7, "metered_cpu_hours": additional_cpu,
                           "metered_active_hours": additional_wall,
                           "estimated_early_cpu_hours": .50, "estimated_early_active_hours": .30}
    output["charged_budget"] = {"starts": starts + 7, "cpu_hours": cpu / 3600 + additional_cpu + .50,
                               "active_hours": active / 3600 + additional_wall + .30}
    output["ceilings"] = {"starts": 2400, "cpu_hours": 64, "active_hours": 50}
    return output


if __name__ == "__main__":
    print(json.dumps(summarize(Path(sys.argv[1])), indent=2) + "\n", end="")
