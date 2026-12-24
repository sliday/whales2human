"""Second implementation of the T-2480 audit, using no scoring modules."""
from collections import Counter, defaultdict
import math
from pathlib import Path
import sys
import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit  # also executes the independent main audit on D, OUT, ADEON

result = audit.report("side-check.json")
data = loadmat(audit.D/"S06"/"sw15_061bprh10.mat", squeeze_me=True,
               variable_names=["A","M","Aw","Mw","head","p","pitch","roll"])
sound = audit.stereo(audit.pilot,include_wearer=True)
centres = defaultdict(list)
candidates = {}
for line, (delay, _) in sound.items():
    row = audit.pilot[line]
    j = math.floor(float(row["TsTo"])*10)
    a,b,c,d = [data[k][j] for k in ("A","M","Aw","Mw")]
    u = np.linalg.solve(np.stack([a,b,np.cross(a,b)]).T,[0,1,0])
    hx,hy,hz = u[0]*c+u[1]*d+u[2]*np.cross(c,d)
    k = (hy*c[2]-hz*c[1])/math.hypot(c[1],c[2])
    rec = row["REC"].split("_")[-1]
    role = "wearer" if float(row["Focal"]) else "other"
    if role=="wearer":
        centres[rec].append([hx,delay])
    if j<109 or j+10>=min(len(data["p"]),268300)-300:
        continue
    if max(abs(data["pitch"][[j,j+10]]))>=math.pi/3:
        continue
    features = np.r_[data["p"][[j-50,j+10]],data["pitch"][[j,j+10]],data["roll"][j+10]]
    if not np.isfinite(features).all():
        continue
    if all(abs(sum(np.exp(1j*data["head"][j+t-9:j+t+1])))>=9
           for t in (-100,-50,-20,0,10)):
        candidates[line] = (rec,role,hx,k,delay)

signs = {}
for version in ("fixed","omit_chunk"):
    passed = Counter()
    total = Counter()
    signs[version] = {}
    for line,(rec,role,hx,k,delay) in candidates.items():
        total[rec,role] += 1
        b,offset = 18.50,-.99
        if version=="omit_chunk":
            x,y = np.array([np.median(rows,axis=0) for key,rows in centres.items()
                            if key!=rec and len(rows)>=5]).T
            assert len(x)>=3 and x.var()>0
            b = np.mean((x-x.mean())*(y-y.mean()))/x.var()
            offset = y.mean()-b*x.mean()
            assert b>0
        lag = delay-offset
        # A direction requires clearing both the physical gate and the
        # entire opposing half-space, plus the wearer exclusion.
        side = 0
        if (abs(lag)<=b+1.5 and abs(lag-b*hx)>4 and abs(lag)>1.5 and k and
                ((abs(lag)-1.5)/b)**2+k**2>1):
            passed[rec,role] += 1
            side = int(math.copysign(1,lag*k))
        signs[version][line] = side
    for (rec,role),n in total.items():
        assert result[version]["chunks"][rec][role]==dict(measured=n,**{"pass":passed[rec,role]})
    for role in ("wearer","other"):
        n = sum(v for (_,k),v in total.items() if k==role)
        m = sum(v for (_,k),v in passed.items() if k==role)
        assert (n,m)==tuple(result[version]["total"][role][k] for k in ("measured","ok"))
        print(version,role,m,"of",n)

# Each trial has two possible costs. Add up the changes in cost for a
# subset of flips, individually or with the changes tied by recording.
same = Counter(same=0,uncertain=0,reversed=0)
effect, by_chunk, linear = [],defaultdict(float),[]
for (x,y,line,s),pred in zip(audit.target,audit.h,strict=True):
    assert s==signs["fixed"][line]
    new = signs["omit_chunk"][line]
    same["same" if new==s else "uncertain" if not new else "reversed"] += 1
    step = -math.copysign(5,x[1]) if abs(x[1])>=3 else 0
    active = s*step>0
    change = audit.change(y,pred)**2 - audit.change(y,pred+step)**2
    gain = -change if active else change
    effect.append(gain)
    by_chunk[audit.pilot[line]["REC"]] += gain
    residual = audit.change(y,pred)
    if active:
        assert -180<residual<180 and -180<residual-45*s<180
        linear.append(residual*s)
assert same==result["retained"]
n = len(effect)
coeff = result["bounds"]["step"]
assert abs(coeff["linear"]-2*sum(linear)/n)<1e-8
assert coeff["active_fraction"]==len(linear)/n
assert coeff["no_wrap"] and coeff["all_positive_lose"] and sum(linear)<0
print("Original rows under omitted chunk",dict(same))
base,observed,auto = audit.summary
for level,deltas in (("row",effect),("chunk",list(by_chunk.values()))):
    cases = [(0,observed)]
    for change in deltas:
        cases += [(d+1,e-change/n) for d,e in cases]
    wins = [d for d,e in cases if e<min(base,auto)-1e-10]
    best = [base-min(e for d,e in cases if d==k) for k in range(len(deltas)+1)]
    reported = result["bounds"][level]
    assert len(cases)==reported["vectors"] and len(wins)==reported["better_than_both"]
    assert min(wins,default=None)==reported["fewest"]
    np.testing.assert_allclose(best,reported["best_gain_by_number_changed"],rtol=0,atol=1e-8)
    print(level,len(wins),"of",len(cases),"beat both, fewest flips",min(wins,default=None))
print("Every positive step through 45 degrees loses on the measured sides")
