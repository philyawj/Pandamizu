"""Verify study inputs, opening-family isolation and exact referee groups."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

import chess

from contrast import robust
from corpus import SOURCES
from replay import read_rows


def digest(path):
    with path.open("rb") as stream:
        h = sha256()
        for block in iter(lambda: stream.read(65536), b""):
            h.update(block)
    return h.hexdigest()


def manifest(session):
    return json.loads(Path("benchmarks/session-" + session + "-manifest.json").read_text())


def verify_sources():
    pins = {}
    historical = json.loads(Path("benchmarks/session-5b/manifest.json").read_text())
    for name, expected in historical["opponents"].items():
        path = Path("..") / name
        assert digest(path) == expected, path
        pins[name] = expected
    for source in sorted(set(sum(SOURCES.values(), ()))):
        session, lane = source.split("/", 1)
        path = Path(".local/session" + source) / "games.pgn"
        matches = manifest(session)["matches"]
        match = matches.get(lane) or next(row for row in matches.values()
                                          if row.get("path") == str(path.parent))
        artifact = (match.get("files") or match["artifacts"])["games.pgn"]
        expected = artifact["sha256"] if isinstance(artifact, dict) else artifact
        assert digest(path) == expected, path
        pins[str(path)] = expected
    return pins


def family_keys(split):
    families = {}
    for source in SOURCES[split]:
        session, lane = source.split("/", 1)
        if lane == "transfer/960":
            continue
        root = Path(".local/session" + session)
        path = root / (lane + ".tsv") if lane == "history-confirm" else root / "families" / (lane + ".tsv")
        for line in path.read_text().splitlines():
            _, family, e = line.split("\t", 2)
            position = chess.Board(e + " 0 1").epd()
            assert position not in families or families[position] == family, position
            families[position] = family
    return families


def audit(path):
    seen = set()
    seen_positions = set()
    summary = {}
    for split in SOURCES:
        families = family_keys(split)
        for group in ("natural", "enriched", "expanded"):
            file = path / f"{split}-{group}.jsonl"
            rows = read_rows(file)
            sources = Counter()
            samples = set()
            for row in rows:
                board = chess.Board(row["start"], chess960=row["chess960"])
                initial = board.epd(shredder=board.chess960)
                family = initial if board.chess960 else families[initial]
                for move in row["moves"]:
                    board.push_uci(move)
                assert board.fen(shredder=board.chess960) == row["fen"], row
                rounds = row.get("root", []) + [lines for budgets in row.get("branches", {}).values()
                                                for lines in budgets]
                for lines in rounds:
                    assert len({line["depth"] for line in lines}) <= 1, row
                    assert len({line["pv"][0] for line in lines}) == len(lines), row
                if group == "expanded":
                    assert family in enrichment, row
                else:
                    assert family not in seen, (file, family)
                    seen.add(family)
                assert initial != board.epd(shredder=board.chess960), row
                assert (initial, tuple(row["moves"])) not in seen_positions, row
                seen_positions.add((initial, tuple(row["moves"])))
                sources[row["source"]] += 1
                samples.add(family)
            if group == "enriched":
                enrichment = samples
            summary[file.name] = {
                "positions": len(rows), "families": len(samples), "sources": dict(sources),
                "white": sum(r["color"] == "white" for r in rows),
                "chess960": sum(r["chess960"] for r in rows),
                "root_candidates": sum(len(r.get("branches", {})) >= 2 for r in rows),
                "multi_reply_candidates": sum(sum(bool(t) for t in r.get("branches", {}).values()) >= 2 for r in rows),
                "strict": sum("high" in row for row in rows),
                "opportunities": sum(bool(robust(r)) for r in rows),
                "piece_range": [min(r["pieces"] for r in rows), max(r["pieces"] for r in rows)],
                "sha256": digest(file),
            }
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", nargs="?", type=Path)
    args = parser.parse_args()
    report = {"assets": verify_sources()}
    if args.corpus:
        report["corpus"] = audit(args.corpus)
    print(json.dumps(report, indent=2))
