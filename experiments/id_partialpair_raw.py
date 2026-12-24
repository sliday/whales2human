"""Reproduce the 24 #1511 pairs and audit surviving click windows."""
from collections import Counter
from contextlib import redirect_stdout
import csv
from hashlib import sha256
import io
from pathlib import Path
import runpy
import sys

here = Path(__file__).resolve().parent
anchors = Path(sys.argv[2])/'id-sharedmarks-anchors.csv'
assert sha256(anchors.read_bytes()).hexdigest()=='5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69'
with anchors.open() as f:
    marks = list(csv.DictReader(f))
with redirect_stdout(io.StringIO()):
    g = runpy.run_path(str(here/'id_coincident.py'))
    pairs = list(g['select'](g['links'],True))
assert len(pairs)==24 and len({c for i,j,_,_ in pairs for c in (i,j)})==48
lookup = {(int(r['clip']),int(r['local'])):r for r in marks}
counts = Counter(r['window'] for r in marks)
clock = {int(r['clip']):int(r['component']) for r in marks}
with (here/'id-partialpair-input.csv').open('w') as f:
    out = csv.writer(f,lineterminator='\n')
    out.writerow(['clip','component','partner','anchors','lag','repeated'])
    selected = {}
    for i,j,a,b in pairs:
        assert clock[i]==clock[j]
        def times(c,x):
            return [k+int(lookup[c,k]['offset']) for k in x]
        assert min(abs(u-v) for u in times(i,a) for v in times(j,b))>441
        for c,h,x in ((i,j,a),(j,i,b)):
            repeated = sum(counts[lookup[c,k]['window']]>1 for k in x)
            selected[c] = (h,len(x),g['features'](c,x)[2],repeated)
    for i in sorted(clock):
        out.writerow([i,clock[i],*selected.get(i,('','','',''))])
