"""Readings without a vote, named in plan.md.   python3 after.py NAME [...]"""
import sys

import numpy as np

import who as W


def rows(D, R, window=W.EARLIER, near=None):
    out, week, day = [], [], []
    for d, r in zip(D, R):
        if near:                                                              # the own past only from nearly the same bearing
            i, j, dt, one, kind = r
            far = abs((d["bearing"][i] - d["bearing"][j] + 180) % 360 - 180) > near
            r = i, j, dt, one, np.where((kind == 1) & far, 0, kind)
        t = W.targets(d, r, window)
        x = t[:, 0].astype(int)
        out.append(t)
        week.append(d["week"][x])
        day.append(np.array([f"{w} {int(h // 24)}" for w, h in zip(d["week"][x], d["t"][x])]))
    return np.concatenate(out), np.concatenate(week), np.concatenate(day)


def show(lab, T, week, day=None):
    m = np.isfinite(T[:, 2]) & np.isfinite(T[:, 3])
    if m.sum() < 30:
        return print(f"  {lab:46s} {m.sum()} whales")
    y, X = T[m, 1], T[m, 2:4]
    if day is not None:
        g = np.unique(day[m], return_inverse=True)[1]
        s = 1 / np.sqrt(np.bincount(g)[g])
        y, X = y * s, X * s[:, None]
    v, q, _, k = W.fit(y, X, week[m])
    print(f"  {lab:46s} its own {W.text(v[0], q[:, 0])}, another's {W.text(v[1], q[:, 1])}  {m.sum()} whales, {k} weeks")


def main(names):
    D = [W.load(n) for n in names]
    R = [W.relate(d) for d in D]
    print(" and ".join(names))
    T, week, day = rows(D, R)
    show("as planned", T, week)
    if len(names) > 1:
        for n in names:
            show(n + " alone", *(lambda k: (T[k], week[k]))(np.char.startswith(week, n + " ")))
    show("every day once", T, week, day)
    show("12 to 48 minutes earlier", *rows(D, R, (.2, .8))[:2])
    show("0.8 to 3 hours earlier", *rows(D, R, (.8, 3))[:2])
    show("the own past within 20 degrees only", *rows(D, R, near=20)[:2])
    m = np.isfinite(T[:, 2]) & np.isfinite(T[:, 3])
    g = np.unique(week[m], return_inverse=True)[1]
    n = np.bincount(g)
    a, b = (np.bincount(g, abs(T[m, 1] - T[m, c])) for c in (2, 3))
    k = np.random.default_rng(0).integers(len(n), size=(4000, len(n)))
    d = (a - b)[k].sum(1) / n[k].sum(1)
    print(f"  mean gap to its own earlier pace {a.sum() / n.sum():.3f}, to another's {b.sum() / n.sum():.3f}, difference {W.text((a - b).sum() / n.sum(), np.percentile(d, [2.5, 97.5]))}")
    for lab, change in (("spacing clear from 8", dict(STRONG=8.0)), ("spacing clear from 20", dict(STRONG=20.0)), ("three times the next peak", dict(LEAD=3.0)), ("one whale below 0.05 ms", dict(SAME=.05)),
                        ("two whales from 0.5 ms", dict(OTHER=.5))):
        old = {c: getattr(W, c) for c in change}
        for c, v in change.items():
            setattr(W, c, v)
        E = [W.load(n) for n in names]
        show(lab, *rows(E, [W.relate(d) for d in E])[:2])
        for c, v in old.items():
            setattr(W, c, v)


if __name__ == "__main__":
    main(sys.argv[1:])
