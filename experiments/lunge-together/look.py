"""After the vote: a closer look at the pair. Exploratory.

Usage: python3 -I look.py DIR      (NumPy, SciPy, pandas) with "<tag> 1Hzprh.mat" and "<tag> lunges.mat" of the pair
"""
import pathlib
import sys

import numpy as np
import scipy.io

D = pathlib.Path(sys.argv[1])
rng = np.random.default_rng(1)


def load(k):
    m = scipy.io.loadmat(D / f"{k} 1Hzprh.mat", variable_names=["DN", "p", "pitch", "roll"])
    t = np.round((m["DN"].ravel() - 719529) * 86400).astype(int)
    grid = np.arange(t[0], t[-1] + 1)
    x = {q: np.interp(grid, t, np.nan_to_num(m[q].ravel().astype(float))) for q in ("p", "pitch")}
    z = np.exp(1j * np.nan_to_num(m["roll"].ravel().astype(float)))
    x["roll"] = np.degrees(np.angle(np.interp(grid, t, z.real) + 1j * np.interp(grid, t, z.imag)))
    x["t"], x["l"] = grid, np.sort(np.round((scipy.io.loadmat(D / f"{k} lunges.mat")["LungeDN"].ravel() - 719529) * 86400).astype(int))
    return x


a, b = load("Bm190916-TDR14"), load("Bm190916-TDR15")  # a: the one behind, b: the one in front
lo, hi = max(a["t"][0], b["t"][0]) + 1800, min(a["t"][-1], b["t"][-1]) - 1800
la, lb = (x["l"][(x["l"] > lo) & (x["l"] < hi)] for x in (a, b))
at = lambda x, t, k: x[k][t - x["t"][0]]
j = np.array([np.argmin(np.abs(lb - v)) for v in la])
lag = la - lb[j]
ok = np.abs(lag) <= 15
print(f"1. {len(la)} and {len(lb)} lunges in {(hi - lo) / 3600:.0f} h. Within 15 s of one of the other: {ok.sum()} of {len(la)}. Lag s 5/25/50/75/95%: {np.percentile(lag[ok], [5, 25, 50, 75, 95])}, behind in {(lag[ok] > 0).sum()}, ahead in {(lag[ok] < 0).sum()}")
dep, hour = at(b, lb[j], "p"), ((lb[j] / 3600) % 24)
for word, m in (("above 50 m", dep < 50), ("50 to 150 m", (dep >= 50) & (dep < 150)), ("below 150 m", dep >= 150), ("from 21 to 5 h", (hour >= 21) | (hour < 5)), ("from 9 to 17 h", (hour >= 9) & (hour < 17))):
    if m.sum():
        print(f"   {word}: {ok[m].sum()} of {m.sum()} in step, median lag {np.median(lag[m & ok]) if (m & ok).any() else np.nan:.0f} s")
dz = at(a, la, "p") - at(b, lb[j], "p")
print(f"   depth of the one behind minus the other at a lunge, m, 5/25/50/75/95%: {np.round(np.percentile(dz[ok], [5, 25, 50, 75, 95]), 1)}")


def rolls(x, least=60):  # without the marks of the authors: times at which the whale is most on its side, below 15 m
    r = np.where((x["p"] > 15) & (x["t"] > lo) & (x["t"] < hi), np.abs(x["roll"]), 0)
    out, i = [], 0
    while i < len(r):
        if r[i] > least:
            k = i
            while k < len(r) and r[k] > least:
                k += 1
            if k - i >= 4:
                out.append(i)
            i = k + 20
        else:
            i += 1
    return x["t"][np.array(out)]


ra, rb = rolls(a), rolls(b)
near = lambda x, y: np.mean([np.abs(y - v).min() <= 7 for v in x])
null = [near(ra + s, rb) for s in rng.choice([-1, 1], 300) * rng.integers(180, 1800, 300)]
print(f"2. By rolls over 60 degrees, without the marks: {len(ra)} and {len(rb)} rolls, in step within 7 s {100 * near(ra, rb):.0f}%, by chance {100 * np.mean(null):.0f}% (most {100 * max(null):.0f}%)")

side = lambda x, t: np.array([np.degrees(np.angle(np.mean(np.exp(1j * np.radians(at(x, np.arange(v - 3, v + 4), "roll")))))) for v in t])
sa, sb = side(a, la), side(b, lb[j])
full = ok & (np.abs(sa) > 45) & (np.abs(sb) > 45)
right_a, right_b = sa[full] > 0, sb[full] > 0
print(f"3. Sides in {full.sum()} common lunges with a roll over 45 degrees: the front whale rolls right in {right_b.sum()}, the one behind right in {right_a.sum()}, left in {(~right_a).sum()}")
runs = 1 + np.sum(right_a[1:] != right_a[:-1])
null = [1 + np.sum(np.diff(rng.permutation(right_a).astype(int)) != 0) for _ in range(5000)]
print(f"   sides of the one behind change in {runs} runs, dealt anew {np.mean(null):.0f} (least {min(null)})")
print("   in order: " + "".join("R" if v else "l" for v in right_a))
for word, v in (("depth difference", dz[full]), ("lag", lag[full].astype(float))):
    d = np.median(v[~right_a]) - np.median(v[right_a])
    print(f"   {word}: left {np.median(v[~right_a]):+.1f}, right {np.median(v[right_a]):+.1f}")

# 4. forecast of the next lunge of the one behind within a run of lunges, from its own rhythm and from the partner
gap = np.diff(la)
rows = [(gap[i], gap[i - 1], lb[j[i + 1]] - la[i], lb[j[i + 1]] - lb[j[i]]) for i in range(1, len(gap)) if gap[i] < 200 and gap[i - 1] < 200 and ok[i] and ok[i + 1]]
g, own, _, other = np.array(rows, float).T
half = len(g) // 2
for word, X in (("mean gap", np.ones((len(g), 1))), ("own last gap", np.c_[np.ones(len(g)), own]), ("gap of the partner", np.c_[np.ones(len(g)), other])):
    e = []
    for tr, te in ((slice(0, half), slice(half, None)), (slice(half, None), slice(0, half))):
        c = np.linalg.lstsq(X[tr], g[tr], rcond=None)[0]
        e += list(np.abs(g[te] - X[te] @ c))
    print(f"4. gaps between lunges of the one behind, {len(g)}, median {np.median(g):.0f} s: median error by {word} {np.median(e):.1f} s")


def dives(x, z=30):
    u = x["p"] > 10
    e = np.flatnonzero(np.diff(u.astype(int)))
    down = [i + 1 for i in e if not u[i]]
    up = [i + 1 for i in e if u[i]]
    out = []
    for i in down:
        k = next((v for v in up if v > i), None)
        if k and x["p"][i:k].max() > z and lo < x["t"][i] < hi:
            out.append((x["t"][i], x["t"][k], x["p"][i:k].max()))
    return np.array(out)


A, B = dives(a), dives(b)
k = np.array([np.argmin(np.abs(B[:, 0] - s)) for s in A[:, 0]])
s0, s1 = A[:, 0] - B[k, 0], A[:, 1] - B[k, 1]
m = np.abs(s0) < 60
print(f"5. dives below 30 m: {len(A)} and {len(B)}, begun within a minute of each other {m.sum()}. The one behind goes down {np.median(s0[m]):+.0f} s ({np.percentile(s0[m], 25):+.0f} to {np.percentile(s0[m], 75):+.0f}) and comes up {np.median(s1[m]):+.0f} s ({np.percentile(s1[m], 25):+.0f} to {np.percentile(s1[m], 75):+.0f}) after the other, later up in {(s1[m] > 0).sum()} of {m.sum()}")
