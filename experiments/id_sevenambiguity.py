"""Challenge ordered #2173 names with one-mark and one-day deletions."""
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


from functools import lru_cache


@lru_cache(None)
def history(day,mode,omit):
    selected = [r for r in meta.values() if r['label'] not in omit and
                (r['day']<day or (mode=='held' and r['day']!=day))]
    days = sorted(set(r['day'] for r in selected))
    labels = sorted(set(r['label'] for r in selected))
    counts = {name:len(set(r['day'] for r in selected if r['label']==name)) for name in labels}
    refs = {}
    for skip in ['']+days:
        gallery = defaultdict(list)
        for r in selected:
            if r['day']!=skip:
                gallery[r['label']].append(float(r['x39']))
        refs[skip] = {k:float(np.median(v)) for k,v in gallery.items()}
    return refs,counts


def assign(peaks, refs):
    if peaks is None or len(refs)<2:
        return (),None,None
    scores = []
    for a,b in permutations(sorted(refs),2):
        distances = abs(refs[a]-peaks[0]),abs(refs[b]-peaks[1])
        scores.append((sum(distances),max(distances),a,b))
    scores.sort()
    loss = scores[0][0]
    gap = scores[1][0]-loss
    return (scores[0][2:] if gap>0 and scores[0][1]<=4.41 else ()),loss,gap


def peaks(cuts,group):
    if len(set(group))<2:
        return None
    return (pulse(cuts[group]),pulse(cuts[~group]))


def challenge(cuts,group,accepted,refs,counts):
    base = peaks(cuts,group) if accepted else None
    guess,loss,gap = assign(base,refs[''])
    fail_marks,fail_days = [],[]
    if guess:
        for i in range(len(group)):
            trial = peaks(np.delete(cuts,i,axis=0),np.delete(group,i))
            if assign(trial,refs[''])[0]!=guess:
                fail_marks.append(str(i+1))
        for d in refs:
            if d and assign(base,refs[d])[0]!=guess:
                fail_days.append(d)
    supported = bool(guess) and min(counts[n] for n in guess)>=2 and 2<=sum(group)<=5
    stable = bool(guess) and not fail_marks and not fail_days
    assert not stable or supported
    return dict(peaks=' '.join(map(str,base or ())),guess=' '.join(guess),issued=int(bool(guess)),
                loss=loss,gap=gap,failed_marks=' '.join(fail_marks),failed_days=' '.join(fail_days),
                support=int(supported),marks=int(bool(guess) and not fail_marks),
                days=int(bool(guess) and not fail_days),stable=int(stable))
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

previous = read(Path(sys.argv[5]),'a49ec0eb80ab86c9981ebdd202ddfe4b495a6459d56ed0583a0c0d82ac98fd63')
records = []
observed = {}
for r in support:
    if int(r['clipped']):
        continue
    comp,d = r['component'],r['day']
    p = pred[comp]
    ids = r['clips'].split()
    times = list(map(int,r['times'].split()))
    target = tuple(dict.fromkeys(meta[i]['label'] for i in ids))
    positive = len(set(ids))==len(target)==2
    oracle = np.array([i==ids[0] for i in ids])
    wav = np.array([curves[i,t] for i,t in zip(ids,times)])
    masks = p['spectral_masks'].split('|')
    best = np.fromstring(masks[0],dtype=int,sep=' ').astype(bool)
    assert best[0] and len(best)==7
    for model in ['S04','Remote','oracle']:
        if model=='oracle' and not positive:
            continue
        group = oracle if model=='oracle' else best
        accepted = model=='oracle' or (p[model+'_issue']=='1' and len(masks)==1)
        for mode in ['held','forward']:
            enrolled = history(d,mode,())[0]['']
            missing = len(set(target)-set(enrolled))
            masks_to_test = {()} | {(a,) for a in enrolled}
            if positive:
                masks_to_test.update([(target[0],),(target[1],),tuple(sorted(target))])
            for omit in sorted(masks_to_test):
                base = not omit or positive and all(a in target for a in omit)
                extended = len(omit)==1 and omit[0] in enrolled
                result = challenge(wav,group,accepted,*history(d,mode,omit))
                exact = positive and np.array_equal(group,oracle) and result['guess']==' '.join(target)
                hidden = positive and bool(set(target)&set(omit))
                assert not exact or not hidden
                item = dict(day=d,component=comp,model=model,mode=mode,positive=int(positive),
                            truth=' '.join(target),missing=missing,masked=len(omit),omit=' '.join(omit),
                            accepted=int(accepted),base=int(base),extended=int(extended),hidden=int(hidden),
                            exact=int(exact),**result)
                records.append(item)
                if base:
                    observed[comp,model,mode,item['omit']] = item
for r in previous:
    if r['rule']=='all':
        match = observed.pop((r['component'],r['model'],r['mode'],r['omit']))
        for key in ('positive','truth','missing','masked','accepted','exact','peaks','guess','issued'):
            assert str(match[key])==r[key],(key,r,match)
assert not observed
print('verified all-mark trials',sum(r['rule']=='all' for r in previous))


def match(rows,key):
    n = sum(r['stable'] for r in rows)
    issued = [r for r in rows if r['issued']]
    values = np.array([r[key] if key=='gap' else -r[key] for r in issued])
    border = np.sort(values)[-n] if n else np.inf
    top,tied = values>border,values==border
    weights = top+(tied*(n-top.sum())/max(1,tied.sum()))
    assert np.isclose(weights.sum(),n)
    for r in rows:
        r['matched_'+key] = 0.
    for r,w in zip(issued,weights):
        r['matched_'+key] = float(w)


def outcome(rows,key):
    n = sum(r[key] for r in rows)
    hits = sum(r[key]*r['exact'] for r in rows)
    hidden = sum(r[key]*r['hidden'] for r in rows)
    return tuple(round(float(v),5) for v in (n,hits,hidden,n-hits-hidden))


def compare(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r['day'],r['omit']].append(r)
    count = 0
    for group in groups.values():
        count += 0<sum(r['stable'] for r in group)<sum(r['issued'] for r in group)
        for key in ('gap','loss'):
            match(group,key)
    print('extended strata informative',len(groups),count,'trials hidden',len(rows),sum(r['hidden'] for r in rows))
    for day in ['']+sorted(set(r['day'] for r in rows)):
        subset = [r for r in rows if r['day']!=day]
        print('drop',day or 'none',*[outcome(subset,k) for k in ('stable','matched_gap','matched_loss')])
    batch = [r.copy() for r in rows]
    for key in ('gap','loss'):
        match(batch,key)
    print('global',*[outcome(batch,k) for k in ('stable','matched_gap','matched_loss')])


print('baseline tuples: issued hits negative_issues one_hidden two_hidden')
print('extended tuples: issued hits hidden_issues other_wrong (stable, margin, min loss)')
for mode in ('held','forward'):
    for model in ('S04','Remote','oracle'):
        subset = [r for r in records if r['model']==model and r['mode']==mode]
        print(mode,model)
        for label in ('all','supported'):
            if mode=='held' and label=='supported':
                continue
            rows = [r for r in subset if r['base'] and
                    (label=='all' or (r['missing']==0 and r['positive']))]
            natural,one,two = [[r for r in rows if r['masked']==m] for m in (0,1,2)]
            print(label,'pos reached neg one reached two reached',
                  sum(r['positive'] for r in natural),sum(r['positive']*r['accepted'] for r in natural),
                  sum(not r['positive'] for r in natural),len(one),sum(r['accepted'] for r in one),
                  len(two),sum(r['accepted'] for r in two))
            for k in ('issued','support','marks','days','stable'):
                print(k,*(sum(r[k] for r in group) for group in
                          (natural,[r for r in natural if r['exact']],
                           [r for r in natural if not r['positive']],one,two)))
        compare([r for r in subset if r['extended']])
with (here/'id-sevenambiguity-decisions.csv').open('w') as f:
    writer = csv.DictWriter(f, fieldnames=[*records[0],'matched_gap','matched_loss'],lineterminator='\n')
    writer.writeheader()
    writer.writerows(records)
