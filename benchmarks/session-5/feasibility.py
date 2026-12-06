"""Development-only upper bound on opportunities with three exact root lines."""
import json
from pathlib import Path
import chess
import chess.engine

ROOT = Path('benchmarks/session-5')
with chess.engine.SimpleEngine.popen_uci('.local/session4c/final/release-a/pandamizu') as engine:
    for row in json.loads((ROOT/'probe.json').read_text()):
        if row['split'] != 'dev':
            continue
        board = chess.Board(row['fen'], chess960=row['chess960'])
        lines = []
        for info in engine.analyse(board,chess.engine.Limit(depth=6),multipv=3,game=object()):
            pv = info['pv']
            child = board.copy(stack=False)
            child.push(pv[0])
            lines.append(dict(move=pv[0].uci(),score=info['score'].relative.score(mate_score=31000),
                              check=len(pv)>1 and child.gives_check(pv[1]), nodes=info['nodes']))
        print(json.dumps(dict(fen=row['fen'],lines=lines)))
