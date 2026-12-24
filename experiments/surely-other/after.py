"""Looked at after the score of other.py, no vote.   python3 after.py DATA"""
import csv
import sys
from pathlib import Path

import numpy as np

import other as O

data = Path(sys.argv[1])
d = O.load(data, O.ENTRANCE)
curve = O.make_curve(d)
H, k = O.background(d, "day", O.CLOSE), d["day"].max() + 1
W = O.draws(k, 4000)
m = ~d["far"] & (d["kind"] == -1)


def table(d, m):
    b, a = d["b"][m], d["a"][m]
    return O.table(b, d["z"][a], d["z"][b], O.turn(d["bear"][a] - d["bear"][b]) < O.CLOSE, d["anchor"][m], d["day"][b], k)


q = lambda x: f"({np.nanpercentile(x, 2.5):+.2f} to {np.nanpercentile(x, 97.5):+.2f})"
S = table(d, m)


def bracket(S, H):
    """As in the plan, but a true same whale is only as close as all pairs of one spacing, chance pairs included. This makes misreading as large as it can be"""
    s1, sw, sa, su = H[..., 1] / H[..., 0], H[..., 3] / H[..., 2], S[..., 1] / S[..., 0], S[..., 3] / S[..., 2]
    return [np.interp(np.clip((su - x) / (s1 - x), 0, 1), *curve) for x in (sa, sw)]


print("one whale as close as all pairs of one spacing, 59.2% and not 84.3%")
for lab, v, w in zip(("E_lo", "E_hi"), bracket(S.sum(0), H.sum(0)), bracket(W @ S, W @ H)):
    print(f"  {lab} {v:+.2f} {q(w)}")
worst = bracket(S.sum(0), H.sum(0))[1], bracket(W @ S, W @ H)[1]
v, w = O.numbers(S.sum(0), H.sum(0), curve), O.numbers(W @ S, W @ H, curve)
for lab, e, r in (("E_hi of the plan", v["E_hi"], w["E_hi"]), ("this worst case", *worst)):
    print(f"what is left of the finding with all of {lab}, {e:+.2f}, taken off: {v['b_all'] - e:+.2f} {q(w['b_all'] - r)}, above 0 in {np.mean(w['b_all'] > r):.1%} of draws")
print("slope on anchored whales only")
e = O.load(data, O.ENTRANCE, apart=O.CLOSE)
far_apart = O.turn(d["bear"][d["b"]] - d["bear"][d["a"]]) >= O.CLOSE
for lab, x, use in (("as planned", d, m), ("pair itself 12 degrees or more apart", d, m & far_apart), ("anchor 12 degrees or more from its partner", e, ~e["far"] & (e["kind"] == -1))):
    s = table(x, use)
    r = W @ s
    print(f"  {lab:46s} {s[:, 4].sum() / s[:, 5].sum():+.2f} {q(r[:, 4] / r[:, 5])}  {s[:, 0].sum():.0f} pairs, {len(np.unique(x['b'][use & x['anchor']]))} whales, {(s[:, 0] > 0).sum()} dates")
s = table(d, m)
lo = []
for g in np.flatnonzero(s[:, 0]):
    r = np.delete(s, g, 0).sum(0)
    lo.append(r[4] / r[5])
print(f"  leaving out one date at a time {min(lo):+.2f} to {max(lo):+.2f}")
# chance: anchored whales with their earlier whale taken from 24 to 72 hours away
r, pool = np.random.default_rng(5), {}
for n in np.flatnonzero(d["far"] & (d["kind"] == -1)):
    pool.setdefault(d["b"][n], []).append(d["a"][n])
    pool.setdefault(d["a"][n], []).append(d["b"][n])
n = np.flatnonzero(m & d["anchor"])
n = n[[x in pool for x in d["b"][n]]]
b = d["b"][n]
real = O.slopes(b, d["z"][d["a"][n]], d["z"][b], np.ones(len(b), bool), d["day"][b], k).sum(0)
z = []
for _ in range(4000):
    a = np.array([pool[x][r.integers(len(pool[x]))] for x in b])
    t = O.slopes(b, d["z"][a], d["z"][b], np.ones(len(b), bool), d["day"][b], k).sum(0)
    z.append(t[0] / t[1])
z = np.array(z)
print(f"  {len(n)} pairs that can be swapped: {real[0] / real[1]:+.2f}, whales of other days in their place {z.mean():+.2f}, 95% below {np.percentile(z, 95):+.2f}, as high in {((z >= real[0] / real[1]).sum() + 1) / 4001:.4f}")


# seasons
row_season = np.array([x.split()[0] for x in d["names"]])
for x in O.ENTRANCE:
    use = m & (row_season[d["b"]] == x)
    s = table(d, use)
    r = W @ s
    print(f"  season {x}: anchored {s[:, 4].sum() / s[:, 5].sum():+.2f} {q(r[:, 4] / r[:, 5])}  {s[:, 0].sum():.0f} pairs; all {s[:, 8].sum() / s[:, 9].sum():+.2f} {q(r[:, 8] / r[:, 9])}")

# the rows again, in the order of load(), for the hour, the loudness and the noise
rows = [r for n in O.ENTRANCE for r in csv.DictReader(open(data / "aeon" / O.PACE[n][0])) if r["station_day"][:-8] == O.PACE[n][1]]
assert len(rows) == len(d["z"])
clock = np.array([float(r["recording"].split("T")[1][:2]) + float(r["recording"].split("T")[1][2:4]) / 60 for r in rows])
print("hour of the day")
two = d["far"] & (d["kind"] == -1)
off = abs((d["dt"] + 12) % 24 - 12)
one = np.ones(len(two), bool)
for lab, use in (("two whales 24 to 72 hours apart, any hour", two), ("  within 1.5 hours of the same time of day", two & (off < 1.5)), ("  8 to 12 hours from it", two & (off >= 8))):
    s = table(d, use)
    r = W @ s
    print(f"  {lab:46s} slope {s[:, 8].sum() / s[:, 9].sum():+.2f} {q(r[:, 8] / r[:, 9])}  {use.sum()} pairs")
pool = {}
for x in np.flatnonzero(two & (off < 1.5)):
    pool.setdefault(d["b"][x], []).append(d["a"][x])
    pool.setdefault(d["a"][x], []).append(d["b"][x])
for lab, base in (("anchored", m & d["anchor"]), ("all", m)):
    n = np.flatnonzero(base)
    n = n[[x in pool for x in d["b"][n]]]
    b = d["b"][n]
    fit = lambda a: (lambda t: t[0] / t[1])(O.slopes(b, d["z"][a], d["z"][b], np.ones(len(b), bool), d["day"][b], k).sum(0))
    real = fit(d["a"][n])
    z = np.array([fit(np.array([pool[x][r2] for x, r2 in zip(b, (r0.integers(len(pool[x])) for x in b))])) for r0 in [np.random.default_rng(6)] for _ in range(4000)])
    print(f"  {lab}, whales of other days at the same time of day in A's place: {z.mean():+.2f}, 95% below {np.percentile(z, 95):+.2f}, real {real:+.2f} on {len(n)} pairs, as high in {((z >= real).sum() + 1) / 4001:.4f}")


def without(X, lab):
    """Pace after a least squares fit on X, all tracks of a season"""
    e = dict(d, z=d["z"].copy())
    for x in O.ENTRANCE:
        i = row_season == x
        A = X[i][:, X[i].any(0)]
        e["z"][i] -= A @ np.linalg.lstsq(A, e["z"][i], rcond=None)[0]
    s = table(e, m)
    r = W @ s
    print(f"  {lab}: anchored {s[:, 4].sum() / s[:, 5].sum():+.2f} {q(r[:, 4] / r[:, 5])}, all {s[:, 8].sum() / s[:, 9].sum():+.2f} {q(r[:, 8] / r[:, 9])}")


print("taken out of the pace first, season by season")
without(np.eye(8)[(clock // 3).astype(int)], "mean of each 3 hours of the day")
level = np.array([[1, float(r["snr"]), float(r["noise"])] for r in rows])
without(level, "loudness and noise, straight line")
without(np.c_[np.eye(8)[(clock // 3).astype(int)], level[:, 1:]], "both")
