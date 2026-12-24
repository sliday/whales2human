"""Rebuild per-click peak measurements with the pinned #1399 extractor."""
import csv
from contextlib import redirect_stdout
from pathlib import Path
import runpy
import sys
import io
import numpy as np

here = Path(__file__).resolve().parent
sys.argv = [str(here/'id_pulse.py'),sys.argv[1],str(here/'id_waveform.py')]
with redirect_stdout(io.StringIO()):
    p = runpy.run_path(sys.argv[0])


def peak(v):
    j = int(np.argmax(v))
    integer = int(p['lags'][j])
    shift = 0.
    if 0 < j < len(v)-1:
        a,b,c = v[j-1:j+2]
        if a-2*b+c < 0:
            shift = .5*(a-c)/(a-2*b+c)
    return integer,integer+shift


with (here/'id-pooledlag-features.csv').open() as f:
    rows = [r for r in csv.DictReader(f) if r['label'] in ('5560','5561')
            and r['day'] in ('2005-01-23','2005-02-03','2005-02-17')]
assert len(rows)==102
with (here/'id-microtime-peaks.csv').open('w') as f:
    out = csv.writer(f,lineterminator='\n')
    out.writerow(['clip','click','integer','refined','early','mean_refined'])
    for row in rows:
        i = int(row['clip'])
        x = p['g']['audio'][i]
        ks = list(p['peaks'](i))
        curves = np.array([p['curve'](x[k-88:k+353]) for k in ks])
        base,mean_refined = peak(curves.mean(0))
        assert base == float(row['x39'])
        for j,(k,v) in enumerate(zip(ks,curves),1):
            early = peak(p['curve'](x[k-1411:k-970]))[1]
            out.writerow([i,j,*peak(v),early,mean_refined])
