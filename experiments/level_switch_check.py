"""Independent nominal recount using a merged event stream, after main replay."""
from collections import deque
from fractions import Fraction
import sys

events = set()
for line in open(sys.argv[1]):
    if '"pm13_061' in line:
        _, t, tag, z = line.split()
        name = tag[-2]
        events.add((Fraction(t)+(2700 if name=='b' else 0), name, Fraction(z)))
windows = {k:deque(maxlen=11) for k in 'ab'}
ticks = {}
for time, name, z in sorted(events | {(t,'tick',0) for t in range(
        0,int(max(events)[0])+31,30)}):
    if name != 'tick':
        windows[name].append((time,z))
        continue
    for k, w in windows.items():
        if not w or time-w[-1][0] > 2:
            continue
        gaps = [w[j+1][0]-w[j][0] for j in range(len(w)-1)]
        cue = None
        if len(gaps)==10 and all(1 <= 10*x <= 20 for x in gaps):
            cue = 10*sorted(gaps[5:])[2] <= 9*sorted(gaps[:5])[2]
        ticks[k,time] = w[-1][1], cue

loss = [0,0,0]
n = missing = 0
missing_cue_risks = []
for (k,t), (z,own) in sorted(ticks.items()):
    a = 'a' if k=='b' else 'b'
    try:
        old, mid = ticks[k,t-60][0], ticks[k,t-30][0]
        c, s = ticks[a,t][1], ticks[a,t-120][1]
    except KeyError:
        continue
    if None in (own,c,s) or min(old,mid,z)<100:
        continue
    sign = 1 if z>mid else -1
    if min(sign*(z-mid), sign*(mid-old))<3:
        continue
    risk = 10+15*(own or abs(mid-old)>=2*abs(z-mid))
    if (k,t+30) not in ticks:
        if c:
            missing_cue_risks.append(risk)
        missing += 1
        continue
    n += 1
    y = sign*(z-ticks[k,t+30][0]) >= 3
    for j, add in enumerate([0,c,s]):
        loss[j] += (risk+15*add-100*y)**2
    if c or y:
        print(k,t-(2700 if k=='b' else 0),c,y)
print(n,missing,loss)
assert (n,missing,loss)==(35,12,[32125,30700,33700])

# Post hoc bounds for the gain if every missing outcome were observed.
# Non-cue outcomes contribute zero because both forecasts coincide.
print("missing cue baseline risks (%)", missing_cue_risks)
for y in [0, 100]:
    extra = sum((y-p)**2 - (y-p-15)**2 for p in missing_cue_risks)
    print("all missing cues reverse" if y else "none reverse",
          (loss[0]-loss[1]+extra)/(10000*(n+missing)))
