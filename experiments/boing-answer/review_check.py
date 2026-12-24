"""Reviewer's own count, written from plan.md, no code taken from boing.py. Numpy only.

usage: python3 -I review_check.py BOINGS_CSV
"""
import csv, sys
import numpy as np

raw = list(csv.DictReader(open(sys.argv[1], newline="")))
T = np.array([r["time_utc"] for r in raw], dtype="datetime64[s]").astype(np.int64).astype(float)
X = (np.array([r["lon"] for r in raw], float) + 159.95) * 102.75
Y = (np.array([r["lat"] for r in raw], float) - 22.55) * 110.75
bounds = [0] + [k for k in range(1, len(T)) if T[k] < T[k - 1] or T[k] - T[k - 1] > 2400] + [len(T)]
tracks = [slice(a, b) for a, b in zip(bounds, bounds[1:])]
print("calls", len(T), "tracks", len(tracks), "shortest", min(s.stop - s.start for s in tracks))

# every (listener, neighbour's call) that qualifies, 3 to 90 km
order = np.argsort(T, kind="stable")
st = T[order]
own = np.empty(len(T), int)
pace_n = np.empty(len(T), int)
for i, s in enumerate(tracks):
    own[s] = i
    pace_n[s] = np.searchsorted(T[s], T[s] + 320) - np.searchsorted(T[s], T[s] - 320)
R = []
for i, s in enumerate(tracks):
    t = T[s]
    k = order[np.searchsorted(st, t[0]):np.searchsorted(st, t[-1], side="right")]
    k = k[own[k] != i]
    d = np.sqrt((np.interp(T[k], t, X[s]) - X[k]) ** 2 + (np.interp(T[k], t, Y[s]) - Y[k]) ** 2)
    a = T[k] + d / 1.5
    q = (d >= 3) & (d < 90) & (a - 320 >= t[0]) & (a + 320 <= t[-1])
    if q.any():
        R.append(np.c_[np.full(q.sum(), i), own[k[q]], T[k[q]], d[q], pace_n[k[q]]])
R = np.concatenate(R)
L, N, TN, D, PN = R[:, 0].astype(int), R[:, 1].astype(int), R[:, 2], R[:, 3], R[:, 4]
A = TN + D / 1.5
DAY = A // 86400
lo = np.array([s.start for s in tracks])[L]
OFF = 2e8                                   # one sorted axis for all tracks: track number * OFF + time
axis = own * OFF + (T - T.min())
base = L * OFF - T.min()


def n(a, b):
    """calls of the listener in [a, b)"""
    return np.searchsorted(axis, base + b) - np.searchsorted(axis, base + a)


SH = [x for x in range(-300, 301, 5) if abs(x) >= 60]
due = lambda a, b: sum(n(a + x, b + x) for x in SH) / len(SH)
PL = n(A - 320, A + 320)


def boot(o, e, seed=0, draws=2000):
    u, k = np.unique(use, return_inverse=True)
    o, e = np.bincount(k, o), np.bincount(k, e)
    g = np.random.default_rng(seed)
    v = [o[j].sum() / e[j].sum() for j in (g.integers(0, len(u), len(u)) for _ in range(draws))]
    return np.percentile(v, [2.5, 97.5]), len(u)


def show(name, m, o, e):
    global use
    use = DAY[m]
    c, days = boot(o[m], e[m])
    print(f"{name}: heard {m.sum()}, days {days}, observed {o[m].sum()}, due {e[m].sum():.1f}, ratio {o[m].sum() / e[m].sum():.3f} ({c[0]:.3f} to {c[1]:.3f})", flush=True)


near, far = (D >= 5) & (D < 15), (D >= 45) & (D < 90)
o, e = n(A + 4, A + 19), due(A + 4, A + 19)
print("\n1. THE PLAN")
show("near 5-15 km, 4-19 s", near, o, e)
show("far 45-90 km", far, o, e)
show("near, slow listener", near & (PL < 8), o, e)
show("near, fast listener", near & (PL >= 8), o, e)
uo, ue = n(A - 2 * D / 1.5, A), due(A - 2 * D / 1.5, A)
show("near, not yet heard", near, uo, ue)
use = DAY[near]
ends = [boot(o[near], e[near], s)[0][0] for s in range(1, 101)]
print(f"lower end of the near range with 100 other random seeds: {min(ends):.4f} to {max(ends):.4f}; above 0.90 (verdict 'no reaction of a tenth') in {sum(x > .9 for x in ends)} of 100")

print("\n2. AFTER THE SCORE: slow with slow")
ss = (PL < 8) & (PN < 9)
o2 = n(A + 10, A + 30)
e2 = (n(A + 120, A + 300) + n(A - 300, A - 120)) / 18
mid = ss & (D >= 10) & (D < 45)
show("10-45 km, 10-30 s", mid, o2, e2)
print("seconds from arrival, 30 s steps, calls against the average of the same listeners 120-300 s away")
for a, b in ((10, 20), (20, 30), (30, 45)):
    m = ss & (D >= a) & (D < b)
    rate = e2[m].sum() * 30 / 20
    print(f"  {a}-{b} km", " ".join(f"{s}:{n(A + s, A + s + 30)[m].sum() / rate:.2f}" for s in range(-300, 300, 30)))
print("10-30 s again, chance level = the whole 300 s either side of the arrival instead of 120-300 s")
e3 = n(A - 300, A + 300) / 30
for a, b in ((10, 20), (20, 30), (30, 45), (10, 45)):
    show(f"  {a}-{b} km", ss & (D >= a) & (D < b), o2, e3)
print("first 5 s after arrival, observed / due")
for a, b in ((10, 20), (20, 30), (30, 45)):
    show(f"  {a}-{b} km", ss & (D >= a) & (D < b), n(A, A + 5), e2 / 4)
print("back to usual? 60 to 90 s after arrival")
for a, b in ((10, 20), (20, 30), (30, 45)):
    show(f"  {a}-{b} km", ss & (D >= a) & (D < b), n(A + 60, A + 90), e2 * 1.5)
print("slow judged only by the 320 s BEFORE the arrival (3 calls or fewer), both whales")
before = n(A - 320, A) <= 3
nb = np.searchsorted(axis, N * OFF + TN - T.min()) - np.searchsorted(axis, N * OFF + TN - 320 - T.min())
show("  10-45 km, 10-30 s", before & (nb <= 3) & (D >= 10) & (D < 45), o2, e2)

print("\n3. GAPS: a call due 10-30 s after arrival (last call + usual gap) against due 180-300 s away; slow with slow, 10-45 km")
rows = []
m = (PN < 9) & (D >= 10) & (D < 45)
for i in np.unique(L[m]):
    t = T[tracks[i]]
    g = np.diff(t)
    if len(g) < 5:
        continue
    usual = np.array([np.median(np.r_[g[max(k - 2, 0):k], g[k + 1:k + 3]]) for k in range(len(g))])
    a = np.sort(A[m & (L == i)])
    dd = t[:-1] + usual
    for s in (0, -300, -240, -180, 180, 240, 300):
        hit = (np.searchsorted(a + s + 10, dd, side="right") > np.searchsorted(a + s + 30, dd, side="right")) & (usual > 180)
        rows.append(np.c_[dd[hit] // 86400, np.full(hit.sum(), s == 0), (g / usual)[hit]])
G = np.concatenate(rows)
u, k = np.unique(G[:, 0], return_inverse=True)
rng = np.random.default_rng(5)
for name, w in (("early, under 0.95 of the usual gap", G[:, 2] < .95), ("on time, 0.95 to 1.05", (G[:, 2] >= .95) & (G[:, 2] < 1.05)),
                ("late, 1.05 to 1.5", (G[:, 2] >= 1.05) & (G[:, 2] < 1.5)), ("double, 1.6 to 2.4", (G[:, 2] >= 1.6) & (G[:, 2] < 2.4))):
    c = [[np.bincount(k, (G[:, 1] == f) * z, len(u)) for z in (w, np.ones(len(w)))] for f in (1, 0)]
    f = lambda j: c[0][0][j].sum() / c[0][1][j].sum() - c[1][0][j].sum() / c[1][1][j].sum()
    v = np.percentile([f(rng.integers(0, len(u), len(u))) for _ in range(2000)], [2.5, 97.5])
    print(f"  {name}: {c[0][0].sum() / c[0][1].sum():.3f} against {c[1][0].sum() / c[1][1].sum():.3f}, difference {f(slice(None)):+.3f} ({v[0]:+.3f} to {v[1]:+.3f})")

print("\n4. MADE UP: no whale reacts, the FINDER loses calls. Tracks moved in time by up to 15 minutes each; a call is then lost with")
print("   chance 0.6 x the share of recorders that another whale's call reached 10 to 30 s earlier. 48 made-up recorders. Slow with slow, 10-60 km")
PH = np.array([(a, b) for a in np.linspace(-10, 10, 4) for b in np.linspace(-29, 29, 12)])
rng = np.random.default_rng(6)
shift = rng.integers(-900, 901, len(tracks))
T2 = T + shift[own]
reach = np.hypot(X[:, None] - PH[:, 0], Y[:, None] - PH[:, 1]) / 1.5
order2 = np.argsort(T2, kind="stable")
s2 = T2[order2]
first = np.argsort(reach, axis=1)
for label, near_rec in (("all 48 recorders count", first), ("only the 4 recorders that hear the call first count", first[:, :4])):
    print("  ", label)
    lost = np.zeros(len(T), bool)
    for q in range(len(T)):
        k = order2[np.searchsorted(s2, T2[q] - 90):np.searchsorted(s2, T2[q] + 60)]
        k = k[own[k] != own[q]]
        if len(k):
            lag = (T2[q] + reach[q]) - (T2[k, None] + reach[k])
            lost[q] = rng.random() < .6 * ((lag >= 10) & (lag < 30)).any(0)[near_rec[q]].mean()
    print(f"   calls lost: {lost.mean():.3f}")
    keep = ~lost
    tk = [(T2[s][keep[s]], X[s][keep[s]], Y[s][keep[s]]) for s in tracks]
    tk = [q for q in tk if len(q[0]) > 1]
    pk = [np.searchsorted(t, t + 320) - np.searchsorted(t, t - 320) for t, _, _ in tk]
    speeds = (1, 1.25, 1.5, 1.75, 2, 3, 1e9)
    O, E = np.zeros(len(speeds)), 0.
    for i, (t, x, y) in enumerate(tk):
        for j, (u, v, w) in enumerate(tk):
            if i == j or u[0] > t[-1] or u[-1] < t[0]:
                continue
            d = np.hypot(np.interp(u, t, x) - v, np.interp(u, t, y) - w)
            a = u + d / 1.5
            f = lambda z: np.searchsorted(t, z)
            m = (d >= 10) & (d < 60) & (a - 320 >= t[0]) & (a + 320 <= t[-1]) & (pk[j] < 9)
            m &= f(a + 320) - f(a - 320) < 8
            if not m.any():
                continue
            E += (f(a[m] + 300) - f(a[m] + 120) + f(a[m] - 120) - f(a[m] - 300)).sum() / 18
            for h, c in enumerate(speeds):
                z = u[m] + d[m] / c
                O[h] += (f(z + 30) - f(z + 10)).sum()
    print("   ratio by the speed of sound tried:", " ".join(f"{'none' if c > 100 else c}:{o / E:.3f}" for c, o in zip(speeds, O)))
