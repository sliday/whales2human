"""Post hoc receiver-frame directions for the two orthogonal lag baselines."""
import csv
import hashlib
import sys
from collections import defaultdict
from itertools import product
from math import sqrt, asin, degrees
from pathlib import Path

path = Path(sys.argv[1])
assert hashlib.sha256(path.read_bytes()).hexdigest() == '5096d1f1d64751c4dd18790931bc7a51c66b7ebc4cf42e0e3725a560ed0e6831'
groups = defaultdict(dict)
with path.open() as f:
    for r in csv.DictReader(f):
        if r['shift'] == '0':
            groups[r['day']][int(r['sample'])] = r


def projection(r, speed):
    return (int(r['lag12'])*speed/(16000*.5*sqrt(2)), int(r['lag34'])*speed/(16000*.5))


def radius2(r, speed, epsilon):
    a,b = (max(0,abs(int(r[k]))-epsilon) for k in ('lag12','lag34'))
    return (a*a/2+b*b)*(speed/(16000*.5))**2


def pairs(marks):
    late = [t for t,x in marks.items() if not int(x['early'])]
    edges = sorted((b-a,a,b) for a,b in product(late,repeat=2) if 0<b-a<=4000
                   and marks[a]['group']!=marks[b]['group'])
    used = set()
    for _,i,j in edges:
        if {i,j}.isdisjoint(used):
            used.update((i,j))
            yield marks[i],marks[j]


def minimum_angle(a,b,c,epsilon):
    # Euclidean distance between projection boxes is a lower bound
    # on the chord of any two feasible unit vectors in three dimensions.
    dx,dy = [max(0,abs(int(a[k])-int(b[k]))-2*epsilon) for k in ('lag12','lag34')]
    chord = sqrt(dx*dx/2+dy*dy)*c/(16000*.5)
    return degrees(2*asin(min(1,chord/2)))


if len(sys.argv)==3:
    with Path(sys.argv[2]).open('x') as f:
        w = csv.writer(f)
        w.writerow(('day','sample','p12','p34','normal_plus','normal_minus','fits_half_sample'))
        for day, marks in sorted(groups.items()):
            for t,r in sorted(marks.items()):
                x,y = projection(r,1500)
                z2 = 1-x*x-y*y
                z = [sqrt(z2),-sqrt(z2)] if z2>=0 else ['','']
                w.writerow([day,t,x,y,*z,int(radius2(r,1500,.5)<=1)])

print('speed epsilon pool marks feasible close_pairs both_feasible distinct min_angle_deg')
for speed in (1450,1500,1550):
    for err in (0,.5,1):
        for day in [*sorted(groups),'all'] if speed==1500 else ['all']:
            days = [d for d in groups if day in (d,'all')]
            marks = [r for d in days for r in groups[d].values()]
            good = lambda r: radius2(r,speed,err)<=1
            tests = [p for d in days for p in pairs(groups[d])]
            angles = [minimum_angle(a,b,speed,err) for a,b in tests if good(a) and good(b)]
            print(speed,err,day,len(marks),sum(map(good,marks)),len(tests),len(angles),
                  sum(a>0 for a in angles),round(min(angles),2) if angles else '-')
