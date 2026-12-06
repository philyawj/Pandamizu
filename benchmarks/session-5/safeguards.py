"""Compare tactical, restricted and analysis choices against the frozen engine."""
import json
from pathlib import Path
import chess
import chess.engine

HERE = Path('benchmarks/session-5')
OLD = '.local/session4c/final/release-a/pandamizu'
NEW = '.local/session5/a/pandamizu'
fixed = chess.engine.Limit(depth=5)
fixtures = [
    ('mate before automatic draw', '7k/8/5KQ1/8/8/8/8/8 w - - 149 1', None),
    ('stalemate resource', '7k/8/5KQ1/8/8/8/8/8 w - - 0 1', ['g6f7']),
    ('50-move claim', '4k3/8/8/8/8/8/3Q4/4K3 b - - 99 1', None),
    ('winning reset', '4k3/8/8/8/8/8/1P1Q4/4K3 w - - 100 1', None),
    ('underpromotion', 'k7/7P/8/8/8/8/8/4K3 w - - 0 1', ['h7h8n','h7h8r']),
]
def compare(old,new,board,limit,roots=None,pv=1):
    lines=[]
    for engine in (old,new):
        infos = engine.analyse(board, limit, game=object(), root_moves=roots, multipv=pv)
        lines.append([(i['score'].relative.score(mate_score=31000),i['pv'][0].uci()) for i in infos])
    assert lines[0]==lines[1], (board.fen(),lines)
    return lines[0]

with chess.engine.SimpleEngine.popen_uci(OLD) as old, chess.engine.SimpleEngine.popen_uci(NEW) as new:
    new.configure({'Style':'Zen','Time Policy':'Adaptive'})
    for name,fen,restricted in fixtures:
        b=chess.Board(fen)
        moves=[b.parse_uci(s) for s in restricted] if restricted else None
        print(name,compare(old,new,b,fixed,moves))
    b=chess.Board('4k1n1/8/8/8/8/8/2Q5/4K1N1 w - - 0 1')
    for s in ('g1f3','g8f6','f3g1','f6g8','g1f3','g8f6','f3g1'):
        b.push_uci(s)
    print('saving repetition',compare(old,new,b,fixed))
    for threads in (1,2):
        for e in (old,new):
            e.configure({'Threads':threads})
        for r in json.loads((HERE/'probe.json').read_text())[:8]:
            b=chess.Board(r['fen'],chess960=r['chess960'])
            compare(old,new,b,chess.engine.Limit(depth=3),pv=3)
    print('16 cold three-line comparisons matched, including two-thread search')
