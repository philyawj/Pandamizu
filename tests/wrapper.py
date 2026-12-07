"""Run the pinned lichess-bot play_move path with in-memory move submission."""

import argparse
from datetime import timedelta
import logging
from pathlib import Path
import subprocess
import sys

import chess

PIN = "a31b965a8eda79f3a8ec76b49ef9349fbf6c63bd"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("engine", type=Path)
    parser.add_argument("wrapper", type=Path)
    parser.add_argument("transcript", type=Path)
    parser.add_argument("--style")
    parser.add_argument("--zen-intensity", type=int, choices=(1, 2))
    args = parser.parse_args()
    assert subprocess.check_output(["git", "-C", args.wrapper, "rev-parse", "HEAD"], text=True).strip() == PIN
    sys.path.insert(0, str(args.wrapper.resolve()))
    from lib.config import Configuration, insert_default_values
    from lib.engine_wrapper import create_engine
    from lib.lichess_bot import setup_board
    from lib.model import Game
    from lib.timer import Timer

    logging.basicConfig(filename=args.transcript, filemode="w", level=logging.DEBUG)
    binary = args.engine.resolve()
    raw = {"engine": {"name": binary.name, "dir": str(binary.parent), "protocol": "uci",
                      "uci_options": {"Threads": 1, "Hash": 32, "go_commands": {"depth": 5}}}}
    if args.zen_intensity is not None:
        raw["engine"]["uci_options"].update({"Style": "Zen Eval", "Zen Intensity": args.zen_intensity})
    if args.style:
        raw["engine"]["uci_options"]["Style"] = args.style
    insert_default_values(raw)
    cfg = Configuration(raw)
    zero = timedelta()

    class Transport:
        def make_move(self, game_id, result):
            assert game_id == game.id and result.move in board.legal_moves
            self.result = result

    transport = Transport()
    with create_engine(cfg) as wrapper:
        for variant in ("Standard", "Chess960"):
            state = {"moves": "", "wtime": 60000, "btime": 60000, "winc": 1000, "binc": 1000}
            start = chess.Board.from_chess960_pos(368) if variant == "Chess960" else chess.Board()
            game = Game({"id": variant, "variant": {"name": variant}, "state": state,
                         "white": {"name": "Local"}, "black": {"name": "Fixture"}, "createdAt": 0,
                         "initialFen": start.fen(shredder=True)}, "Local", "http://localhost/", zero)
            for turn in range(4):
                board = setup_board(game)
                assert len(board.move_stack) == 2 * turn
                wrapper.play_move(board, game, transport, Timer(), zero, True, False, zero, cfg.engine, zero)
                result = transport.result
                played = board.uci(result.move)
                board.push(result.move)
                if turn == 1:
                    reply = result.ponder
                    assert reply in board.legal_moves
                else:
                    reply = next(m for m in board.legal_moves if m != result.ponder)
                state["moves"] = " ".join(filter(None, (state["moves"], played, board.uci(reply))))
    # Drop the transport exactly when the wrapper submits its move. Its
    # exceptional context exit must close even an active ponder subprocess.
    class LostConnection:
        def make_move(self, game_id, result):
            raise TimeoutError("fixture submission timeout")

    state["moves"] = " ".join(state["moves"].split()[:2])
    board = setup_board(game)
    try:
        with create_engine(cfg, game) as interrupted:
            terminated = interrupted.engine.returncode
            interrupted.play_move(board, game, LostConnection(), Timer(), zero, True,
                                  False, zero, cfg.engine, zero)
    except TimeoutError as error:
        assert str(error) == "fixture submission timeout"
    else:
        raise AssertionError("missing synthetic transport timeout")
    terminated.result(timeout=5)
    with create_engine(cfg, game) as reconnected:
        reconnected.play_move(setup_board(game), game, transport, Timer(), zero, False,
                              False, zero, cfg.engine, zero)
    trace = args.transcript.read_text()
    for command in ("go ponder", "ponderhit", "UCI_Chess960 value true", "stop", "quit"):
        assert command in trace, command
    commands = [row.split(" << ", 1)[1] for row in trace.splitlines() if " << " in row]
    first = [i for i, cmd in enumerate(commands) if cmd.startswith("go ") and "movetime 10000" in cmd]
    assert len(first) == 2
    for i in first:
        assert next(cmd for cmd in commands[i+1:] if cmd.startswith("go ")).startswith("go wtime")
    assert commands.count("ponderhit") == 2
    print("Pinned wrapper passed standard and Chess960 reconstruction, ponder hit/miss and shutdown.")


if __name__ == "__main__":
    main()
