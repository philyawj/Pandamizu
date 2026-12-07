"""Run historical endgame fixtures and check score domain isolation."""
from pathlib import Path
import sys

import chess
import chess.engine

sys.path.insert(0, str(Path("benchmarks/session-5b").resolve()))
from safety import active_switch, compare, switches
import safety


def main(binary, style, log):
    # Reuse the exact historical fixtures and comparison procedures with
    # the experimental UCI values of this trial.
    def settings(mode):
        return {"Style": style if mode else "Neutral", "Zen Reply Bias": mode}

    safety.settings = settings
    with (chess.engine.SimpleEngine.popen_uci(".local/session4c/final/release-a/pandamizu") as control,
          chess.engine.SimpleEngine.popen_uci(binary) as candidate):
        compare(control, candidate, [1, 2])
        switches(control, candidate, [1, 2])
    active_switch(binary, Path(log), style)


if __name__ == "__main__":
    main(*sys.argv[1:])
