"""Audit the previously frozen eligible referee lines for bound or depth mismatch."""
import json
from pathlib import Path
import chess
import chess.engine

from referee import SF

root=Path('benchmarks/session-5')
probes=json.loads((root/'probe.json').read_text())
labels=[json.loads(line) for line in (root/'labels.jsonl').read_text().splitlines()]
with chess.engine.SimpleEngine.popen_uci(SF) as engine:
    engine.configure({'Threads':1,'Hash':32})
    for pos,label in zip(probes,labels):
        if len(set(label['verified'].values()))!=2:
            continue
        board=chess.Board(pos['fen'],chess960=pos['chess960'])
        for nodes in (200000,1000000):
            result=engine.analyse(board,chess.engine.Limit(nodes=nodes),multipv=3,game=object())
            entries=[dict(move=r['pv'][0].uci(),depth=r['depth'],cp=r['score'].relative.score(),
                          bounded=r.get('lowerbound',False) or r.get('upperbound',False))
                     for r in result if r['pv'][0].uci() in label['verified']]
            print(json.dumps(dict(split=pos['split'],fen=pos['fen'],nodes=nodes,lines=entries)))
