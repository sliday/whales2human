"""After the score: the ten dates without 2 March 2015, where the bound gives way.

    python3 after_date.py ten.csv [worlds]"""
import sys

import numpy as np

import after_ten as a
import model as m

T, N = a.T, int(sys.argv[2]) if len(sys.argv) > 2 else 120
g = m.Group([r for r in zip(T.day, T.who, T.leaves, T.back, T.y) if r[0] != "2015-03-02"])


def one(job):
    p, b, seed = job
    return a.test(g, g.made(np.array(p), b, np.random.default_rng(seed)))[0]


if __name__ == "__main__":
    est, _ = a.test(g, g.y)
    d = T.day == "2015-03-02"
    print(f"2015-03-02: {d.sum()} hunts, {(T.H[d].sum(1) > 0).sum()} with a cue. Without it: pull {est:+.3f}")
    with m.mp.get_context("fork").Pool(6) as pool:
        for b in 0, .2, .4:
            r = np.array(pool.map(one, [(g.fit(g.y, b).x[:5], b, (8, int(b * 10), k)) for k in range(N)], chunksize=4))
            print(f"  made-up pull {b:.1f}: mean {r.mean():+.2f}, sd {r.std():.2f}, at or above the real one {(r >= est).mean():.0%}, at or below {(r <= est).mean():.0%}")
