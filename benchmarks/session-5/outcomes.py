"""Game descriptors and independent midgame landmarks for the diagnostic lanes."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import random
import statistics

import chess
import chess.engine
import chess.pgn

from referee import SF
from secondary import material

ROOT = Path('.local/session5')


def clustered(records):
    if not records:
        return {'n':0}
    groups = defaultdict(list)
    for family,success in records:
        groups[family].append(success)
    values=list(groups.values())
    rng=random.Random(2026120605)
    draws=[]
    for _ in range(2000):
        sample=rng.choices(values,k=len(values))
        draws.append(sum(map(sum,sample))/sum(map(len,sample)))
    draws.sort()
    return dict(n=len(records),success=sum(x for f,x in records),families=len(values),
                interval=[draws[49],draws[1949]] if len(values)>1 and draws[49]!=draws[1949] else [0,1])


def main():
    with chess.engine.SimpleEngine.popen_uci(SF) as referee:
        referee.configure({'Threads':1,'Hash':32})
        for lane in ('direct','clock-match','fish','tran'):
            landmarks=defaultdict(list)
            lengths=defaultdict(list)
            counts=Counter()
            with (ROOT/lane/'games.pgn').open() as f:
                while g:=chess.pgn.read_game(f):
                    side=g.headers['White']=='Pandamizu'
                    points={'1-0':int(side),'0-1':int(not side),'1/2-1/2':.5}[g.headers['Result']]
                    outcome={1:'win',.5:'draw',0:'loss'}[points]
                    b=g.board()
                    start=b.fen()
                    deficits=0
                    invested=False
                    initial=material(b,side)
                    moves=list(g.mainline_moves())
                    lengths[outcome].append(len(moves))
                    for i,m in enumerate(moves,1):
                        b.push(m)
                        delta=material(b,side)-initial
                        deficits=deficits+1 if delta<=-1 else 0
                        invested|=deficits>=4
                        if i==16:
                            score=referee.analyse(b,chess.engine.Limit(nodes=200000),game=object())['score'].pov(side).score(mate_score=31000)
                            if score>=150:
                                landmarks['converted'].append((start,int(points==1)))
                            elif score<=-150:
                                landmarks['saved'].append((start,int(points>=.5)))
                    if points==1:
                        counts['wins']+=1
                        counts['wins within 60 played plies']+=len(moves)<=60
                        counts['wins after four-ply material investment']+=invested
                    if points==.5:
                        counts['draws']+=1
                        counts['draws finishing up 3 material points']+=material(b,side)>=3
            print(json.dumps(dict(lane=lane,game_lengths={k:statistics.median(v) for k,v in lengths.items()},
                                  descriptive=counts,landmarks={k:clustered(landmarks[k]) for k in ('converted','saved')})),flush=True)


if __name__=='__main__':
    main()
