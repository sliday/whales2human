"""Check 6 of plan.md: chance from dealt hunts that all end in time.    python3 fits.py DATA SITE [SITE ...]"""
import csv
import sys

import numpy as np

import joint_silence as js


def limits(data, site, F):
    """latest end that step 3 allows, for each file of F"""
    folder = f"shru_{site[-4:]}_{'slope' if site[:5] == 'slope' else 'canyon'}"
    b = np.sort([js.start(q["file"].rsplit("/", 1)[1][5:-5]) for q in csv.DictReader(open(f"{data}/inputs.csv")) if folder in q["file"]])
    k = [np.searchsorted(b, f[1][0], "right") - 1 for f in F]
    return [min(b[q + 1] if q + 1 < len(b) else 1e18, b[q] + 13740) - js.AFTER for q in k]


def fitting(x, y, limit, n, rng):
    assert (y <= limit).all()
    d, r = np.repeat((y - x)[None], n, 0), np.arange(n)
    for _ in range(60 * len(x)):
        i, j = rng.integers(len(x), size=(2, n))
        a, b = d[r, i], d[r, j]
        ok = (x[i] + b <= limit) & (x[j] + a <= limit)
        d[r[ok], i[ok]], d[r[ok], j[ok]] = b[ok], a[ok]
    return x + d


def main(data, sites):
    F, E = [], []
    for s in sites:
        f = js.load(data, [s])[0]
        F += f
        E += limits(data, s, f)
    rng = np.random.default_rng(2)
    late = [(js.deal(x, y, 500, rng) > e).mean() * len(x) for (_, x, y, _), e in zip(F, E)]
    print(f"free deals put {sum(late) / sum(len(f[1]) for f in F):.1%} of the ends too late")
    G = [fitting(x, y, e, js.DEALS, rng) for (_, x, y, _), e in zip(F, E)]
    days = sorted({f[0] for f in F})
    for name, k in (("ends within 5 minutes", {}), ("ends within 2 minutes", dict(near=120.0)), ("ends within 10 minutes", dict(near=600.0)), ("begun 3 to 15 minutes apart", dict(band=(180, 900))), ("begun 15 minutes apart or more", dict(band=(900, 1e9)))):
        O, D = np.zeros((len(days), 2)), np.zeros((len(days), 2, js.DEALS))
        for (day, x, y, z), g in zip(F, G):
            q = days.index(day)
            O[q] += np.array(js.pairs(x, y[None], z, **k))[:, 0]
            D[q] += js.pairs(x, g, z, **k)
        print(name + ":", js.text(js.result(O, D)))
        if not k:
            h = O[:, 0].argmax()
            print(f"  without {days[h]}:", js.text(js.result(np.delete(O, h, 0), np.delete(D, h, 0))))
            R = {d: js.result(np.delete(O, q, 0), np.delete(D, q, 0)) for q, d in enumerate(days) if O[q, 0]}
            w = max(R, key=lambda d: R[d][3])
            print(f"  largest p with one day left out, {w}:", js.text(R[w]))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
