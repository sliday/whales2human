"""Historical acoustic checks only. Run beside recognition_donors.py with the data directory."""
import hashlib
import runpy
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from math import fsum
from pathlib import Path
from statistics import fmean

PIN = 'ea276c466c0a7eac9458a04a1a34658388a8f12f07753d868b5d3771cab3f3ee'
NAMES = ('H-F', 'G-F', 'H-G', 'H-D', 'D-F')


def check_dates(module, donors):
    for minimum in (1, 7):
        output = list(module['validate'](donors, minimum))
        errors = [scores for _,_,scores,_ in output]
        averages = tuple(fmean(values) for values in zip(*errors))
        held = sum(count for _,_,_,count in output)
        print('minimum', minimum, 'dates', len(output), 'held', held, 'of', len(donors)*19)
        print('Brier p f d g', *(f'{x:.12f}' for x in averages))
        for index,name in enumerate(('f','d','g'),1):
            delta = [loss[index]-loss[0] for loss in errors]
            without = [(fsum(delta)-x)/(len(delta)-1) for x in delta]
            print(name, 'minus p', f'{fmean(delta):.12f}', 'better dates', sum(x>0 for x in delta),
                  'omit one scored date range', min(without), max(without))
        if minimum == 1:
            print('historical gate', averages[0] < min(averages[1],averages[3]), flush=True)


def residuals(p,f,d,g):
    return p-f, g-f, p-g, p-d, d-f


def budget(module, donors):
    # Uniform draw from all historical calls, no held-out labels.
    sums = [Counter() for _ in range(4)]
    sizes = [Counter() for _ in range(4)]
    labels = []
    for _,ticks,hit in donors:
        key = (*ticks[:2],len(ticks)==4)
        end = ticks[-1] if len(ticks)==4 else 0
        keys = (key,key+((end+3)//4,),key+(end,),ticks)
        labels.append(keys)
        for k,s,n in zip(keys,sums,sizes):
            s[k] += hit
            n[k] += 1
    for name,s,n in zip('FDGT',sums,sizes):
        mixed = [k for k in n if 0 < s[k] < n[k]]
        print(name, 'cells/mixed/donors in mixed', len(n),len(mixed),sum(n[k] for k in mixed))
    total = len(donors)
    model = module['Observer'](donors)
    q = [Counter() for _ in NAMES]
    pure = [Counter() for _ in range(3)]
    occupied = {}
    noise = F(0)
    for (_,ticks,hit),keys in zip(donors,labels):
        levels = [F(s[k],n[k]) for k,s,n in zip(keys,sums,sizes)]
        # T is the conditional mean given the entire tick sequence.
        T = levels.pop()
        noise += (hit-T)**2
        r = residuals(F(hit),*levels)
        terminal = residuals(T,*levels)
        # One trajectory per donor, plus its final complete first-five state.
        path = model.trace(ticks, horizon=37)
        m = [residuals(x.p,x.f,x.d,x.g) for x in path]
        assert all(not any(u) for u in m[:ticks[1]])
        for age,x in enumerate(path):
            prefix = age,tuple(t for t in ticks if t<=age)
            occupied[prefix] = x
            for k,table in enumerate(pure):
                table[prefix,keys[k]] += 1
        for i,value in enumerate(r):
            q[i]['raw'] += value**2
            q[i]['terminal'] += terminal[i]**2
            for age,u in enumerate(m):
                q[i][age] += u[i]**2
                q[i]['delta'] += (u[i]-m[max(0,age-8)][i])**2
    print('H-T variance', noise/total, float(noise/total))
    for i,table in enumerate(pure):
        divided = {prefix for (prefix,key),n in table.items() if n<sizes[i][key]}
        whole = occupied.keys()-divided
        assert all(occupied[t].p == occupied[t][i+1] for t in whole)
        print('FDG'[i], 'whole-group prefixes',len(whole))
    for name,row in zip(NAMES,q):
        # j = 0,1 contribute zero. The 38 remaining increments telescope.
        assert row[0]==0 and all(row[j]<=row[j+1] for j in range(37))
        assert row['delta']==sum(row[j] for j in range(30,38))
        assert row[37]<=row['terminal']<=row['raw']
        assert row[24]==row['terminal']  # Empirical result for this specific donor law.
        v, exposure = row['raw']/total, row['delta']/total
        print(name, 'variance', v, float(v), 'exposure', exposure, float(exposure),
              'raw upper', float(8*v), 'terminal variance',float(row['terminal']/total))
    assert q[0]['raw']==q[1]['raw']+q[2]['raw']
    assert q[0]['raw']==q[3]['raw']+q[4]['raw']
    assert q[0]['delta']==q[1]['delta']+q[2]['delta']
    print('split exposure share',float(q[2]['delta']/q[0]['delta']))


def main(data):
    file = Path(__file__).with_name('recognition_donors.py')
    if file.is_symlink() or hashlib.sha256(file.read_bytes()).hexdigest()!=PIN:
        raise ValueError('Check donor module revision')
    module = runpy.run_path(str(file))
    donors, flow = module['load'](data)
    print(dict(flow), flush=True)
    check_dates(module, donors)
    budget(module, donors)


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Run without optimization')
    main(Path(sys.argv[1]))
