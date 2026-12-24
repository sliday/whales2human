"""Attempts to break the result of elsewhere.py, made after its score.

    python3 after.py escarpment.csv elsewhere.csv [unchecked.csv]     checks on the tables
    python3 after.py twins NAME=tracks.pkl [...]                      is one whale counted as two? Needs the tracks
    python3 after.py halves OUT.csv NAME=tracks.pkl [...]             depth before and after minute 4. Needs the tracks
    python3 after.py next escarpment-halves.csv elsewhere-halves.csv  another whale's depth before minute 4 against one's own after it"""
import csv
import pickle
import sys

import numpy as np

import elsewhere as E


def drop(W, d, days):
    return W.alike(d, ~np.isin(W.day, days))


def checks(W, B, U=None):
    d = W.plain()
    print("two whales of one recording         ", E.text(W.alike(d)))
    apart = abs((W.a[W.i] - W.a[W.j] + 180) % 360 - 180)
    far = np.hypot(W.x[W.i] - W.x[W.j], W.y[W.i] - W.y[W.j])
    keep = W.i, W.j, W.w
    for say, m in (("bearings 15 to 60 degrees apart", apart < 60), ("bearings 60 degrees apart or more", apart >= 60), ("less than 1 km apart", far < 1000), ("1 km apart or more", far >= 1000)):
        W.i, W.j, W.w = keep[0][m], keep[1][m], keep[2][m]
        print(f"  {say:34s}", E.text(W.alike(d)))
    W.i, W.j, W.w = keep
    heavy = {q: W.w[W.day[W.i] == q].sum() for q in set(W.day[W.i])}
    top = sorted(heavy, key=heavy.get)[::-1]
    print(f"  without the heaviest day ({heavy[top[0]] / sum(heavy.values()):.0%})  ", E.text(drop(W, d, top[:1])))
    print("  without the three heaviest days   ", E.text(drop(W, d, top[:3])))
    one = [np.sum(W.w[k] * d[W.i[k]] * d[W.j[k]]) / np.sum(W.w[k]) for k in (W.day[W.i] == q for q in top)]
    print(f"  days alike in sign: {np.sum(np.array(one) > 0)} of {len(one)} above 0")
    # every pair of recordings of one day: can be the same whale again
    I, J = [], []
    for q in set(W.day):
        k = np.flatnonzero(W.day == q)
        i, j = np.triu_indices(len(k), 1)
        m = W.file[k[i]] != W.file[k[j]]
        I.append(k[i[m]]), J.append(k[j[m]])
    W.i, W.j = np.concatenate(I), np.concatenate(J)
    W.w = np.ones(len(W.i))
    print("  other recordings of the day       ", E.text(W.alike(d)))
    i, j = np.triu_indices(len(W.z), 1)
    m = (W.station[i] == W.station[j]) & (abs(W.when[i] - W.when[j]) >= E.DAYS)
    W.i, W.j = i[m], j[m]
    W.w = np.ones(len(W.i))
    print("  whales three days or more apart   ", E.text(W.alike(d)))
    W.i, W.j, W.w = keep
    # the coefficient of the Escarpment, used here as it stands
    b = B.alike(B.plain())[0]
    days, k = np.unique(W.day[W.i], return_inverse=True)
    left, all_ = (np.bincount(k, W.w * v) for v in (((d[W.i] - b * d[W.j]) ** 2 + (d[W.j] - b * d[W.i]) ** 2) / 2, (d[W.i] ** 2 + d[W.j] ** 2) / 2))
    z = np.random.default_rng(0).integers(len(days), size=(E.REPS, len(days)))
    lo, hi = np.percentile(1 - left[z].sum(1) / all_[z].sum(1), [2.5, 97.5])
    print(f"  depth named from the other whale with the coefficient of the Escarpment, {b:.2f}: {1 - left.sum() / all_.sum():.0%} less squared error ({lo:.0%} to {hi:.0%})")
    for s in sorted(set(W.station)):
        m = W.station == s
        print(f"  {s}: depth {np.median(W.z[m]):.0f} m in the middle, spread {W.z[m].std():.0f} m, two whales of one recording differ by {np.median(abs(W.z[W.i] - W.z[W.j])[W.station[W.i] == s]):.0f} m")
    if U is not None:
        print("with echoes that do not fit left in   ", E.text(U.alike(U.plain())))


CUT = 240.0                                            # s


def halves(out, sources):
    with open(out, "w", newline="") as f:
        o = csv.writer(f)
        o.writerow(["deployment", "file", "whale", "half", "depth", "range", "bearing"])
        for s in sources:
            name, path = s.split("=")
            for k, v in sorted(pickle.load(open(path, "rb"))["files"].items()):
                for q, w in enumerate(v[0]):
                    for half in (0, 1):
                        m = (w["t"] >= CUT) == bool(half)
                        x = {c: w[c][m] for c in ("t", "dep", "r", "az", "paired")}
                        z = E.hunting(x)
                        if z is not None:
                            p, a = x["paired"], np.radians(x["az"])
                            o.writerow([name, E.re.search(r"\d{8}T\d{6}", k).group(), q, half, f"{z:.0f}", f"{np.median(x['r'][p]):.0f}",
                                        f"{np.degrees(np.arctan2(np.sin(a[p]).mean(), np.cos(a[p]).mean())):.1f}"])


def read(path):
    """{recording: {half: {whale: (depth less the usual, bearing)}}}, the usual from each half by itself"""
    rows = list(csv.DictReader(open(path)))
    out = {}
    for h in "01":
        g = [r for r in rows if r["half"] == h]
        W = E.Whales([(r["deployment"], r["file"], float(r["depth"]), float(r["range"]), float(r["bearing"])) for r in g])
        for r, d, a in zip(g, W.plain(), W.a):
            out.setdefault((r["deployment"], r["file"]), {}).setdefault(int(h), {})[r["whale"]] = d, a
    return out


def rows(path):
    """own depth after the cut, own before (or nan), mean of the others before, day. One row for each whale"""
    out = []
    for (dep, f), v in read(path).items():
        for w, (d, a) in v.get(1, {}).items():
            o = [e for q, (e, b) in v.get(0, {}).items() if q != w and abs((a - b + 180) % 360 - 180) >= E.APART]
            if o:
                out.append((d, v[0].get(w, (np.nan,))[0], np.mean(o), dep + f[:8]))
    return [np.array(q) for q in zip(*out)]


def following(first, second):
    B, W = rows(first), rows(second)
    fit = lambda A, y: np.linalg.lstsq(np.column_stack(A), y, rcond=None)[0]
    k = np.isfinite(B[1])
    alone, own, both = fit([B[2]], B[0]), fit([B[1][k]], B[0][k]), fit([B[1][k], B[2][k]], B[0][k])
    d, mine, other, day = W
    u, c = np.unique(day, return_inverse=True)
    z = np.random.default_rng(0).integers(len(u), size=(E.REPS, len(u)))

    def less(say, m, guess, base):
        a, b = (np.bincount(c[m], v[m] ** 2, len(u)) for v in (d - guess, d - base))
        lo, hi = np.percentile(1 - a[z].sum(1) / b[z].sum(1), [2.5, 97.5])
        print(f"  {say:44s} {1 - a.sum() / b.sum():+.0%} squared error gone ({lo:+.0%} to {hi:+.0%}), {m.sum()} whales, {len(set(day[m]))} days")

    print(f"coefficients of {first}: others {alone[0]:.2f}, own {own[0]:.2f}, together {both[0]:.2f} and {both[1]:.2f}")
    every, k = np.ones(len(d), bool), np.isfinite(mine)
    less("depth after minute 4 from the others before it", every, alone[0] * other, 0 * d)
    less("the same, whales not heard before minute 4", ~k, alone[0] * other, 0 * d)
    m = np.where(k, mine, 0)
    less("from its own depth before", k, own[0] * m, 0 * d)
    less("what the others add to its own", k, both[0] * m + both[1] * other, own[0] * m)


def twins(sources):
    """a second track of the same whale has its clicks a steady moment after those of the first"""
    print("share of the clicks of the smaller track that have a partner at one steady delay within 3 s, against the same with delays shifted")
    n, high = 0, 0
    for s in sources:
        name, path = s.split("=")
        for f, v in sorted(pickle.load(open(path, "rb"))["files"].items()):
            g = [w for w in v[0] if E.hunting(w) is not None]
            for a in range(len(g)):
                for b in range(a):
                    az = [np.degrees(np.angle(np.exp(1j * np.radians(w["az"])).mean())) for w in (g[a], g[b])]
                    if abs((az[0] - az[1] + 180) % 360 - 180) < E.APART:
                        continue
                    t, u = sorted((g[a]["t"], g[b]["t"]), key=len)
                    lag = (u[None] - t[:, None]).ravel()
                    lag = np.sort(lag[abs(lag) < 3])
                    best = max((np.searchsorted(lag, lag + 0.01) - np.arange(len(lag))).max() if len(lag) else 0, 0) / len(t)
                    usual = len(lag) / 6 * 0.01 / len(t)
                    n += 1
                    if best > 0.25 and best > 4 * usual:
                        high += 1
                        print(f"  {name} {f.split('/')[-1]}: {best:.0%} of {len(t)} clicks, usual {usual:.0%}, bearings {az[0]:.0f} and {az[1]:.0f}")
    print(f"{high} of {n} pairs look like one whale")


if __name__ == "__main__":
    if sys.argv[1] == "twins":
        twins(sys.argv[2:])
    elif sys.argv[1] == "halves":
        halves(sys.argv[2], sys.argv[3:])
    elif sys.argv[1] == "next":
        following(*sys.argv[2:])
    else:
        t = [E.load(p) for p in sys.argv[1:]]
        checks(t[1], t[0], t[2] if len(t) > 2 else None)
