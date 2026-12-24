"""Could a noisy hour make two paces look alike? Clicks lost in noise lengthen the intervals of every whale of that hour. Checks without a vote.

    python3 heard.py table CLICKS DATA SITE       how well each whale was heard, from the click tables of scan.py
    python3 heard.py score DATA SITE [SITE ...]   the likeness and the forecast with that taken off, and with ranks in place of paces

heard-SITE.csv: share of double intervals among double and single ones, share of intervals near half the middle one, level of the clicks over the noise (dB), noise (dB).
The first two are ratios of intervals, so they do not grow with the interval itself."""
import csv
import gzip
import sys
from collections import defaultdict

import numpy as np

from pace import Gulf, text
from tracks import HALF, sine

LOST, HALVES = 0.20, 0.15
NAMES = "missed", "halves", "level", "noise"


def table(clicks, data, site):
    M, F = defaultdict(list), defaultdict(list)
    for q in csv.DictReader(gzip.open(f"{data}/minutes-{site}.csv.gz", "rt")):
        M[q["whale"]].append((float(q["time"]), float(q["interval"]), float(q["sine"])))
    from datetime import datetime, timezone
    for q in csv.DictReader(open(f"{data}/whales-{site}.csv")):
        F[q["file"]].append(q["whale"])
    out = csv.writer(open(f"{data}/heard-{site}.csv", "w"), lineterminator="\n")
    out.writerow(["whale", *NAMES])
    rows = {}
    for f, W in F.items():
        z = np.load(f"{clicks}/SHRU_{f}.npz")
        d, t, noise = z["d"], z["t"], z["noise"]
        m = d[:, 11] > d[:, 13]
        d, t = d[m], t[m]
        s, begin = sine(d), datetime.strptime(f, "%Y_%m%d_%H%M%S").replace(tzinfo=timezone.utc).timestamp()
        for w in W:
            a = np.array(M[w])
            x = a[:, 0] - begin
            k = (t >= x[0] - 30) & (t < x[-1] + 30)
            k[k] = abs(s[k] - np.interp(t[k], x, a[:, 2])) < HALF
            c, share, half = t[k], [], []
            for u, p in zip(x, a[:, 1]):
                g = np.diff(c[(c >= u - 30) & (c < u + 30)])
                if len(g) > 3 and p > 0:
                    one, two = (abs(g / p - 1) < 0.2).sum(), (abs(g / p - 2) < 0.3).sum()
                    share.append(two / max(one + two, 1)), half.append((abs(g / p - 0.5) < 0.08).mean())
            n = noise[int(max(x[0], 0)):int(x[-1]) + 1, 1]
            rows[int(w)] = [np.mean(share), np.mean(half), 20 * np.log10(np.median(d[k, 7])), 20 * np.log10(np.nanmedian(n))]
    for w in sorted(rows):
        out.writerow([w, *(f"{v:.3f}" for v in rows[w])])


def show(G, name):
    a, d = G.at_once(), G.beyond(G.ahead())
    print(f"{name}\n  A {text(a)}\n  C {text(d).replace('pairs', 'moments')}, {d[6]:.1%}")


def score(data, sites):
    G = Gulf(data, sites)
    show(G, "paces as planned")
    H = np.concatenate([np.array([[float(q[k]) for k in NAMES] for q in csv.DictReader(open(f"{data}/heard-{s}.csv"))]) for s in sites])
    X = np.nan_to_num(H - np.array([np.nanmean(H[G.good & (G.site == c)], 0) for c in range(G.site.max() + 1)])[G.site])
    ok = G.good
    y = np.where(ok, G.z * G.sd, 0.0)
    print("pace of a whale against how well it was heard, coefficient of correlation:", ", ".join(f"{n} {np.corrcoef(X[ok, k], y[ok])[0, 1]:+.2f}" for k, n in enumerate(NAMES)))
    b = np.linalg.lstsq(X[ok], y[ok], rcond=None)[0]
    print(f"  together they explain {1 - np.var(y[ok] - X[ok] @ b) / np.var(y[ok]):.1%} of the spread")
    old = G.p
    G.p = [p - x @ b for p, x in zip(old, X)]
    G.settle()
    show(G, "less what follows from how well a whale was heard")
    G.p = old
    G.settle()
    keep = G.I, G.J
    well = (H[:, 0] <= LOST) & (H[:, 1] <= HALVES)
    m = well[G.I] & well[G.J]
    G.I, G.J = G.I[m], G.J[m]
    show(G, f"only whales with at most {LOST:.0%} double and {HALVES:.0%} half intervals")
    G.I, G.J = keep
    m = np.array([np.median(p) if len(p) else np.nan for p in G.p])
    lo, hi = np.nanpercentile(m[ok], [2, 98])
    G.p = [np.clip(p, lo, hi) for p in old]
    G.settle()
    show(G, f"paces cut off at {np.exp(lo):.2f} and {np.exp(hi):.2f} s")
    G.p = old
    G.settle()
    z = G.z.copy()
    for c in range(G.site.max() + 1):
        k = np.nonzero(ok & (G.site == c))[0]
        G.z[k] = (np.argsort(np.argsort(z[k])) / max(len(k) - 1, 1) - 0.5) * 12 ** 0.5
    print(f"ranks in place of paces\n  A {text(G.at_once())}")


if __name__ == "__main__":
    table(*sys.argv[2:5]) if sys.argv[1] == "table" else score(sys.argv[2], sys.argv[3:])
