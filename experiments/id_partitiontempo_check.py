"""Check temporal features over every split, including singleton and label swaps."""
from itertools import product
from pathlib import Path
import runpy

import numpy as np

module = runpy.run_path(str(Path(__file__).with_name('id_partitiontempo.py')))
t = np.array([-.31, -.13, -.09, 0., .03, .14, .26])
for mask in product((False, True), repeat=7):
    if len(set(mask)) < 2:
        continue
    g = np.array(mask)
    a, b = np.flatnonzero(g), np.flatnonzero(~g)
    p, q = np.log(np.diff(t[a])), np.log(np.diff(t[b]))
    expected_o = [min(len(a),len(b)), sum(v!=w for v,w in zip(mask, mask[1:])),
                  abs(a.mean()-b.mean())]
    expected_w = [sum(len(x)*x.var() for x in (p,q) if len(x))/5,
                  abs(p.mean()-q.mean()) if len(p)*len(q) else 0,
                  abs(np.ptp(t[a])-np.ptp(t[b]))/np.ptp(t)]
    out = module['features'](None, t, g)
    np.testing.assert_allclose(out['O'], expected_o, atol=1e-14)
    np.testing.assert_allclose(out['W'], expected_w, atol=1e-14)
np.testing.assert_equal(module['select'](np.array([.1,.2,.3,.2]),2), [0,.5,1,.5])
print('All 126 masks and budget ties verified')
