"""Looks after the score, none planned. checks.py CLALL"""
import math, sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as s


def strangers(clicks, wins, rng, tags):
    """The same stretches with the second whale replaced by one of another date, at the same time since its own dive began."""
    out = []
    for date, name, sil, clear in wins:
        a, other = date + name[-2], None
        while other is None:
            tag = tags[rng.integers(len(tags))]
            if tag[:8] == date:
                continue
            hunts = [h for h in HUNTS[tag] if len(h) >= len(clear)]
            if hunts:
                h = hunts[rng.integers(len(hunts))]
                k = rng.integers(len(h) - len(clear) + 1)
                other = h[k:k + len(clear)]
        out.append((date, name, [sil[0], other], clear))
    return out


HUNTS = {}


def runs(x):
    e = np.flatnonzero(np.diff(np.r_[False, x, False].astype(int)))
    return list(zip(e[::2], e[1::2]))


def main():
    clicks = s.cs.read(sys.argv[1])
    near, far = s.windows(clicks, s.ht.NEAR), s.windows(clicks, s.ht.FAR)
    tags = sorted({w[0] + c for w in near for c in w[1][-2:]})
    for tag in tags:
        w = s.cs.Whale(*clicks[tag])
        HUNTS[tag] = [s.silent(clicks[tag][0], np.arange(math.ceil(a), math.floor(b))) for a, b, h in zip(w.start, w.end, w.hunt) if h]
    rng = np.random.default_rng(5)
    real, buzz = s.Test(near).run(), s.Test([w for w in near if w[0] in s.BUZZES]).run()
    got = np.array([[(t := s.Test(strangers(clicks, near, rng, tags))).run(999)[k] for k in ("log", "low", "high")] for _ in range(300)])
    print(f"whales of different dates in the same stretches, 300 times: median ratio {np.exp(np.median(got[:, 0])):.2f}, "
          f"middle 95% {np.exp(np.quantile(got[:, 0], .025)):.2f}-{np.exp(np.quantile(got[:, 0], .975)):.2f}, "
          f"called low {np.mean(got[:, 1] <= .025):.0%}, called high {np.mean(got[:, 2] <= .025):.0%}")
    print(f"near pairs {real['ratio']:.2f}: as high in {np.mean(got[:, 0] >= real['log']):.1%} of them, as low in {np.mean(got[:, 0] <= real['log']):.1%}; "
          f"spread {got[:, 0].std():.3f} against {real['sd']:.3f} from rolling")
    print("longest times with both silent, s:")
    each = sorted(((e - b, w[0], i, b, len(w[3])) for i, w in enumerate(near) for b, e in runs(w[2][0] & w[2][1] & w[3])), reverse=True)
    print("   ", ", ".join(f"{n} ({d}, {b} of {total})" for n, d, _, b, total in each[:8]))
    for end in (180, 300):
        cut = [(d, n, [x[:-end] for x in y], c[:-end]) for d, n, y, c in near]
        s.show(f"near, without the last {end // 60} minutes", s.Test(cut).run())
        print("   without one date:", {k: round(v, 2) for k, v in s.without(cut).items()})
        tail = [(d, n, y, np.r_[np.zeros(len(c) - end, bool), c[-end:]]) for d, n, y, c in near]
        s.show(f"near, only the last {end // 60} minutes", s.Test(tail).run())
    for longest in (60, 30):
        some = [(d, n, [np.where(np.isin(np.arange(len(x)), np.concatenate([np.arange(b, e) for b, e in runs(x) if e - b > longest] or [[]])), False, x) for x in y], c) for d, n, y, c in near]
        s.show(f"near, silences up to {longest} s only", s.Test(some).run())
        print("   without one date:", {k: round(v, 2) for k, v in s.without(some).items()})
    base = s.SILENT
    s.SILENT = 10.0
    s.show("near, silences of 10 s or more", s.Test(s.windows(clicks, s.ht.NEAR)).run())
    s.SILENT = base
    for lags in ((30, 120), (120, 600)):
        keep, s.LAGS = s.LAGS, lags
        s.show(f"near, rolled by {lags[0]} to {lags[1]} s", s.Test(near).run())
        s.show(f"far, rolled by {lags[0]} to {lags[1]} s", s.Test(far).run())
        s.LAGS = keep


if __name__ == "__main__":
    main()
