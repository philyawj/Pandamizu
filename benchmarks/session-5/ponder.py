"""Replay archived replies with real predictions and a 40 ms simulated opponent turn."""
import json
from pathlib import Path
import resource
import sys
import time

import chess
import chess.engine
import chess.pgn

ROOT = Path('benchmarks/session-5')
sys.path.insert(0,str(ROOT.resolve().parents[1]/'tests'))
from protocol import Pipe, replay_pv

rows = [r for r in json.loads((ROOT/'probe.json').read_text()) if r['split']=='dev'][::4]
rows = [r for r in rows if not r['chess960']]
wanted = {(r['source'],r['game']):r for r in rows}
cases = []
for folder in sorted({r['source'] for r in rows}):
    with (Path('.local/session4c')/folder/'games.pgn').open() as f:
        while game := chess.pgn.read_game(f):
            r = wanted.get((folder,game.headers['GameId']))
            if not r:
                continue
            board = game.board()
            moves = list(game.mainline_moves())
            for move in moves[:r['ply']]:
                board.push(move)
            assert board.shredder_fen()==r['fen']
            cases.append((board,moves[r['ply']:r['ply']+2]))

def main():
    binary = '.local/session5/a/pandamizu'
    for mode in ('off','on'):
        before = resource.getrusage(resource.RUSAGE_CHILDREN)
        with open('.local/session5/ponder-'+mode+'.log','w') as trace:
            p = Pipe(binary,trace)
            for board,actual in cases:
                p.send('ucinewgame')
                p.send('setoption name Style value Zen')
                p.send('setoption name Move Overhead value 0')
                p.send('isready')
                p.recv('readyok')
                p.send('position fen '+board.fen())
                p.send('go nodes 100000')
                _, result = p.recv('bestmove ',board)
                fields = result.split()
                if len(fields)!=4 or len(actual)!=2 or board.parse_uci(fields[1])!=actual[0]:
                    continue
                child = board.copy()
                child.push(actual[0])
                predicted = child.parse_uci(fields[3])
                hit = predicted == actual[1]
                prefix = 'position fen '+board.fen()+' moves '+fields[1]+' '
                forecast = child.copy()
                forecast.push(predicted)
                if mode=='on':
                    p.send(prefix+fields[3])
                    p.send('go ponder movetime 50')
                time.sleep(.040)
                start = time.monotonic()
                if mode=='on' and not hit:
                    p.send('stop')
                    p.finish(forecast)
                stop_ms = (time.monotonic()-start)*1000
                child.push(actual[1])
                if mode=='on' and hit:
                    p.send('ponderhit')
                else:
                    p.send(prefix+actual[1].uci())
                    p.send('go movetime 50')
                stamp, _ = p.recv('bestmove ',child)
                print(json.dumps(dict(mode=mode,fen=board.fen(),hit=hit,
                                      latency=(stamp-start)*1000,cancel_ms=stop_ms)))
            p.send('quit')
            p.close()
        after = resource.getrusage(resource.RUSAGE_CHILDREN)
        print(json.dumps(dict(mode=mode,cpu_s=after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime)))
if __name__=='__main__':
    main()
