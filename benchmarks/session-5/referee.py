"""Freeze independent king-exposure labels before seeing candidate decisions."""
from pathlib import Path
import json
import chess
import chess.engine

OUT = Path('benchmarks/session-5')
SF = Path('../Pandatran/.local/stockfish-calibration-01/engine/stockfish-19').resolve()
ARASAN = Path('.local/session2/arasan-26.1/arasanx-64-neon').resolve()


def lines(engine, board, nodes):
    info = engine.analyse(board, chess.engine.Limit(nodes=nodes), multipv=3, game=object())
    result = []
    for line in info:
        pv = line['pv']
        child = board.copy(stack=False)
        child.push(pv[0])
        result.append(dict(move=pv[0].uci(), cp=line['score'].relative.score(mate_score=31000),
                           exposed=len(pv) > 1 and child.gives_check(pv[1]),
                           pv=' '.join(m.uci() for m in pv[:9])))
    return result


def labels(analysis):
    return {line['move']:line['exposed'] for line in analysis
            if analysis[0]['cp']-line['cp'] <= 10 and abs(line['cp']) < 1000}


def main():
    with chess.engine.SimpleEngine.popen_uci(SF) as sf, chess.engine.SimpleEngine.popen_uci(
            ARASAN, cwd=ARASAN.parent) as ar, (OUT/'labels.jsonl').open('w') as f:
        for engine in (sf, ar):
            engine.configure({'Threads':1, 'Hash':32})
        for row in json.loads((OUT/'probe.json').read_text()):
            board = chess.Board(row['fen'], chess960=row['chess960'])
            base = lines(sf, board, 200000)
            initial = labels(base)
            verified = {}
            more = {}
            if len(set(initial.values())) == 2:
                deep = lines(sf, board, 1000000)
                more['deep'] = deep
                deep_labels = labels(deep)
                verified = {m:v for m,v in initial.items() if deep_labels.get(m)==v}
                if initial != deep_labels and board.chess960:
                    verified = {}  # The pinned secondary has no Chess960 support.
                elif initial != deep_labels:
                    more['secondary'] = lines(ar, board, 200000)
                    second = labels(more['secondary'])
                    verified = {m:v for m,v in verified.items() if second.get(m)==v}
            f.write(json.dumps(dict(fen=row['fen'], base=base, verified=verified, **more))+'\n')
            f.flush()


if __name__ == '__main__':
    main()
