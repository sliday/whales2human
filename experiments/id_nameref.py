"""Chronological two-anchor assignment conditional on oracle labels."""
from collections import Counter, defaultdict
from pathlib import Path
from hashlib import sha256
import csv
import sys
import wave
import numpy as np

here = Path(__file__).parent
root,table,seconds = map(Path,sys.argv[1:])


def read(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


meta = {int(r['clip']):r for r in read(here/'id-pooledlag-features.csv',
    '3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')}
refs = read(table,'5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
cases = read(seconds,'5739b8f12f72dc7d010c4b49e501142e8671a5a6f9998008e4efe804f6cb91a4')
freq = Counter(r['window'] for r in refs)
affected = {int(r['clip']) for r in refs if freq[r['window']]>1}
groups = defaultdict(list)
component,offset = {},{}
for r in refs:
    i,c,a,d = map(int,(r['clip'],r['component'],r['local'],r['offset']))
    assert component.setdefault(i,c)==c and offset.setdefault(i,d)==d
    groups[c].append((a+d,i,r['window']))
queries = []
for r in cases:
    if r['clean_past']!='1':
        continue
    c,j = int(r['component']),int(r['second'])
    marks = groups[c]
    assert {meta[i]['day'] for _,i,_ in marks}=={r['day']}
    start = min(offset[i] for _,i,_ in marks)
    clean = defaultdict(list)
    for t,i,w in sorted(marks):
        if (t-start)//44100==j and freq[w]==1 and sum(abs(t-u)<=441 for u,_,_ in marks)==1:
            clean[meta[i]['label']].append((t,i))
    assert len(clean)==2 and min(map(len,clean.values()))>=2
    if any(v[0][1]!=v[1][1] for v in clean.values()):
        print('mixed group',c,j)
        continue
    names = sorted(clean,key=lambda n:clean[n][0][0])
    gallery = {n:[i for i in meta if i not in affected and meta[i]['day']<r['day']
                  and meta[i]['label']==n] for n in names}
    if not all(gallery.values()):
        print('missing references',c,j)
        continue
    queries.append((r,clean,names,gallery))

components = sorted({int(r['component']) for r,*_ in queries})
pairs = sorted({r['names'] for r,*_ in queries})
days = sorted({r['day'] for r,*_ in queries})
print(len(queries),len(components),pairs,days)
print(Counter((r['names'],names[0]) for r,_,names,_ in queries))
assert len(components)>=10 and len(pairs)>=2 and len(days)>=2

audio = {}
digest = sha256()
for i in range(1,363):
    path = root/'S07'/f'{i}.wav'
    digest.update(sha256(path.read_bytes()).digest())
    if i in meta:
        with wave.open(str(path)) as f:
            assert (f.getframerate(),f.getsampwidth(),f.getnchannels())==(44100,2,1)
            audio[i] = np.frombuffer(f.readframes(f.getnframes()),'<i2')
if digest.hexdigest()!='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3':
    raise ValueError('S07 release mismatch')

curves,windows = {},{}
for r in refs:
    i,a = int(r['clip']),int(r['local'])
    cut = audio[i][a-88:a+353]
    assert len(cut)==441 and windows.setdefault(cut.tobytes(),r['window'])==r['window']
    v = cut-cut.mean()
    ac = np.correlate(v,v,'full')[440:]
    assert ac[0]>0
    curves[i,a] = abs(ac[89:221])/ac[0]
assert len(windows)==len(freq)


def peak(seq):
    return int(np.mean(seq,axis=0).argmax())+89


def credit(delta):
    return .5 if delta==0 else float(delta>0)


clip_peak = {i:peak([v for (k,a),v in curves.items() if k==i]) for i in meta}
out = []
for r,clean,names,gallery in queries:
    row = {k:r[k] for k in ['component','second','day','names']}
    row['first'] = names[0]
    for j,n in enumerate(names):
        past = defaultdict(list)
        for i in gallery[n]:
            assert component[i]!=int(r['component'])
            past[component[i]].append(clip_peak[i])
        row[f'blocks{j}'] = len(past)
        row[f'median{j}'] = np.median([np.median(v) for v in past.values()])
        row[f'clip{j}'] = clean[n][0][1]
        row[f'anchors{j}'] = ' '.join(str(t-offset[i]) for t,i in clean[n][:2])
        row[f'query{j}'] = peak([curves[i,t-offset[i]] for t,i in clean[n][:2]])
    for swap in [0,1]:
        row[f'cost{swap}'] = sum(abs(row[f'query{j}']-row[f'median{j^swap}']) for j in [0,1])
    row['lag'] = credit(row['cost1']-row['cost0'])
    row['prior'] = credit(row['blocks0']-row['blocks1'])
    out.append(row)

with (here/'id-nameref-decisions.csv').open('w') as f:
    writer = csv.DictWriter(f,fieldnames=out[0],lineterminator='\n')
    writer.writeheader()
    writer.writerows(out)


def summary(key,sub):
    sizes = Counter(r['component'] for r in sub)
    values = []
    for mode in ['lag','prior']:
        values.extend([sum(r[mode] for r in sub)/len(sub),
                       sum(r[mode]/sizes[r['component']] for r in sub)/len(sizes)])
    print(key,len(sub),len(sizes),sum(r['lag']==.5 for r in sub),*['%.6f'%x for x in values])


print('group seconds components ties lag_seconds lag_components prior_seconds prior_components')
summary('all',out)
for day in days:
    summary(day,[r for r in out if r['day']==day])
    summary('omit_'+day,[r for r in out if r['day']!=day])
for pair in pairs:
    summary(pair.replace(' ','/'),[r for r in out if r['names']==pair])

weights = np.zeros((len(components),2))
balance = np.zeros((len(components),len(pairs)),int)
sizes = Counter(int(r['component']) for r in out)
for r in out:
    c = int(r['component'])
    i = components.index(c)
    weights[i] += (1-2*r['lag'])*np.array([1.,1./sizes[c]])
    balance[i,pairs.index(r['names'])] += 1 if r['first']==r['names'].split()[0] else -1
flips = (np.arange(2**len(components))[:,None]>>np.arange(len(components)))&1
differences = flips@weights
keep = ((flips@balance)==0).all(axis=1)
for key,sel in [('all',np.ones(len(flips),bool)),('conditional',keep)]:
    tail = (differences[sel]>=-1e-10).sum(axis=0)
    print(key,sel.sum(),tail,tail/sel.sum())
