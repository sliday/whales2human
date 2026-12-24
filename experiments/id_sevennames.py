"""Joint seven-mark tests from #2172 decisions and frozen #1519 pulse matching."""
from collections import defaultdict
import csv
from hashlib import sha256
from itertools import permutations
from pathlib import Path
import sys
import wave

import numpy as np


def read(path, digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(f'Unexpected SHA-256 for {path.name}')
    with path.open() as f:
        return list(csv.DictReader(f))


here = Path(__file__).resolve().parent
root = Path(sys.argv[1])
meta = {r['clip']:r for r in read(here/'id-pooledlag-features.csv',
        '3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')}
anchors = read(Path(sys.argv[2]),'5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
support = read(Path(sys.argv[3]),'af0f5a75687033bbe81b794e35ab164e4caa845094f31188aced256eb4e00863')
pred = {r['component']:r for r in read(Path(sys.argv[4]),
        '63906f6fda8dba25186f5ffede66919f9240d930907f525323495d9e66074c51')}
files = [root/'S07'/f'{i}.wav' for i in range(1,363)]
if sha256(b''.join(sha256(p.read_bytes()).digest() for p in files)).hexdigest()!=(
        '3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3'):
    raise ValueError('Unexpected mono recordings')


def pulse(curves):
    return int(np.mean(curves,axis=0).argmax())+89


def gallery(day, mode):
    history = defaultdict(list)
    for r in meta.values():
        if r['day']<day or (mode=='held' and r['day']!=day):
            history[r['label']].append(float(r['x39']))
    return {name:float(np.median(v)) for name,v in history.items()}


def assign(peaks, refs):
    if peaks is None or len(refs)<2:
        return ()
    scores = []
    for a,b in permutations(sorted(refs),2):
        distances = abs(refs[a]-peaks[0]),abs(refs[b]-peaks[1])
        scores.append((sum(distances),max(distances),a,b))
    scores.sort()
    if scores[0][0]==scores[1][0] or scores[0][1]>4.41:
        return ()
    return scores[0][2:]


curves = {}
indexed = defaultdict(list)
for r in anchors:
    indexed[r['clip']].append(r)
for clip,marks in indexed.items():
    with wave.open(str(files[int(clip)-1])) as f:
        assert (f.getframerate(),f.getsampwidth(),f.getnchannels())==(44100,2,1)
        x = np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').astype(float)
    whole = []
    for mark in marks:
        t = int(mark['local'])
        w = x[t-88:t+353]
        assert len(w)==441
        v = w-w.mean()
        c = np.correlate(v,v,'full')[440:]
        curve = abs(c[89:221])/c[0] if c[0] else np.zeros(132)
        curves[clip,t+int(mark['offset'])] = curve
        whole.append(curve)
    assert pulse(whole)==float(meta[clip]['x39'])
assert len(indexed)==231
print('verified catalogue peaks',len(indexed))

records = []
for r in support:
    if int(r['clipped']):
        continue
    comp,d = r['component'],r['day']
    p = pred[comp]
    ids = r['clips'].split()
    times = list(map(int,r['times'].split()))
    names = [meta[i]['label'] for i in ids]
    assert p['day']==d and int(p['rows'])==len(set(ids)) and int(p['names'])==len(set(names))
    positive = len(set(ids))==len(set(names))==2
    oracle = np.array([i==ids[0] for i in ids])
    target = tuple(dict.fromkeys(names))
    wav = np.array([curves[i,t] for i,t in zip(ids,times)])
    masks = p['spectral_masks'].split('|')
    best = np.fromstring(masks[0],dtype=int,sep=' ').astype(bool)
    assert best[0] and len(best)==7
    if len(masks)==1 and positive:
        assert np.array_equal(best,oracle)==bool(float(p['rows_spectrum']))
    for model in ['S04','Remote','oracle']:
        if model=='oracle' and not positive:
            continue
        group = oracle if model=='oracle' else best
        accepted = model=='oracle' or (p[model+'_issue']=='1' and len(masks)==1)
        for rule in ['all','two']:
            cuts = [wav[group],wav[~group]]
            usable = accepted and (rule=='all' or min(map(len,cuts))>=2)
            peaks = tuple(pulse(c if rule=='all' else c[:2]) for c in cuts) if usable else None
            for mode in ['held','forward']:
                refs = gallery(d,mode)
                missing = len(set(names)-set(refs))
                for omit in ([(),(target[0],),(target[1],),tuple(sorted(target))] if positive else [()]):
                    guess = assign(peaks,{a:b for a,b in refs.items() if a not in omit})
                    grouped = positive and accepted and np.array_equal(group,oracle)
                    exact = grouped and guess==target
                    assert not exact or (not missing and not omit)
                    records.append(dict(day=d,component=comp,model=model,rule=rule,mode=mode,
                                        rows=len(set(ids)),truth=' '.join(target),positive=int(positive),
                                        missing=missing,masked=len(omit),omit=' '.join(omit),
                                        grouped=int(grouped),accepted=int(accepted),usable=int(usable),
                                        peaks=' '.join(map(str,peaks or ())),guess=' '.join(guess),
                                        issued=int(bool(guess)),exact=int(exact)))

def summary(rows):
    natural = [r for r in rows if not r['masked']]
    pos = [r for r in natural if r['positive']]
    neg = [r for r in natural if not r['positive']]
    n = lambda group,key: sum(r[key] for r in group)
    out = [len(pos),n(pos,'usable'),n(pos,'grouped'),n(pos,'issued'),n(pos,'exact'),
           len(neg),n(neg,'issued')]
    for m in (1,2):
        test = [r for r in rows if r['masked']==m]
        out.extend([len(test),n(test,'usable'),n(test,'issued')])
    return out


print('positive to_naming exact_group issued exact negative issued_neg masked1 usable1 issued1 masked2 usable2 issued2')
for mode in ('held','forward'):
    for model in ('S04','Remote','oracle'):
        for rule in ('all','two'):
            subset = [r for r in records if (r['mode'],r['model'],r['rule'])==(mode,model,rule)]
            assert summary(subset)[0]==34
            print(mode,model,rule,*summary(subset))
            if mode=='forward':
                for missing in (0,1,2):
                    group = [r for r in subset if r['missing']==missing and r['positive']]
                    assert summary(group)[0]==[17,6,11][missing]
                    print('missing',missing,*summary(group))
            else:
                print('5130',*summary([r for r in subset if '5130' in r['truth'] and r['positive']]))
            if rule=='all':
                for d in sorted(set(r['day'] for r in records)):
                    print('day',d,*summary([r for r in subset if r['day']==d]))
                    print('omit',d,*summary([r for r in subset if r['day']!=d]))
with (here/'id-sevennames-decisions.csv').open('w') as f:
    writer = csv.DictWriter(f, fieldnames=records[0],lineterminator='\n')
    writer.writeheader()
    writer.writerows(records)

# Post hoc attribution of single-mask errors. All accepted positive
# partitions in the full held-day test coincide with the reference.
print('post hoc single masks: held-day substitutions and retained name correct')
for model in ['S04','Remote','oracle']:
    counts = defaultdict(int)
    retained = 0
    for r in records:
        if (r['mode'],r['model'],r['rule'],r['masked'],r['issued'])!=('held',model,'all',1,1):
            continue
        assert r['grouped']
        truth,guess = r['truth'].split(),r['guess'].split()
        i = truth.index(r['omit'])
        counts[truth[i],guess[i]]+=1
        retained += int(truth[1-i]==guess[1-i])
    print(model,sorted(counts.items()),retained)
