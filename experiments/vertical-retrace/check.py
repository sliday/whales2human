"""Independent unshifted recount by binning each mark onto twenty-second ticks."""
from collections import Counter
from math import ceil, isfinite
from statistics import mean
import sys

clock = dict(sw02_254a=40164, sw02_254b=37731, sw02_254c=38055,
             sw03_253a=0, sw03_253b=582.55, sw03_253c=2363.91,
             pm10_222a=44400, pm10_222b=45360, pm10_228a=36960, pm10_228b=43560)
marks = {k:{} for k in clock}
with open(sys.argv[1]) as f:
    next(f)
    for line in f:
        _,s,k,z = line.replace('"','').split()
        if k in clock and s != 'NA' and z != 'NA':
            t = float(s)+clock[k]
            if isfinite(t) and isfinite(float(z)) and (k[2:4]!='02' or t>=55200):
                marks[k][t] = float(z)

depth, count, run = {}, Counter(), {}
for k, data in marks.items():
    last = -float('inf')
    for t in sorted(data):
        if t-last >= 480:
            start = t
        last = t
        tick = ceil(t/20)*20
        count[k,ceil(t/60)*60] += 1
        if tick-t <= 5:
            depth[k,tick] = data[t]
            run[k,tick] = start


def travel(k,t):
    steps = [depth[k,u]-depth[k,u-20] for u in (t-40,t-20,t)]
    return min(sum(max(0,x) for x in steps),sum(max(0,-x) for x in steps))


for day in sorted({k[:-1] for k in clock}):
    values = []
    for a in clock:
        for b in clock:
            if a == b or a[:-1]!=day or b[:-1]!=day:
                continue
            pending = []
            for t in range(0,int(max(marks[b]))+1,120):
                if min(depth.get((k,u),0) for k in (a,b) for u in (t,t-60))<100:
                    continue
                if not all((b,u) in depth for u in range(t-120,t,20)):
                    continue
                candidates = [s for s in pending if s>=t-900
                              and abs(count[a,t]-count[a,s])>=10
                              and abs(count[b,t]-count[b,s])<=20
                              and all(run[k,t]==run[k,s] and abs(depth[k,t]-depth[k,s])<=100
                                      and abs((depth[k,t]-depth[k,t-60])-
                                              (depth[k,s]-depth[k,s-60]))<=30 for k in (a,b))]
                if not candidates:
                    pending.append(t)
                    continue
                s = max(candidates)
                pending.remove(s)
                h,l = sorted([s,t],key=lambda u:-count[a,u])
                try:
                    values.append((travel(b,h+60)-travel(b,h))-(travel(b,l+60)-travel(b,l)))
                except KeyError:
                    pass
    print(day,len(values),mean(values) if values else None)
