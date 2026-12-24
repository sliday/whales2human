"""Exact recovery over unordered two-track partitions. Inputs adapted from T-2161."""
from collections import Counter
import csv
from hashlib import file_digest,sha256
from itertools import combinations, product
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
        clean = {i:[u for u in row if all(abs(u-v)>10*ms for seq,k in rows.items()
                                          if k!=i for v in seq)] for row,i in rows.items()}
        used = set()
        for (a,i),(b,j) in combinations(rows.items(),2):
            if max(a[0],b[0])>=min(a[-1],b[-1]):
                continue
            l,r = clean[i],clean[j]
            if min(len(l),len(r))<4 or min(l[-2],r[-2])-max(l[1],r[1])<50*ms:
                continue
            if used.intersection((i,j)):
                counts["row_reuse"]+=1
                continue
            used.update((i,j))
            t = np.array([[l[:2],r[:2]],[l[-2:],r[-2:]]])
            rev = int((l[0]-r[0])*(l[-2]-r[-2])<0)
            counts["timing"]+=1
            counts["reversals"]+=rev
            if t.min()<32*ms or t.max()+8*ms>len(x):
                counts["edge"]+=1
                continue
            idx = t[...,None]+np.arange(-2*ms,8*ms)
            clips = x[idx]
            hashes = {sha256(c.copy()).digest() for c in clips.reshape(-1,10*ms)}
            if len(hashes)!=8 or seen_cuts.intersection(hashes):
                counts["cut_repeat"]+=1
                continue
            seen_cuts.update(hashes)
            clipped = int(abs(clips.astype(float)).max()>=.999*32768)
            counts["clipped"]+=clipped
            assert idx.min()>=ms and idx.max()+ms<len(x)
            yield dict(panel=panel,stem=name,block=group(name),row1=i,row2=j,
                       reversed=rev,clipped=clipped), t.reshape(-1), [
                       x[idx+shift].reshape(8,-1).astype(float)
                       for shift in (0,-30*ms,-ms,ms)]
    print(panel,"support",dict(counts))
    assert (counts["reversals"],counts["timing"])==((30,93) if remote else (10,60))


splits = np.array([(True,)+bits for bits in product([False,True],repeat=7) if not all(bits)])
sizes = np.minimum(splits.sum(1),8-splits.sum(1))
assert len(splits)==127 and sum(sizes==4)==35


def unit(x):
    return x/np.where((d:=np.linalg.norm(x,axis=1,keepdims=True))>0,d,1)


def spectrum(z):
    x = z-z.mean(axis=1,keepdims=True)
    return unit(abs(np.fft.rfft(x*np.hanning(z.shape[1]),axis=1))[:,30:201])


def sse(x):
    # Within-centroid sum of squares via the pairwise distance matrix.
    d = np.sum((x[:,None]-x[None,:])**2,axis=2)
    return sum(np.sum((g@d)*g,axis=1)/(2*g.sum(axis=1)) for g in (splits,~splits))


def costs(cuts):
    z,bg,minus,plus = cuts
    x = z-z.mean(axis=1,keepdims=True)
    env = np.stack([np.sqrt(np.mean(c*c,axis=1)) for c in np.array_split(x,21,axis=1)],axis=1)
    level = np.log(np.sqrt(np.mean(x*x,axis=1,keepdims=True)))
    assert np.isfinite(level).all()
    return dict(spectrum=sse(spectrum(z)),level=sse(level),envelope=sse(unit(env)),
                background=sse(spectrum(bg)),minus=sse(spectrum(minus)),plus=sse(spectrum(plus)))


def timing(t):
    def score(times):
        if len(times)<3:
            return 0.0
        v = np.log(np.diff(np.sort(times)))
        return np.sum((v-v.mean())**2)
    return np.array([score(t[g])+score(t[~g]) for g in splits])


def evaluate(cuts,t,truth):
    values = costs(cuts)
    values["rhythm"] = timing(t)
    agreement = np.mean(splits==truth,axis=1)
    agreement = np.maximum(agreement,1-agreement)
    output = {}
    for method,s in values.items():
        for equal in (True,False):
            mask = sizes==4 if equal else np.ones(len(s),bool)
            selected = mask & (s<=s[mask].min()+1e-10)
            weights = np.bincount(sizes[selected],minlength=5)[1:]/selected.sum()
            output[method,equal] = (float(np.mean(agreement[selected]==1)),
                                    float(agreement[selected].mean()),int(selected.sum()),*weights)
    odd = np.argsort(t).argsort()%2==0
    acc = np.mean(odd==truth)
    output["alternate",True] = (float(acc in (0,1)),float(max(acc,1-acc)),1,0.,0.,0.,1.)
    return output


def summarize(rows):
    groups = []
    for rev in (1,0):
        part = [r for r in rows if r["reversed"]==rev]
        files = sorted({r["stem"] for r in part})
        if not files:
            groups.append(np.nan)
            continue
        groups.append(float(np.mean([np.mean([r["exact"] for r in part if r["stem"]==file])
                                      for file in files])))
    return [*groups,float(np.mean(groups))]


def direct(z):
    # Independent order, direct centroid residuals, no labels.
    v = spectrum(z)
    residual = []
    for g in splits:
        def loss(u):
            return ((u-u.mean(axis=0))**2).sum()
        residual.append(loss(v[g])+loss(v[~g]))
    result = {}
    for equal in (True,False):
        best = min(r for r,k in zip(residual,sizes) if not equal or k==4)
        result[equal] = [g for g,r,k in zip(splits,residual,sizes)
                         if (not equal or k==4) and r<=best+1e-10]
    return result


check_rng = np.random.default_rng(1472)
rng = np.random.default_rng(2161)
records = []
for panel in ("Remote","S04"):
    for info,t,cuts in examples(panel):
        p = rng.permutation(8)
        out = evaluate([z[p] for z in cuts],t[p],(p%4)<2)
        rev = evaluate([z[p[::-1]] for z in cuts],t[p[::-1]],(p[::-1]%4)<2)
        assert out==rev
        q = check_rng.permutation(8)
        picked = direct(cuts[0][q])
        for equal,masks in picked.items():
            truth = (q%4)<2
            accuracy = [max(np.mean(g==truth),np.mean(g!=truth)) for g in masks]
            assert out["spectrum",equal][:3]==(np.mean(np.array(accuracy)==1),np.mean(accuracy),len(masks))
        for (method,equal),values in out.items():
            records.append(dict(**info,method=method,equal=int(equal),
                                **dict(zip(("exact","marks","ties","one","two","three","four"),values))))
with (here/"id-blindpartition-decisions.csv").open("w") as f:
    writer = csv.DictWriter(f, fieldnames=records[0],lineterminator="\n")
    writer.writeheader()
    writer.writerows(records)

for panel in ("Remote","S04"):
    for inclusive in (False,True):
        if inclusive and panel=="Remote":
            continue
        print(panel,"inclusive" if inclusive else "primary",
              "method equal reversed_hits n ordinary_hits n mean_mark reversed_rate ordinary_rate balanced sizes")
        for method,equal in out:
            rows = [r for r in records if r["panel"]==panel and r["method"]==method and
                    r["equal"]==equal and (inclusive or not r["clipped"])]
            parts = [[r["exact"] for r in rows if r["reversed"]==flag] for flag in (1,0)]
            print(method,int(equal),*(x for group_rows in parts for x in (sum(group_rows),len(group_rows))),
                  round(float(np.mean([r["marks"] for r in rows])),6),*np.round(summarize(rows),6),
                  *(round(float(sum(r[k] for r in rows)),4) for k in ("one","two","three","four")))
            if method=="spectrum":
                for attr in ("stem","block"):
                    for name in sorted(set(r[attr] for r in rows)):
                        subset = [r for r in rows if r[attr]!=name]
                        print("drop",attr,name,*np.round(summarize(subset),6))

print("paired primary and first per file diagnostic")
for panel in ("Remote","S04"):
    for equal in (1,0):
        pool = [r for r in records if r["panel"]==panel and not r["clipped"] and r["equal"]==equal]
        a,b = [[r for r in pool if r["method"]==m] for m in ("spectrum","level")]
        first = {}
        for r in a:
            first.setdefault(r["stem"],r)
        for rev in (1,0):
            delta = [r["exact"]-s["exact"] for r,s in zip(a,b) if r["reversed"]==rev]
            print(panel,equal,rev,"wins losses",sum(v>0 for v in delta),sum(v<0 for v in delta))
        print("first",len(first),*np.round(summarize(list(first.values())),5))
