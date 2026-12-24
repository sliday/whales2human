"""Exact within-pool adjacency expectations on frozen whole-component peaks."""
from collections import Counter,defaultdict
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
from math import comb
from pathlib import Path
import csv
import sys

here = Path(__file__).parent
anchor,folder = map(Path,sys.argv[1:])


def read(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def write(name,rows):
    with (here/f'id-interleavepool-{name}.csv').open('w') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def codes(seq):
    a,b,c,d = seq
    if not all(seq) or a==b:
        return 0
    return 1 if a==c and b==d else 2 if a==d and b==c else 0


@lru_cache(None)
def expected(counts,groups,mask):
    # Positive symbols are clip indices, zero covers all unmatched
    # or unpaired rows. Temporally eligible windows have a set bit.
    @lru_cache(None)
    def visit(left,tail):
        if not sum(left):
            return (1,1,1,1,0)
        total = [0]*5
        for i,n in enumerate(left):
            if not n:
                continue
            rem = list(left)
            rem[i] -= 1
            q = tail+(i,)
            win = codes(q) if len(q)==4 and mask&(1<<(10-sum(left))) else 0
            if win and groups[q[0]]==groups[q[1]]:
                win = 0
            ways,a,b,u,w = visit(tuple(rem),q[-3:])
            total[0] += ways
            total[1] += 0 if win==1 else a
            total[2] += 0 if win==2 else b
            total[3] += 0 if win else u
            total[4] += w+ways*bool(win)
        return tuple(total)
    ways,a,b,u,w = visit(counts,())
    # Counts ordered by catalogue label. All cross-row pairs in the
    # first two groups count, while two clips of one label must not.
    expected_windows = Fraction(sum(comb(x,2)*comb(y,2) for (x,g),(y,h) in combinations(zip(counts[1:],groups[1:]),2) if g!=h)*2*mask.bit_count(),
                                3*comb(13,4))
    assert Fraction(w,ways)==expected_windows
    return [Fraction(ways-z,ways) for z in (a,b,u)]+[expected_windows]


peaks = read(folder/'id-nameoverlap-peaks.csv','479b80fc8bba3e6f75ccd25ecaa9e967e491e21bcd3c2a7fb234cd68dd182afa')
prior = {r['component']:r for r in read(folder/'id-nameoverlap-decisions.csv',
         'f8adf1ba276d363210b6fda00753d6b45a618d1c565d9d5cceab5e716210aebc') if r['source']=='pool' and r['mode']=='row'}
windows = []
for r in peaks:
    p = sorted(map(int,r['picks'].split()))
    assert len(set(p))==13 and min(b-a for a,b in zip(p,p[1:]))>441
    for j in range(10):
        w = p[j:j+4]
        windows.append(dict(component=r['component'],start=j,peaks=' '.join(map(str,w)),short=int(w[-1]-w[0]<=26460)))
write('proposals',windows)

labels = {r['clip']:r['label'] for r in read(here/'id-pooledlag-features.csv',
          '3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')}
anchors = read(anchor,'5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
freq = Counter(r['window'] for r in anchors)
raw = defaultdict(list)
for r in anchors:
    raw[r['component']].append((int(r['offset'])+int(r['local']),r['clip'],r['window']))


def summarize():
    for row in peaks:
        c = row['component']
        old = prior[c]
        marks = raw[c]
        clean = [(t,i) for t,i,w in marks if freq[w]==1 and sum(abs(t-u)<=441 for u,_,_ in marks)==1]
        rows = {i for t,i,w in marks}
        names = {labels[i] for i in rows}
        seq = []
        for p in sorted(map(int,row['picks'].split())):
            hits = [i for t,i in clean if abs(t-p-int(row['origin']))<=88]
            assert len(hits)<=1
            seq.append(hits[0] if hits else '')
        assert sum(map(bool,seq))==int(old['marks'])
        sub = [w for w in windows if w['component']==c]
        def kind(q):
            code = codes(q)
            if code and len(names)==2 and labels[q[0]]!=labels[q[1]]:
                return code
            return 0
        all_codes = set(map(kind,combinations(seq,4)))
        assert (1 in all_codes)==bool(int(old['alternating']))
        assert (2 in all_codes)==bool(int(old['nested']))
        for w in sub:
            q = seq[w['start']:w['start']+4]
            w.update(clips=' '.join(i or '-' for i in q),status=(
                'alternating' if kind(q)==1 else 'nested' if kind(q)==2 else
                'incomplete' if not all(q) else 'single_row' if len(set(q))==1 else
                'same_name' if codes(q) and labels[q[0]]==labels[q[1]] else 'other'))
        for mode in ('all','short'):
            chosen = [w for w in sub if mode=='all' or w['short']]
            counts = Counter(w['status'] for w in chosen)
            mask = sum(1<<w['start'] for w in chosen)
            reps = sorted(i for i in rows if seq.count(i)>=2)
            null = [Fraction(0)]*4
            if len(names)==2 and len({labels[i] for i in reps})==2:
                groups = ('',)+tuple(sorted(names).index(labels[i]) for i in reps)
                n = tuple(seq.count(i) for i in reps)
                null = expected((13-sum(n),)+n,groups,mask)
            a,b = counts['alternating'],counts['nested']
            yield dict(component=c,day=old['day'],names=old['names'],rows=len(rows),labels=len(names),mode=mode,
                       past=int(old['past']),pool=int(old['balanced']),ceiling=int(old['overlap']),
                       slots=len(chosen),positive=a+b,alternating=int(a>0),nested=int(b>0),either=int(a+b>0),
                       **{k:counts[k] for k in ('incomplete','single_row','same_name','other')},
                       **dict(zip(('null_alt','null_nested','null_either','null_windows'),null)))


def totals(rows):
    for mode in ('all','short'):
        data = [r for r in rows if r['mode']==mode]
        for past in [0,1]:
            sub = [r for r in data if r['past']>=past]
            scopes = [('total','',sub),('one_row','',[r for r in sub if r['rows']==1]),
                      ('multiple_one_label','',[r for r in sub if r['rows']>1 and r['labels']==1])]
            for field in ('day','names'):
                for v in sorted({r[field] for r in sub}):
                    scopes.append((field,v,[r for r in sub if r[field]==v]))
                    if field=='day':
                        scopes.append(('omit',v,[r for r in sub if r[field]!=v]))
            for scope,v,part in scopes:
                yield dict(mode=mode,past=past,scope=scope,value=v,n=len(part),
                           **{k:sum(r[k] for r in part) for k in list(rows[0])[7:]})


data = list(summarize())
write('windows',windows)
write('components',data)
write('summary',list(totals(data)))
