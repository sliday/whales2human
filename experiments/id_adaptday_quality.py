"""Rebuild split-click stability from the same raw #1407 anchors."""
from contextlib import redirect_stdout
import csv
import io
from pathlib import Path
import runpy
import sys

here = Path(__file__).resolve().parent
sys.argv = [str(here/'id_pulse.py'),sys.argv[1],str(here/'id_waveform.py')]
with redirect_stdout(io.StringIO()):
    p = runpy.run_path(sys.argv[0])
with (here/'id-pooledlag-features.csv').open() as f:
    rows = list(csv.DictReader(f))
assert len(rows)==len(p['gap'])==231
with (here/'id-adaptday-quality.csv').open('w') as f:
    out = csv.writer(f,lineterminator='\n')
    out.writerow(['clip','gap'])
    for r,i,peak,gap in zip(rows,p['g']['idx'],p['peak'],p['gap']):
        assert int(r['clip'])==i and float(r['x39'])==peak
        out.writerow([i,gap])
