"""Assignment across two disjoint doublet pairs on a common PCM intersection."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from itertools import combinations, permutations, product
from pathlib import Path
import sys
import wave

import numpy as np


here = Path(__file__).resolve().parent


def read(file,digest):
    assert sha256(file.read_bytes()).hexdigest()==digest
    with file.open() as f:
        return list(csv.DictReader(f))


meta = {int(r["clip"]):(r["label"],r["day"],r["type"])
        for r in read(here/"id-pooledlag-features.csv",
                      "3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8")}
anchors = read(Path(sys.argv[2]),"5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69")
marks = defaultdict(list)
component,shift = {},{}
for r in anchors:
    i = int(r["clip"])
    component[i],shift[i] = int(r["component"]),int(r["offset"])
    marks[i].append((int(r["local"])+shift[i],int(r["window"])))
freq = Counter(w for m in marks.values() for _,w in m)
affected = {i for i in marks if any(freq[w]>1 for _,w in marks[i])}
assert len(affected)==30


def pcm(i):
    with wave.open(str(Path(sys.argv[1])/"S07"/f"{i}.wav")) as f:
        assert (f.getframerate(),f.getsampwidth(),f.getnchannels())==(44100,2,1)
        return np.frombuffer(f.readframes(f.getnframes()),dtype="<i2")


def support():
    counts = Counter()
    for i,j in combinations(sorted(marks),2):
        if component[i]!=component[j] or meta[i][0]==meta[j][0]:
            continue
        a,b = marks[i],marks[j]
        if max(a[0][0],b[0][0])>=min(a[-1][0],b[-1][0]):
            continue
        counts["overlap"]+=1
        if meta[i][2]!=meta[j][2]:
            continue
        counts["same"]+=1
        x,y = pcm(i),pcm(j)
        lo,hi = max(shift[i],shift[j]),min(len(x)+shift[i],len(y)+shift[j])
        common = x[lo-shift[i]:hi-shift[i]]
        assert hi-lo>=2205 and np.array_equal(common,y[lo-shift[j]:hi-shift[j]])
        def clean(k):
            others = [s for other in marks if component[other]==component[k] and other!=k
                      for s,_ in marks[other]]
            return [t-lo for t,w in marks[k] if freq[w]==1 and lo+1764<=t<hi-441
                    and all(abs(t-s)>441 for s in others)]
        left,right = clean(i),clean(j)
        if min(len(left),len(right))<4:
            continue
        counts["strict"]+=1
        if min(left[-2],right[-2])-max(left[1],right[1])<2205:
            continue
        counts["separated"]+=1
        times = np.array([[left[:2],right[:2]],[left[-2:],right[-2:]]])
        yield i,j,common.astype(float),lo,times
    print("screen",dict(counts))


def unit(z):
    den = np.linalg.norm(z,axis=-1,keepdims=True)
    return z/np.where(den>0,den,1)


def spectrum(z):
    return unit(abs(np.fft.rfft(z*np.hanning(441),axis=-1))[...,30:201])


contrasts = []


def assignment(signal,times):
    def block(offset):
        v = signal[times[...,None]+np.arange(-88,353)-offset]
        return v-v.mean(axis=-1,keepdims=True)
    vectors = []
    def contrast(x):
        means = x.mean(axis=2)
        d = means[:,0]-means[:,1]
        vectors.append(d*np.sign(times[:,1,0]-times[:,0,0])[:,None])
        return float(d[0]@d[1])
    z = block(0)
    chunks = z.reshape(*times.shape,21,21)
    env = np.sqrt((chunks**2).mean(axis=-1))
    level = np.log(np.sqrt((z**2).mean(axis=-1,keepdims=True)))
    assert np.isfinite(level).all()
    contrasts.append(vectors)
    return dict(spectrum=contrast(spectrum(z)),level=contrast(level),envelope=contrast(unit(env)),
                flattened=contrast(spectrum(unit(chunks).reshape(z.shape))),
                background=contrast(spectrum(block(1323))),
                order=contrast(times[:,:,:1,None].astype(float)),
                interval=contrast(np.diff(times,axis=2)[...,None].astype(float)))


rows = []
for i,j,signal,origin,times in support():
    rows.append(dict(day=meta[i][1],component=component[i],clip_a=i,clip_b=j,
                     reused=int(i in affected or j in affected),origin=origin,
                     times=" ".join(map(str,times.flatten())),**assignment(signal,times)))
assert len({r["component"] for r in rows})==len(rows)==15
dates = sorted({r["day"] for r in rows})
assert [sum(r["day"]==d for r in rows) for d in dates]==[5,3,5,2]
with (here/"id-trackcontrast-decisions.csv").open("w") as f:
    writer = csv.DictWriter(f, fieldnames=rows[0],lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)

keys = list(rows[0])[7:]
print("n",*keys)
signs = np.sign(np.array([[r[k] for k in keys] for r in rows]))
day = np.array([r["day"] for r in rows])
clean = np.array([not r["reused"] for r in rows])


def report(tag,mask):
    accuracy = np.mean([signs[mask&(day==d)].mean(axis=0) for d in sorted(set(day[mask]))],axis=0)
    print(tag,int(mask.sum()),*np.round((accuracy+1)/2,6))


for mask in [np.ones(len(rows),bool),clean]:
    print("pooled hits",*((signs[mask]+1)/2).sum(axis=0))
    report("equal",mask)
    for d in dates:
        if np.any(mask&(day==d)):
            report(d,mask&(day==d))
            report("drop "+d,mask&(day!=d))
for key in ["level","order"]:
    other = signs[:,keys.index(key)]
    mask = signs[:,0]!=other
    print("differ",key,int(mask.sum()),"spectrum hits",float(((signs[mask,0]+1)/2).sum()))

w = np.array([1/(len(dates)*sum(day==d)) for d in day])
for mode in ["component","date"]:
    n = len(rows) if mode=="component" else len(dates)
    swaps = np.asarray(list(product((-1,1),repeat=n)))
    if mode=="date":
        swaps = swaps[:,[dates.index(d) for d in day]]
    scores = (swaps*w)@signs/2
    print(mode,len(scores),"upper tail count and fraction")
    for j,key in enumerate(keys):
        diff = scores[:,0]-scores[:,j] if j else scores[:,0]
        count = int((diff>=diff[-1]-1e-12).sum())
        print(key,count,count/len(diff))

print("diagnostic: order-preserving permutations across components")
for key in ["spectrum","flattened","level","background"]:
    choices,baseline = [],[]
    for d in dates:
        vectors = np.array([c[keys.index(key)] for c,date in zip(contrasts,day) if date==d])
        count = len(vectors)
        matrix = (np.sign(vectors[:,0]@vectors[:,1].T)+1)/2
        assert np.array_equal(np.diag(matrix),(1+signs[day==d,keys.index(key)])/2)
        others = matrix[~np.eye(count,dtype=bool)]
        baseline.append(float(others.mean()))
        choices.append([matrix[np.arange(count),idx].mean() for idx in permutations(range(count))])
        print(key,d,"off-diagonal hits pairs",float(others.sum()),len(others))
    scores = np.mean(np.array(list(product(*choices))),axis=1)
    assert len(scores)==172800
    count = int((scores>=scores[0]-1e-12).sum())
    print(key,"observed off-diagonal tail fraction",float(scores[0]),float(np.mean(baseline)),count,count/len(scores))
