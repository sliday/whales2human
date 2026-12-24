"""Image method for two single-receiver examples and a separate array check."""
from pathlib import Path
from collections import defaultdict
from statistics import mean
from math import sqrt, hypot
import csv
import hashlib
import sys

for samples in [3526,4382]:
    h = 40
    d = 1500*samples/256000
    ranges = []
    for z in (20,100):
        r = sqrt((4*h*h-d*d)*(4*z*z-d*d))/(2*d)
        replay = (hypot(r,z+h)-hypot(r,z-h))*256000/1500
        print('samples',samples,'depth',z,'horizontal',round(r,4),'replay',round(replay,6))
        assert abs(replay-samples) < .01
        ranges.append(r)
    assert abs(ranges[1]-ranges[0])>1

path = Path(sys.argv[1])
assert hashlib.sha256(path.read_bytes()).hexdigest() == 'f4b9157ae8ef92ea8d8648e6f2d140e4404afef1535514aae50cf602ec96e533'
files = defaultdict(dict)
with path.open() as f:
    for r in csv.DictReader(f):
        files[r['file']][r['train']] = r


def overlap(a,b):
    return (min(round(1000*float(x['end_s'])) for x in (a,b)) -
            max(round(1000*float(x['start_s'])) for x in (a,b))) >= 10000


def az(a,b):
    delta = round(10*float(a['azimuth_deg']))-round(10*float(b['azimuth_deg']))
    return abs((delta+1800)%3600-1800)/10


def period(x):
    return round(float(x['interval_s'])*10000)


daily = defaultdict(list)
best_hits = defaultdict(list)
total = tilted = short = alone = higher = used = 0
for name, trains in files.items():
    day = name.split('.')[1][:8]
    for x in trains.values():
        if x['echo']!='yes':
            continue
        total += 1
        if x['tilt_uncertain']!='0':
            tilted += 1
            continue
        p = trains[x['echo_of']]
        assert p['echo']=='no'
        if not overlap(x,p):
            short += 1
            continue
        controls = [v for v in trains.values() if v['echo']=='no' and v!=p and overlap(x,v)]
        if not controls:
            alone += 1
            continue
        rival = min(controls,key=lambda v:(abs(period(x)-period(v)),int(v['train'])))
        a,b = az(x,p),az(x,rival)
        daily[day].append((a,b))
        best_hits[day].append(any(az(x,v)<=5 for v in controls))
        used += 1
        higher += int(a<=5 and float(x['elevation_deg'])>float(p['elevation_deg']))
print('total tilted short no_rival scored days higher_within_5',total,tilted,short,alone,used,len(daily),higher)
for d,z in sorted(daily.items()):
    print(d,len(z),sum(a<=5 for a,b in z),sum(b<=5 for a,b in z))
for cut in (2,5,10):
    v = {d:[mean(q<=cut for q in col) for col in zip(*z)] for d,z in daily.items()}
    print(cut,'totals',*[sum(q<=cut for q in col) for col in zip(*sum(daily.values(),[]))])
    print('equal date',*[round(mean(x),6) for x in zip(*v.values())])
    diff = {d:x-y for d,(x,y) in v.items()}
    omit = [mean(b for d,b in diff.items() if d!=j) for j in v]
    print('omit range',round(min(omit),6),round(max(omit),6))
    rest = [b for d,b in diff.items() if not '20191028'<=d<='20191104']
    print('omit dense block',len(rest),round(mean(rest),6))
print('post hoc any competitor at 5 degrees',sum(map(sum,best_hits.values())),
      'equal date',round(mean(mean(v) for v in best_hits.values()),6))
