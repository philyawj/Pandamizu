"""Expand the archived holdout without consulting candidate moves or scores."""

from collections import Counter, defaultdict
from hashlib import sha256
from io import TextIOWrapper
import json
from pathlib import Path
import random
import sys
from zipfile import ZipFile

import chess
import chess.engine

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from development_openings import STRATA, V0_SHA, generate_block, write_block
from openings import BOOK_SHA, endpoints, games

RESERVE_SHA = "699917d851aec6266ed277adef4a7d9cdd992a2f9318610b29e14cb01eca4a48"
SEED = 2026120608


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def epd(text):
    return chess.Board(" ".join(text.split()[:4]) + " 0 1").epd()


def main(out):
    local = ROOT / ".local"
    panda = ROOT.parent / "Pandatran"
    fish = ROOT.parent / "Pandafish"
    source_book = panda / ".local/checkpoint-01/downloads/8moves_v3.pgn.zip"
    v0 = local / "session2/pandamizu-neutral-v0-stack-safe"
    reserve = local / "session3/families/final-reserve.epd"
    assert digest(source_book) == BOOK_SHA and digest(v0) == V0_SHA
    assert digest(reserve) == RESERVE_SHA

    family_paths = []
    for directory in ("session2/openings", "session3/families", "session3/generated-families",
                      "session4/families", "session4/anchor-adjust", "session4/shelter-families",
                      "session4b/families", "session4c/families", "session4c/anchor-replication",
                      "session5/families", "session5b/families"):
        paths = sorted((local / directory).glob("*.tsv"))
        assert paths, directory
        family_paths.extend(path for path in paths if not path.name.endswith(".lines.tsv")
                            and path.name != "final-reserve.tsv")
    families, positions = set(), set()
    for path in family_paths:
        for row in path.read_text().splitlines():
            _, family, end = row.split("\t")
            families.add(epd(family))
            positions.add(epd(end))

    historic_epds = sorted((panda / "benchmarks").glob("*.epd"))
    checkpoint = panda / ".local/checkpoint-10"
    historic_epds.extend([checkpoint / "primary.epd", checkpoint / "longer.epd"])
    for path in historic_epds:
        positions.update(epd(row) for row in path.read_text().splitlines() if row.strip())

    historic_pgns = sorted((fish / "tools/research/validation").glob("**/games.pgn"))
    assert historic_pgns
    historic_pgns.extend([checkpoint / "primary.pgn", checkpoint / "longer.pgn"])
    for path in historic_pgns:
        with path.open() as stream:
            for game in games(stream):
                start = game.board()
                end, family, _ = endpoints(game)
                positions.add(end)
                if start.epd() == chess.Board().epd() and family:
                    families.add(family)
                else:
                    positions.add(start.epd())

    # Recover alternate ancestry of historical endpoints and of the reserve.
    book_positions = defaultdict(set)
    locations = {}
    with ZipFile(source_book) as archive, TextIOWrapper(archive.open("8moves_v3.pgn")) as stream:
        for game in games(stream):
            end, family, first = endpoints(game)
            if family is None:
                continue
            kind = first if first in STRATA[:2] else "other"
            book_positions[end].add(family)
            if end in positions:
                families.add(family)
            locations.setdefault((end, family, kind), " ".join(move.uci() for move in game.mainline_moves()))

    frozen = [row.split("\t") for row in reserve.with_suffix(".tsv").read_text().splitlines()]
    assert len(frozen) == 60 and [row[2] for row in frozen] == reserve.read_text().splitlines()
    assert Counter(row[0] for row in frozen) == dict.fromkeys(STRATA, 20)
    rng = random.Random(SEED)
    original = defaultdict(list)
    rejected = []
    for kind, family, end in frozen:
        assert (end, family, kind) in locations
        if family in families or end in positions or book_positions[end] != {family}:
            rejected.append(end)
        else:
            original[kind].append((kind, family, end, locations[end, family, kind], "reserve"))
            families.add(family)
            positions.add(end)

    families.update(family for sources in book_positions.values() for family in sources)
    positions.update(book_positions)
    out.mkdir(parents=True, exist_ok=False)
    allocation = {}
    with chess.engine.SimpleEngine.popen_uci(v0) as engine:
        for index, lane in enumerate(("pandafish", "pandatran")):
            held = [row for kind in STRATA for row in original[kind][index::2]]
            used = Counter(row[0] for row in held)
            # Generate complete strata cycles, then take only each lane's deficit.
            extra = generate_block(engine, rng, 3 * max(64 - used[kind] for kind in STRATA), families, positions)
            for row in extra:
                if used[row[0]] < 64:
                    held.append(row)
                    used[row[0]] += 1
            rng.shuffle(held)
            assert used == dict.fromkeys(STRATA, 64)
            write_block(out, lane, held)
            allocation[lane] = dict(used)

        for lane, count in (("stockfish", 24), ("arasan", 24), ("slower", 18),
                            ("fixed-nodes", 24), ("real-clocks", 6)):
            rows = generate_block(engine, rng, count, families, positions)
            write_block(out, lane, rows)
            allocation[lane] = dict(Counter(row[0] for row in rows))

    old_960 = {518}
    for session in ("session4b", "session4c"):
        path = local / session / "transfer/960.tsv"
        old_960.update(int(row.split("\t")[1]) for row in path.read_text().splitlines())
    indices = rng.sample([index for index in range(960) if index not in old_960], 24)
    rows = [("chess960", str(index), chess.Board.from_chess960_pos(index).epd(shredder=True))
            for index in indices]
    (out / "chess960.epd").write_text("".join(f"{row[2]}\n" for row in rows))
    (out / "chess960.tsv").write_text("".join("\t".join(row) + "\n" for row in rows))

    seen_families, seen_positions = set(), set()
    for lane in allocation:
        records = (out / f"{lane}.tsv").read_text().splitlines()
        lines = (out / f"{lane}.lines.tsv").read_text().splitlines()
        for record, line in zip(records, lines, strict=True):
            kind, family, end = record.split("\t")
            moves, score = line.split("\t")
            board = chess.Board()
            for ply, move in enumerate(moves.split(), 1):
                board.push_uci(move)
                if ply == 4:
                    assert board.epd() == family
                if ply == (16 if score == "reserve" else 8):
                    break
            assert board.epd() == end and board.is_valid() and not board.is_game_over()
            assert family not in seen_families and end not in seen_positions and kind in STRATA
            seen_families.add(family)
            seen_positions.add(end)

    report = {"seed": SEED, "archive_sha256": BOOK_SHA, "control_sha256": V0_SHA,
              "reserve_sha256": RESERVE_SHA, "reserve_accepted": 60 - len(rejected),
              "reserve_excluded": len(rejected), "ancestry_paths": len(family_paths),
              "historical_pgns": len(historic_pgns), "historic_epds": len(historic_epds),
              "allocation": allocation, "chess960_indices": indices,
              "files": {path.name: digest(path) for path in sorted(out.iterdir())}}
    (out / "schedule.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
