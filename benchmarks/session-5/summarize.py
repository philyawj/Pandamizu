"""Rebuild the compact evidence manifest from the frozen session artifacts."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import statistics

HERE = Path('benchmarks/session-5')
OUT = Path('.local/session5')


def rows(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def components(info):
    s = info.split()
    return s[s.index('pv')+1], int(s[s.index('score')+2])


def signature(data):
    return sha256(json.dumps(data,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def group(rows_,keys):
    groups=defaultdict(list)
    for r in rows_:
        groups[tuple(r[k] for k in keys)].append(r)
    return groups


def main():
    probe=json.loads((HERE/'probe.json').read_text())
    labels=rows(HERE/'labels.jsonl')
    assert [r['fen'] for r in probe]==[r['fen'] for r in labels]
    assert len(set(r['family'] for r in probe))==240
    summary={'frozen_source':'02a206b81d8e11ca99d387a11b819de8dca05c04',
             'candidate_source':'e4610b9','candidate_sha256':digest(OUT/'a/pandamizu'),
             'neutral_signature':digest(OUT/'bench/signature.json'),
             'opening_files':{p.name:digest(p) for p in sorted((OUT/'families').glob('*.epd'))},
             'probe_sha256':digest(HERE/'probe.json'),'labels_sha256':digest(HERE/'labels.jsonl')}
    summary['modes']={}
    for sample in ('development','final','clock'):
        data=rows(OUT/(sample+'.jsonl'))
        for (style,policy),values in group(data,['style','policy']).items():
            totals=list(map(sum,zip(*(r['stats'] for r in values))))
            key=' '.join((sample,style,policy))
            summary['modes'][key]=dict(positions=len(values),totals=totals,
                mean_ms=statistics.mean(r['elapsed_ms'] for r in values),
                choices=signature([(r['fen'],r['move'],components(r['pv']),r['stats']) for r in values]))
    development={r['fen']:r for r in rows(OUT/'development.jsonl') if r['style']=='Neutral'}
    clock=group(rows(OUT/'clock.jsonl'),['fen','style'])
    bands=defaultdict(list)
    for (fen,style),values in clock.items():
        history=list(map(components,development[fen]['iterations'][-3:]))
        stable=(len(history)==3 and len({m for m,cp in history})==1 and
                max(abs(history[i][1]-history[i-1][1]) for i in (1,2))<=20)
        by_policy={r['policy']:r for r in values}
        a,f=by_policy['Adaptive'],by_policy['Fixed']
        bands[(style,stable)].append(a['elapsed_ms']-f['elapsed_ms'])
    summary['clock_ms_difference_by_fixed_work_stability']={
        f'{s} {b}':dict(n=len(v),mean=statistics.mean(v)) for (s,b),v in bands.items()}
    summary['low_clock']=[]
    for r in json.loads((OUT/'clock-samples/samples.json').read_text()):
        summary['low_clock'].append({k:v for k,v in r.items() if k!='requests'} |
            {'max_reply_ms':max(q['elapsed_ms'] for q in r['requests']), 'requests':len(r['requests'])})
    ponder=rows(OUT/'ponder.jsonl')
    summary['ponder']={}
    for mode in ('on','off'):
        v=[r for r in ponder if r['mode']==mode]
        samples=[r for r in v if 'hit' in r]
        summary['ponder'][mode]=dict(cases=len(samples),hits=sum(r['hit'] for r in samples),
            max_ms=max(r['latency'] for r in samples),cpu_s=v[-1]['cpu_s'],
            max_cancel_ms=max(r['cancel_ms'] for r in samples))
    summary['calibration']=rows(OUT/'calibration.jsonl')
    summary['secondary']=rows(OUT/'secondary.jsonl')
    summary['artifacts']={name:digest(OUT/name) for name in
        ('development.jsonl','final.jsonl','feasibility.jsonl','clock.jsonl','ponder.jsonl',
         'qa-replay.log','safeguards.log','wrapper.log','openings.log')}
    summary['label_audit']=rows(OUT/'label-check.jsonl')
    summary['performance']=[{k:v for k,v in row.items() if k!='trials'} for row in rows(OUT/'performance.jsonl')]
    summary['outcomes']=rows(OUT/'outcomes.jsonl')
    summary['matches']={}
    for name in ('direct','clock-match','fish','tran'):
        lane=OUT/name
        info=json.loads((lane/'audit.json').read_text())
        events=rows(lane/'events.jsonl')
        info['starts']=sum(e['event']=='game_started' for e in events)
        assert info['starts']==info['games']==sum(e['event']=='game_finished' for e in events)
        with (lane/'wire.log').open() as trace:
            assert not any('<--- go ponder' in line for line in trace)
        info['digests']={p:digest(lane/p) for p in ('games.pgn','events.jsonl','wire.log','argv.txt')}
        info['seconds']={k:float(v) for k,v in (line.split() for line in (lane/'time.txt').read_text().splitlines()
                                                if line.startswith(('real ','user ','sys ')))}
        summary['matches'][name]=info
    print(json.dumps(summary,indent=2))


if __name__=='__main__':
    main()
