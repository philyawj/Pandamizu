"""Repair only referee rows whose terminal MultiPV updates were not comparable."""
import argparse
import json
from pathlib import Path

from corpus import label, open_referee
from replay import read_rows


def skewed(row):
    groups = row.get("root", []) + [lines for budgets in row.get("branches", {}).values()
                                    for lines in budgets]
    return any(len({v["depth"] for v in lines}) > 1
               or len({v["pv"][0] for v in lines}) != len(lines) for lines in groups)


def certify(infile, outfile):
    repairs = 0
    entries = read_rows(infile)
    with open_referee() as referee, outfile.open("x") as stream:
        for row in entries:
            if skewed(row):
                for key in ("root", "branches", "high", "low", "effect"):
                    row.pop(key, None)
                label(referee, row)
                repairs += 1
            assert not skewed(row), row["fen"]
            stream.write(json.dumps(row) + "\n")
            stream.flush()
    print(f"Rechecked {repairs}/{len(entries)} rows in {infile.name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    certify(args.source, args.out)
