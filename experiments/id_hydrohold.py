"""Score every first-device query, then audit the proposed links by time."""
import csv
from hashlib import sha256
from pathlib import Path
import runpy
import sys
import tempfile
from contextlib import redirect_stdout
import shutil

import numpy as np


here = Path(__file__).resolve().parent
reader = Path(sys.argv[1])/"id_externalpanel.py"
root = Path(sys.argv[2])
assert sha256(reader.read_bytes()).hexdigest()=="4c90d57e43a873ec5219e597d784b074021a1e23b6667ddff6a634f8fbee39b4"
with tempfile.TemporaryDirectory() as work, redirect_stdout(sys.stderr):
    for source in [reader,reader.with_name("id-externalpanel-hashes.txt")]:
        shutil.copyfile(source,Path(work)/source.name)
    sys.argv = [str(reader),str(root)]
    base = runpy.run_path(str(Path(work)/reader.name))
fs = base["fs"]
fixed = {9:5,11:6,15:-304}
threshold = 0.20457400070136805
shifts = [0,-1000,-500,500,1000]
files = {}
for line in (here/"id-hydrohold-hashes.txt").read_text().splitlines():
    name,digest = line.split()
    assert sha256((root/name).read_bytes()).hexdigest()==digest
    files[name[6:-4],int(name[3:5])] = root/name
assert len(files)==12


def spectrum(x,i):
    block = x[i-96:i+384]
    spectrum = np.abs(np.fft.rfft(np.hanning(len(block))*(block-block.mean())))[30:201]
    return spectrum/np.linalg.norm(spectrum)


def rank(query,bank):
    if len(bank)<3:
        return None,0.0
    d = np.maximum(0,1-bank@query)
    u,v = np.partition(d,1)[:2]
    return np.argmin(d),float((v-u)/v) if v else 0.0


def save(name,rows):
    with (here/f"id-hydrohold-{name}.csv").open("w") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0],lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


rows,windows = [],{}
for (stamp,n),path in sorted(files.items()):
    if n%2==0:
        continue
    ca,a = base["read"](path)
    cb,b = base["read"](files[stamp,n+1])
    ia,ib = map(base["detect"],(a,b))
    ia = ia[(ia>=3*fs)&(ia<32*fs)]
    ib = ib[(ib>=2*fs)&(ib<33*fs)]
    bank = np.asarray([spectrum(b,i) for i in ib])
    for i in ia:
        j,gap = rank(spectrum(a,i),bank)
        rows.append(dict(stamp=stamp,device=n,query=i+20*fs,candidates=len(ib),
                         best=ib[j]+20*fs if j is not None else "",gap=gap,issued=int(gap>threshold)))
    windows[stamp] = n,ib+20*fs,ca,cb
save("scores",rows)


def link(ib,q,lag):
    diff = np.abs(ib-q-48*lag)
    return ib[np.argmin(diff)] if len(diff) and min(diff)<=144 else ""


for stamp,(n,ib,ca,cb) in windows.items():
    local,r = base["offset"](ca,cb)
    print(stamp,"offsets fixed local r",fixed[n],local,round(r,5))
    for row in rows:
        if row["stamp"]!=stamp:
            continue
        for key,lag in [("fixed",fixed[n]),("local",local)]:
            row[key+"_ms"] = lag
            for shift in shifts:
                row[key+str(shift)] = link(ib,row["query"],lag+shift)
save("timing",rows)


def report(tag,data):
    print(tag,"changed reference",sum(r["fixed0"]!=r["local0"] for r in data))
    for key in ["fixed","local"]:
        valid = [r for r in data if r[key+"0"]!=""]
        issued = [r for r in data if r["issued"]]
        agree = sum(r[key+"0"]==r["best"] for r in issued)
        unlinked = [r for r in data if r[key+"0"]==""]
        outside = sum(r["issued"] for r in unlinked)
        controls = [int(sum(r[key+str(s)]!="" for r in data)) for s in shifts[1:]]
        shifted = [int(sum(r[key+str(s)]==r["best"] for r in issued)) for s in shifts[1:]]
        def fraction(a,b):
            return round(a/b,5) if b else "NA"
        print(key,len(data),len(valid),len(issued),agree,len(issued)-agree,len(unlinked),outside,
              fraction(len(issued),len(data)),fraction(agree,len(issued)),fraction(agree,len(valid)),
              fraction(outside,len(unlinked)),controls,shifted)


print("query linked issued agree disagree unlinked outside issue_rate agreement recovery outside_rate shifted_links shifted_agreements")
for stamp in windows:
    report(stamp,[r for r in rows if r["stamp"]==stamp])
for date in ["20240512","20240613"]:
    report(date,[r for r in rows if r["stamp"].startswith(date)])

# Post-score concentration check. Count distinct device-time choices within window.
from collections import Counter
for stamp in windows:
    c = Counter(r["best"] for r in rows if r["stamp"]==stamp and r["issued"])
    print(stamp,"issued distinct largest",sum(c.values()),len(c),max(c.values(),default=0))

for stamp in windows:
    group = [r for r in rows if r["stamp"]==stamp and r["issued"]]
    c = Counter(r["best"] for r in group)
    n = sum(v==1 for v in c.values())
    top = {r["query"] for r in sorted(group,key=lambda r:(-r["gap"],r["query"]))[:n]}
    for r in group:
        r["unique"] = int(c[r["best"]]==1)
        r["top"] = int(r["query"] in top)
print("post-score retained (agreement unlinked) unique vs top-gap")
for tag in list(windows)+["20240512","20240613"]:
    for key in ["fixed0","local0"]:
        def compare(policy):
            retained = [r for r in rows if r["stamp"].startswith(tag) and r.get(policy)]
            return (len(retained),int(sum(r[key]==r["best"] for r in retained)),
                    int(sum(r[key]=="" for r in retained)))
        print(tag,key,compare("unique"),compare("top"))
