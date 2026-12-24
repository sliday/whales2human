"""Rank one transient against a complete candidate list using no times in scoring."""
from contextlib import redirect_stdout
import csv
from hashlib import sha256
from pathlib import Path
import runpy
import sys
import shutil
import tempfile

import numpy as np


here = Path(__file__).resolve().parent
reader = Path(sys.argv[1])/"id_externalpanel.py"
root = Path(sys.argv[2])
assert sha256(reader.read_bytes()).hexdigest()=="4c90d57e43a873ec5219e597d784b074021a1e23b6667ddff6a634f8fbee39b4"
sys.argv = [str(reader), str(root)]
with tempfile.TemporaryDirectory() as work, redirect_stdout(sys.stderr):
    for source in [reader, reader.with_name("id-externalpanel-hashes.txt")]:
        shutil.copyfile(source,Path(work)/source.name)
    base = runpy.run_path(str(Path(work)/reader.name))
fs = base["fs"]
offsets = {9:5,11:6,15:-304}
methods = ["profile","lag","level","spectrum"]


def features(x,mark):
    lag,profile = base["features"](x,mark)
    block = x[mark-96:mark+384]
    block = block-block.mean()
    level = np.log(np.sqrt(np.mean(block**2)))
    spectrum = np.abs(np.fft.rfft(np.hanning(len(block))*block))[30:201]
    return profile,lag,level,spectrum/np.linalg.norm(spectrum)


def distances(a,others):
    profile,lag,level,spectrum = zip(*others)
    return (np.maximum(0,1-np.asarray(profile)@a[0]),
            np.abs(np.asarray(lag)-a[1]),
            np.abs(np.asarray(level)-a[2]),
            np.maximum(0,1-np.asarray(spectrum)@a[3]))


def rank(d):
    u,v = np.partition(d,1)[:2]
    return (int(np.argmin(d)),float((v-u)/v) if v else 0.0)


def panel(name,n,blocks):
    cal = name=="calibration"
    a,b = (blocks[k][0 if cal else 1] for k in (n,n+1))
    start,end = 3*fs,(17 if cal else 32)*fs
    delta = 0 if cal else 20*fs
    ia,ib = map(base["detect"],(a,b))
    ia = ia[(ia>=start)&(ia<end)]
    ib = ib[(ib>=start-fs)&(ib<end+fs)]
    pairs = base["matches"](ia,ib,offsets[n])
    print(name,n,"anchors targets candidates",len(ia),len(pairs),len(ib))
    if len(ib)<3:
        return []
    shift = 1440 if name=="background" else 0
    bank = [features(b,j-shift) for j in ib]
    rows = []
    for i,j in pairs:
        truth = list(ib).index(j)
        for key,d in zip(methods,distances(features(a,i-shift),bank)):
            winner,gap = rank(d)
            masked,masked_gap = rank(np.delete(d,truth))
            rows.append(dict(panel=name,device=n,query=i+delta,reference=j+delta,
                             candidates=len(ib),metric=key,credit=float(d[truth]==d.min())/sum(int(v==d.min()) for v in d),
                             winner=ib[winner]+delta,gap=gap,masked_winner=np.delete(ib,truth)[masked]+delta,
                             masked_gap=masked_gap))
    return rows


def metrics(rows):
    if not rows:
        return np.full(5,np.nan)
    top = np.mean([r["credit"] for r in rows])
    if not cut:
        return np.r_[top,np.full(4,np.nan)]
    correct = sum(r["issued"] and r["winner"]==r["reference"] for r in rows)
    issued = sum(r["issued"] for r in rows)
    false = sum(r["masked_issue"] for r in rows)
    return np.array([top,correct/len(rows),issued/len(rows),false/len(rows),
                     correct/issued if issued else np.nan])


all_rows = []
for name in ("calibration","replay","next","background"):
    if name=="next":
        blocks = {}
        for line in (here/"id-hydroblind-hashes.txt").read_text().splitlines():
            filename,digest = line.split()
            assert sha256((root/filename).read_bytes()).hexdigest()==digest
            blocks[int(filename[3:5])] = base["read"](root/filename)
    elif name!="background":
        blocks = base["audio"]
    records = [r for n in offsets for r in panel(name,n,blocks)]
    if name=="calibration":
        cut = {}
        for method in methods:
            gaps = [r["masked_gap"] for r in records if r["metric"]==method]
            if len(gaps)>=10:
                cut[method] = float(np.quantile(gaps,.95,method="higher"))
        print("frozen thresholds",cut)
    for r in records:
        r["issued"] = int(r["gap"]>cut[r["metric"]]) if cut else ""
        r["masked_issue"] = int(r["masked_gap"]>cut[r["metric"]]) if cut else ""
    all_rows.extend(records)
    print("top_one correct_rate issue_rate masked_rate precision")
    for method in methods:
        scores = []
        for n in offsets:
            sub = [r for r in records if r["device"]==n and r["metric"]==method]
            scores.append(metrics(sub))
            print(name,method,n,len(sub),*np.round(scores[-1],5))
        print("May mean",method,*np.round(np.mean(scores[:2],axis=0),5))

with (here/"id-hydroblind-decisions.csv").open("w") as f:
    writer = csv.DictWriter(f, fieldnames=all_rows[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(all_rows)
