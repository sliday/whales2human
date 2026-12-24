"""Independent calculation. No import of the scoring programs."""
import csv
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path
import sys
import numpy as np
from scipy.io import loadmat, wavfile
from scipy.signal import butter, sosfiltfilt

HERE = Path(__file__).resolve().parent
D, OUT = (Path(a) for a in sys.argv[1:3])
DATA = Path(sys.argv[3]) if len(sys.argv)>3 else HERE.parent/"adeon"
INPUTS = []
for file, path in (("pins.sha256",D), ("bearing.sha256",DATA)):
    for line in (HERE/file).read_text().splitlines():
        key, name = line.split()
        f = path/name
        assert hashlib.sha256(f.read_bytes()).hexdigest() == key
        INPUTS.append(f)
assert len(INPUTS) == 240


def read_csv(path):
    with path.open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def report(name):
    return json.loads((OUT/name).read_text())


def deg(x):
    return math.degrees(math.atan2(math.sin(x), math.cos(x)))


def change(x,y):
    return deg(math.radians(x-y))


def line_to_ts(r):
    t = [float(r["TsTo"])]
    for i in range(1,int(r["nClicks"])):
        v = float(r[f"ICI{i}"] or 0)
        if not v>0:
            break
        t.append(t[-1]+v)
    return np.asarray(t)


def has_echo(x,y):
    hits = sorted((b-a,i,j) for i,a in enumerate(x) for j,b in enumerate(y)
                  if abs(a-b) <= .050)
    for k, (d,i,j) in enumerate(hits):
        if k+2>=len(hits) or hits[k+2][0]-d > .0015:
            continue
        for e,l,m in hits[k+1:]:
            if e-d>.0015:
                break
            if l!=i and m!=j and any(u not in [l,i] and v not in [m,j] and
                h-d<=.0015 for h,u,v in hits[k+1:]):
                return True
    return False


def stereo(rows, include_wearer=False):
    # Time-domain dot products at integer lags. Interpolate the correlation
    # itself with the even-length periodic cardinal kernel (Nyquist halved).
    grid = np.linspace(-5,5,321)
    delta = grid[:,None]-np.arange(-120,121)[None,:]
    weights = np.ones_like(delta)
    nz = delta!=0
    weights[nz] = np.sin(np.pi*delta[nz])/(256*np.tan(np.pi*delta[nz]/256))
    seq = list(range(1204,1390))+list(range(1391,1423))
    starts = {}
    clicks = {i:line_to_ts(r) for i,r in rows.items()}
    for i, r in rows.items():
        starts.setdefault(r["REC"], i)
    order = sorted(rows, key=lambda i:(starts[rows[i]["REC"]],float(rows[i]["Whale"]),i))
    filt = butter(4,[2000/60000,45000/60000],btype="bandpass",output="sos")
    found = {}
    for i, f in zip(order,seq,strict=True):
        r = rows[i]
        if not include_wearer and float(r["Focal"]):
            continue
        origin = clicks[i][0]
        end = (int(10*origin)+10)/10.
        marks = clicks[i][clicks[i]<=end]
        if len(marks)<3:
            continue
        other = [v[v<=end] for j,v in clicks.items() if i!=j and v[0]<=end]
        if any(has_echo(marks,y) for y in other):
            continue
        busy = np.concatenate(other) if other else np.array([np.inf])
        hz, raw = wavfile.read(D/"S07"/f"{f}.wav")
        assert hz==120000 and abs((float(r["Duration"])+1)*hz-len(raw))<2.001
        raw = raw[:int((.5+end-origin)*hz)]/32768
        x = sosfiltfilt(filt,raw.T)
        med = np.median(np.abs(x),axis=1)
        lags = []
        for time in marks:
            if time>end-.01 or np.min(abs(busy-time)) <= .003:
                continue
            first = round((.5+(time-origin))*hz)-240
            p = first + np.argmax(np.sum(np.abs(x[:,first:first+481]),axis=0))
            z = x[:,p-60:p+61]
            if np.max(abs(raw[p-60:p+61]))>=.999 or np.any(abs(z).max(axis=1)<med*10):
                continue
            v,w = z * (.5-.5*np.cos(np.arange(121)*np.pi/60))
            corr = weights @ np.correlate(w,v,"full") / math.sqrt((v@v)*(w@w))
            lag = grid[np.argmax(corr)]
            if abs(lag)<5 and corr.max()>=.70:
                lags.append(lag/0.12)
        if len(lags)>=3 and np.median(abs(lags-np.median(lags)))<=2:
            found[i]=(float(np.median(lags)),len(marks))
    return found


def reconstruct(tag, path, marked, lags=None):
    fields = ["p","head","pitch","roll"] + (["A","M","Aw","Mw"] if lags else [])
    d = loadmat(path, squeeze_me=True,variable_names=fields)
    limit = min(len(d["p"]),10*dict(sw061b=26830,sw106a=30655,sw119a=33470,
               sw078a=35600,sw085a=34260,sw090b=32485).get(tag,100000))-300
    def yaw(idx):
        z = d["head"][idx-9:idx+1]
        y, x = sum(map(math.sin,z)), sum(map(math.cos,z))
        if math.hypot(y,x)<9:
            return float("nan")
        return math.degrees(math.atan2(y,x))
    rows, previous = [], -1000
    for t, loc in sorted((int(float(r["TsTo"])*10),i) for i,r in marked.items()
                           if r["Tag"]==tag and r["Focal"]=="0.0"):
        if t-previous<60 or t<109 or t+10>=limit:
            continue
        if max(abs(d["pitch"][[t,t+10]]))>=math.pi/3:
            continue
        side = 0
        if lags is not None:
            if loc not in lags:
                continue
            delay,n = lags[loc]
            # Change basis by solving the linear system from raw vector pairs.
            a, b, g, f = (d[key][t] for key in ["A","M","Aw","Mw"])
            mat = np.column_stack([a,b,np.cross(a,b)])
            h = np.column_stack([g,f,np.cross(g,f)]) @ np.linalg.solve(mat,[0,1,0])
            proj = (g[2]*h[1]-g[1]*h[2])/math.hypot(g[2],g[1])
            delta = delay+.99
            if (abs(delta)>20 or abs(delta-18.5*h[0])<=4 or
                    abs(delta)<=18.5*math.sqrt(max(0.,1-proj**2))+1.5):
                continue
            side = 1 if delta*proj>0 else -1
        a,b,c,e,f = [yaw(t+q) for q in (-100,-50,-20,0,10)]
        z = [change(b,a),change(e,b),change(e,c),change(f,e)]
        y = d["pitch"][t+10]
        r = d["roll"][t+10]
        pressure = d["p"][t+10]
        x = z + list(map(abs,z)) + [math.degrees(y), math.degrees(y-d["pitch"][t]),
                math.sin(r),math.cos(r),math.log1p(max(pressure,0)),
                pressure-d["p"][t-50],z[1]*z[3]]
        if not np.all(np.isfinite(x)):
            continue
        previous = t
        if t+60>=limit or not math.isfinite(yaw(t+60)):
            continue
        rows.append((x,change(yaw(t+60),f),loc,side))
    return rows


def train(rows, query):
    x = np.array([r[0] for r in rows])
    y = np.array([r[1] for r in rows])
    a = x.mean(axis=0)
    b = np.sqrt(np.mean((x-a)**2,axis=0))
    b[b==0]=1.
    z = np.vstack([(x-a)/b, math.sqrt(10)*np.eye(len(a))])
    coef = np.linalg.lstsq(z,np.r_[y-y.mean(),np.zeros(len(a))],rcond=None)[0]
    return np.clip((np.array([r[0] for r in query])-a)/b@coef+y.mean(),-45,45)


table = dict(enumerate(read_csv(next(f for f in INPUTS if f.suffix==".csv" and "retagged" in f.name)),2))
pilot = {k:v for k,v in table.items() if k<=219}
lags = stereo(pilot)
source = {}
for file in INPUTS:
    if file.suffix==".mat":
        name = "sw"+file.name[5:9]
        source[name] = reconstruct(name,file,pilot,lags) if name=="sw061b" else reconstruct(name,file,table)
target = source.pop("sw061b")
mse = []
for row in read_csv(OUT/"movement.csv"):
    tag = row["tag"]
    trials = source[tag]
    assert len(trials)==int(row["n"])
    pred = train([r for k,v in source.items() if k!=tag for r in v],trials)
    mse.append(abs(np.mean([change(a[1],b)**2 for a,b in zip(trials,pred)])-float(row["history"])))
assert max(mse)<1e-8
h = train(sum(source.values(),[]),target)
expected = read_csv(OUT/"errors.csv")
assert [x[2] for x in target]==[int(v["line"]) for v in expected]
losses = []
for (x, y, loc, s), q, row in zip(target,h,expected,strict=True):
    active = s*x[1]<=-3
    z = q+5*s*active
    other = q-math.copysign(2.5,x[1])*(abs(x[1])>=3)
    a,b,c = [change(y,v)**2 for v in (q,z,other)]
    assert active==bool(int(row["active"]))
    assert abs(a-b-float(row["change"]))<1e-6 and abs(c-b-float(row["versus_auto"]))<1e-6
    losses.append((a,b,c))
result = report("social.json")["primary"]["score"]
summary = np.mean(losses,axis=0)
assert max(abs(summary-[result["loss"][k] for k in ("history","conditional","automatic")]))<1e-8
print("Source hashes verified",len(INPUTS))
print("Movement rows",sum(map(len,source.values())),"test dates",len(mse),
      "max absolute MSE difference",format(max(mse),".3g"))
print("Rebuilt stereo cases",len(target),"all row IDs, corrections and error differences agree")
print("MSE history, directional, automatic",*(round(v,6) for v in summary))

# Rebuild horizontal turns by complex phase and a separate nearest search.
paths = {}
for j in range(1,6):
    raw = np.loadtxt(D / "S185B" / f"autec{j}.txt")
    paths[j] = {int(t):complex(x,y) for t,x,y,_ in raw}
courses, bounded = [], []
for j, v in paths.items():
    for t in range(0, max(v)+1,10):
        if not {t-20,t-10,t,t+10}.issubset(v):
            continue
        chosen = min(((abs(w[t]-v[t]),i) for i,w in paths.items() if
                      i!=j and t in w and t-10 in w),default=None)
        if chosen is None:
            continue
        r,i = chosen
        a,b,c = [v[k]-v[k-10] for k in [t-10,t,t+10]]
        if r<50 or min(abs(a),abs(b),abs(c))<5:
            continue
        bearing = np.angle((paths[i][t]-v[t])/b)
        if abs(math.sin(bearing)) < .25:
            continue
        increase = r-abs(paths[i][t-10]-v[t-10])
        away = int(increase>=5)
        # Independent check of the illustrative 2 m error bound.
        # Each displacement has at most 4 m error. Each range change has 8 m.
        if r>=54 and min(abs(a),abs(b))>=9 and (increase < -3 or increase >= 13):
            margin = min(abs(bearing), math.pi-abs(bearing))-math.asin(.25)
            if margin>=math.asin(4/abs(b))+math.asin(4/r):
                bounded.append(away)
        actual = math.degrees(np.angle(c/b))
        base = max(-22.5,min(22.5,math.degrees(np.angle(b/a))/2))
        delta = math.copysign(5.,bearing)*away
        courses.append([away,actual**2,change(actual,base)**2,change(actual,base+delta)**2,
                        change(actual,delta)**2])
z = np.array(courses)
track = report("tracks.json")["all"]
assert len(z)==track["n"] and sum(z[:,0])==track["opening"]
assert max(abs(z.mean(0)[1:4]-[track[k] for k in ("straight","history","geometry")]))<1e-8
assert abs(z[z[:,0]==1,4].mean()-report("stress.json")["bahamas"]["steer"])<1e-8
print("Track windows",len(z),"separating",int(z[:,0].sum()),"all geometry means agree")

bench = report("stress.json")["bahamas"]
assert (len(bounded), sum(bounded)) == (bench["guard_all"], bench["guard_separating"])
print("With 2 m per point",len(bounded),"remain,",sum(bounded),"separating")
for name in ("season","heading"):
    readings = defaultdict(dict)
    for r in read_csv(DATA/(name+"-windows.csv")):
        readings[r["recording"],r["whale"]][int(r["window"])] = float(r["bearing"])
    counts = defaultdict(lambda:[0,0,0])
    signed = defaultdict(list)
    for pair in read_csv(DATA/(name+"-pairs.csv")):
        file = pair["recording"]
        day = file.split(".")[1][:8]
        for first,second in (("a","b"),("b","a")):
            a,b = [readings[file,pair["whale_"+k]] for k in (first,second)]
            for j in a.keys() & b.keys():
                if j-1 not in a or not {j-1,j+1,j+2}.issubset(b):
                    continue
                u,v = deg(a[j-1]-b[j-1]), deg(a[j]-b[j])
                if u*v<=0 or min(abs(u),abs(v))<15 or max(abs(u),abs(v))>165:
                    continue
                side = 1 if u>0 else -1
                slack = min(-side*deg(b[j]-b[j-1]),abs(v)-abs(u))
                if slack>0:
                    signed[day].append((side*deg(b[j+1]-b[j]),side*deg(b[j+2]-b[j+1])))
                if min(abs(u),abs(v))>=16 and max(abs(u),abs(v))<=164:
                    counts[day][int(slack>-.25)+int(slack>.25)] += 1
    published = report("stress.json")["angles"][name]
    back = np.mean([np.mean(v,axis=0) for v in signed.values()],axis=0)
    assert max(abs(back-[published[k]["mean"] for k in ["shared","later"]]))<1e-8
    direct = np.mean([.25*x/(x+2*y) for _,x,y in counts.values() if x+y])
    assert abs(direct-published["artifact"]["mean"])<1e-8
    assert len(signed)==published["shared"]["dates"]
    assert sum(map(len,signed.values()))==published["shared"]["n"]
    print(name,len(signed),"dates,",sum(map(len,signed.values())),"trials, induced effect",round(direct,6))
