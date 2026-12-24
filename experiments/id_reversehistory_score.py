"""Score frozen thresholds, including one-history-date omissions."""
import csv
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from id_reversehistory import HERE, inputs, freeze


def report(label,data,method,omit='none'):
    selected = []
    cold = 0
    for r in data:
        if r['called']!='1':
            continue
        if method=='raw':
            keep = True
        elif method=='half':
            keep = r['keep_winner']=='1'
        else:
            c = cuts[r['day'],method,omit]
            cold += int(c=='')
            keep = c!='' and float(r['winner'])>=float(c)
        if keep:
            selected.append(r)
    natural = [r for r in selected if r['kind']!='mask']
    hits = sum(int(r['hit']) for r in natural)
    outsiders = sum(r['kind']=='outside' for r in natural)
    print(label,method,omit,*(sum(r['kind']==k for r in data) for k in ('known','outside')),
          len(natural),hits,len(natural)-hits-outsiders,outsiders,len(selected)-len(natural),
          sum(int(r['hit']) for r in data)-hits,cold)


scores,rows = inputs(*map(Path,sys.argv[1:]))
with (HERE/'id-reversehistory-cuts.csv').open() as f:
    locked = list(csv.DictReader(f))
if locked!=[{k:str(v) for k,v in c.items()} for c in freeze(scores)]:
    raise ValueError('threshold drift')
cuts = {(r['day'],r['direction'],r['omit']):r['cutoff'] for r in locked}
print('subset method omitted_day known outside calls hits wrong outsider_calls masked_calls lost_hits cold_calls_both')
for name in ['all','ready','transfer','interior','transfer_ready']:
    data = [r for r in rows if (name in ('all','ready') or r['panel']==name.split('_')[0])
            and ('ready' not in name or all(cuts[r['day'],m,'none']!='' for m in scores))]
    for m in ('raw','half',*scores):
        report(name,data,m)
for day in sorted({d for d,_,_ in cuts}):
    part = [r for r in rows if r['day']==day]
    if not part:
        continue
    for m in ('raw','half'):
        report(day,part,m)
    for d,m,omit in cuts:
        if day==d:
            report(day,part,m,omit)
