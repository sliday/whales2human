"""After the score: jolts come early. Is the whale still settling? Usage: attack.py S06_DIR"""
import importlib.util
import pathlib
import sys

import numpy as np
import scipy.io

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
rng = np.random.default_rng(7)
base = s.rests(sys.argv[1])
track = {}
for tag in s.RESTS:
    m = scipy.io.loadmat(next(pathlib.Path(sys.argv[1]).glob(f"{tag}prh*.mat")), variable_names=["Aw", "p", "fs"])
    fs = float(m["fs"].squeeze())
    n = int(len(m["p"]) / fs)
    i = (np.arange(n + 1) * fs).astype(int)
    mean = lambda v: np.add.reduceat(np.nan_to_num(v), i[:-1], 0)[:n] / np.diff(i)[:, None]
    a = mean(m["Aw"])
    track[tag] = a / np.linalg.norm(a, axis=1, keepdims=True), mean(m["p"].reshape(-1, 1))[:, 0]


def early(q, edge=60):
    """Two-sided p for the mean place, with the first and last `edge` seconds left out"""
    d = []
    for t, a, n, j in q:
        c = edge - 60
        k = j[(j >= c) & (j < n - c)] - c
        if n - 2 * c > 120:
            d.append((t, a, n - 2 * c, k))
    r, m, _, _ = s.test(d, s.late, s.turned, 10)
    z = np.array([s.late(s.turned(d)) for _ in range(4000)])
    return r, sum(len(x[3]) for x in d), (1 + (np.abs(z - .5) >= abs(r - .5)).sum()) / 4001


for edge in (60, 120, 180, 240):
    r, k, p = early(base, edge)
    print(f"first and last {edge} s left out: {k} jolts, place {r:.3f}, two-sided p {p:.4f}")
rate = [[0, 0] for _ in range(10)]
for t, a, n, j in base:
    for m in range(10):
        lo = m * 120
        rate[m][0] += ((j + 60 >= lo) & (j + 60 < lo + 120)).sum()
        rate[m][1] += max(0, min(n + 60, lo + 120) - max(60, lo))
print("jolts an hour by two minutes from the start of the rest: " + ", ".join(f"{3600 * x / y:.0f}" for x, y in rate if y > 1800))
# settling: slow turn of the body and speed up or down, in each tenth of the rest
turn, sink = np.zeros((len(base), 5)), np.zeros((len(base), 5))
steady = []
for r, (t, a, n, j) in enumerate(base):
    up, z = track[t]
    w = np.array([np.degrees(np.arccos(np.clip(up[u] @ up[u + 20], -1, 1))) for u in range(a + 60, a + 60 + n)])  # turn in 20 s
    v = np.abs([z[u + 20] - z[u] for u in range(a + 60, a + 60 + n)]) / 20
    for k in range(5):
        c = slice(k * n // 5, (k + 1) * n // 5)
        turn[r, k], sink[r, k] = np.median(w[c]), np.median(v[c])
    # early part with the body as steady as in its later half?
    calm = np.array([w[max(0, int(h) - 40):max(1, int(h) - 19)].mean() if h >= 40 else np.nan for h in j])
    steady += [(r, h / n, c <= np.median(w[n // 2:])) for h, c in zip(j, calm) if np.isfinite(c)]
print("median turn in 20 s by fifth of the rest, degrees: " + " ".join(f"{x:.1f}" for x in np.median(turn, 0)) + " | speed up or down, m/s: " + " ".join(f"{x:.3f}" for x in np.median(sink, 0)))
q = [p for _, p, c in steady if c]
print(f"jolts out of a posture as steady as in the second half of the rest: {len(q)}, place {np.mean(q):.3f}, in the first half {sum(x < .5 for x in q)}")
who = {}
for t, a, n, j in base:
    if len(j):
        who.setdefault((t, a), []).append(((j + .5) / n).mean())
v = np.array([x[0] for x in who.values()])
print(f"rests with jolts {len(v)}, mean place in the first half in {(v < .5).sum()}")
# jolts an hour in early and late halves, apart for a steady and a drifting body (turn from 40 to 20 s before)
cell = {(e, c): [0, 0] for e in (0, 1) for c in (0, 1)}
rows = []
for r, (t, a, n, j) in enumerate(base):
    up, _ = track[t]
    w = np.array([np.degrees(np.arccos(np.clip(up[u - 40] @ up[u - 20], -1, 1))) for u in range(a + 60, a + 60 + n)])
    calm, half = (w <= np.median(w)).astype(int), (np.arange(n) < n / 2).astype(int)
    hit = np.zeros(n)
    hit[j.astype(int)] = 1
    rows.append((calm, half, hit))
    for e in (0, 1):
        for c in (0, 1):
            k = (half == e) & (calm == c)
            cell[e, c][0] += hit[k].sum()
            cell[e, c][1] += k.sum()
for c, word in ((1, "steady"), (0, "drifting")):
    print(f"{word} body: first half {cell[1, c][0]:.0f} jolts, {3600 * cell[1, c][0] / cell[1, c][1]:.0f} an hour; second half {cell[0, c][0]:.0f} jolts, {3600 * cell[0, c][0] / cell[0, c][1]:.0f} an hour")
# Mantel-Haenszel ratio early to late with the steadiness held, jolts turned in a circle for chance
def ratio(rs):
    up = dn = 0
    for c in (0, 1):
        a = sum(h[(e == 1) & (k == c)].sum() for k, e, h in rs); b = sum(h[(e == 0) & (k == c)].sum() for k, e, h in rs)
        na = sum(((e == 1) & (k == c)).sum() for k, e, h in rs); nb = sum(((e == 0) & (k == c)).sum() for k, e, h in rs)
        up, dn = up + a * nb / (na + nb), dn + b * na / (na + nb)
    return up / dn
r = ratio(rows)
z = np.array([ratio([(k, e, np.roll(h, rng.integers(len(h)))) for k, e, h in rows]) for _ in range(2000)])
print(f"early to late with steadiness held: {r:.2f} times, chance {np.quantile(z, .025):.2f} to {np.quantile(z, .975):.2f}, two-sided p {2 * min(np.mean(z >= r), np.mean(z <= r)):.4f}")
s2 = [(e, k, h) for k, e, h in rows]
q = ratio(s2)
z = np.array([ratio([(e, k, np.roll(h, rng.integers(len(h)))) for e, k, h in s2]) for _ in range(2000)])
print(f"steady to drifting with the half held: {q:.2f} times, chance {np.quantile(z, .025):.2f} to {np.quantile(z, .975):.2f}")
