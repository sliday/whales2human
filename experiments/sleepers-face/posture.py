"""After review: the turn from head down to head up. Usage: posture.py S06_DIR

The mean direction of the back apart for the time head down and head up. The compass and the companion again,
the turning within one posture, and the power of the companion test with the real directions of one whale.
"""
import importlib.util
import itertools
import pathlib
import sys

import numpy as np
import scipy.io

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
rng = np.random.default_rng(4)
unit = lambda v: v / np.abs(v)
D, U, net, both = {}, {}, [], 0
for t, rests in s.RESTS.items():
    z = s.back(sys.argv[1], t)
    m = scipy.io.loadmat(next(pathlib.Path(sys.argv[1]).glob(f"{t}prh*.mat")), variable_names=["pitch", "fs"])
    f = float(m["fs"].squeeze())
    p = np.degrees(np.nan_to_num(m["pitch"].ravel()))[(np.arange(int(len(m["pitch"].ravel()) / f)) * f).astype(int)]
    for a, d in rests:
        i = np.arange(a + 60, a + d - 60)
        down, up = i[p[i] < -45], i[p[i] > 45]
        both += len(down) > 60 and len(up) > 60
        for k, box in ((down, D), (up, U)):
            if len(k) > 60:
                box[t, a] = unit(z[k].sum())
                w = np.unwrap(np.angle(z[k][::10]))
                net.append(abs(np.degrees(w[-1] - w[0])) / (len(k) / 600))
print(f"rests with both postures for more than a minute: {both} of 31; net turn within one posture, median {np.median(net):.0f} degrees in 10 minutes, quartiles {np.quantile(net, .25):.0f} and {np.quantile(net, .75):.0f}")
for word, box in (("head up", U), ("head down", D)):
    tags = [unit(sum(v for (t, _), v in box.items() if t == k)) for k in s.RESTS if any(t == k for t, _ in box)]
    d = np.array(tags)
    print(f"compass, {word}: {len(d)} tags, one way {abs(d.mean()):.2f} toward {np.degrees(np.angle(d.mean())) % 360:.0f}, one axis {abs((d ** 2).mean()):.2f}, p {np.mean(s.chance(len(d)) >= s.compass(d)):.3f}")
pair = list(zip(s.RESTS["sw15_090a"], s.RESTS["sw15_090b"]))
for word, box in (("head down", D), ("head up", U)):
    x, y = (np.array([box[t, r[k][0]] for r in pair]) for k, t in enumerate(("sw15_090a", "sw15_090b")))
    f = lambda o: abs((x * np.conj(y[list(o)])).mean())
    null = np.array([f(o) for o in itertools.permutations(range(5))])
    print(f"PINCHY and FORK, both {word}: angles {[round(float(v)) for v in np.degrees(np.angle(x * np.conj(y))) % 360]}, likeness {f(range(5)):.2f}, other matchings {null.mean():.2f}, p {np.mean(null >= f(range(5)) - 1e-9):.2f}")
# power with the real mean directions of PINCHY and of LAIUS, the companion at a constant angle plus noise
z = {t: s.back(sys.argv[1], t) for t in ("sw15_090a", "sw15_100a")}
real = [np.array([unit(z["sw15_090a"][a + 60:a + d - 60].sum()) for a, d in s.RESTS["sw15_090a"]]), np.array([unit(z["sw15_100a"][a + 60:a + d - 60].sum()) for a, d in s.RESTS["sw15_100a"][-4:]])]
for spread in (20, 40, 60):
    hit = 0
    for _ in range(300):
        top, ways = 0, []
        for x in real:
            y = x * np.exp(1j * (rng.uniform(0, 6.283) + np.radians(spread) * rng.normal(size=len(x))))
            v = np.abs(np.array([(x * np.conj(y[list(o)])).sum() for o in itertools.permutations(range(len(x)))]))
            top, ways = top + v[0], ways + [v]
        hit += np.mean(np.add.outer(*ways) >= top - 1e-9) < .025
    print(f"companion at a constant angle, spread {spread} degrees, real directions of one whale: found {hit / 300:.2f}")
