"""Audit competing predictions for a common recorded event."""
from collections import Counter,defaultdict
from hashlib import sha256
from pathlib import Path
import csv
import sys
import numpy as np

here = Path(__file__).parent.resolve()
sys.path.insert(0,str(here))
from id_twoarrays import best_match
root = Path(sys.argv[1])
fs = 16000
tracks = defaultdict(dict)
with (here/'id-twoarrays-main-marks.tsv').open() as f:
    for r in csv.DictReader(f,delimiter='\t'):
        if r['track']!='-':
            tracks[r['file']][int(r['track'])]=np.cumsum(list(map(int,r['sample_deltas'].split(','))))
with (here/'id-twoarrays.csv').open() as f:
    manifest = list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-weakambiguity-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


from itertools import combinations
array = Path(sys.argv[2]) if len(sys.argv)>2 else here
assign = Path(sys.argv[3]) if len(sys.argv)>3 else here


def read(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def key(r):
    return r['stamp'],r['start'],r['a'],r['q']


def gate(arr,t):
    v = arr[np.searchsorted(arr,t-160):np.searchsorted(arr,t+161)]
    return sorted(map(int,v),key=lambda p:(abs(t-p),p))


data = read(array/'id-weakarray-support.csv','13344c1b349d36fd740dc6c5bfcf8006c9e11b5b88dd2ade0ad5d4a438338107')
assert len(set(key(r) for r in data))==len(data)
flags = ['same_a','same_b','gate','cut','shared_sw','shared_peak','nearest_sw','nearest_peak']
pairs = []
targets = []
excluded = set()
for info in manifest:
    name = info['second']
    stamp = info['first'].split('.')[1]
    sub = [r for r in data if r['stamp']==stamp]
    if not sub:
        continue
    sw = np.unique(np.concatenate(list(tracks[name].values())))
    with np.load(root/'quality1622'/(Path(name).stem+'.npz')) as z:
        peak = np.rint(z['times']*fs).astype(int)
    for r in sub:
        t = int(r['p'])
        r['sw'],r['peak'] = gate(sw,t),gate(peak,t)
        assert bool(r['sw'])==(r['stage'] in ('positive','other'))
        assert r['stage']!='ungrouped' or r['peak']
    for a,b in combinations(sub,2):
        delta = abs(int(a['p'])-int(b['p']))
        tests = [a['q']==b['q'],delta==0,delta<=320,delta<480]
        tests.extend(bool(set(a[k])&set(b[k])) for k in ('sw','peak'))
        tests.extend(bool(a[k] and b[k] and a[k][0]==b[k][0]) for k in ('sw','peak'))
        if not any(tests):
            continue
        excluded.update([key(a),key(b)])
        pairs.append(dict(panel=a['panel'],stamp=stamp,first=a['q'],second=b['q'],
                          track1=a['a'],track2=b['a'],different=int(a['a']!=b['a']),
                          stage1=a['stage'],stage2=b['stage'],delta=delta,
                          **dict(zip(flags,map(int,tests)))))
    for r in sub:
        targets.append(dict(**{k:r[k] for k in ('panel','stamp','start','a','q','p','stage','guard')},
                            sw=' '.join(map(str,r['sw'])),peak=' '.join(map(str,r['peak'])),
                            conflict=int(key(r) in excluded)))
write('targets',targets)
for panel in ('transfer','screen'):
    x = [r for r in data if r['panel']==panel]
    y = [r for r in pairs if r['panel']==panel]
    print(panel,len(x),len(y),Counter(r['stage'] for r in x if key(r) in excluded))
    for k in flags:
        print(k,sum(r[k] for r in y),sum(r[k]*r['different'] for r in y))
    for group in ('all','ungrouped','positive'):
        part = [r for r in x if group=='all' or r['stage']==group]
        print(group,len(part),len(set(r['p'] for r in part)))
        for k in ('sw','peak'):
            v = Counter(r[k][0] for r in part if r[k])
            clocks = Counter((r['stamp'],r[k][0]) for r in part if r[k])
            print(k,sum(v.values()),len(clocks),sum(n>1 for n in clocks.values()),len(set((r['stamp'],q) for r in part for q in r[k])))
if not pairs:
    raise SystemExit(0)
write('pairs',pairs)

def summaries(records):
    for (panel,method),rows in records.items():
        partitions = [('total','',rows)]
        for d in sorted({r['day'] for r in rows}):
            partitions.extend([('date',d,[r for r in rows if r['day']==d]),
                               ('omit',d,[r for r in rows if r['day']!=d])])
        for scope,date,sub in partitions:
            for guard in (0,1):
                for keep in ('all','clean'):
                    part = [r for r in sub if int(r['guard'])>=guard and (keep=='all' or key(r) not in excluded)]
                    if not part:
                        continue
                    layers = defaultdict(list)
                    fields = ('held','held_shift','held_delta') if method=='held' else ('actual','control','delta')
                    for r in part:
                        layers[(r['day'],r['stamp'],r['start'])].append([float(r[k]) for k in fields])
                    sizes = []
                    for _ in range(3):
                        temp = defaultdict(list)
                        sizes.append(len(layers))
                        for group,v in layers.items():
                            temp[group[:-1]].append(np.mean(v,axis=0))
                        layers = temp
                    a,b,d = np.mean(layers[()],axis=0)
                    yield dict(panel=panel,method=method,scope=scope,date=date,guard=guard,keep=keep,
                               n=len(part),blocks=sizes[0],files=sizes[1],days=sizes[2],actual=a,
                               control=b,delta=d,pooled=np.mean([float(r[fields[2]]) for r in part]))


records = defaultdict(list)
for r in read(array/'id-weakarray-contrasts.csv','ab0c09a92b4c9b80866d0b1f6ca157c3ae8f2d0fb46b134adb1513a47a496118'):
    if r['group']!='strict':
        records[r['panel'],r['group']].append(r)
for r in read(assign/'id-weakassign-contrasts.csv','6e60fc43ed638b8c424b829135e4134e4ebf66e9dcbea9c9b9fabc9f3fd878d4'):
    if r['stage']=='ungrouped':
        records[r['panel'],'held'].append(r)
write('summary',list(summaries(records)))
