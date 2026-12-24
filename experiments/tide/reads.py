"""What the plan reads without a vote, and checks added after the score.

    python3 reads.py tides.json TRACKS [TRACKS ...] --gulf INNER_TRACKS"""
import json
import sys

import numpy as np

import carried as C
from water import HOURS

F = C.F
SPEED = 1.2


def everything(h, b, names=HOURS):
    """Constant, steady current and any current with the periods of the five tides."""
    r = np.radians(b)
    c, s = np.cos(r), np.sin(r)
    x = [np.ones(len(h)), c, s]
    for k in names:
        p = 2 * np.pi * h / HOURS[k]
        x += [f * g for f in (c, s) for g in (np.cos(p), np.sin(p))]
    return np.stack(x, 1)


def fit(X, z):
    return X @ np.linalg.lstsq(X, z, rcond=None)[0]


def share(h, b, z, names=("M2",)):
    X = everything(h, b, names)
    y = z - fit(X[:, :3], z)
    return 1 - ((z - fit(X, z)) ** 2).sum() / (y @ y)


def one_recording(paths, tide=True):
    """Likeness of the drifts of two whales of one recording, before and after the tide of each recorder is taken out."""
    R, U, D, H, B, Z = [], [], [], [], [], []
    for path in paths:
        for (name, day), whales in F.read(path)[0].items():
            unit, s = name.split(".")
            hour = (np.datetime64(f"{s[:4]}-{s[4:6]}-{s[6:8]}T{s[9:11]}:{s[11:13]}:{s[13:15]}") - np.datetime64("2020-01-01")) / np.timedelta64(1, "h")
            for w in whales:
                if len(w) >= 4:
                    R.append(name), U.append(day[:-8] + unit), D.append(day), H.append(hour + w[:, 0].mean() / 3600), B.append(w[:, 1].mean()), Z.append(F.drift(w)[0])
    return [np.array(v) for v in (R, U, D, H, B, Z)]


def likeness(D, c, zi, zj, i, seed=0, reps=4000):
    n = c * zi * zj
    d, k = np.unique(D[i], return_inverse=True)
    N, M = np.bincount(k, n), np.bincount(k, abs(n))
    r = np.random.default_rng(seed).integers(len(d), size=(reps, len(d)))
    return n.sum() / abs(n).sum(), np.percentile(N[r].sum(1) / M[r].sum(1), [2.5, 97.5]), N, M, r


def company(name, paths, only=None):
    R, U, D, H, B, Z = one_recording(paths)
    if only:
        k = np.char.startswith(D, only)
        R, U, D, H, B, Z = (v[k] for v in (R, U, D, H, B, Z))
    def without(hours):
        z = Z.copy()
        for u in np.unique(U):
            k = U == u
            if k.sum() >= 60:
                z[k] = Z[k] - fit(everything(hours[k], B[k]), Z[k])
        return z

    steady = Z.copy()
    for u in np.unique(U):
        k = U == u
        steady[k] = Z[k] - fit(everything(H[k], B[k])[:, :3], Z[k])
    left = without(H)
    i, j = np.nonzero((U[:, None] == U) & np.tri(len(U), k=-1, dtype=bool) & (abs(F.turn(B[:, None] - B)) >= F.APART))
    c, gap = np.cos(np.radians(B[i] - B[j])), abs(H[i] - H[j])
    phase = abs((gap / C.M2 + .5) % 1 - .5) * C.M2
    k = R[i] == R[j]
    print(f"\n{name}: {len(Z)} whales, {k.sum()} pairs in one recording")
    keep = {}
    for lab, z in (("as measured", Z), ("without the steady part", steady), ("without the five tides too", left)):
        v, ci, N, M, r = likeness(D, c[k], z[i[k]], z[j[k]], i[k])
        keep[lab] = N[r].sum(1) / M[r].sum(1)
        print(f"  one recording, {lab}: {v:+.3f} ({ci[0]:+.3f} to {ci[1]:+.3f})")
    rng, day, n = np.random.default_rng(0), np.unique(D, return_inverse=True)[1], []
    for _ in range(300):                                                       # a fit with as many numbers takes something away even if there is no tide
        x = without(H + rng.uniform(0, 7200, day.max() + 1)[day])
        n.append((c[k] * x[i[k]] * x[j[k]]).sum() / abs(c[k] * x[i[k]] * x[j[k]]).sum())
    v = likeness(D, c[k], left[i[k]], left[j[k]], i[k])[0]
    print(f"  the same fit with the hours of every day moved at random: {np.mean(n):+.3f} (95% {np.percentile(n, 2.5):+.3f} to {np.percentile(n, 97.5):+.3f}), as low as with the true hours in {np.mean(np.array(n) <= v):.1%}")
    far = gap >= 72
    for lab, z in (("as measured", Z), ("without the five tides", left)):
        v = [(c[q] * z[i[q]] * z[j[q]]).sum() / abs(c[q] * z[i[q]] * z[j[q]]).sum() for q in (far & (phase < 1.5), far & (phase > C.M2 / 2 - 1.5))]
        print(f"  three days apart or more, {lab}: same phase of the tide {v[0]:+.4f}, opposite phase {v[1]:+.4f}")


if __name__ == "__main__":
    a = sys.argv[2:]
    tides, paths, inner = json.load(open(sys.argv[1])), a[:a.index("--gulf")], a[a.index("--gulf") + 1:]
    u, h, b, z = C.table(paths)

    print("Ellipse of the tide, long axis m/s, short over long (sign: sense), hour of the strongest flow after 2020-01-01 00:00 UTC, within half a period")
    def ellipse(x, y):
        x, y = complex(*x), complex(*y)                                       # cos and sin parts: speed = Re((c - i s) e^(ipt))
        p, m = (x.conjugate() + 1j * y.conjugate()) / 2, (x + 1j * y) / 2     # anticlockwise and clockwise parts
        return abs(p) + abs(m), (abs(p) - abs(m)) / (abs(p) + abs(m)), (np.angle(m) - np.angle(p)) / 2 % np.pi / 2 / np.pi * C.M2
    print("  model   %.2f  %+.2f  %.2f" % ellipse(tides["u"]["M2"], tides["v"]["M2"]))
    for k, year in C.SEASON.items():
        m = u == k
        w = np.linalg.lstsq(C.columns(h[m], b[m]), z[m], rcond=None)[0]       # c*C c*X s*C s*X: vy, -vx
        print("  whales %s  -  %+.2f  %.2f" % ((year,) + ellipse((-w[7], -w[8]), (w[5], w[6]))[1:]))

    print("\nHow strong? Share of the spread of drifts explained by any current of the period M2")
    rng = np.random.default_rng(0)
    for k, year in C.SEASON.items():
        m = u == k
        got = share(h[m], b[m], z[m])
        rate, err = [], []
        for path in paths:
            for (name, day), whales in F.read(path)[0].items():
                if name.startswith(k) and day.startswith("aeon1"):
                    for w in whales:
                        if len(w) >= 4:
                            q, r = F.drift(w)
                            rate.append(r), err.append(abs(r / q) if abs(q) < F.CUT else np.nan)
        rate, err = np.array(rate), np.array(err)
        size = np.median(abs(rate))
        err = np.where(np.isfinite(err), err, rng.choice(err[np.isfinite(err)], len(err)))
        flow = np.stack(C.flow(tides, ["M2"], h[m], 1), 1)
        line = []
        for part in (1, .5, .25):
            out = []
            for _ in range(20):
                a0 = rng.uniform(0, 2 * np.pi, m.sum())
                v = SPEED * np.stack([np.cos(a0), np.sin(a0)], 1) + part * flow
                t = np.radians(b[m])
                speed = v[:, 1] * np.cos(t) - v[:, 0] * np.sin(t)
                far = np.exp(rng.normal(0, .5, m.sum()))                       # distances spread by half a natural log unit, scaled to the drifts found
                x = speed / far
                x *= size / np.median(abs(x))
                out.append(share(h[m], b[m], np.clip((x + rng.normal(0, err)) / err, -F.CUT, F.CUT)))
            line.append(f"{part:.0%} of the current {100 * np.mean(out):.1f}%")
        print(f"  {year}: found {100 * got:.1f}%. Whales at {SPEED} m/s in random directions, carried by " + ", ".join(line))

    company("Northeast Channel", paths, "aeon1")
    company("Inside the Gulf of Maine", inner)
