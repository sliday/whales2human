"""The 28 rests of the plan, and every whole stretch of a tag off the whale, against 100 copies that keep spectra, axes and gusts

("both" of shape_off.py). Usage: shape_rests.py S06_DIR [TAG ...]
"""
import importlib.util
import pathlib
import sys

import numpy as np

here = pathlib.Path(__file__)
spec = importlib.util.spec_from_file_location("shape_off", here.with_name("shape_off.py"))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
s = m.s
for tag in sorted(f.name[:9] for f in pathlib.Path(sys.argv[1]).glob("sw*prh*.mat")):
    rests = s.HELD.get(tag, [])
    if len(sys.argv) > 2 and tag not in sys.argv[2:]:
        continue
    m.rng = np.random.default_rng(31)
    fs, A, p = s.load(sys.argv[1], tag)
    rise = m.o.final_rise(p, A, fs)
    jobs = [("rest", a, d) for a, d in rests] + ([("off", rise[0] + 60, rise[1] - rise[0])] if rise else [])
    for kind, a, d in jobs:
        hp = s.band(A[int((a + 60) * fs):int((a + d - 60) * fs)], fs)
        e = s.envelope(hp, fs)
        t = s.beat(e, fs)[1]
        real = s.shape(hp, e, fs, t)[1]
        null = []
        for _ in range(100):
            h = m.both(hp, fs)
            x = s.shape(h, s.envelope(h, fs), fs, t)
            null.append(x[1] if x else 0)
        print(f"{kind} {tag} at {int(a)}: r {real:.2f}, copies {np.mean(null):.2f}, best of 100 {max(null):.2f}, {'above all' if real > max(null) else 'not above'}", flush=True)
