"""Check lower issue volume and temporal tolerance using the saved proposals."""
import csv
from pathlib import Path

with Path(__file__).with_name('id-phasebank-decisions.csv').open() as f:
    data = [r for r in csv.DictReader(f) if r['stage']!='calibration']


def matched(group,clock,n):
    if not n:
        return 0
    gaps = [float(r['gap']) for r in group]
    cut = sorted(gaps,reverse=True)[n-1]
    assert cut>0
    p = (n-sum(g>cut for g in gaps))/gaps.count(cut)
    return sum((p if g==cut else int(g>cut)) for r,g in zip(group,gaps)
               if r[clock] and r['best']==r[clock])


def agrees(r,clock,ms=3,shift=0):
    difference = int(r['best'])-int(r['query'])
    return abs(difference-48*(int(r[clock+'_ms'])+shift))<=48*ms


for stage in ('next','later'):
    for day in ('20240512','20240613'):
        group = [r for r in data if r['stage']==stage and r['stamp'].startswith(day)]
        def issued(method):
            return {(r['stamp'],r['query']):r for r in group
                    if r['method']==method and r['issued']=='1'}
        wave,spec = issued('wave'),issued('spectrum')
        both = wave.keys() & spec.keys()
        same = {k for k in both if wave[k]['best']==spec[k]['best']}
        print(stage,day,'wave spectrum both same',len(wave),len(spec),len(both),len(same))
        for clock in ('fixed','local'):
            extra = sum(agrees(r,clock) for k,r in wave.items() if k not in same)
            print(clock,'wave agreements absent from frozen spectrum',extra)
            for m in ('wave','spectrum','scrambled'):
                answers = list(issued(m).values())
                total = 0
                for stamp in sorted({r['stamp'] for r in group}):
                    sub = [r for r in group if r['method']==m and r['stamp']==stamp]
                    total += matched(sub,clock,sum(s==stamp for s,q in wave))
                strict = sum(agrees(r,clock,1) for r in answers)
                shifts = [sum(agrees(r,clock,3,h) for r in answers)
                          for h in (-1000,-500,500,1000)]
                print(m,'matched agreements, original within 1 ms, shifts',total,strict,shifts)
