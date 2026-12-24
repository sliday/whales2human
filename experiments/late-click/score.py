"""Does a late click warn that a hunting whale is about to pause? See plan.md.

Usage: python3 -I experiments/late-click/score.py clall.txt ListOfTagsUsed.txt --count | --real
Needs NumPy, pandas and SciPy.
"""
import hashlib
import sys

import numpy as np
import pandas as pd
from scipy.stats import rankdata

WANT = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"


def read(path, listed):
    with open(path, "rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != WANT:
            sys.exit("unexpected version of the click list")
    d = pd.read_csv(path, sep=" ", index_col=None)
    place = pd.read_csv(listed, sep=r"\s+").set_index("tag").location
    out = []
    for tag, q in d.groupby("tag"):
        q = q.sort_values("sss")
        t, z = q.sss.values, q.z.values
        g = np.diff(t)
        ok = (g >= .2) & (g <= 2.5)
        # number of usual gaps that end at each click, counting back without a break
        n = len(g)
        last_bad = np.maximum.accumulate(np.where(ok, -1, np.arange(n)))
        run = np.arange(n) - last_bad  # for gap i: length of the unbroken run that ends with it
        at = np.flatnonzero((run >= 21) & ok)
        at = at[at + 1 < n]
        after = g[at + 1]
        keep = (after >= 3) | ((after >= .2) & (after <= 2.5))
        at, stop = at[keep], (after >= 3)[keep]
        if stop.sum() < 10:
            continue
        w = np.lib.stride_tricks.sliding_window_view(g, 16)[at - 15]  # the sixteen latest gaps
        late = lambda j: np.clip(np.log(w[:, 15 - j] / np.median(w[:, 10 - j:15 - j], 1)), -.5, .5)
        ends = np.flatnonzero((g >= 3) & np.r_[False, run[:-1] >= 21])
        lengths = run[ends - 1]
        done = np.searchsorted(ends, at)
        usual = np.array([np.median(lengths[:k]) if k else 80 for k in range(len(lengths) + 1)])[done]
        ten = np.sort(w[:, 6:], 1)
        level = ten[:, 4:6].mean(1)
        length = np.log(run[at])
        rel = length - np.log(usual)
        depth = z[at + 1] / 1000
        base = np.c_[length, length ** 2, rel, rel ** 2, depth, depth ** 2, np.log(level), np.log((ten[:, 8] - ten[:, 1]) / level + .01)]
        cue = np.c_[late(0), late(0) ** 2, late(1), late(1) ** 2]
        old = np.c_[late(9), late(9) ** 2, late(10), late(10) ** 2] if w.shape[1] >= 16 else None
        out.append(dict(tag=tag, sea=place.get(tag, "not listed"), block=f"{place.get(tag, tag[:2])}{tag[:4]}", stop=stop, base=base, cue=cue, old=old))
    return out


def fit(x, y):
    """Logistic regression by Newton steps with a very small ridge."""
    b = np.zeros(x.shape[1])
    b[0] = np.log(y.mean() / (1 - y.mean()))
    for _ in range(12):
        p = 1 / (1 + np.exp(-x @ b))
        step = np.linalg.solve((x * (p * (1 - p))[:, None]).T @ x + 1e-3 * np.eye(len(b)), x.T @ (y - p) - 1e-3 * b)
        b += step
        if np.abs(step).max() < 1e-6:
            break
    return b


def area(p, y):
    r = rankdata(p)
    return (r[y].sum() - y.sum() * (y.sum() + 1) / 2) / (y.sum() * (~y).sum())


def main():
    data = read(*sys.argv[1:3])
    print(f"tags {len(data)}, place-years {len({d['block'] for d in data})}, clicks {sum(len(d['stop']) for d in data)}, pauses {sum(d['stop'].sum() for d in data)}")
    if "--count" in sys.argv:
        return
    rng = np.random.default_rng(1)
    blocks = sorted({d["block"] for d in data})
    fold = dict(zip(rng.permutation(blocks), np.arange(len(blocks)) % 5))
    rows = [dict(tag=d["tag"], sea=d["sea"], block=d["block"]) for d in data]
    for name, parts in (("base", ("base",)), ("late", ("base", "cue")), ("old", ("base", "old"))):
        join = [np.hstack([d[p] for p in parts]) for d in data]
        for f in range(5):
            train = [i for i, d in enumerate(data) if fold[d["block"]] != f]
            x, y = np.vstack([join[i] for i in train]), np.concatenate([data[i]["stop"] for i in train]).astype(float)
            m, s = x.mean(0), x.std(0)
            b = fit(np.c_[np.ones(len(x)), (x - m) / s], y)
            for i, d in enumerate(data):
                if fold[d["block"]] == f:
                    p = np.clip(1 / (1 + np.exp(-np.c_[np.ones(len(join[i])), (join[i] - m) / s] @ b)), 1e-6, 1 - 1e-6)
                    y1 = d["stop"]
                    rows[i][name + "_loss"] = -np.mean(np.where(y1, np.log(p), np.log(1 - p)))
                    rows[i][name + "_area"] = area(p, y1)
                    top = np.argsort(-p, kind="stable")[: y1.sum()]
                    rows[i][name + "_right"] = y1[top].mean()
                    rows[i]["rate"] = y1.mean()
    r = pd.DataFrame(rows)
    code = pd.factorize(r.block)[0]

    def show(label, v, scale=1, digits=3):
        v = np.asarray(v) * scale
        draws = []
        for _ in range(4000):
            w = np.bincount(rng.integers(code.max() + 1, size=code.max() + 1), minlength=code.max() + 1)[code]
            draws.append((w * v).sum() / w.sum())
        lo, hi = np.quantile(draws, [.025, .975])
        print(f"{label:52} {v.mean():+.{digits}f} ({lo:+.{digits}f} to {hi:+.{digits}f}), above zero in {100 * (v > 0).mean():.0f}% of tags")

    show("gain in log loss, thousandths of a nat per click", r.base_loss - r.late_loss, 1000, 2)
    show("   placebo, gap ten clicks earlier", r.base_loss - r.old_loss, 1000, 2)
    show("rise of the area under the curve", r.late_area - r.base_area)
    show("   placebo", r.old_area - r.base_area)
    print(f"area: baseline {r.base_area.mean():.3f}, with lateness {r.late_area.mean():.3f}")
    print(f"one alarm for each pause, right: baseline {100 * r.base_right.mean():.1f}%, with lateness {100 * r.late_right.mean():.1f}%, by chance {100 * r.rate.mean():.1f}%")
    for sea, q in r.groupby("sea"):
        print(f"   {sea:14} tags {len(q):2}  area {q.base_area.mean():.3f} to {q.late_area.mean():.3f}, right alarms {100 * q.base_right.mean():.0f}% to {100 * q.late_right.mean():.0f}%")


if __name__ == "__main__":
    main()
