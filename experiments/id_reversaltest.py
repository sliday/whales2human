"""Reversal and ordinary assignment accuracy on Remote and S04 worksheets."""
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


checks = []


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
            if remote and rev and not clipped:
                assert idx.min()>=ms and idx.max()+ms<len(x)
                delta = []
                for shift in (-ms,ms):
                    block = x[idx+shift].astype(float)
                    pair = spectrum(block-block.mean(axis=-1,keepdims=True)).mean(axis=2)
                    diff = pair[:,0]-pair[:,1]
                    delta.append((1+float(np.sign(diff[0]@diff[1])))/2)
                checks.append((name,i,j,*delta))
            yield dict(panel=panel,stem=name,block=group(name),row1=i,row2=j,
                       reversed=rev,clipped=clipped),t,clips.astype(float),x[idx-30*ms].astype(float)
    print(panel,"support",dict(counts))
    assert (counts["reversals"],counts["timing"])==((30,93) if remote else (10,60))


def unit(z):
    den = np.linalg.norm(z,axis=-1,keepdims=True)
    return z/np.where(den>0,den,1)


def spectrum(z):
    return unit(abs(np.fft.rfft(z*np.hanning(z.shape[-1]),axis=-1))[...,30:201])


def scores(t,x,bg):
    def contrast(v):
        d = v.mean(axis=2)
        delta = d[:,0]-d[:,1]
        return float(delta[0]@delta[1])
    z = x-x.mean(axis=-1,keepdims=True)
    chunks = np.array_split(z,21,axis=-1)
    env = np.stack([np.sqrt((c**2).mean(axis=-1)) for c in chunks],axis=-1)
    rms = np.sqrt((z**2).mean(axis=-1,keepdims=True))
    assert np.all(rms>0)
    return dict(spectrum=contrast(spectrum(z)),level=contrast(np.log(rms)),
                envelope=contrast(unit(env)),flattened=contrast(spectrum(np.concatenate(
                    [unit(c)*np.sqrt(c.shape[-1]) for c in chunks],axis=-1))),
                background=contrast(spectrum(bg-bg.mean(axis=-1,keepdims=True))),
                order=contrast(t[:,:,:1,None].astype(float)),
                interval=contrast(np.diff(t,axis=2)[...,None].astype(float)))


def rates(rows):
    if not rows:
        return np.full(len(keys),np.nan)
    return np.mean([[(np.sign(r[k])+1)/2 for k in keys] for r in rows],axis=0)


def summary(tag,rows):
    values = []
    for rev in [1,0]:
        sub = [r for r in rows if r["reversed"]==rev]
        files = sorted({r["stem"] for r in sub})
        values.append(np.mean([rates([r for r in sub if r["stem"]==f]) for f in files],axis=0)
                      if files else rates([]))
        if tag in ("primary","inclusive"):
            print(tag,rev,len(sub),len(files),"pooled hits",*np.round(rates(sub)*len(sub),4),
                  "equal files",*np.round(values[-1],5))
    print(tag,"spectrum reversed ordinary balanced",*(round(float(v[0]),5) for v in values),
          "balanced all",*np.round(np.mean(values,axis=0),5))


records = []
for panel in ["Remote","S04"]:
    rows = []
    for meta,t,x,bg in examples(panel):
        result = scores(t,x,bg)
        assert (result["order"]<0)==bool(meta["reversed"])
        rows.append(dict(**meta,**result))
    keys = list(result)
    records.extend(rows)
    print("methods",*keys)
    for tag,group_rows in [("primary",[r for r in rows if not r["clipped"]]),("inclusive",rows)]:
        summary(tag,group_rows)
        both = {r["stem"] for r in group_rows if r["reversed"]} & {
            r["stem"] for r in group_rows if not r["reversed"]}
        summary("both", [r for r in group_rows if r["stem"] in both])
        for attr in ["stem","block"]:
            for name in sorted({r[attr] for r in group_rows}):
                summary("drop "+attr+" "+name,[r for r in group_rows if r[attr]!=name])

with (here/"id-reversaltest-decisions.csv").open("w") as f:
    writer = csv.DictWriter(f, fieldnames=records[0],lineterminator="\n")
    writer.writeheader()
    writer.writerows(records)

print("diagnostic Remote reversal spectrum and level")
subset = [r for r in records if r["panel"]=="Remote" and r["reversed"] and not r["clipped"]]
assert [(r["stem"],r["row1"],r["row2"]) for r in subset]==[c[:3] for c in checks]
for tag,sub in [("all",subset),("no203_223",[r for r in subset if r["block"] not in ("CETI23-203","CETI23-223")]),
                ("dated",[r for r in subset if r["block"].startswith("20")])]:
    files = sorted({r["stem"] for r in sub})
    mat = np.array([rates([r for r in sub if r["stem"]==file])[:2] for file in files])
    print(tag,"trials files hits equal_files",len(sub),len(files),*(rates(sub)[:2]*len(sub)),
          *np.round(mat.mean(axis=0),6))
    if tag=="all":
        delta = mat[:,0]-mat[:,1]
        null = np.array(list(product((-1,1),repeat=len(files))))@delta
        print("file swaps tail",int((null>=delta.sum()-1e-12).sum()),len(null))
        for shift,k in [(-1,3),(1,4)]:
            means = [np.mean([c[k] for c in checks if c[0]==file]) for file in files]
            print("shift",shift,"hits equal_files",sum(c[k] for c in checks),round(float(np.mean(means)),6))
