"""Measure identical cold positions, including an identical-work Verify control."""
import argparse
import json
from pathlib import Path
import random
import sys
import time

import chess

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'tests'))
from protocol import Pipe, replay_pv

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('engine')
    parser.add_argument('split', choices=['dev','final','clock'])
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    rows = json.loads((HERE/'probe.json').read_text())
    split = 'dev' if args.split == 'clock' else args.split
    cases = [r for r in rows if r['split'] == split]
    cells = [('Neutral','Fixed'), ('Verify','Fixed'), ('Zen','Fixed')]
    command = 'go nodes 100000'
    if args.split == 'clock':
        cases = cases[::4]
        cells = [(s,t) for s in ('Neutral','Zen') for t in ('Fixed','Adaptive')]
        command = 'go wtime 3000 btime 3000 movestogo 30'
    rng = random.Random(2026120605)
    with args.output.open('x') as out, args.output.with_suffix('.log').open('w') as trace:
        pipe = Pipe(args.engine, trace)
        try:
            pipe.send('uci')
            pipe.recv('uciok')
            pipe.send('debug on')
            for case in cases:
                board = chess.Board(case['fen'], chess960=case['chess960'])
                rng.shuffle(cells)
                for style, policy in cells:
                    for name, value in [('Style',style),('Time Policy',policy),
                                        ('UCI_Chess960',str(board.chess960).lower())]:
                        pipe.send(f'setoption name {name} value {value}')
                    pipe.send('ucinewgame')
                    pipe.send('position fen '+board.fen(shredder=board.chess960))
                    pipe.send('isready')
                    pipe.recv('readyok')
                    start = pipe.send(command)
                    iterations = []
                    while True:
                        when, line = pipe.lines.get(timeout=8)
                        if line.startswith('bestmove'):
                            move = board.parse_uci(line.split()[1]).uci()
                            break
                        fields = line.split()
                        if line.startswith('info depth'):
                            replay_pv(board,line)
                            iterations.append(line)
                        elif line.startswith('info string search_stats'):
                            stats = list(map(int,fields[3:]))
                    assert stats[5] * 10 <= stats[0] - stats[5]
                    if args.split != 'clock':
                        assert stats[0] <= 100000
                    print(json.dumps(dict(fen=case['fen'],style=style,policy=policy,move=move,
                                          elapsed_ms=(when-start)*1000,stats=stats,pv=iterations[-1],
                                          iterations=iterations)),file=out,flush=True)
            pipe.send('quit')
        finally:
            pipe.close()


if __name__ == '__main__':
    main()
