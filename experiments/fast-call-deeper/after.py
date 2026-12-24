"""after.py S04_DIR: post hoc. One echo path through every call of the wearer in a clip with fast calls,
with 74 blanked bins (frozen program) and with 75 (the words of the plan)."""
import inspect
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
import soundfile as sf
import echo_depth as E
import score as S

words = dict(E.__dict__)
exec(inspect.getsource(E.rows).replace("q + 60]", "q + 61]"), words)
for name in ["sw140a_Coda_16"] + [f"sw143a_Coda_{i}" for i in (1, 3, 4, 5, 6)]:
    x, fs = sf.read(f"{sys.argv[1]}/{name}.flac")
    every = list(S.sheet(f"{sys.argv[1]}/{name}.xls"))
    own = sorted((q[2] for q in every if len(q[2]) >= 3 and q[2][-1] < len(x) / fs - .4 and q[0] == 1), key=lambda c: c[0])
    t = np.array([c[0] for c in own])
    for bins, rows in ((74, E.rows), (75, words["rows"])):
        s, tau = E.path(rows(x, fs, own, [v for q in every for v in q[2]]), t)
        print(name, bins, f"contrast {s:.2f}", "seconds:metres", *(f"{a - t[0]:.0f}:{b * E.METRES:.0f}" for a, b in zip(t, tau)))
