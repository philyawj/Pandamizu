#!/usr/bin/env python3
"""Serial color-swapped external pilots with python-chess and strict clocks.

Stockfish Skill can choose a legal move outside its reported PV. These pilots
independently validate bestmove and score the board result and wall clock.
"""

import argparse
from collections import Counter
import json
import logging
from pathlib import Path
import resource
import statistics
import time

import chess
import chess.engine
import chess.pgn

BASE = 5.0
INC = 0.05
CANDIDATE = "Pandamizu"


def play(board, candidate_color, candidate, opponent, label, options, round_no, event, base=BASE, increment=INC):
    game = chess.pgn.Game()
    game.setup(board)
    names = {candidate_color: CANDIDATE, not candidate_color: label}
    game.headers.update(Event=event,
                        White=names[chess.WHITE], Black=names[chess.BLACK],
                        Round=str(round_no), TimeControl=f"{base:g}+{increment:g}")
    node = game
    clock = {chess.WHITE: base, chess.BLACK: base}
    termination = None
    started = time.monotonic()
    with chess.engine.SimpleEngine.popen_uci(candidate, timeout=4) as neutral, \
         chess.engine.SimpleEngine.popen_uci(opponent, timeout=4) as anchor:
        neutral.configure({"Hash": 32, "Threads": 1, "Move Overhead": 75})
        anchor.configure(options)
        engines = {candidate_color: neutral, not candidate_color: anchor}
        while not board.is_game_over(claim_draw=True):
            color = board.turn
            moved_at = time.monotonic()
            try:
                result = engines[color].play(board, chess.engine.Limit(
                    white_clock=clock[chess.WHITE], black_clock=clock[chess.BLACK],
                    white_inc=increment, black_inc=increment), game=game, info=chess.engine.INFO_ALL)
            except (TimeoutError, chess.engine.EngineError) as error:
                termination = f"Engine error: {type(error).__name__}: {error}"
                break
            wall = time.monotonic() - moved_at
            if wall >= clock[color]:
                termination = "Time forfeit"
                break
            if result.move not in board.legal_moves:
                termination = "Illegal move"
                break
            clock[color] += increment - wall
            node = node.add_variation(result.move)
            node.set_clock(clock[color])
            if "depth" in result.info:
                node.comment += " depth=" + str(result.info["depth"])
            if "nodes" in result.info:
                node.comment += " nodes=" + str(result.info["nodes"])
            if "score" in result.info:
                node.set_eval(result.info["score"], result.info.get("depth"))
            board.push(result.move)
        if termination is not None:
            game.headers["Result"] = "0-1" if board.turn else "1-0"
        else:
            outcome = board.outcome(claim_draw=True)
            game.headers["Result"] = outcome.result()
            termination = outcome.termination.name
    game.headers["Termination"] = termination
    return game, time.monotonic() - started


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate")
    parser.add_argument("anchor")
    parser.add_argument("openings", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--label", required=True)
    parser.add_argument("--event", default="Pandamizu Session 2 anchor pilot")
    parser.add_argument("--skill", type=int)
    parser.add_argument("--pairs", type=int, default=12)
    parser.add_argument("--clock", default=f"{BASE:g}+{INC:g}", metavar="SECONDS+INCREMENT")
    parser.add_argument("--chess960", action="store_true")
    parser.add_argument("--option", action="append", default=[], metavar="NAME=VALUE")
    args = parser.parse_args()
    try:
        base, increment = map(float, args.clock.split("+"))
        if not 0 < base < 1_000_000 or not 0 <= increment < 1_000_000:
            raise ValueError
    except ValueError:
        parser.error("clock must have a positive base and nonnegative increment in seconds")
    args.out.mkdir(parents=True, exist_ok=False)
    logging.basicConfig(filename=args.out / "wire.log", level=logging.DEBUG,
                        format="%(asctime)s %(name)s %(levelname)s %(message)s")
    options = {} if args.skill is None else {"Skill Level": args.skill, "Hash": 32, "Threads": 1}
    for setting in args.option:
        name, sep, value = setting.partition("=")
        if not sep or not name:
            parser.error(f"invalid UCI option: {setting}")
        options[name] = value
    rows = args.openings.read_text().splitlines()
    if args.pairs <= 0 or len(rows) != args.pairs:
        raise ValueError(f"Expected {args.pairs} positive, scheduled opening pairs")
    stats = Counter()
    timings = []
    manifest = dict(vars(args), out=str(args.out), openings=str(args.openings), options=options)
    (args.out / "config.json").write_text(json.dumps(manifest, indent=2) + "\n")
    start = time.monotonic()
    with (args.out / "games.pgn").open("w") as pgn, (args.out / "timings.jsonl").open("w") as timing:
        for index, epd in enumerate(rows):
            for color in (chess.WHITE, chess.BLACK):
                game, seconds = play(chess.Board(epd + " 0 1", chess960=args.chess960), color, args.candidate,
                                     args.anchor, args.label, options, index + 1, args.event, base, increment)
                pgn.write(str(game) + "\n\n")
                pgn.flush()
                result = game.headers["Result"]
                stats["D" if result == "1/2-1/2" else "W" if (result == "1-0") == color else "L"] += 1
                timings.append(seconds)
                timing.write(json.dumps({"round": index + 1, "white": color, "seconds": seconds,
                                         "result": result, "termination": game.headers["Termination"]}) + "\n")
                timing.flush()
                print(index + 1, game.headers["White"], result, game.headers["Termination"],
                      f"{seconds:.2f}s", flush=True)
    child = resource.getrusage(resource.RUSAGE_CHILDREN)
    parent = resource.getrusage(resource.RUSAGE_SELF)
    print(json.dumps({"wdl": dict(stats), "wall_seconds": time.monotonic() - start,
                      "cpu_seconds": child.ru_utime + child.ru_stime + parent.ru_utime + parent.ru_stime,
                      "max_child_rss_native_units": child.ru_maxrss,
                      "p50_game_s": statistics.median(timings),
                      "p90_game_s": sorted(timings)[int(len(timings) * .9)]}, indent=2))


if __name__ == "__main__":
    main()
