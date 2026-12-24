"""After the second review: zero of the roll taken on the whale, spin bouts, the start of the record. Usage: onwhale.py DIR

attack.py took the zero from everything above 0.5 m. That is mostly the tag floating after it had come off, so it was wrong on five tags.
Here it is the median of the roll from 0.5 to 5 m within 45 degrees of upright.
"""
import contextlib
import importlib.util
import io
import itertools
import pathlib

import numpy as np

spec = importlib.util.spec_from_file_location("attack", pathlib.Path(__file__).with_name("attack.py"))
a = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()):
    spec.loader.exec_module(a)
zero = {}
for t, (r, q, z) in a.T.items():
    k = (z > .5) & (z < 5) & (np.abs(r) < 45) & (np.abs(q) < 30)
    zero[t] = float(np.median(r[k]))
print("zero of the roll on the whale: " + ", ".join(f"{t} {v:+.0f}" for t, v in zero.items()))


def rolls(t, high=135, shift=0., skip=0, bout=None):
    """side of each roll over; skip: seconds at the start left out; bout: rolls closer than so many seconds count once"""
    r, q, z = a.T[t]
    r = (r + shift + 180) % 360 - 180
    state, side, out, last = None, 0, [], -1e9
    dive = np.cumsum(np.r_[0, np.diff((z > 1).astype(int)) == 1])
    for i in range(int(skip * 5), len(r)):
        b = abs(r[i])
        if z[i] < 5 or abs(q[i]) > 60:
            state = None
        elif b < 45:
            state, side = "up", 0
        elif state == "up" and b <= high:
            side = np.sign(r[i])
        elif state == "up":
            if side and np.sign(r[i]) == side:
                if not (bout and i / 5 - last < bout and out and out[-1][1] == side):
                    out.append((dive[i], side))
                last = i / 5
            state = "over"
    return np.array(out).reshape(-1, 2)


for word, kw in (("as scored", {}), ("zero on the whale", {"zero": 1}), ("first 10 minutes left out", {"skip": 600}), ("rolls one way within 10 s count once", {"bout": 10}), ("all three", {"zero": 1, "skip": 600, "bout": 10})):
    kw = dict(kw)
    z = kw.pop("zero", 0)
    d = {t: rolls(t, shift=-zero[t] if z else 0., **kw) for t in a.T}
    d = {t: e for t, e in d.items() if len(e) >= 5}
    f = {t: (e[:, 1] > 0).mean() for t, e in d.items()}
    x, s = np.array(list(f.values())), np.array([t.endswith("m") for t in f])
    diff = x[s].mean() - x[~s].mean()
    null = [x[list(c)].mean() - np.delete(x, c).mean() for c in itertools.combinations(range(len(x)), int(s.sum()))]
    flips = np.array(list(itertools.product((1, -1), repeat=len(x)))) @ (x - .5)
    n, m, v, c, p = a.own(d)
    print(f"{word}: {n} tags, {m} rolls, by the left {100 * x.mean():.0f}% (p {np.mean(np.abs(flips) >= abs((x - .5).sum()) - 1e-9):.2f}); spread {v:.1f} against {c:.1f} points, p {p:.4f}; southern {100 * x[s].mean():.0f}% ({s.sum()}), northern {100 * x[~s].mean():.0f}% ({(~s).sum()}), exact p {np.mean(np.abs(null) >= abs(diff) - 1e-12):.3f}", flush=True)
