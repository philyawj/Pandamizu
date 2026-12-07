"""Play complete offline games through the pinned wrapper and a local transport."""

import argparse
from contextlib import ExitStack
from datetime import timedelta
import logging
from pathlib import Path
import subprocess
import sys
import time

import chess
import chess.pgn
import yaml

sys.path.insert(0, str(Path("tests").resolve()))
from wrapper import PIN


class Transport:
    def __init__(self, board, game_id):
        self.board = board
        self.game_id = game_id
        self.move = None

    def make_move(self, game_id, result):
        assert game_id == self.game_id and self.move is None
        assert result.move in self.board.legal_moves, (self.board.fen(), result.move)
        time.sleep(.002)
        self.move = result.move


def play(start, configs, players, fixture, api):
    game_type, setup_board, timer = api
    zero = timedelta()
    variant = "Chess960" if start.chess960 else "Standard"
    state = {"moves": "", "wtime": 60000, "btime": 60000, "winc": 1000, "binc": 1000}
    game = game_type({"id": fixture, "variant": {"name": variant}, "state": state,
                      "white": {"name": "Local"}, "black": {"name": "Offline"}, "createdAt": 0,
                      "initialFen": start.fen(shredder=start.chess960)}, "Local", "http://localhost/", zero)
    pgn = chess.pgn.Game()
    pgn.setup(start)
    pgn.headers.update(Event="Offline wrapper fixture", Round=fixture, White="Local", Black="Offline",
                       TimeControl="60+1")
    node = pgn
    minimum = 60_000
    played = 0
    while True:
        board = setup_board(game)
        if outcome := board.outcome(claim_draw=True):
            pgn.headers.update(Result=outcome.result(), Termination=outcome.termination.name)
            return pgn, played, minimum
        transport = Transport(board, fixture)
        index = 0 if board.turn == chess.WHITE else 1
        field = ("wtime", "btime")[index]
        config = configs[index]
        started = time.monotonic()
        players[index].play_move(board, game, transport, timer(), timedelta(milliseconds=config.move_overhead),
                                 config.engine.ponder, False, zero, config.engine, zero)
        elapsed = (time.monotonic() - started) * 1000
        assert transport.move is not None and elapsed < state[field], (state, elapsed)
        minimum = min(minimum, state[field] - elapsed)
        state[field] += 1000 - round(elapsed)
        node = node.add_variation(transport.move)
        node.set_clock(state[field] / 1000)
        state["moves"] = " ".join(filter(None, (state["moves"], board.uci(transport.move))))
        played += 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("engine", type=Path)
    parser.add_argument("wrapper", type=Path)
    parser.add_argument("config", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--cycles", type=int, default=2)
    args = parser.parse_args()
    assert subprocess.check_output(["git", "-C", args.wrapper, "rev-parse", "HEAD"], text=True).strip() == PIN
    sys.path.insert(0, str(args.wrapper.resolve()))
    from lib.config import Configuration, insert_default_values
    from lib.engine_wrapper import create_engine
    from lib.lichess_bot import setup_board
    from lib.model import Game
    from lib.timer import Timer

    args.out.mkdir(parents=True, exist_ok=False)
    logging.basicConfig(filename=args.out / "wire.log", level=logging.DEBUG)
    binary = args.engine.resolve()
    configs = []
    for dedicated in (False, True):
        raw = yaml.safe_load(args.config.read_text())
        assert "token" not in raw
        raw["engine"].update(dir=str(binary.parent), name=binary.name)
        if dedicated:
            raw["engine"].update(ponder=True)
            raw["engine"]["uci_options"].update(Threads=2, Hash=8)
        raw["engine"]["uci_options"]["go_commands"] = {"depth": 5}
        insert_default_values(raw)
        configs.append(Configuration(raw))

    with (args.out / "games.pgn").open("w") as stream:
        for cycle in range(args.cycles):
            with ExitStack() as stack:
                ordered = configs[::1 if cycle % 2 == 0 else -1]
                players = [stack.enter_context(create_engine(config)) for config in ordered]
                exits = [player.engine.returncode for player in players]
                for index, start in enumerate((chess.Board(), chess.Board.from_chess960_pos(368))):
                    game, plies, margin = play(start, ordered, players, f"{cycle + 1}.{index + 1}",
                                               (Game, setup_board, Timer))
                    stream.write(str(game) + "\n\n")
                    stream.flush()
                    print(game.headers["Round"], start.chess960, game.headers["Result"],
                          game.headers["Termination"], plies, round(margin, 2), flush=True)
            assert all(result.result(timeout=5) == 0 for result in exits)


if __name__ == "__main__":
    main()
