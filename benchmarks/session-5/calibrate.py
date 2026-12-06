"""Local linear calibration near even on independent 4C paired game families."""
from collections import defaultdict
import json
from pathlib import Path
import random
import re
import chess
import chess.pgn

groups = defaultdict(lambda: defaultdict(list))
with Path('.local/session4c/transfer/direct/games.pgn').open() as f:
    while g := chess.pgn.read_game(f):
        board = g.board()
        white = {'1-0':1,'1/2-1/2':.5,'0-1':0}[g.headers['Result']]
        for node in g.mainline():
            match = re.match(r'([+-]?\d+(?:\.\d+)?)/',node.comment)
            if match:
                cp = round(float(match[1])*100)
                if abs(cp)<=100:
                    phase = sum(len(board.pieces(p,c))*w for p,w in [
                        (chess.KNIGHT,1),(chess.BISHOP,1),(chess.ROOK,2),(chess.QUEEN,4)]
                        for c in chess.COLORS)
                    band = 'late' if phase<=8 else 'early' if phase>=17 else 'middle'
                    groups[band][g.headers['FEN']].append((cp,white if board.turn else 1-white))
            board.push(node.move)

def slope(sums):
    n,x,y,xx,xy = map(sum,zip(*sums))
    return 800*(xy-x*y/n)/(xx-x*x/n)

rng = random.Random(2026120605)
for phase, families in sorted(groups.items()):
    sums = [(len(v),sum(x for x,y in v),sum(y for x,y in v),sum(x*x for x,y in v),
             sum(x*y for x,y in v)) for v in families.values()]
    boots = sorted(slope(rng.choices(sums,k=len(sums))) for _ in range(2000))
    print(json.dumps(dict(phase=phase,families=len(sums),positions=sum(s[0] for s in sums),
                          pp_per_8cp=slope(sums),ci95=[boots[49],boots[1949]])))
