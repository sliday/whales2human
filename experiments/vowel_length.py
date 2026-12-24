"""Does the spectral class of a coda set its length? See vowel-length-plan.md.

python experiments/vowel_length.py INPUTS control   # made-up lengths only
python experiments/vowel_length.py INPUTS score1  # labels, days and depth
python experiments/vowel_length.py INPUTS score2  # two lengths of i
"""
import collections
import csv
import hashlib
import math
import pathlib
import sys

import numpy as np
from scipy import io, stats
from scipy.optimize import minimize

FOUR = "ATWOOD", "FORK", "PINCHY", "TBB"
PUBLISHED = -.1318
HERE = pathlib.Path(__file__).parent


def read(root):
    root = pathlib.Path(root)
    for line in (HERE / "vowel-length.sha256").read_text().splitlines():
        want, name = line.split()
        assert hashlib.sha256((root / name).read_bytes()).hexdigest() == want, name
    table = lambda name: list(csv.DictReader(open(root / name, encoding="utf-8-sig")))
    clock = {r["codaNUM2018"].split(".")[0]: r for r in table("S19A/retag.csv")}
    auto = {r["codanum"]: r["autovbycoda"] for r in table("S58B/codasp.csv")}
    own = collections.defaultdict(list)
    for k, r in clock.items():
        if r["Focal"] == "1.0":
            own[r["Tag"]].append((float(r["TsTo"]), float(r["TsTo"]) + float(r["Duration"]), k))
    bout = {10: {}, 60: {}}
    for gap in bout:
        for tag, x in own.items():
            x.sort()
            n = 0
            for i, (start, _, k) in enumerate(x):
                n += i > 0 and start - x[i - 1][1] >= gap
                bout[gap][k] = tag, n
    # codas credited to the wearers of two tags on one date
    twice, days = set(), collections.defaultdict(list)
    for tag, x in own.items():
        for *_, k in x:
            r = clock[k]
            days[r["Date"]].append((tag, int(r["nClicks"]), k, np.array([float(r[f"ICI{i}"]) for i in range(1, 41)])))
    for x in days.values():
        for i, a in enumerate(x):
            for b in x[:i]:
                if a[0] != b[0] and a[1] == b[1] > 2 and np.abs(a[3] - b[3]).max() < .002:
                    twice |= {a[2], b[2]}
    depth, rows = {}, []
    for r in table("S58B/codamd.csv"):
        k = r["codanum"]
        if r["codatype"] != "1+1+3" or r["handv"] not in ("a", "i") or k not in clock:
            continue
        c = clock[k]
        assert abs(float(c["Duration"]) - float(r["Duration"])) < .001 and c["Focal"] == "1.0"
        tag, start = c["Tag"], float(c["TsTo"])
        if r["whale"] in FOUR and tag not in depth:
            m = io.loadmat(next((root / "S06").glob(f"sw??_{tag[2:]}prh10.mat")), variable_names=["p", "fs"])
            depth[tag] = m["p"].ravel(), float(m["fs"].ravel()[0])
        p = depth[tag][0][int(start * depth[tag][1])] if tag in depth else math.nan
        rows.append(dict(k=k, whale=r["whale"], tag=tag, start=start, y=float(r["Duration"]), i=r["handv"] == "i",
                         bout=bout[10][k], wide=bout[60][k], agree=auto[k] == r["handv"], twice=k in twice, depth=p))
    return sorted(rows, key=lambda r: (r["tag"], r["start"]))


def groups(rows, key="bout"):
    out = collections.defaultdict(list)
    for j, r in enumerate(rows):
        out[r[key]].append(j)
    return [np.array(v) for v in out.values()]


def inside(y, lab, gs):
    """Least squares slope with one level per group, and each group's share of numerator and denominator."""
    parts = np.array([((lab[g] - lab[g].mean()) @ y[g], ((lab[g] - lab[g].mean()) ** 2).sum()) for g in gs])
    return parts[:, 0].sum() / parts[:, 1].sum(), parts


def test1(y, lab, gs, rng, draws):
    gs = [g for g in gs if 0 < lab[g].sum() < len(g)]
    b, parts = inside(y, lab, gs)
    left = (parts[:, 0].sum() - parts[:, 0]) / (parts[:, 1].sum() - parts[:, 1])
    n = len(gs)
    se = math.sqrt((n - 1) / n * ((left - left.mean()) ** 2).sum())
    half = stats.t.ppf(.975, n - 1) * se
    null = np.zeros(draws)
    for g in gs:
        z = lab[g] - lab[g].mean()
        every = np.array([np.roll(z, s) @ y[g] for s in range(len(g))])
        null += every[rng.integers(len(g), size=draws)]
    null /= parts[:, 1].sum()
    p = (1 + (np.abs(null) >= abs(b) - 1e-12).sum()) / (1 + draws)
    return dict(b=b, lo=b - half, hi=b + half, p=p, bouts=n, codas=sum(map(len, gs)))


def verdict(r):
    if r["p"] < .05 and r["hi"] < 0:
        return "survives" + (", smaller" if r["lo"] > PUBLISHED else "")
    return "not seen at the published size" if r["p"] >= .05 and r["lo"] > PUBLISHED else "inconclusive"


def model(y, x, who):
    """REML fit of y ~ x + (x | who), as in the published script. Returns slope, t and the per-whale lines."""
    X = np.column_stack([np.ones(len(y)), x]).astype(float)
    names = sorted(set(who))
    S = [(X[g].T @ X[g], X[g].T @ y[g], y[g] @ y[g]) for g in (np.flatnonzero(who == w) for w in names)]

    def solve(q):
        L = np.array([[q[0], 0], [q[1], q[2]]])
        A, b, c, logdet = np.zeros((2, 2)), np.zeros(2), 0., 0.
        for xx, xy, yy in S:
            M = np.eye(2) + L.T @ xx @ L
            K = L @ np.linalg.solve(M, L.T)
            A, b, c = A + xx - xx @ K @ xx, b + xy - xx @ K @ xy, c + yy - xy @ K @ xy
            logdet += np.linalg.slogdet(M)[1]
        B = np.linalg.solve(A, b)
        return A, B, c - b @ B, logdet, L

    def loss(q):
        A, _, r, logdet, _ = solve(q)
        return logdet + np.linalg.slogdet(A)[1] + (len(y) - 2) * math.log(r)

    q = min((minimize(loss, s, method="Nelder-Mead", options=dict(xatol=1e-5, fatol=1e-7, maxiter=3000))
             for s in ([.5, 0, .2], [.1, .1, .5])), key=lambda f: f.fun).x
    A, B, r, _, L = solve(q)
    se = math.sqrt(np.linalg.inv(A)[1, 1] * r / (len(y) - 2))
    lines = {w: B + L @ np.linalg.solve(np.eye(2) + L.T @ xx @ L, L.T @ (xy - xx @ B)) for w, (xx, xy, _) in zip(names, S)}
    return B[1], B[1] / se, lines


def dip(x):
    """Hartigan's dip, after the corrected algorithm of the R package diptest."""
    x = [0.] + sorted(map(float, x))
    n = len(x) - 1
    if x[1] == x[n]:
        return .5 / n
    mn, mj = [0] * (n + 1), [0] * (n + 1)
    mn[1], mj[n] = 1, n
    for j in range(2, n + 1):
        a = j - 1
        while a != 1 and (x[j] - x[a]) * (a - mn[a]) >= (x[a] - x[mn[a]]) * (j - a):
            a = mn[a]
        mn[j] = a
    for k in range(n - 1, 0, -1):
        a = k + 1
        while a != n and (x[k] - x[a]) * (a - mj[a]) >= (x[a] - x[mj[a]]) * (k - a):
            a = mj[a]
        mj[k] = a
    low, high, best = 1, n, 1.
    while True:
        g, l = [0, high], [0, low]
        while g[-1] > low:
            g.append(mn[g[-1]])
        while l[-1] < high:
            l.append(mj[l[-1]])
        ig, ih, d = len(g) - 1, len(l) - 1, 0.
        lg, ll, ix, iv = ig, ih, ig - 1, 2
        if lg == ll == 2:
            d = 1.
        else:
            while True:
                a, b = g[ix], l[iv]
                if a > b:
                    c = g[ix + 1]
                    e = b - c + 1 - (x[b] - x[c]) * (a - c) / (x[a] - x[c])
                    iv += 1
                    if e >= d:
                        d, ig, ih = e, ix + 1, iv - 1
                else:
                    c = l[iv - 1]
                    e = (x[a] - x[c]) * (b - c) / (x[b] - x[c]) - (a - c - 1)
                    ix -= 1
                    if e >= d:
                        d, ig, ih = e, ix + 1, iv
                ix, iv = max(ix, 1), min(iv, ll)
                if g[ix] == l[iv]:
                    break
        if d < best:
            break
        for path, first, last, sign in (g, ig, lg, 1), (l, ih, ll, -1):
            for j in range(first, last):
                b, e = sorted((path[j], path[j + 1]))
                if e - b > 1 and x[e] != x[b]:
                    slope = (e - b) / (x[e] - x[b])
                    best = max(best, max(sign * (q - b - (x[q] - x[b]) * slope) + 1 for q in range(b, e + 1)))
        if (low, high) == (g[ig], l[ih]):
            break
        low, high = g[ig], l[ih]
    return best / (2 * n)


def spread(y, gs):
    """Between-group and within-group variance (unequal sizes, method of moments)."""
    n, k = len(y), len(gs)
    within = sum(((y[g] - y[g].mean()) ** 2).sum() for g in gs) / (n - k)
    size = np.array([len(g) for g in gs])
    m0 = (n - (size ** 2).sum() / n) / (k - 1)
    between = (sum(len(g) * (y[g].mean() - y.mean()) ** 2 for g in gs) / (k - 1) - within) / m0
    return max(between, 0), within


def one_length(size, between, within, shape, rng):
    k = len(size)
    mean = rng.standard_normal(k) if shape == "normal" else (rng.random(k) - .5) * math.sqrt(12)
    return np.repeat(mean * math.sqrt(between), size) + rng.standard_normal(sum(size)) * math.sqrt(within)


def flat(n, rng, draws):
    return np.sort([dip(rng.random(n)) for _ in range(draws)])


def share(null, d):
    return (1 + (null >= d - 1e-12).sum()) / (1 + len(null))


def halves(y):
    """Best split of y into a short and a long group (2-means in one dimension)."""
    s = np.sort(y)
    cost = [s[:j].var() * j + s[j:].var() * (len(s) - j) for j in range(1, len(s))]
    j = int(np.argmin(cost)) + 1
    return (s[j - 1] + s[j]) / 2, s[:j].mean(), s[j:].mean(), cost[j - 1] / len(s)


def neighbours(rows, gs):
    return [(a, b) for g in gs for a, b in zip(g, g[1:]) if rows[b]["start"] - rows[a]["start"] - rows[a]["y"] < 10]


def control(rows, rng):
    lab = np.array([r["i"] for r in rows], float)
    y = np.array([r["y"] for r in rows])
    gs = groups(rows)
    between, within = spread(y, gs)
    e = [y[g] - y[g].mean() for g in gs if len(g) > 4]
    lag = sum(v[1:] @ v[:-1] for v in e) / sum(v @ v for v in e)
    print(f"all labels together: spread between bouts {between ** .5:.3f} s, within {within ** .5:.3f} s, lag-one {lag:.2f}")
    phi = max(lag, 0)
    for name, effect, wander in ("no difference", 0, 0), ("no difference, wandering tempo", 0, 1), ("-0.05 s", -.05, 0), ("-0.132 s", PUBLISHED, 0):
        got = collections.Counter()
        hit = 0
        for _ in range(400):
            z = effect * lab
            for g in gs:
                step = rng.standard_normal(len(g))
                if wander:
                    v = np.cumsum(step) * math.sqrt(within) / 2
                else:
                    v = np.empty(len(g))
                    v[0] = step[0]
                    for j in range(1, len(g)):
                        v[j] = phi * v[j - 1] + math.sqrt(1 - phi ** 2) * step[j]
                    v *= math.sqrt(within)
                z[g] += v
            r = test1(z, lab, gs, rng, 999)
            got[verdict(r)] += 1
            hit += r["p"] < .05
        print(f"test 1, {name}: p < .05 in {hit / 4:.1f}% ", dict(got))
    for w in FOUR:
        own = [r for r in rows if r["whale"] == w and r["i"]]
        v, gi = np.array([r["y"] for r in own]), groups(own)
        size = [len(g) for g in gi]
        between, within = spread(v, gi)
        _, short, long, var = halves(v)
        cut5 = np.quantile(flat(len(v), rng, 2000), .95)
        line = [f"test 2, {w}, {len(v)} i in {len(size)} bouts:"]
        bar = 0
        for shape in "normal", "uniform":
            d = np.array([dip(one_length(size, between, within, shape, rng)) for _ in range(1000)])
            bar = max(bar, np.quantile(d, .95))
            line.append(f"one length ({shape} bouts) called two by the ordinary test {100 * (d > cut5).mean():.0f}%;")
        for how in "coda", "bout":
            hits = 0
            for _ in range(400):
                pick = rng.random(len(v)) < .5 if how == "coda" else np.repeat(rng.random(len(size)) < .5, size)
                hits += dip(np.where(pick, short, long) + rng.standard_normal(len(v)) * math.sqrt(var)) > bar
            line.append(f"two lengths picked per {how} found {hits / 4:.0f}%;")
        print(*line)


def score1(rows, every, rng):
    lab = np.array([r["i"] for r in rows], float)
    y = np.array([r["y"] for r in rows])
    who = np.array([r["whale"] for r in rows])
    b, t, lines = model(y, lab, who)
    print(f"published model: {len(rows)} codas, i - a = {b:.4f} s, t = {t:.2f}", {w: np.round(v, 3).tolist() for w, v in lines.items()})

    def show(name, keep, key="bout", source=rows):
        part = [r for r, k in zip(source, keep) if k]
        r = test1(np.array([q["y"] for q in part]), np.array([q["i"] for q in part], float), groups(part, key), rng, 20000)
        print(f"{name}: {r['b']:+.4f} s [{r['lo']:+.4f}, {r['hi']:+.4f}], p = {r['p']:.4f}, {r['bouts']} bouts, {r['codas']} codas | {verdict(r)}")
    print("\nTest 1, i minus a inside a bout")
    show("PRIMARY", [1] * len(rows))
    show("bouts of 60 s", [1] * len(rows), "wide")
    for w in FOUR:
        show(f"without {w}", who != w)
    for w in FOUR:
        show(f"only {w}", who == w)
    show("labels agree", [r["agree"] for r in rows])
    show("without codas credited twice", [not r["twice"] for r in rows])
    show("all whales", [1] * len(every), source=every)
    gs = groups(rows)
    pairs = neighbours(rows, gs)
    for name, first in ("a then i", 0), ("i then a", 1):
        d = [(y[q] - y[p]) * (1 if lab[q] else -1) for p, q in pairs if lab[p] != lab[q] and lab[p] == first]
        print(f"neighbours, {name}: i - a = {np.mean(d):+.4f} s, {len(d)} pairs, i shorter in {sum(v < 0 for v in d)}")
    same = [abs(y[q] - y[p]) for p, q in pairs if lab[p] == lab[q]]
    print(f"neighbours with one label: mean absolute change {np.mean(same):.4f} s, {len(same)} pairs")
    tags = groups(rows, "tag")
    null = []
    for _ in range(2000):
        z = lab.copy()
        for g in tags:
            z[g] = np.roll(lab[g], rng.integers(len(g)))
        null.append(model(y, z, who)[:2])
    null = np.array(null)
    print(f"published model, labels rotated over each day: |t| > 2 in {100 * (abs(null[:, 1]) > 2).mean():.1f}%, |t| >= {abs(t):.2f} in {100 * (abs(null[:, 1]) >= abs(t)).mean():.1f}%, slope as large in {100 * (abs(null[:, 0]) >= abs(b)).mean():.1f}%")
    shallow = np.array([r["depth"] < 20 for r in rows])
    bs, ts, ls = model(y[shallow], lab[shallow], who[shallow])
    print(f"published model above 20 m: {shallow.sum()} codas ({int(lab[shallow].sum())} i), {bs:+.4f} s, t = {ts:.2f}", {w: np.round(v, 3).tolist() for w, v in ls.items()})
    print("missing depth", sum(math.isnan(r["depth"]) for r in rows))

    print("\nTest 3, mean length by day")
    for g in tags_by_whale(rows):
        for name in "a", "i":
            v = y[g][lab[g] == (name == "i")]
            if len(v):
                print(rows[g[0]]["whale"], rows[g[0]]["tag"], name, f"{v.mean():.3f} s, {len(v)}")


def score2(rows, rng):
    print("Test 2, two lengths of i")
    for key in "bout", "wide":
        for w in FOUR:
            own = [r for r in rows if r["whale"] == w and r["i"]]
            v, gi = np.array([r["y"] for r in own]), groups(own, key)
            size = [len(g) for g in gi]
            between, within = spread(v, gi)
            d = dip(v)
            line = f"{key} {w}: {len(v)} i, {len(size)} bouts, dip {d:.4f}, ordinary p {share(flat(len(v), rng, 5000), d):.4f}, spread between bouts {between ** .5:.3f} within {within ** .5:.3f}, calibrated p"
            for shape in "normal", "uniform":
                line += f" {shape} {share(np.array([dip(one_length(size, between, within, shape, rng)) for _ in range(5000)]), d):.4f}"
            print(line)
    for w in FOUR:
        own = [r for r in rows if r["whale"] == w and r["i"]]
        v, gi = np.array([r["y"] for r in own]), groups(own)
        cut, short, long, _ = halves(v)
        near = np.array(neighbours(own, gi))
        side = v > cut
        cross = (side[near[:, 0]] != side[near[:, 1]]).sum()
        null = np.array([(s[near[:, 0]] != s[near[:, 1]]).sum() for s in (rng.permutation(side) for _ in range(20000))])
        big = [side[g] for g in gi if len(g) > 1]
        tags = collections.Counter((r["tag"], "long" if s else "short") for r, s in zip(own, side))
        print(f"{w}: cut {cut:.3f} s, short {short:.3f} ({(~side).sum()}), long {long:.3f} ({side.sum()}); neighbours on two sides {cross} of {len(near)}, shuffled mean {null.mean():.1f}, p {(1 + (null <= cross).sum()) / 20001:.5f}; bouts with both {sum(0 < s.sum() < len(s) for s in big)} of {len(big)};", dict(sorted(tags.items())))


def tags_by_whale(rows):
    return sorted(groups(rows, "tag"), key=lambda g: (rows[g[0]]["whale"], rows[g[0]]["tag"]))


if __name__ == "__main__":
    every = read(sys.argv[1])
    rows = [r for r in every if r["whale"] in FOUR]
    assert len(rows) == 628
    mode = sys.argv[2]
    if mode == "control":
        control(rows, np.random.default_rng(1))
    elif mode == "score1":
        score1(rows, every, np.random.default_rng(2))
    elif mode == "score2":
        score2(rows, np.random.default_rng(3))
