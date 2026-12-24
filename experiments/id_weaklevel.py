"""Fixed peak-count and level control on earlier waveform alignments."""
import csv
from collections import defaultdict, Counter
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np

here = Path(__file__).parent
root = Path(sys.argv[1])
folder = Path(sys.argv[2]) if len(sys.argv)>2 else here


def read(key,digest):
    path = folder/f'id-weakassign-{key}.csv'
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-weaklevel-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def support():
    cases = read('support','88e07287291653861ca1f677d69fd5f9975ce8db584826583ef6b8f1ab56044e')
    with (here/'id-twoarrays.csv').open() as f:
        manifest = list(csv.DictReader(f))
    for info in manifest:
        stamp = info['first'].split('.')[1]
        with np.load(root/'quality1622'/(Path(info['second']).stem+'.npz')) as z:
            p = np.rint(z['times']*16000).astype(int)
            level = z['x'][:,0]
        assert min(np.diff(p))>=192
        for r in cases:
            if r['stamp']!=stamp or r['stage']!='ungrouped' or not r['controls'] or int(r['count'])<4:
                continue
            def peaks(s):
                x = level[abs(p-int(r['p'])-16*s)<=160]
                assert len(x) in (1,2)
                return len(x),float(x.max())
            n,h = peaks(0)
            controls = list(map(int,r['controls'].split()))
            values = [peaks(t) for t in controls]
            same = [t for t,(m,v) in zip(controls,values) if n==m]
            match = [t for t,(m,v) in zip(controls,values) if n==m and abs(h-v)<=3]
            yield dict(panel=r['panel'],day=r['day'],stamp=stamp,start=r['start'],guard=r['guard'],
                       q=r['q'],count=n,level=h,controls=r['controls'],counts=' '.join(str(m) for m,v in values),
                       levels=' '.join(str(v) for m,v in values),equal=len(same),matched=' '.join(map(str,match)))


inventory = list(support())
write('support',inventory)
for panel in ('transfer','screen'):
    for guard in (0,1):
        pool = [r for r in inventory if r['panel']==panel and int(r['guard'])>=guard]
        print(panel,guard,len(pool),sum(r['equal']>0 for r in pool),
              sum(len(r['controls'].split()) for r in pool),sum(r['equal'] for r in pool),
              sum(len(r['matched'].split()) for r in pool),Counter(r['day'] for r in pool if r['matched']))
ready = [r for r in inventory if r['matched']]
primary = [r for r in ready if r['panel']=='transfer']
if len(primary)<15 or len({r['day'] for r in primary})<3:
    raise SystemExit('insufficient matched comparisons')

trace = {}
for r in read('trace','abbe487015f2187ff5fc88c8a8ca23da1809b2d413017364deee2efcb22d20aa'):
    k = (r['stamp'],r['q'],r['shift'])
    v = np.array([np.mean([float(r['ch'+c]) for c in '134']),float(r['ch2']),float(r['near'])])
    if k in trace:
        assert np.array_equal(trace[k],v)
    trace[k] = v


def score():
    for r in ready:
        def lookup(shift):
            return trace[r['stamp'],r['q'],shift]
        target = lookup('0')
        out = dict(r)
        for k in ('controls','matched'):
            avg = np.mean([lookup(t) for t in r[k].split()],axis=0)
            for name,a,b in zip(('held','ch2','near'),target,avg):
                out[name] = a
                out[k+'_'+name] = b
                out[k+'_'+name+'_delta'] = a-b
        yield out


def summary(data):
    fields = list(data[0])[len(ready[0]):]
    for panel in ('transfer','screen'):
        sample = [r for r in data if r['panel']==panel]
        subsets = [('total','',sample)]
        for d in sorted(set(r['day'] for r in sample)):
            subsets.extend([('date',d,[r for r in sample if r['day']==d]),
                            ('omit',d,[r for r in sample if r['day']!=d])])
        for scope,key,part in subsets:
            for guard in (0,1):
                x = [r for r in part if int(r['guard'])>=guard]
                if not x:
                    continue
                layers = defaultdict(list)
                for r in x:
                    layers[(r['day'],r['stamp'],r['start'])].append([r[k] for k in fields])
                sizes = []
                for _ in range(3):
                    nxt = defaultdict(list)
                    sizes.append(len(layers))
                    for group,values in layers.items():
                        nxt[group[:-1]].append(np.mean(values,axis=0))
                    layers = nxt
                out = dict(zip(fields,np.mean(layers[()],axis=0)))
                out.update({'pooled_'+k:np.mean([r[k] for r in x]) for k in fields})
                yield dict(panel=panel,scope=scope,key=key,guard=guard,n=len(x),
                           blocks=sizes[0],files=sizes[1],days=sizes[2],**out)


data = list(score())
write('contrasts',data)
write('summary',list(summary(data)))
