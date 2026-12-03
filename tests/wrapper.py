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
    trace = args.transcript.read_text()
    for command in ("go ponder", "ponderhit", "UCI_Chess960 value true", "stop", "quit"):
        assert command in trace, command
    print("Pinned wrapper passed standard and Chess960 reconstruction, ponder hit/miss and shutdown.")


if __name__ == "__main__":
    main()
