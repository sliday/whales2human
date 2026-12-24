"""Different enrollment path, literal sums for the profiles, BFGS for the forecast."""

import sys
from collections import defaultdict
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from itertools import groupby, pairwise, product
from math import isfinite
from pathlib import Path
from statistics import mean

import numpy as np
import rdata
from scipy.optimize import minimize
from scipy.special import expit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pair as p


def raw(path):
    assert (
        sha256(Path(path).read_bytes()).hexdigest()
        == "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
    )
    o = rdata.read_rda(path)
    m = o["mtab"]
    a, b = {}, {}
    cols = ["ind", "datetime", "depth_first", "BUZZ_pres"]
    for (row, tag, t, z, f), ok in zip(
        m[cols].itertuples(name=None), o["fitBool_baseline"], strict=True
    ):
        if tag not in ("sw19_241a", "sw19_241b"):
            continue
        tr = a if tag.endswith("a") else b
        r = round(10 * t)
        assert r not in tr and abs(10 * t - r) < 1e-4
        if ok and isfinite(z) and isfinite(f):
            tr[r] = (int(row), float(z), int(f > 0))
    return a, b


def check(x, y, eps=1e-10):
    np.testing.assert_allclose(x, y, rtol=0, atol=eps, equal_nan=True)


def segment(data, times):
    z = [data[t][1] for t in times] + [data[times[-1] + 600][1]]
    mid = [(x + y) / 2 for x, y in pairwise(z)]
    v = [int(y > x + 10) - int(y < x - 10) for x, y in pairwise(z)]
    f = [data[t][2] for t in times]
    thirds = [int(k * 3 >= len(f)) + int(k * 3 >= 2 * len(f)) for k in range(len(f))]
    prob = []
    for groups in [v, list(zip(v, thirds, strict=True))]:
        prob.append(
            [
                mean(y for g, y in zip(groups, f, strict=True) if g == cell)
                for cell in groups
            ]
        )
    return z, mid, [f, [mean(f)] * len(f), *prob]


def cuts(a, b):
    # b first; constant minute grids have no exact 30 s ties in these files.
    delta = (min(a) - min(b) + 300) % 600 - 300
    assert abs(delta) < 300
    valid = []
    for s in sorted(b):
        t = s + delta
        if (
            s + 600 in b
            and t in a
            and t + 600 in a
            and min(a[t][1], b[s][1], a[t + 600][1], b[s + 600][1]) >= 100
        ):
            valid.append(s)
    runs = []
    for _, group in groupby(enumerate(valid), lambda x: x[1] - 600 * x[0]):
        tb = [t for i, t in group]
        ta = [s + delta for s in tb]
        if all(
            min(sum(x[t][2] == f for t in grid) for f in (0, 1)) >= 2
            for x, grid in ((a, ta), (b, tb))
        ):
            runs.append((ta[0], tb[0], len(tb), segment(a, ta), segment(b, tb)))
    return runs


def audit_depth(a, b, left, right):
    runs = cuts(a, b)
    eligible = p.eligible(left, right, p.spans(left, right))
    assert [(left.t[i], right.t[j], n) for i, j, n in eligible] == [r[:3] for r in runs]
    tab, detail = p.cube(left, right, eligible)
    for i, j in product(range(len(runs)), repeat=2):
        _, x, xx = runs[i][3]
        _, y, yy = runs[j][4]
        hits = [
            (u, v)
            for u, h in enumerate(x)
            for v, k in enumerate(y)
            if abs(h - k) <= 100
        ]
        for no, (f, g) in enumerate(zip(xx, yy, strict=True)):

            def rate(a, b, hits=hits):
                return sum(a[u] * b[v] for u, v in hits) / (sum(a) * sum(b))

            m, n = [1 - u for u in f], [1 - v for v in g]
            val = rate(f, g)
            check([val, val - rate(m, g) - rate(f, n) + rate(m, n)], tab[i, j, no])
        if i == j:
            both = [k for k in range(len(x)) if xx[0][k] and yy[0][k]]
            check(
                [
                    sum(0 < u < 1 for u in xx[-1]),
                    sum(0 < u < 1 for u in yy[-1]),
                    sum((k, k) in hits for k in both),
                    len(both),
                ],
                detail[i],
            )
    print("runs, ordered comparisons, label rules:", len(runs), len(runs) ** 2, len(xx))
    return runs


def example(runs):
    print(
        "illustration: run, event, offset, a/b marks, boundary a/b and midpoint a/b (m)"
    )
    for n in [6, 7, 8]:
        t, s, size, (za, x, xx), (zb, y, yy) = runs[n - 1]
        a, b = xx[0], yy[0]
        print("run", n, "clock difference b-a (s)", (s - t) / 10)
        for note, test in [("start", 0), ("either", 1), ("both", 2)]:
            k = next((i for i in range(size) if a[i] + b[i] >= test), None)
            if k is not None:
                if note == "either" and k > 0:
                    print(
                        n,
                        "previous-boundaries",
                        k - 1,
                        a[k - 1],
                        b[k - 1],
                        f"{za[k - 1]:.1f}",
                        f"{zb[k - 1]:.1f}",
                    )
                print(n, note, k, a[k], b[k], *(f"{z[k]:.1f}" for z in [za, zb, x, y]))
            else:
                print(n, note, "none")
        gaps = [
            (abs(x[i] - y[j]), i == j)
            for i, j in product(range(size), repeat=2)
            if a[i] and b[j]
        ]
        print(
            "min gap across marks; nearest-position min gap",
            f"{min(g for g, _ in gaps):.1f}",
            f"{min((g for g, same in gaps if same), default=float('nan')):.1f}",
        )


def hist(d, t):
    count = 0
    while t - count * 600 in d and d[t - count * 600][1] >= 100 and count <= 30:
        count += 1
    if count < 4:
        return None
    depths = [d[t - k * 600][1] for k in range(4)]
    speed = (depths[0] - depths[1]) / 100
    return [
        depths[0] / 1000,
        speed,
        abs(speed),
        (depths[0] - depths[3]) / 300,
        (count - 1) / 30,
    ] + [d[t - k * 600][2] for k in (3, 2, 1)]


def enroll(src, rec, role):
    out = []
    diff = 600 + (min(rec) - min(src)) % 600
    for u in sorted(src):
        t = u + diff
        if t not in rec:
            continue
        a, b = hist(src, u), hist(rec, t)
        if a is None or b is None:
            continue
        later = next(k for k in range(1, 6) if u + k * 600 > t + 600)
        old = rec[t - 3000][2] if t - 3000 in rec else np.nan
        late = src[u + later * 600][2] if u + later * 600 in src else np.nan
        x = [1, *b, *a[:7], abs(src[u][1] - rec[t][1]) / 500, a[7]]
        out.append((t, (role, rec[t][0], src[u - 600][0]), x, rec[t][2], old, late))
    return out


def fit(x, y):
    def risk(w):
        z = x @ w
        cost = np.logaddexp(0, z).sum() - y @ z + 0.5 * (w[1:] @ w[1:])
        return cost, x.T @ (expit(z) - y) + np.r_[0, w[1:]]

    result = minimize(
        risk, np.zeros(x.shape[1]), jac=True, method="BFGS", options={"gtol": 1e-9}
    )
    assert np.max(abs(result.jac)) < 1e-5
    return result.x


def audit_forecast(src, rec, a, b, role):
    ref = enroll(src, rec, role)
    with redirect_stdout(StringIO()):
        cases = p.enroll(b, a, role)
        scored = p.predict(cases)
    assert (
        len(ref)
        == len(cases)
        == len({z[1] for z in ref})
        == len({c.key for c in cases})
    )
    for r, c in zip(ref, cases, strict=True):
        assert r[:2] == c[:2]
        check(r[2], c.x)
        check(r[3:], c[3:])
    assert len(scored) == len({r.key for r, v in scored})
    res = []
    byhour = defaultdict(list)
    for hr, group in groupby(ref, lambda z: z[0] // 36000):
        old = [z for z in ref if hr * 36000 - z[0] >= 36600]
        y = np.array([r[3] for r in old])
        if len(old) < 40 or min(y.sum(), len(y) - y.sum()) < 5:
            continue
        features = np.array([r[2] for r in old])
        co = [fit(features[:, :size], y) for size in [9, 17, 18]]
        for t, key, x, obs, pre, late in group:
            pred = [expit(np.dot(w, x[: len(w)])) for w in co] + [
                expit(np.dot(co[-1], x[:-1] + [late]))
            ]
            res.append((key, pred))
            byhour[hr].append(-np.log2([v if obs else 1 - v for v in pred[:3]]))
    assert len(scored) == len(res) > 0
    for (r, values), (key, pr) in zip(scored, res, strict=True):
        assert r.key == key
        check(values, pr, 1e-6)
    loss = np.mean([np.mean(l, axis=0) for l in byhour.values()], axis=0)
    agg = p.reduce(
        [(role, r.time // 36000) for r, _ in scored],
        np.array(
            [
                -np.log2(np.array(v[:3]) if r.y else 1 - np.array(v[:3]))
                for r, v in scored
            ]
        ),
    )
    check(loss, agg, 1e-6)
    print(
        "recipient",
        role,
        "known, forecast, hours:",
        len(cases),
        len(scored),
        len(byhour),
        "H C F",
        *(f"{v:.6f}" for v in loss),
    )


def main(path):
    a, b = raw(path)
    left, right = p.read(path)
    for shift in [0, -200, 200]:
        print("b shift (ticks):", shift)
        z = {t + shift: x for t, x in b.items()}
        v = right._replace(t=right.t + shift)
        runs = audit_depth(a, z, left, v)
        if shift == 0:
            example(runs)
        audit_forecast(z, a, v, left, "a")
        audit_forecast(a, z, left, v, "b")
    print(
        "UTC keys, profiles, features, pre and decoy flags, BFGS probabilities and grouped losses agree."
    )


if __name__ == "__main__":
    main(sys.argv[1])
