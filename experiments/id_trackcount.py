"""One or two worksheet rows on seven consecutive isolated marks."""
from collections import Counter
import csv
from hashlib import file_digest,sha256
from itertools import product
from pathlib import Path
import re
import sys

import numpy as np
import soundfile as sf
import xlrd


here = Path(__file__).resolve().parent
root = Path(sys.argv[1])
# Exact name dates only, from remote-shortage-checks.md (T-1056).
march = {70:1,86:2,104:3,109:4,116:4,157:7,184:10,192:10,205:13,221:13,225:13,232:15}


def group(name):
    if name.startswith("sw"):
        return "2018-05-20" if name.startswith("sw140") else "2018-05-23"
    if name=="CETI22-027":
        return "2022-07-09"
    if name[-1].isdigit() and int(name[-3:]) in march:
        return f"2023-03-{march[int(name[-3:])]:02}"
    return re.sub("[a-z]$","",name)


def inputs(panel):
    files = {}
    for manifest in ["paired-opening","inputs","may-audio"]:
        for line in (here/f"{manifest}.sha256").read_text().splitlines():
            digest,rel = line.split()
            if rel.startswith(panel+"/"):
                p = root/rel
                with p.open("rb") as f:
                    assert file_digest(f,"sha256").hexdigest()==digest
                files.setdefault(p.stem,{})[p.suffix.lower()] = p
    assert len(files)==(33 if panel=="Remote" else 27)
    return files



def examples(panel):
    remote = panel=="Remote"
    seen_audio,seen_cuts = set(),set()
    counts = Counter()
    for name,pair in sorted(inputs(panel).items()):
        path = pair[".wav" if remote else ".flac"]
        assert sf.info(path).subtype=="PCM_16"
        audio,fs = sf.read(path,always_2d=True,dtype="int16")
        assert fs==(96000 if remote else 60000)
        ms = fs//1000
        x = np.ascontiguousarray(audio[:,0])
        digest = sha256(x).digest()
        if digest in seen_audio:
            counts["duplicate_audio"]+=1
            continue
        seen_audio.add(digest)
        sheet = xlrd.open_workbook(str(pair[".xls"])).sheet_by_index(0)
        rows = {}
        for i in range(0 if remote else 1,sheet.nrows):
            values = sheet.row_values(i)[0 if remote else 4:]
            row = tuple(round(v*fs) for v in values if isinstance(v,(int,float)))
            if row:
                counts["row_copies"] += int(row in rows)
                rows.setdefault(row,i+1)
        all_marks = sorted((t,i) for row,i in rows.items() for t in row)
        marks = [(v,i) for k,(v,i) in enumerate(all_marks)
                 if (k==0 or v-all_marks[k-1][0]>10*ms)
                 and (k==len(all_marks)-1 or all_marks[k+1][0]-v>10*ms)]
        for size in (8,7):
            used = set()
            for j in range(len(marks)-size+1):
                window = marks[j:j+size]
                t,labels = map(np.array,zip(*window))
                span = t[-1]-t[0]
                if span>2*fs:
                    continue
                groups = set(labels)
                k = len(groups)
                counts[f"slide {size} {k}"]+=1
                if used.intersection(groups):
                    continue
                used.update(groups)
                counts[f"distinct {size} {k}"]+=1
                if size==8:
                    continue
                if t.min()<32*ms or t.max()+8*ms>len(x):
                    counts["edge"]+=1
                    continue
                idx = t[:,None]+np.arange(-2*ms,8*ms)
                clips = x[idx]
                hashes = {sha256(c.copy()).digest() for c in clips}
                if len(hashes)!=size or seen_cuts.intersection(hashes):
                    counts["cut_repeat"]+=1
                    continue
                seen_cuts.update(hashes)
                clipped = int(abs(clips.astype(float)).max()>=.999*32768)
                counts["clipped"]+=clipped
                yield dict(panel=panel,stem=name,block=group(name),start=j,span_samples=int(span),
                           tracks=k,minor=min(Counter(labels).values()) if k==2 else 0,
                           clipped=clipped),labels,clips.astype(float),x[idx-30*ms].astype(float)
    print(panel,"support",dict(sorted(counts.items())))
    assert [counts[f"distinct 7 {n}"] for n in (1,2)]==([97,281] if remote else [92,198])
    assert counts["distinct 8 1"]==(3 if remote else 26)


splits = np.array([(True,)+bits for bits in product([False,True],repeat=6) if not all(bits)])
assert len(splits)==63


def spectrum(x):
    v = np.abs(np.fft.rfft(x*np.hanning(x.shape[1]),axis=1))[:,30:201]
    n = np.linalg.norm(v,axis=1,keepdims=True)
    return v/np.where(n>0,n,1)


def score(x):
    d = np.sum((x[:,None]-x[None,:])**2,axis=2)
    total = d.sum()/(2*len(x))
    costs = sum(np.sum((g@d)*g,axis=1)/(2*g.sum(axis=1)) for g in (splits,~splits))
    return (float(1-costs.min()/total) if total else 0.0),splits[costs<=costs.min()+1e-10]


def matched(rows):
    a = [r for r in rows if r["tracks"]==1]
    b = [r for r in rows if r["tracks"]==2]
    choices = []
    for i,r in enumerate(a):
        for j,s in enumerate(b):
            if r["stem"]!=s["stem"]:
                continue
            x,y = r["span_samples"],s["span_samples"]
            if 5*max(x,y)<=6*min(x,y):
                choices.append((np.log(max(x,y)/min(x,y)),r["start"],s["start"],i,j))
    used_a,used_b = set(),set()
    pairs = []
    for _,_,_,i,j in sorted(choices):
        if i not in used_a and j not in used_b:
            used_a.add(i)
            used_b.add(j)
            pairs.append((a[i],b[j]))
    return pairs


def counts(rows):
    single = [r for r in rows if r["tracks"]==1]
    double = [r for r in rows if r["tracks"]==2]
    other = [r for r in rows if r["tracks"]>2]
    return (len(single),sum(r["issued"] for r in single),len(double),
            sum(r["issued"] for r in double),sum(r["exact"] for r in double),
            len(other),sum(r["issued"] for r in other),sum(r["issued"] for r in rows))


records = []
methods = ["spectrum","level","earlier"]
rng = np.random.default_rng(2163)
for panel in ("Remote","S04"):
    for info,labels,x,bg in examples(panel):
        p = rng.permutation(7)
        z = x-x.mean(axis=1,keepdims=True)
        level = np.log(np.sqrt((z*z).mean(axis=1,keepdims=True)))
        assert np.isfinite(level).all()
        for key,v in zip(methods,(spectrum(z),level,spectrum(bg-bg.mean(axis=1,keepdims=True)))):
            statistic,best = score(v[p])
            truth = labels[p]==labels[p[0]]
            credit = float(np.mean(np.all(best==truth,axis=1))) if info["tracks"]==2 else 0.0
            records.append(dict(**info,method=key,score=statistic,credit=credit))

print("counts single false double issued exact other issued_other proposals")
for panel in ("Remote","S04"):
    for key in methods:
        calibration = [r["score"] for r in records if r["panel"]!=panel and
                       r["method"]==key and not r["clipped"] and r["tracks"]==1]
        assert len(calibration)>=20
        cut = float(np.quantile(calibration,.95,method="higher"))
        data = [r for r in records if r["panel"]==panel and r["method"]==key]
        for r in data:
            r["threshold"] = cut
            r["issued"] = int(r["score"]>cut)
            r["exact"] = r["credit"]*r["issued"]
            r["match"] = ""
        print(panel,key,"calibration",len(calibration),cut)
        print("inclusive",*counts(data))
        rows = [r for r in data if not r["clipped"]]
        print("primary",*counts(rows))
        for m in (1,2,3):
            print("minor",m,*counts([r for r in rows if r["minor"]==m]))
        pairs = matched(rows)
        for i,(a,b) in enumerate(pairs):
            a["match"] = b["match"] = i
        wins = sum(float((np.sign(b["score"]-a["score"])+1)/2) for a,b in pairs)
        print("matched wins files",wins,len(set(a["stem"] for a,b in pairs)),
              *counts([r for pair in pairs for r in pair]))
        for attr in ["stem","block"]:
            for val in sorted(set(r[attr] for r in rows)):
                print("drop",attr,val,*counts([r for r in rows if r[attr]!=val]))
with (here/"id-trackcount-decisions.csv").open("w") as f:
    writer = csv.DictWriter(f, fieldnames=records[0],lineterminator="\n")
    writer.writeheader()
    writer.writerows(records)
