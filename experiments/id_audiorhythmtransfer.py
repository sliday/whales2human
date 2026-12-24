"""Transfer fixed guard selection to component-disjoint 2005 crops."""
import csv
import hashlib
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent / "s07-join-audit"))
from common import load_dc, load_map, clip_detections, pattern, read_pcm, match_counts
from score import anchored, SCALES, TOL

root = Path(sys.argv[1])
table = root / "S01/DominicaCodas.csv"
files = {i: root / f"S07/{i}.wav" for i in range(1, 363)}
sha = hashlib.sha256
assert sha(table.read_bytes()).hexdigest() == "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
digest = sha(b''.join(sha(p.read_bytes()).digest() for p in files.values()))
assert digest.hexdigest() == "3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3"

assert sha((Path(__file__).parent/'s07-join-audit/clip-rows.csv').read_bytes()).hexdigest()=='32e6191d3bbe28b43680dcec09abe1e69843de86059a2cb1be63a83ea081ba55'
dc = load_dc(table)
proposed = load_map()
with table.open(encoding="utf-8-sig") as f:
    ids = {i: r["IDN"] for i, r in enumerate(csv.DictReader(f), 2)}

by_count = defaultdict(list)
for r in dc.values():
    if r["ok"]:
        by_count[r["n"]].append(r)

fails = Counter()
links = {}
for i, p in files.items():
    fs, dur, ts, _, _ = clip_detections(str(p))
    assert fs == 44100 and len(ts) == 1
    t = np.sort(ts[0])
    ranks = sorted(((anchored([t], pattern(r["ici"])), j)
                    for j, r in dc.items() if r["ok"]
                    and abs(r["dur"] + 1 - dur) * fs <= 1.00001), reverse=True)
    if not ranks:
        fails["no duration"] += 1
        continue
    hits, line = ranks[0]
    row = dc[line]
    if row["n"] < 5:
        fails["short"] += 1
    elif hits / row["n"] < .9:
        fails["weak"] += 1
    elif hits - (ranks[1][0] if len(ranks) > 1 else 0) < 2:
        fails["margin"] += 1
    else:
        pool = [r for r in by_count[row["n"]] if r["date"] != row["date"]]
        decoys = random.Random(1600+i).sample(pool, 40)
        if sum(anchored([t], pattern(r["ici"])) >= .8*r["n"] for r in decoys) > 10:
            fails["decoys"] += 1
        else:
            links[i] = line, t

print("blind links", len(links), fails)
counts = Counter(line for line, _ in links.values())
for i, (line, _) in list(links.items()):
    if counts[line] > 1 or proposed[i] != line:
        fails["duplicate" if counts[line] > 1 else "disagree"] += 1
        del links[i]


here = Path(__file__).resolve().parent
def read(path,digest):
    assert sha(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-audiorhythmtransfer-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


from itertools import combinations
from decimal import Decimal as D, ROUND_CEILING, ROUND_FLOOR
from datetime import datetime
from scipy.signal import butter,sosfiltfilt,find_peaks
sos = butter(4,(3000,20000),btype='bandpass',fs=44100,output='sos')
lags = np.arange(89,221)
bins = np.flatnonzero(np.diff(lags*10000//44100,prepend=-1))


def detect(x):
    y = abs(sosfiltfilt(sos,x))
    candidates = find_peaks(y)[0]
    picks = []
    for t in candidates[np.argsort(-y[candidates],kind='stable')]:
        if all(abs(t-u)>441 for u in picks):
            picks.append(int(t))
            if len(picks)==15:
                break
    return picks


def measure(x,times):
    if len(times)!=5:
        return None
    curves = []
    for t in times:
        if t<88 or t+353>len(x):
            return None
        v = x[t-88:t+353]
        u = v-v.mean()
        ac = np.correlate(u,u,'full')[440:]
        if not ac[0]:
            return None
        curves.append(abs(ac[lags])/ac[0])
    curve = np.mean(curves,axis=0)
    profile = np.maximum.reduceat(curve,bins)
    if not np.linalg.norm(profile):
        return None
    return lags[curve.argmax()],profile/np.linalg.norm(profile),profile



work = root


def study(key,name,digest):
    return read((here if key=='audiorhythmguard' else work)/f'id-{key}-{name}.csv',digest)


old = study('audioblindpulse','trials','5e3bca5a08689d61857700e24e0d3112a007dfe8a3dbaaab0be2f77f99a6e8fc')
queries = {int(r['query']) for r in old}
refs = {int(r[k]) for r in old for k in ('same','rival')}
assert len(queries)==43 and len(refs)==75
original = defaultdict(list)
for r in read(here/'id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69'):
    original[int(r['clip'])].append(int(r['local']))
assert set(original)=={i for i,(line,t) in links.items() if ids[line] not in ('','0')}
marks = {}
for i,(line,t) in links.items():
    pred = pattern(dc[line]['ici'])
    offsets = np.arange(.495,.505125,.00025)
    _,scale,offset = max((int(n),s,o) for s in SCALES
                         for n,o in zip(match_counts(t,pred*s,offsets,TOL),offsets))
    expected = pred*scale+offset
    nearest = [t[np.argmin(abs(t-q))] for q in expected]
    marks[i] = [int(round(a*44100)) for a,q in zip(nearest,expected) if abs(a-q)<=TOL]
    if i in original:
        assert marks[i]==original[i]
raw = dict(enumerate(read(table,'53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'),2))
batches,history = defaultdict(list),{}
for line,r in raw.items():
    n = int(r['nClicks'])
    gaps = tuple(D(r[f'ICI{k}']) for k in range(1,n))
    date = dc[line]['date']
    assert date==datetime.strptime(r['Date'].replace('-', '/'),'%d/%m/%Y').date().isoformat()
    if n>=2:
        batches[date,n].append((line,gaps))
    if n==5 and r['CodaType']=='1+1+3' and min(gaps)>0 and D(r['Duration'])>0:
        history[line] = (D(r['Duration']),*gaps)
bad = set()
pairs = 0
for batch in batches.values():
    for (i,g),(j,h) in combinations(batch,2):
        if all(abs(a-b)<D('.002') for a,b in zip(g,h)):
            bad.update((i,j))
            pairs += 1
assert (len(raw),pairs,len(bad))==(8719,498,861)
day = {i:dc[proposed[i]]['date'] for i in files}
block = {i:i for i in files}
for r in study('pcmshort','all','c57f4055af1861fb04c3308a0aadb5bbc8d380bf89313ad462a2611cc0575940'):
    a,b = int(r['a']),int(r['b'])
    assert day[a]==day[b]
    x,y = block[a],block[b]
    block = {i:x if v==y else v for i,v in block.items()}
used = {block[i] for i in queries}
qdays,rdays = ({day[i] for i in pool} for pool in (queries,refs))
prior,limits = {},{}
for d in sorted(set(day.values())):
    hist = [j for j in history if dc[j]['date']<d]
    prior[d] = [j for j in hist if j not in bad]
    def bounds(pool):
        values = list(zip(*(history[j] for j in pool)))
        return (np.array([int((min(col)*44100).to_integral_value(rounding=ROUND_CEILING)) for col in values]),
                np.array([int((max(col)*44100).to_integral_value(rounding=ROUND_FLOOR)) for col in values]))
    limits[d] = bounds(prior[d])
    print(d,len(hist),len(prior[d]),'changed',any(not np.array_equal(u,v) for u,v in zip(bounds(hist),limits[d])))
flow = []
eligible = []
for d in sorted(set(day.values())):
    g = {i for i in files if day[i]==d}
    item = dict(date=d,query_day=int(d in qdays),reference_day=int(d in rdays),history=len(prior[d]),mono=len(g))
    for k,test in [('rhythm',lambda i:proposed[i] in history),('aligned',lambda i:i in marks),
                   ('spacing',lambda i:len(marks[i])==5 and min(np.diff(marks[i]))>=486),
                   ('screen',lambda i:proposed[i] not in bad),('outside',lambda i:i not in queries),
                   ('disjoint',lambda i:block[i] not in used),('earlier',lambda i:bool(prior[d]))]:
        g = {i for i in g if test(i)}
        item[k] = len(g)
    item.update(named=len(g&set(original)),reference=len(g&refs),components=len({block[i] for i in g}))
    flow.append(item)
    eligible.extend(sorted(g))
write('support',flow)
from statistics import mean

frozen = study('audiorhythmguard','limits','8ab7c34e3c5abab585537976d14d0eafc512133009c32de9a83cfa06db7ca684')
for d in qdays:
    subset = [r for r in frozen if r['day']==d]
    for k,field in enumerate(('first_sample','last_sample')):
        assert list(limits[d][k])==[int(r[field]) for r in subset]
records = []
for i in eligible:
    d = day[i]
    x = read_pcm(str(files[i]))[0][:,0].astype(float)
    picks = detect(x)
    assert len(picks)==15
    options = np.array(list(combinations(sorted(picks),5)),dtype=int)
    rank = {t:j+1 for j,t in enumerate(picks)}
    sums = np.array([sum(rank[t] for t in seq) for seq in options])
    order = np.argsort(sums,kind='stable')
    lo,hi = limits[d]
    timing = np.column_stack((options[:,4]-options[:,0],np.diff(options,axis=1)))
    within = (lo<=timing)&(timing<=hi)
    matched = sum((abs(options-m)<=88).any(axis=1).astype(int) for m in marks[i])
    assert list(options[order[0]])==sorted(picks[:5])
    for method in ('height','duration','intervals'):
        passes = within.all(axis=1) if method=='intervals' else within[:,0] if method=='duration' else np.ones(len(options),bool)
        admitted = order[passes[order]]
        best = admitted[0] if len(admitted) else None
        ts = [] if best is None else list(options[best])
        good = measure(x,ts) is not None
        score = 0 if best is None else int(matched[best])
        assert score==sum(any(abs(m-t)<=88 for t in ts) for m in marks[i])
        if len(admitted):
            assert best==min(admitted,key=lambda j:(sums[j],tuple(options[j])))
        records.append(dict(clip=i,day=d,component=block[i],named=int(i in original),
                            reference=int(i in refs),method=method,feasible=len(admitted),
                            ceiling=max(matched[admitted],default=0),matched=score,
                            complete=int(score==5),usable_marks=score*int(good),refused=int(not good)))
write('clips',records)


def balanced(g,k,v):
    groups = defaultdict(list)
    for r in g:
        groups[r[k]].append(r[v])
    return mean(mean(z) for z in groups.values()) if groups else ''


summary = []
cuts = [('all',lambda r:True),('query_free',lambda r:r['day'] not in qdays),
        ('new_date',lambda r:r['day'] not in qdays|rdays),
        ('reused_date',lambda r:r['day'] in qdays),
        ('after_last',lambda r:r['day']>max(qdays)),
        ('unlabelled',lambda r:not r['named'])]
cuts += [(d,lambda r,d=d:r['day']==d) for d in sorted({r['day'] for r in records})]
for tag,test in cuts:
    for method in ('height','duration','intervals'):
        g = [r for r in records if r['method']==method and test(r)]
        item = dict(panel=tag,method=method,clips=len(g),days=len({r['day'] for r in g}),
                    components=len({r['component'] for r in g}),perfect_available=sum(r['ceiling']==5 for r in g))
        for key in ('ceiling','matched','complete','usable_marks','refused'):
            item[key] = sum(r[key] for r in g)
            for level in ('day','component'):
                item[key+'_'+level] = balanced(g,level,key)
        summary.append(item)
write('summary',summary)

influence = []
for d in sorted(qdays):
    for omitted in sorted(set(day[i] for i in eligible)-qdays-rdays):
        filtered = [j for j in prior[d] if dc[j]['date']!=omitted]
        low,high = bounds(filtered)
        lo,hi = limits[d]
        influence.append(dict(original_day=d,excluded_day=omitted,
            historical_rows_removed=len(prior[d])-len(filtered),
            extrema_changed=int(sum(low!=lo)+sum(high!=hi))))
write('influence',influence)
