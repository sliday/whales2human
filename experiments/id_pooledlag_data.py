"""Rebuild derived profile rows using the published anchors and exact-overlap screen."""
import csv
from pathlib import Path
import runpy
import sys
import io
from contextlib import redirect_stdout
import numpy as np
here = Path(__file__).parent.resolve()
sys.path.insert(0,str(here))
from id_cepstrum import profile
from id_verifier import features

sys.argv = [str(here/'id_pair.py'),sys.argv[1],str(here/'id_waveform.py'),str(here/'id_pulse.py')]
with redirect_stdout(io.StringIO()):
    data = runpy.run_path(sys.argv[0])
p,g = data['p'],data['g']
ids = set(g['idx'])
shared = set()
w = g['w']
for i in ids:
    x = g['audio'][i]
    s = np.r_[0,np.cumsum(x*x)]
    energy = s[w:]-s[:-w]
    pos = np.searchsorted(g['keys'],energy)
    for k in np.flatnonzero(np.r_[g['keys'],-1][pos]==energy):
        for j,h in g['blocks'][energy[k]]:
            if j in ids and i!=j and np.array_equal(x[k:k+w],g['audio'][j][h:h+w]):
                shared.update([i,j])
assert len(ids)==231 and len(shared)==105
with (here/'id-pooledlag-features.csv').open('w',newline='') as f:
    out = csv.writer(f,lineterminator='\n')
    out.writerow(['clip','day','label','type','clean',*[f'x{i}' for i in range(40)],*[f'c{i}' for i in range(30)]])
    for n,(i,row) in enumerate(zip(g['idx'],features(p))):
        kind = data['types'][g['links'][i][0]]
        out.writerow([i,p['days'][n],p['y'][n],kind,int(i not in shared),*row,*profile(p,i,-88)])
