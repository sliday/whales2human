"""One early 705 seed. Primary cutoffs precomputed from forward history only."""
import csv
from collections import defaultdict
from pathlib import Path
import sys
from statistics import median
import numpy as np

here = Path(__file__).resolve().parent
src = Path(sys.argv[2]) if len(sys.argv)>2 else here
sys.path[:0] = [str(here),str(src.resolve())]
import id_lagtag as lt
import id_twoarrays as old
import id_relink as rl
from id_weakmask import waves, read, fs, band, corr
lt.old = old
root = Path(sys.argv[1])
with (Path(sys.argv[3]) if len(sys.argv)>3 else here/'id-weaksingle-calls.csv').open() as f:
    forward = list(csv.DictReader(f))
with (Path(sys.argv[4]) if len(sys.argv)>4 else here/'id-singlehistory-thresholds.csv').open() as f:
    frozen = {v['day']:v for v in csv.DictReader(f) if v['omitted']=='none'}
assert len(forward)==1668 and len(frozen)==10
primary = {}
for d,t in frozen.items():
    past = [float(v['winner']) for v in forward if v['day']<d and v['winner']]
    primary[d] = median(past) if past else None
    assert len(past)==int(t['single_n']) and primary[d]==(float(t['single']) if t['single'] else None)
ref = {(r['file'],int(r['sample'])):r for r in forward}
assert len(ref)==len(forward)
ff = {r['file'] for r in forward}
fb = {(r['file'],int(r['block'])) for r in forward}
main = defaultdict(dict)
with (here/'id-twoarrays-main-marks.tsv').open() as f:
    for r in csv.DictReader(f,delimiter='\t'):
        if r['track']!='-':
            main[r['file']][int(r['track'])]=np.cumsum(list(map(int,r['sample_deltas'].split(','))))


def series(panel,name,offset):
    if panel=='interior':
        yield from rl.series(root/'twoarrays-interior',name,offset)
    else:
        for i in range(9):
            start = (offset+20*i)*fs
            yield {k:(v[(v>=start)&(v<start+20*fs)]-start)/fs for k,v in main[name].items()
                   if np.any((v>=start)&(v<start+20*fs))}


def queries(a):
    return sorted((round(t*fs),k) for k,v in a.items() for t in v if 12.02<=t<16)


def replay(panel):
    seen = set()
    for name,r in read(panel).items():
        day = name.split('.')[1][:8]
        if panel=='transfer' and day not in seen:
            seen.add(day)
            continue
        offset = int(r['offset'])-51
        loaded = False
        for i,(a,b) in enumerate(zip(series(panel,name,0),series(panel,r['second'],offset),strict=True)):
            prior = lt.seeds(a,b)
            if len(prior)==1:
                k = next(iter(prior))
                for q,v in queries(a):
                    prev = ref.pop((name,i*20*fs+q))
                    assert int(prev['target'])==v and int(prev['seed'])==k and int(prev['block'])==i
            links = lt.seeds(b,a)
            if len(links)!=1:
                continue
            k = next(iter(links))
            lag = round(links[k][1]*fs)
            marks = np.rint(np.concatenate(list(a.values()))*fs).astype(int)
            for q,v in queries(b):
                sample = q+(20*i+offset)*fs
                err = int(min(abs(marks-q-lag)))
                item = dict(panel=panel,day=day,file=name,second=r['second'],block=i,sample705=sample,
                            forward_links=len(prior),same_file=int(name in ff),same_block=int((name,i) in fb),
                            seed=k,target=v,lag=lag,known=int(v==k),timing=int(err<=160),residual=err,
                            winner=None,forward_cut=primary[day],forward=0)
                if err<=160:
                    if not loaded:
                        A,B = waves(panel,r)
                        loaded = True
                    u = band(B,sample)[768:928]
                    score = corr(u-u.mean(),band(A,q+20*i*fs+lag)[608:1088])
                    item.update(winner=score,forward=int(primary[day] is not None and score>=primary[day]))
                yield item


rows = [v for panel in ('transfer','interior') for v in replay(panel)]
assert not ref
for day in sorted(frozen):
    past = [v['winner'] for v in rows if v['day']<day and v['timing']]
    cut = median(past) if past else None
    print(day,'history',frozen[day]['single_n'],primary[day],len(past),cut)
    for v in rows:
        if v['day']==day:
            v.update(reverse_cut=cut,reverse=int(v['timing'] and cut is not None and v['winner']>=cut))
with (here/'id-singlereverse-calls.csv').open('w',newline='') as f:
    w = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
    w.writeheader()
    w.writerows(rows)

print('panel unit method files blocks known outside initial_refused hits errors lost_hits rejected_errors')
for panel in ('transfer','interior'):
    sub = [v for v in rows if v['panel']==panel]
    days = sorted({v['day'] for v in sub})
    for unit in ['all','cold','history','same_file','same_block','other_block']+days+['-'+d for d in days]:
        p = [v for v in sub if unit in ('all',v['day'],'history' if v['forward_cut'] is not None else 'cold',
              'same_block' if v['same_block'] else 'other_block') or (unit=='same_file' and v['same_file'])
              or (unit.startswith('-') and unit[1:]!=v['day'])]
        for method in ('timing','forward','reverse'):
            known = sum(v['known'] for v in p)
            kept = [v for v in p if v[method]]
            dropped = [v for v in p if v['timing'] and not v[method]]
            h,l = [sum(v['known'] for v in z) for z in [kept,dropped]]
            print(panel,unit,method,len({v['file'] for v in p}),len({(v['file'],v['block']) for v in p}),
                  known,len(p)-known,len(p)-len(kept)-len(dropped),h,len(kept)-h,l,len(dropped)-l)
