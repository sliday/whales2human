"""Reconstruct the three separated maxima at each #1399 anchor."""
from contextlib import redirect_stdout
import csv
import io
from pathlib import Path
import runpy
import sys
import numpy as np

here = Path(__file__).resolve().parent
sys.argv = [str(here/'id_pulse.py'),sys.argv[1],str(here/'id_waveform.py')]
with redirect_stdout(io.StringIO()):
    p = runpy.run_path(sys.argv[0])


def delays(curve):
    scores = curve.copy()
    selected = []
    for _ in range(3):
        j = int(np.argmax(scores))
        assert np.isfinite(scores[j])
        selected.append(int(p['lags'][j]))
        scores[max(0,j-11):j+12] = -np.inf
    return sorted(selected)


with (here/'id-pooledlag-features.csv').open() as f:
    data = [r for r in csv.DictReader(f) if r['label'] in ('5560','5561')
            and r['day'] in ('2005-01-23','2005-02-03','2005-02-17')]
assert len(data)==102
with (here/'id-peakratios-lags.csv').open('w') as f:
    out = csv.writer(f,lineterminator='\n')
    out.writerow(['clip','click','a','b','c','early_a','early_b','early_c'])
    for r in data:
        i = int(r['clip'])
        x = p['g']['audio'][i]
        curves = []
        for j,k in enumerate(p['peaks'](i),1):
            aligned = p['curve'](x[k-88:k+353])
            early = p['curve'](x[k-1411:k-970])
            curves.append(aligned)
            out.writerow([i,j,*delays(aligned),*delays(early)])
        assert p['lags'][np.mean(curves,axis=0).argmax()]==float(r['x39'])
