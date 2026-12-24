"""Diagnostic level separability and fixed shifts on the frozen 27 pairs."""
from collections import Counter
import csv
from pathlib import Path
import runpy

import numpy as np
import soundfile as sf

here = Path(__file__).resolve().parent
p = runpy.run_path(str(here/'id_partitiontag.py'))
root = p['root']
m = p['m']
m['verify'](root)
roles = {r['line']:r for r in m['load_rows'](root/m['S19A_NAME'])}
with (here/'id-partitiontag-support.csv').open() as f:
    rows = [r for r in csv.DictReader(f) if not any(int(r[k]) for k in ('clipped','constant','repeated','copy'))]
out = []
for r in rows:
    x,fs = sf.read(root/'S07'/(r['clip']+'.wav'))
    frames = np.fromstring(r['frames'],sep=' ',dtype=int)
    y = r['truth']
    a,b = [roles[int(r[key])] for key in ('line1','line2')]
    assert a['start']<b['start'] and r['roles'] in ('WO','OW')
    # First retained mark need not be the first mark of the earlier row.
    owner = next(c for i,c in m['join_clips'](list(roles.values())) if i==int(r['clip']))
    origin = owner['start']-.5
    first = min((a,b),key=lambda c:min(abs((c['t']-origin)*fs-frames[0])))
    wearer = np.array([label==('A' if first['role']=='W' else 'B') for label in y])
    for shift in (0,-1,1):
        idx = frames[:,None]+np.arange(-240,960)+120*shift
        assert idx.min()>=0 and idx.max()<len(x)
        cuts = x[idx].transpose(2,0,1)
        if shift==0:
            level = np.array([p['feature'](z,'level')[:,0] for z in cuts])
            high = level[:,wearer].min(1)>level[:,~wearer].max(1)
            low = level[:,wearer].max(1)<level[:,~wearer].min(1)
            separated = int(np.all(high|low))
            ordered = [p['mask'](u.argsort().argsort()>=4) if np.sort(u)[3]!=np.sort(u)[4]
                       else '-' for u in level]
            sorted_status = p['status'](*ordered,y)
            assert separated==(sorted_status=='both')
        row = dict(clip=r['clip'],cluster=r['cluster'],shift=shift,clipped=int(abs(cuts).max()>=.999),
                   separate=separated,quieter=int(low.sum()),sorted_original=sorted_status)
        for key in ('spectrum','level'):
            for n in (127,35):
                u,v = [p['choose'](p['feature'](z,key),n==35) for z in cuts]
                row[key+str(n)] = p['status'](u,v,y)
        out.append(row)
p['save']('control',out)
for shift in (0,-1,1):
    sub = [r for r in out if r['shift']==shift]
    print('shift',shift,'n',len(sub),'clip',sum(r['clipped'] for r in sub))
    for group in ((None,0,1) if not shift else (None,)):
        sample = [r for r in sub if group is None or group==r['separate']]
        print('separated',group,'n',len(sample))
        if not shift:
            print('quieter channels',sum(r['quieter'] for r in sample))
        for key in (('sorted_original',) if not shift else ())+('spectrum127','level127','spectrum35','level35'):
            rates = [np.mean([r[key]=='both' for r in sample if r['cluster']==c])
                     for c in sorted({r['cluster'] for r in sample})]
            print(key,dict(Counter(r[key] for r in sample)),round(np.mean(rates),6) if rates else None)
