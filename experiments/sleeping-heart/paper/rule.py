"""After a question in review: why do counts of windows of 240 s with a beat differ between programs? Usage: python3 -I rule.py S06_DIR

One set of 2,000 shuffled copies for every window. Both rules are then applied to sets of 100 drawn from them, 2,000 times:
above the highest of 100 (consistency.py, masking.py, offwhale.py) and above numpy's quantile .99 of 100, which is
next to the second highest (after.py). Also the plain share of copies that are as high.
"""
import importlib.util
import pathlib
import re
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("offwhale", pathlib.Path(__file__).resolve().parents[1] / "offwhale.py")
o = importlib.util.module_from_spec(spec)
spec.loader.exec_module(o)
s, rng = o.s, np.random.default_rng(21)


def look(a, fs):
    e = s.envelope(s.band(a, fs), fs)
    h = s.beat(e, fs)[0]
    return np.array([s.beat(s.shuffled(e, fs, rng), fs)[0] >= h for _ in range(2000)])


def show(word, v):
    n = np.zeros((2000, 2), int)
    for x in v:
        k = x[rng.integers(2000, size=(2000, 100))].sum(1)  # copies as high as the window among 100
        n[:, 0] += k == 0
        n[:, 1] += k <= 1
    q = lambda i: f"{n[:, i].mean():.1f} (95% of draws {np.quantile(n[:, i], .025):.0f} to {np.quantile(n[:, i], .975):.0f})"
    print(f"{word}: {len(v)} windows | above the highest of 100: {q(0)} | above the second highest: {q(1)} | fewer than 1 in 100 of 2,000 copies as high: {sum(x.mean() < .01 for x in v)}", flush=True)


rest, off = [], []
for tag, rests in o.SLEEP.items():
    fs, A, p = s.load(sys.argv[1], tag)
    w, m, mine = int(240 * fs), np.zeros(len(p), bool), []
    for a, d in rests:
        m[int(a * fs):int((a + d) * fs)] = True
    for i in range(0, len(p) - w, w):
        if m[i:i + w].all():
            mine.append(look(A[i:i + w], fs))
    show(tag, mine)
    rest += mine
show("all at rest", rest)
for path in sorted(pathlib.Path(sys.argv[1]).glob("sw*prh*.mat")):
    fs, A, p = s.load(sys.argv[1], re.match(r"(sw\d\d_\d+[a-d])", path.name)[1])
    rise = o.final_rise(p, A, fs)
    if rise:
        off += [look(A[int(a * fs):int((a + 240) * fs)], fs) for a in np.arange(rise[0] + 120, rise[1] - 240, 240)]
show("off the whale", off)
