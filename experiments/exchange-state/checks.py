"""Everything looked at after the score. None of it was planned in detail, no p here is corrected for the number of looks.

  checks.py INPUTS         INPUTS holds retagged.csv and S06/, the movement files sw??_????prh*.mat
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import *
from scipy.io import loadmat

BOTH = {**OPEN, **HELD}
FAST = lambda c: c[3].startswith("5R")
PARTS = {"all codas": lambda r: r, "own codas only": lambda r: [c for c in r if c[4]], "codas of other whales only": lambda r: [c for c in r if not c[4]],
         "5R codas taken out": lambda r: [c for c in r if not FAST(c)], "first three codas only": lambda r: r[:3]}


def pair(job):
    name, (e, t, y, X), (e2, t2, y2, X2), cols, only = job
    Z, Q = scaled(X, e)[:, cols], scaled(X2, e2)[:, cols]
    V = Q @ rule(Z, y).T
    a = against(lambda q: ranked(left_out(Z, q, e), q, e, only), y, t, 5, 1999)
    b = against(lambda q: ranked(V, q, e2, only), y2, t2, 6, 1999)
    return f"{name:44s} open {a[0]:4.0%} (p {a[4]:.4f}, n {len(y)}) | held out {b[0]:4.0%} (p {b[4]:.4f}, n {len(y2)})"


def humps(x):
    """Gain in BIC of two normal curves over one for ln duration, their centres and weights."""
    x, n, best = np.log(x), len(x), -1e9
    for q in (0.2, 0.35, 0.5, 0.65, 0.8):
        a, b, w = x[x <= np.quantile(x, q)], x[x > np.quantile(x, q)], np.array([q, 1 - q])
        m, s = np.array([a.mean(), b.mean()]), np.maximum([a.std(), b.std()], 0.02)
        for _ in range(200):
            f = w * np.exp(-0.5 * ((x[:, None] - m) / s) ** 2) / s / np.sqrt(2 * np.pi)
            r = f / f.sum(1, keepdims=True)
            k = r.sum(0)
            m = (r * x[:, None]).sum(0) / k
            s, w = np.maximum(np.sqrt((r * (x[:, None] - m) ** 2).sum(0) / k), 0.02), k / n
        L = np.log((w * np.exp(-0.5 * ((x[:, None] - m) / s) ** 2) / s / np.sqrt(2 * np.pi)).sum(1)).sum()
        best, keep = (L, (np.exp(m), w)) if L > best else (best, keep)
    return 2 * (best + n / 2 * np.log(2 * np.pi * x.var()) + n / 2) - 3 * np.log(n), *keep


def main():
    folder = sys.argv[1]
    A, B, every = table(folder, OPEN), table(folder, HELD), list(range(13))
    P = {k: (arrays(A, f), arrays(B, f)) for k, f in PARTS.items()}
    jobs = [("all thirteen signs", *P["all codas"], every, None), ("mean duration alone", *P["all codas"], [4], None), ("share of 5R alone", *P["all codas"], [9], None),
            ("number, timing and overlap alone", *P["all codas"], [0, 1, 2, 3], None)]
    jobs += [(k, *P[k], [i for i in every if i != 9] if "5R" in k else every, None) for k in list(PARTS)[1:]]
    jobs += [(f"{NAMES[a]} against {NAMES[b]}", *P["all codas"], every, (a, b)) for a, b in PAIRS]
    with ProcessPoolExecutor(12) as pool:
        print("\n".join(pool.map(pair, jobs)), flush=True)

    (e, t, y, X), (e2, t2, y2, X2) = P["all codas"]
    Z = scaled(X, e)
    for name, V, y, e in (("open", left_out(Z, y, e), y, e), ("held out", scaled(X2, e2) @ rule(Z, y).T, y2, e2)):
        by = {str(q): ranked(V[e == q], y[e == q], e[e == q]) for q in np.unique(e)}
        by = {q: s for q, s in by.items() if np.isfinite(s)}
        said = V.argmax(1)
        print(f"\n{name}, by encounter: " + ", ".join(f"{q} {s:.0%}" for q, s in by.items()) + f"; equal weights {np.mean(list(by.values())):.1%}; {sum(s > 0.5 for s in by.values())} of {len(by)} above one half, least possible p {0.5 ** len(by):.4f}")
        print(f"  naming one of the three outright: {np.mean(said == y):.1%} right, always the commonest {np.bincount(y).max() / len(y):.1%}; going down or not: {np.mean((said == 0) == (y == 0)):.1%}")
        print("  " + "; ".join(f"{NAMES[a]}: said " + ", ".join(f"{NAMES[b]} {np.sum((y == a) & (said == b))}" for b in range(3)) for a in range(3)))

    rows = A + B
    print("\nDuration of 1+1+3, s, mean over exchanges with two or more of them (codas / exchanges), one tag a day")
    M = []
    for e in sorted({r[0] for r in rows}):
        v = [[[c[1] for c in r[3] if c[3] == "1+1+3"] for r in rows if r[0] == e and r[2] == k] for k in range(3)]
        v = [[q for q in k if len(q) >= 2] for k in v]
        M.append([np.mean([np.mean(q) for q in k]) if k else np.nan for k in v])
        print(f"  {e:8s}" + "".join(f"  {n} {m:.2f} ({sum(map(len, k))}/{len(k)})" if k else f"  {n} -" for n, m, k in zip(NAMES, M[-1], v)))
    M = np.array(M)
    for a, b in ((1, 0), (2, 0), (1, 2)):
        d = (M[:, a] - M[:, b])[np.isfinite(M[:, a] - M[:, b])]
        print(f"  {NAMES[a]} longer than {NAMES[b]} in {(d > 0).sum()} of {len(d)} encounters, mean {d.mean():+.2f} s")

    codas, _, on = read(folder)                                         # every 1+1+3 of every tag, by the wearer's vertical speed over 30 s
    C, D = [], {}
    for t in sorted(codas):
        if t == "sw133b":
            continue
        m = loadmat(next((Path(folder) / "S06").glob(f"sw??_{t[2:]}prh*.mat")), variable_names=["p", "fs"])
        p, fs = m["p"].ravel(), float(m["fs"].ravel()[0])
        D[t] = p[(np.arange(int(len(p) / fs)) * fs).astype(int)]
        for s, d, n, k, own in codas[t]:
            i, w = int(s * fs), int(15 * fs)
            if k == "1+1+3" and on[t][0] + 20 < s < on[t][1] - 20 and i >= w and i + w < len(p):
                C.append((BOTH[t[2:5]], t, s, d, own, p[i], (p[i + w] - p[i - w]) / 30))
    e, t, own = np.array([c[0] for c in C]), np.array([c[1] for c in C]), np.array([c[4] for c in C])
    s, d, z, v = (np.array([c[i] for c in C]) for i in (2, 3, 5, 6))
    way = np.select([v > 0.4, v < -0.4, abs(v) <= 0.2], [0, 1, 2], 3)
    print(f"\nEvery 1+1+3 of every tag ({len(d)}) by vertical speed: sinking over 0.4 m/s, rising over 0.4, level under 0.2")
    for a, b in ((0, 10), (10, 30), (30, 100), (100, 500)):
        q = [(way == k) & (z >= a) & (z < b) for k in range(3)]
        print(f"  {a:3d}-{b:3d} m " + "".join(f"  {n} {d[m].mean():.2f} ({m.sum()})" if m.sum() > 4 else f"  {n} -" for n, m in zip(("sinking", "rising", "level"), q)))
    k = way < 3
    X = np.column_stack([way[k] == 1, way[k] == 2, s[k] / 3600] + [t[k] == q for q in np.unique(t[k])]).astype(float)
    b = np.linalg.lstsq(X, np.log(d[k]), rcond=None)[0]
    print(f"  tag and hours since tagging held: rising {np.exp(b[0]) - 1:+.0%}, level {np.exp(b[1]) - 1:+.0%} against sinking")
    for name, m in (("sinking", way == 0), ("rising", way == 1)):
        r = [np.corrcoef(abs(v[m & (e == q)]), np.log(d[m & (e == q)]))[0, 1] for q in np.unique(e) if (m & (e == q)).sum() >= 10]
        print(f"  while {name}, correlation of speed with ln duration by encounter: " + ", ".join(f"{x:+.2f}" for x in r))
    deep = lambda r: np.median([D[r[1]][min(int(c[0]), len(D[r[1]]) - 1)] for c in r[3]])
    down = [(deep(r), np.exp(np.mean([np.log(max(c[1], 0.05)) for c in r[3]]))) for r in rows if r[2] == 0]
    few = lambda q: f"{len(q)} exchanges, mean coda {np.mean(q):.2f} s"
    print(f"  exchanges going down with the whale above 50 m: {few([b for a, b in down if a < 50])}; below: {few([b for a, b in down if a >= 50])}")
    print("\nOne hump or two in the duration of 1+1+3 (gain in BIC over 10 is strong)")
    for label, group in [(q, e == q) for q in np.unique(e)] + [(q + " own", (t == q) & own) for q in np.unique(t)]:
        if group.sum() >= (15 if "own" in label else 40):
            g, c, w = humps(d[group])
            cut, share = np.sqrt(c[0] * c[1]), lambda k: f"{np.mean(d[group & (way == k)] < cut):.0%} of {(group & (way == k)).sum()}" if (group & (way == k)).any() else "-"
            print(f"  {label:12s} n {group.sum():3d}  gain {g:+6.1f}  centres {c[0]:.2f} and {c[1]:.2f} s, slow share {w[1]:.0%} | fast when sinking {share(0)}, level {share(2)}, rising {share(1)}")


if __name__ == "__main__":
    main()
