"""Recompute #1535's later lags for a one-day gallery."""
from pathlib import Path
import csv
import io
import runpy
from contextlib import redirect_stdout

here = Path(__file__).parent.resolve()
with redirect_stdout(io.StringIO()):
    o = runpy.run_path(str(here/'id_outsiders.py'))
assert len(o['labels'])==13
with (here/'id-pooledlag-later.csv').open('w',newline='') as f:
    out = csv.writer(f,lineterminator='\n')
    out.writerow(['clip','label','ch1','ch2'])
    for i in sorted(o['labels']):
        lags = []
        for c in (0,1):
            audio = o['resample_poly'](o['audio'][i,c].astype(float),147,320)
            lags.append(o['peak'](audio,o['times'][i,c],o['linked'][i],44100))
        out.writerow([i,o['labels'][i],*lags])
