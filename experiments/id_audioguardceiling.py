"""Exact catalogue conflict bounds under four waveform input definitions."""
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
    with (here/f'id-audioguardceiling-{key}.csv').open('w',newline='') as f:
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





def study(key,name,digest):
    return read((Path(sys.argv[1]) if key in ('audioscreen','audiolink','audiorhythmguard','audiorhythmtransfer','pcmshort','audioindependence') else here)/f'id-{key}-{name}.csv',digest)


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
support = study('audiorhythmtransfer','support','4f46aa3926c1c636f28d1facf54dd088b6cbcd4ee57d6c96e7eed76162dacfcb')
eligible = sorted(i for i in marks if proposed[i] in history and proposed[i] not in bad and
                  len(marks[i])==5 and min(np.diff(marks[i]))>=486)
assert len(eligible)==125
for row in support:
    assert sum(day[i]==row['date'] for i in eligible)==int(row['screen'])

labels = {i:ids[proposed[i]] for i in eligible}
methods = ('height','guard','joint','marked')
values,reasons = {},{}
for i in eligible:
    d = day[i]
    earlier = [history[j] for j in history if j not in bad and dc[j]['date']<d]
    x = read_pcm(str(files[i]))[0][:,0]
    assert x.dtype==np.int16
    picks = detect(x.astype(float))
    assert len(picks)==15
    choices = dict(height=sorted(picks[:5]),marked=marks[i],guard=())
    if earlier:
        bounds = [(int((min(v)*44100).to_integral_value(rounding=ROUND_CEILING)),
                   int((max(v)*44100).to_integral_value(rounding=ROUND_FLOOR))) for v in zip(*earlier)]
        opt = [(sum(picks.index(t)+1 for t in s),s) for s in combinations(sorted(picks),5)
               if all(l<=v<=h for (l,h),v in zip(bounds,[s[-1]-s[0],*np.diff(s)]))]
        if opt:
            choices['guard'] = min(opt)[1]
    for k,s in choices.items():
        if not s:
            reasons[i,k] = 'infeasible' if earlier else 'no_history'
        elif measure(x.astype(float),s) is None:
            reasons[i,k] = 'invalid'
        else:
            values[i,k] = (tuple(x[t-88:t+353].tobytes() for t in s),)
    if (i,'height') in values and (i,'guard') in values:
        values[i,'joint'] = values[i,'height']+values[i,'guard']
    else:
        reasons[i,'joint'] = reasons.get((i,'guard'),reasons.get((i,'height')))

summary,duplicates = [],[]
common = {i for i in eligible if all((i,m) in values for m in methods)}
for k in methods:
    present = {i for i in eligible if (i,k) in values}
    for mode in ('ordered','multiset'):
        keys = {i:tuple(tuple(sorted(s)) if mode=='multiset' else s for s in values[i,k]) for i in present}
        for i,j in combinations(sorted(present),2):
            match = all(Counter(a)==Counter(b) if mode=='multiset' else b''.join(a)==b''.join(b)
                        for a,b in zip(values[i,k],values[j,k]))
            assert match==(keys[i]==keys[j])
        for batch,ids_ in [('all',set(eligible)),('common',common)]:
            for d in ['all',*sorted(set(day.values()))]:
                base = {i for i in ids_ if d=='all' or d==day[i]}
                usable = base&present
                labelled = {i for i in usable if labels[i] not in ('','0')}
                full = defaultdict(list)
                for i in sorted(usable):
                    full[keys[i]].append(i)
                groups = defaultdict(list)
                for i in sorted(labelled):
                    groups[keys[i]].append(i)
                rec = dict(method=k,mode=mode,batch=batch,day=d,clips=len(base),available=len(usable),
                           unknown=len(usable-labelled),
                           all_classes=len(full),unknown_repeated=sum(len(g)>1 and bool(set(g)-labelled) for g in full.values()),
                           all_cross_date=sum(len({day[i] for i in g})>1 for g in full.values()),
                           unknown_label_overlap=sum(len(full[keys[i]])>len(groups.get(keys[i],[])) for i in labelled),
                           scored=len(labelled),classes=len(groups),
                           repeated=0,cross_date=0,ambiguous=0,errors=0,cost=0,repeated_cost=0)
                for cause in ('invalid','no_history','infeasible'):
                    rec[cause] = sum(reasons[i,k]==cause for i in base-usable)
                assert sum(rec[c] for c in ('invalid','no_history','infeasible'))==len(base-usable)
                for g in groups.values():
                    if len(g)==1:
                        continue
                    counts = Counter(labels[i] for i in g)
                    dates = sorted({day[i] for i in g})
                    err = len(g)-max(counts.values())
                    assert err==min(sum(labels[i]!=l for i in g) for l in counts)
                    rec['errors'] += err
                    rec['ambiguous'] += int(err>0)
                    rec['cost'] += len(g) if err else 0
                    rec['repeated'] += 1
                    rec['repeated_cost'] += len(g)
                    rec['cross_date'] += int(len(dates)>1)
                    if d=='all':
                        duplicates.append(dict(method=k,mode=mode,batch=batch,dates=' '.join(dates),
                                               clips=' '.join(map(str,g)),size=len(g),labels=len(counts),errors=err))
                rec['max_correct'] = len(labelled)-rec['errors']
                rec['ceiling'] = rec['max_correct']/len(labelled) if labelled else ''
                rec['zero_error_capacity'] = len(labelled)-rec['cost']
                summary.append(rec)
write('summary',summary)
write('classes',duplicates)
