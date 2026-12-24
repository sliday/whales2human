"""One query and two same-day historical alternatives across matched timings."""
import csv
from collections import defaultdict
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from statistics import mean
import sys
import numpy as np

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])
sys.path.insert(0,str(here/'s07-join-audit'))
from common import read_pcm


def read(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-audiolink-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


meta = read(root/'id-audioindependence-components.csv',
            '9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c')
features = read(here/'id-pooledlag-features.csv','3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')
dc = dict(enumerate(read(root/'S01/DominicaCodas.csv',
            '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'),2))
marks = defaultdict(list)
for r in read(root/'id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69'):
    marks[int(r['clip'])].append(int(r['local']))
paths = {i:root/f'S07/{i}.wav' for i in range(1,363)}
assert sha256(b''.join(sha256(p.read_bytes()).digest() for p in paths.values())).hexdigest()=='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3'
day,label,component,mixed,kind,n,dur,shape = ({} for _ in range(8))
for r,v in zip(meta,features,strict=True):
    i = int(r['clip'])
    s = dc[int(r['line'])]
    assert r['clip']==v['clip'] and r['label']==v['label']==s['IDN']
    day[i],label[i],component[i],mixed[i] = r['day'],r['label'],r['component'],int(r['mixed'])
    kind[i],n[i],dur[i] = s['CodaType'],int(s['nClicks']),Decimal(s['Duration'])
    gaps = np.array([float(s[f'ICI{j}']) for j in range(1,n[i])])
    assert min(gaps)>0 and dur[i]>0
    shape[i] = gaps/gaps.sum()
blocks = {i:i for i in day}
for r in read(root/'id-pcmfolds-edges.csv','2a9a0c14138c52f5b766816dad8da01102d04c45bfc88bea74ec0f5bfbd84aae'):
    a,b = (blocks[int(r[k])] for k in ('a','b'))
    blocks = {k:a if v==b else v for k,v in blocks.items()}
assert all((blocks[i]==blocks[j])==(component[i]==component[j]) for i in day for j in day)


def ratio(t):
    lengths = [dur[i] for i in t]
    return max(lengths)/min(lengths)


good = {i for i in day if len(marks[i])>=4 and min(np.diff(marks[i]))>=486}
triples = [(q,a,b) for q in day for a in day if day[a]<day[q] and label[a]==label[q]
           for b in day if day[b]==day[a] and label[b]!=label[q]]
support = []
for step,test in [('all',lambda t:True),('spacing',lambda t:all(i in good for i in t)),
                  ('component',lambda t:len({component[i] for i in t})==3),
                  ('category',lambda t:len({kind[i] for i in t})==1 and kind[t[0]].lower() not in ('','0','na','unknown')),
                  ('count',lambda t:len({n[i] for i in t})==1),
                  ('detected',lambda t:len({len(marks[i]) for i in t})==1),
                  ('duration',lambda t:ratio(t)<=Decimal('1.10'))]:
    triples = [t for t in triples if test(t)]
    support.append(dict(step=step,trials=len(triples),queries=len({q for q,a,b in triples}),
                        days=len({day[q] for q,a,b in triples}),names=len({label[q] for q,a,b in triples})))
write('support',support)
print(support)
used,greedy = set(),set()
for t in sorted(triples,key=lambda t:(ratio(t),t)):
    comps = {component[i] for i in t}
    if not used.intersection(comps):
        greedy.add(t)
        used.update(comps)

lags = np.arange(89,221)
bins = np.flatnonzero(np.diff(lags*10000//44100,prepend=-1))
profile,level = {},{}
for i in {i for t in triples for i in t}:
    x = read_pcm(str(paths[i]))[0][:,0].astype(float)
    curves,db = [],[]
    for m in marks[i]:
        v = x[m-88:m+353]
        assert len(v)==441
        c = np.correlate(v-v.mean(),v-v.mean(),'full')[440:]
        assert c[0]>0
        curves.append(abs(c[lags])/c[0])
        db.append(10*np.log10(c[0]/441))
    p = np.maximum.reduceat(np.mean(curves,axis=0),bins)
    v = next(r for r in features if int(r['clip'])==i)
    np.testing.assert_allclose(p,[float(v[f'x{k}']) for k in range(9,39)],atol=1e-12,rtol=0)
    profile[i],level[i] = p/np.linalg.norm(p),mean(db)


def credit(delta):
    return .5 if abs(delta)<=1e-12 else int(delta>0)


rows = []
for t in triples:
    q,a,b = t
    rows.append(dict(query=q,same=a,rival=b,day=day[q],earlier=day[a],name=label[q],other=label[b],
                     kind=kind[q],ratio=ratio(t),mixed=int(any(mixed[i] for i in t)),greedy=int(t in greedy),
                     profile=credit(profile[q]@(profile[a]-profile[b])),
                     level=credit(abs(level[q]-level[b])-abs(level[q]-level[a])),
                     shape=credit(np.linalg.norm(shape[q]-shape[b])-np.linalg.norm(shape[q]-shape[a])),
                     duration=credit(float(abs(dur[q]-dur[b])-abs(dur[q]-dur[a])))))
write('triples',rows)


def avg(g,k,keys=(('day',),('name',),('query',),('earlier','other'))):
    if not keys:
        return mean(r[k] for r in g)
    groups = defaultdict(list)
    for r in g:
        groups[tuple(r[v] for v in keys[0])].append(r)
    return mean(avg(sub,k,keys[1:]) for sub in groups.values())


# Post-score screen. The mask is committed and independently checked by id_audioscreen.py.
keep = {int(r['clip']) for r in read(here/'id-audioscreen-clips.csv',
        'ceda78799c10096e0b46d2cd72505e86df4b8a5ae3fc52bf4485824325e4a427') if int(r['keep'])}
out = []
for panel,test in [('screen',lambda r:{r['query'],r['same'],r['rival']}<=keep),
                   ('all',lambda r:True),('no_noise',lambda r:'NOISE' not in r['kind']),
                   ('unmixed',lambda r:not r['mixed']),('greedy',lambda r:r['greedy'])]:
    group = [r for r in rows if test(r)]
    cuts = [('all','')]+[('day',d) for d in sorted(set(day.values()))]
    cuts += [('drop_day',d) for d in sorted(set(day.values()))]+[('drop_name',v) for v in sorted(set(label.values()))]
    for cut,key in cuts:
        sub = [r for r in group if cut=='all' or (cut=='day' and key==r['day'])
               or (cut=='drop_day' and key not in (r['day'],r['earlier']))
               or (cut=='drop_name' and key not in (r['name'],r['other']))]
        clips = {r[v] for r in sub for v in ('query','same','rival')}
        result = dict(panel=panel,cut=cut,value=key,trials=len(sub),clips=len(clips),
                      components=len({component[i] for i in clips}),queries=len({r['query'] for r in sub}),
                      days=len({r['day'] for r in sub}),names=len({r['name'] for r in sub}))
        for k in ('profile','level','shape','duration'):
            result[k] = avg(sub,k) if sub else ''
            result[k+'_total'] = sum(r[k] for r in sub)
        out.append(result)
assert (out[0]['trials'],out[0]['queries'],out[0]['days'])==(2656,43,5)
write('summary',out)
