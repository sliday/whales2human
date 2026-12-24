"""After the score: tags that had come off, cut into pieces as long as the stretches on the whale. Usage: off.py DIR"""
import pathlib

import numpy as np

here = pathlib.Path(__file__)
g = {"__file__": __file__, "__name__": "attack"}
exec(here.with_name("attack.py").read_text().split("sets = {")[0], g)  # only its functions
s, D = g["s"], g["D"]


def height(h, fs, how):
    c = g["curve"](g["envelope"](h, fs)).max() if how else s.curve(h, fs).max()
    null = np.array([g["curve"](g["envelope"](g["shuffled"](h, fs, 1, 2), fs)).max() if how else s.curve(s.copy(h), fs).max() for _ in range(300)])
    return (c - null.mean()) / null.std()


on, off = [], []
for t in s.HELD + s.TUNING:
    for w in s.windows(D / f"oo{t}.npz"):
        h, fs = w[4], w[5]
        n = int(45 * fs)
        if w[3]:
            off += [(t, h[i:i + n], fs) for i in range(0, len(h) - n + 1, n)]
        elif t in s.HELD:
            on.append((t, h[:n], fs))
rng = np.random.default_rng(4)
for how, word in ((0, "copies with random phases, as planned"), (1, "pieces of 1 to 2 s dealt anew")):
    x, y = (np.array([height(h, fs, how) for _, h, fs in v]) for v in (on, off))
    both, k = np.r_[x, y], len(x)
    d = x.mean() - y.mean()
    null = np.array([(lambda o: o[:k].mean() - o[k:].mean())(rng.permutation(both)) for _ in range(20000)])
    print(f"{word}: on the whale {x.mean():+.2f} spreads (error {x.std(ddof=1) / k ** .5:.2f}, {k} stretches of up to 45 s), off the whale {y.mean():+.2f} (error {y.std(ddof=1) / len(y) ** .5:.2f}, {len(y)} pieces of two tags); one-sided p that the whale has more {np.mean(null >= d):.2f}")
