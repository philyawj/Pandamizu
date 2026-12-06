"""Select one unseen style decision per archived opening family, before mode testing."""
import collections
import json
import random
import re
from pathlib import Path

import chess
import chess.pgn

ROOT = Path('.local/session4c')
OUT = Path('benchmarks/session-5')
NAMES = ('quiet', 'pressure', 'exchange', 'resource', 'tactical', 'king')


def indication(board, node):
    move = node.move
    score = re.match(r'([+-]?\d+(?:\.\d+)?)/', node.comment)
    if not score or board.ply() < 12 or node.next() is None:
        return []
    cp = round(float(score[1]) * 100)
    child = node.board()
    reply = node.next().move
    checks = child.gives_check(reply)
    capture = board.is_capture(move)
    results = []
    if checks and not child.is_check():
        results.append('king')
    if board.legal_moves.count() == 1 or (capture and board.piece_type_at(move.from_square) >
        (board.piece_type_at(move.to_square) or 1) and child.is_capture(reply) and cp > -40):
        results.append('tactical')
    if 70 <= cp <= 350 and capture and child.is_capture(reply) and reply.to_square == move.to_square:
        results.append('exchange')
    if -180 <= cp <= -25 and node.game().headers['Result'] == '1/2-1/2':
        results.append('resource')
    if not capture and not child.is_check() and not board.is_check():
        if abs(cp) <= 35:
            results.append('quiet')
        if 35 < cp < 145:
            results.append('pressure')
    return results


def main():
    rng = random.Random(2026120605)
    used = set()
    rows = []
    counts = collections.Counter()
    strata = ('tactical', 'resource', 'king', 'exchange', 'pressure', 'quiet')
    for folder in ('transfer/960', 'activity-confirm', 'king-confirm', 'continuation-confirm'):
        games = []
        with (ROOT / folder / 'games.pgn').open() as f:
            while game := chess.pgn.read_game(f):
                games.append(game)
        rng.shuffle(games)
        for game in games:
            family = game.headers['FEN']
            if family in used:
                continue
            split = ('dev', 'final')[len(used) % 2]
            board = game.board()
            options = []
            for ply, node in enumerate(game.mainline()):
                if ply >= 6:
                    for name in indication(board, node):
                        key = split, name, board.turn
                        if counts[key] < 10:
                            options.append((key, board.copy(stack=False), ply))
                board.push(node.move)
            if not options:
                continue
            key, board, ply = min(options, key=lambda o: (
                counts[o[0]], strata.index(o[0][1]), rng.random()))
            used.add(family)
            counts[key] += 1
            rows.append(dict(split=split, stratum=key[1], fen=board.shredder_fen(),
                             chess960=board.chess960, pieces=len(board.piece_map()),
                             source=folder, game=game.headers['GameId'], ply=ply, family=family))
            if len(rows) == 240:
                (OUT/'probe.json').write_text(json.dumps(rows, indent=1)+'\n')
                return
    raise RuntimeError(counts)


if __name__ == '__main__':
    main()
