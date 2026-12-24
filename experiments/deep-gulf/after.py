"""Readings after the score, none of them planned.   python3 after.py"""
import numpy as np

import pace
from pace import FAR, LATER, NEAR, TEST, Trains, like, say

T = Trains(TEST)
z = T.usual(T.y)
near, later = T.pairs(NEAR, FAR), T.pairs(LATER, FAR)
s = np.log(T.sp)
crowd, noise, level, pure = np.log(T.d["all_clicks"]), T.d["noise"], T.d["level"], T.d["clicks"] / np.maximum(T.d["meanwhile"], T.d["clicks"])
solar = (T.h - 89 / 15) % 24 * np.pi / 12
clock = [np.cos(solar), np.sin(solar), np.cos(2 * solar), np.sin(2 * solar)]


def only(p, k):
    return p[0][k], p[1][k]


def both(p, m):
    return only(p, m[p[0]] & m[p[1]])


print("1. What takes A down to C? One thing taken out at a time")
for name, c in (("size: spacing and its square", [s, s ** 2]), ("crowd: clicks in the recording", [crowd]), ("noise", [noise]), ("loudness of the train", [level]), ("purity of the train", [pure]), ("size, crowd and purity", [s, s ** 2, crowd, pure]), ("all but the crowd", [s, s ** 2, noise, level, pure]), ("time of day", clock)):
    x = T.usual(T.y, c)
    say("   " + name, like(T, x, near))
    print(f"      explains {1 - x.var() / z.var():.1%} of the spread")
bare = T.usual(T.y, T.conditions())
say("   everything, less different whales 1 to 3 days apart", like(T, bare, near, later))
say("   everything and time of day", like(T, T.usual(T.y, T.conditions() + clock), near))

print("2. The clock: different whales a day apart")
say("   at the same hour of the day, 22.5 to 25.5 h", like(T, z, T.pairs((22.5, 25.5), FAR)))
say("   A less that", like(T, z, near, T.pairs((22.5, 25.5), FAR)))

print("3. One whale taken for two? By how much the spacings differ")
i, j = T.pairs(NEAR)
a, b = T.pairs((72.0, 240.0))
d, e = abs(T.sp[i] - T.sp[j]), abs(T.sp[a] - T.sp[b])
for lo, hi in ((0, .02), (.02, .05), (.05, .10), (.10, .15), (.15, .25), (.25, .5), (.5, 1), (1, 5)):
    k = (d >= lo) & (d < hi)
    r = like(T, z, only((i, j), k))
    print(f"   {lo:.2f} to {hi:.2f} ms: {k.mean():.1%} of the pairs, {((e >= lo) & (e < hi)).mean():.1%} of those days apart, likeness {r[0]:+.2f} ({r[1]:+.2f} to {r[2]:+.2f})")

print("4. Better trains")
n = T.d["clicks"]
for name, m in (("40 clicks or more", n >= 40), ("60 clicks or more", n >= 60), ("intervals within 3%", T.d["jitter"] < .03), ("spacing twice as clear as the next peak", T.d["peak"] > 2 * T.d["second"]), ("purity above the middle", pure > np.median(pure)), ("fewer clicks in the recording than the middle", crowd < np.median(crowd))):
    say("   " + name, like(T, z, both(near, m)))

print("5. Which weeks, places and years carry it?")
u = np.unique(T.week[near[0]])
v = [(like(T, z, only(near, T.week[near[0]] != w), reps=400), like(T, z, only(near, T.week[near[0]] != w), only(later, T.week[later[0]] != w), reps=400)) for w in u]
print(f"   any one week left out: A {min(q[0][0] for q in v):+.2f} to {max(q[0][0] for q in v):+.2f}, lower end {min(q[0][1] for q in v):+.2f} or more; B {min(q[1][0] for q in v):+.2f} to {max(q[1][0] for q in v):+.2f}, lower end {min(q[1][1] for q in v):+.2f} or more")
for g in ("s1", "s3", "s6", "s7", "s9"):
    m = T.place != g
    say(f"   without {g.upper()}: A", like(T, z, both(near, m)))
    say(f"   without {g.upper()}: B", like(T, z, both(near, m), both(later, m)))
for y, k in (("dep02", "November 2018 to spring 2019"), ("dep03", "spring to autumn 2019"), ("dep04", "autumn 2019 to June 2020")):
    m = np.char.startswith(T.d["recorder"], y)
    say(f"   {k}: A", like(T, z, both(near, m)))
    say(f"   {k}: B", like(T, z, both(near, m), both(later, m)))
q = near[0]
rank = np.argsort(np.argsort(T.y)) / len(T.y)
say("   ranks in place of paces", like(T, T.usual(rank), near))

print("6. As a forecast that looks only back")
P = {}
for x, y in zip(*near):
    P.setdefault(y, []).append(x)
w = np.array(sorted(P))
m = np.array([z[P[k]].mean() for k in w])
c = np.array([len(P[k]) for k in w])
g = np.minimum(c, 3)
for name, y in (("against the usual pace of the recorder", z), ("after size, crowd, noise, loudness and purity", bare)):
    m = np.array([y[P[k]].mean() for k in w])
    f = np.zeros(len(w))
    for r in np.unique(T.d["recorder"][w]):                                     # weights from the other recorders
        t = T.d["recorder"][w] == r
        for q in (1, 2, 3):
            f[t & (g == q)] = m[t & (g == q)] * (m[~t & (g == q)] @ y[w][~t & (g == q)]) / (m[~t & (g == q)] @ m[~t & (g == q)])
    o, l = (y[w] - f) ** 2, y[w] ** 2
    D = pace.draws(T.week.max() + 1, 4000)
    S = [np.bincount(T.week[w], x, T.week.max() + 1) for x in (o, l)]
    B = 100 * (1 - (D @ S[0]) / (D @ S[1]))
    print(f"   {name}: squared error {-100 * (1 - o.sum() / l.sum()):+.1f}% ({-np.percentile(B, 97.5):+.1f} to {-np.percentile(B, 2.5):+.1f}), {len(w)} trains, {len(set(T.week[w]))} weeks")

print("7. The last deployments, autumn 2019 to June 2020, and trains above the middle of purity")
last, clean = np.char.startswith(T.d["recorder"], "dep04"), pure > np.median(pure)
size = T.usual(T.y, [s, s ** 2])


def gap(y, k, l):
    """likeness of the pairs in k less that of the pairs in l, weeks drawn"""
    D = pace.draws(T.week.max() + 1, 4000)
    f = lambda S: (S[0].sum() / S[1].sum(), (D @ S[0]) / (D @ S[1]))
    (p, P), (q, Q) = (f(T.sums(y, x, T.week)) for x in (k, l))
    return f"{p - q:+.2f} ({np.nanpercentile(P - Q, 2.5):+.2f} to {np.nanpercentile(P - Q, 97.5):+.2f})"


print("   A before autumn 2019 less A after it", gap(z, both(near, ~last), both(near, last)))
for name, m in (("before autumn 2019", ~last), ("from autumn 2019", last)):
    print("  " + name)
    say("      size taken out: A", like(T, size, both(near, m)))
    say("      everything taken out: A", like(T, bare, both(near, m)))
    say("      everything taken out: B", like(T, bare, both(near, m), both(later, m)))
    say("      purer trains: A", like(T, z, both(near, m & clean)))
    say("      purer trains: B", like(T, z, both(near, m & clean), both(later, m & clean)))
    print(f"      middle interval {np.exp(np.median(T.y[m])):.3f} s, middle spacing {np.median(T.sp[m]):.2f} ms, spread of the log interval {T.y[m].std():.3f}, clicks in the recording {np.median(T.d['all_clicks'][m]):.0f}")
say("   purer trains, size taken out: A", like(T, size, both(near, clean)))
say("   purer trains, size taken out: B", like(T, size, both(near, clean), both(later, clean)))
say("   purer trains, everything taken out: A", like(T, bare, both(near, clean)))
say("   purer trains, everything taken out: B", like(T, bare, both(near, clean), both(later, clean)))
say("   all trains, size taken out: B", like(T, size, near, later))

print("8. Machines? Sounders and pingers of ships and moorings tick as evenly as a clock")
U = Trains(TEST, sized=False)
even = T.d["jitter"] >= 0.01
few = lambda p: tuple(x[even[p[0]] & even[p[1]]] for x in p)
print(f"   trains whose intervals differ by less than 0.3%: {(U.d['jitter'] < 0.003).sum()} of {len(U.y)}, by less than 1%: {(~even).sum()} of the {len(T.y)} with a clear spacing")
say("   without those under 1%: A", like(T, z, few(near)))
say("   without those under 1%: B", like(T, z, few(near), few(later)))
