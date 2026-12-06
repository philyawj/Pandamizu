"""Check every cold Neutral probe decision against the actual archived binary."""
import json
from pathlib import Path
import chess
import chess.engine

out = Path('.local/session5')
probes = json.loads(Path('benchmarks/session-5/probe.json').read_text())
cases = {r['fen']: r for name in ('development','final')
         for r in map(json.loads,(out/(name+'.jsonl')).open()) if r['style']=='Neutral'}
with chess.engine.SimpleEngine.popen_uci('.local/session4c/final/release-a/pandamizu') as engine:
    for pos in probes:
        b = chess.Board(pos['fen'],chess960=pos['chess960'])
        info = engine.analyse(b,chess.engine.Limit(nodes=100000),game=object())
        expected = cases[pos['fen']]['pv'].split()
        assert info['depth']==int(expected[2]) and info['nodes']==int(expected[8])
        assert [m.uci() for m in info['pv']]==expected[expected.index('pv')+1:]
        score = info['score'].relative
        actual = score.score() if 'cp' in expected else score.mate()
        assert actual == int(expected[expected.index('score')+2])
print(f'{len(cases)} frozen Neutral positions matched depth, completed nodes, score and PV')
