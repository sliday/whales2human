"""Planned checks 1 to 8 of two-kinds-plan.md. python experiments/two_kinds_checks.py INPUTS"""
import collections
import sys

import numpy as np

import two_kinds as K

root = sys.argv[1]
DRAWS = 4000
cs, x, owner, order, bad = K.load(root)
who = np.array([cs[o]["tag"] for o in owner])
z = np.array([cs[o]["z"] for o in owner])
base = K.build(cs, x, owner)
main = K.test(base, np.random.default_rng(K.SEED), DRAWS)
rng = lambda: np.random.default_rng(K.SEED)


def go(name, tags, **kw):
    K.show(name, tags, K.PRIMARY, K.test(tags, rng(), DRAWS, **kw))


def subset(keep):
    """Everything rebuilt, axis and ends included, from some of the clicks."""
    return K.build(cs, x, owner, use=keep)


ends = {t: (x[(who == t) & (z < 5)].mean(0), x[(who == t) & (z >= 30)].mean(0)) for t in K.PRIMARY}
borrowed = {t: np.mean([ends[o][1] - ends[o][0] for o in K.PRIMARY if o != t], 0) for t in K.PRIMARY}
go("1 axis of the other two tags", [K.Tag(b.coda, b.bout, b.z, x[who == t] @ borrowed[t]) for t, b in zip(K.PRIMARY, base)])
go("2 middle .25 to .75", base, low=.25, high=.75)
go("2 middle .35 to .65", base, low=.35, high=.65)
go("2 range .1 to .9", base, cut=.1)
K.SHALLOW, K.DEEP = 3., 40.
go("2 ends at 3 and 40 m", K.build(cs, x, owner))
K.SHALLOW, K.DEEP = 5., 30.

print("3 distance to the nearer end, no axis")
for t, b, r in zip(K.PRIMARY, base, main["tags"]):
    X = x[who == t]
    d = np.minimum(*(np.linalg.norm(X - e, axis=1) for e in ends[t]))
    own = np.r_[np.linalg.norm(X[b.S] - ends[t][0], axis=1), np.linalg.norm(X[b.D] - ends[t][1], axis=1)]
    line, mid, R = np.quantile(own, .9), K.middle(b.u()), r["R"]
    a = ends[t][1] - ends[t][0]
    u = b.u()
    # rest after the axis: how far a click lies from the straight line between the ends
    off = lambda m: np.median(np.linalg.norm(X[m] - ends[t][0] - np.outer(u[m], a), axis=1))
    print(f"   {t}: beyond the 90th percentile of the ends {(d[R] > line).mean():.3f} of range clicks, {(d[R & mid] > line).mean():.3f} of those in the "
          f"middle; ends apart {np.linalg.norm(a):.1f}; median distance off the line: surface {off(b.S):.2f}, deep {off(b.D):.2f}, middle of the range {off(R & mid):.2f}")

print("4 codas")
one = []
for t, b, r in zip(K.PRIMARY, base, main["tags"]):
    ids, inv = np.unique(b.coda, return_inverse=True)
    n = np.bincount(inv)
    first = np.array([np.flatnonzero(inv == i)[0] for i in range(len(ids))])
    one.append((ids, b.bout[first], b.z[first], np.bincount(inv, b.s) / n))
    u = b.u()
    m = np.bincount(inv, u) / n
    sd = np.array([u[inv == i].std(ddof=1) if n[i] > 1 else np.nan for i in range(len(ids))])
    zz = b.z[first]
    mid = K.middle(m) & (zz >= r["lim"][0]) & (zz <= r["lim"][1])
    end = (zz < 5) | (zz >= 30)
    share = np.array([K.middle(u[inv == i]).mean() for i in range(len(ids))])
    print(f"   {t}: {mid.sum()} range codas with a mean in the middle; spread of their clicks {np.nanmedian(sd[mid]):.3f}, of end codas {np.nanmedian(sd[end]):.3f}; "
          f"share of their clicks in the middle {share[mid].mean():.3f}")
old = K.tag_result


def coda_result(t, low=K.LOW, high=K.HIGH, cut=.2):
    """As tag_result, for one value per coda: at least 5 codas in each end and in the range."""
    u = t.u()
    lim = K.changing(t, u, cut)
    R = (t.z >= lim[0]) & (t.z <= lim[1])
    if min(R.sum(), t.S.sum(), t.D.sum()) < 5:
        return None
    mid, w = K.middle(u, low, high), (u[R] > .5).mean()
    return dict(n=int(R.sum()), M=mid[R].mean(), two=(1 - w) * mid[t.S].mean() + w * mid[t.D].mean(), slide=K.slide_share(t, u, R, low, high)[0],
                w=w, lim=lim, R=R, PS=mid[t.S].mean(), PD=mid[t.D].mean())


K.tag_result = coda_result
go("4 one value per coda", [K.Tag(*v) for v in one])
K.tag_result = old
go("4 without first clicks", subset(order != min(order)))

kind = np.array([cs[o]["type"] for o in owner])
go("5 only 1+1+3", subset(kind == "1+1+3"))
other = collections.defaultdict(list)
for r in K.table(root, "S19A/retag.csv"):
    other[r["Tag"]].append((float(r["TsTo"]), float(r["TsTo"]) + float(r["Duration"]), int(float(r["codaNUM2018"])) if r["codaNUM2018"] else None))
clean = np.array([not any(a < c["end"] and e > c["start"] and k != c["k"] for a, e, k in other[c["tag"]]) for c in cs])
print("   codas without an overlapping coda:", clean.sum(), "of", len(cs), "| in the range:",
      [(t, int(sum(clean[i] for i in set(b.coda[r["R"]]))), len(set(b.coda[r["R"]]))) for t, b, r in zip(K.PRIMARY, base, main["tags"])])
go("5 no overlapping coda", subset(clean[owner]))
go("6 slow depth change", subset(np.array([abs(c["speed"]) < .2 for c in cs])[owner]))
before = np.array([c["before"] for c in cs])[owner]
u6 = []
for t, b in zip(K.PRIMARY, base):
    u6.append(K.Tag(b.coda, b.bout, np.maximum(before[who == t], 0), b.s))
go("6 depth 60 s earlier", u6)

print("5 and 6 with the axis, ends and range of the planned test kept: share in the middle of the range clicks that remain")
speed = np.array([abs(c["speed"]) < .2 for c in cs])
for t, b, r in zip(K.PRIMARY, base, main["tags"]):
    mid = K.middle(b.u())
    own = [cs[o] for o in b.coda]
    for name, m in (("only 1+1+3", np.array([c["type"] == "1+1+3" for c in own])), ("no overlapping coda", clean[b.coda]), ("slow depth change", speed[b.coda])):
        q = r["R"] & m
        print(f"   {t} {name}: {mid[q].mean():.3f} of {q.sum()} clicks, {len(set(b.coda[q]))} codas" if q.any() else f"   {t} {name}: none")

auto = {int(r["codanum"]): (r["autovbycoda"], r["handv"]) for r in K.table(root, "S58B/codasp.csv")}
print("7 labels of codas: automatic / manual")
for t, b, r in zip(K.PRIMARY, base, main["tags"]):
    mid = K.middle(b.u())
    for name, m in (("surface end", b.S), ("deep end", b.D), ("range, in the middle", r["R"] & mid), ("range, not in the middle", r["R"] & ~mid)):
        c = [auto[cs[o]["k"]] for o in b.coda[m]]
        print(f"   {t} {name}, clicks: automatic {dict(collections.Counter(v[0] for v in c))}, manual {dict(collections.Counter(v[1] or 'none' for v in c))}")

for i, t in enumerate(K.PRIMARY):
    two = [b for j, b in enumerate(base) if j != i]
    K.show(f"8 without {t}", two, [w for w in K.PRIMARY if w != t], K.test(two, rng(), DRAWS))
c2, x2, o2, *_ = K.load(root, ("sw078a",))
b2 = K.build(c2, x2, o2, ("sw078a",))[0]
r2 = K.tag_result(b2)
print("8 sw078a:", None if r2 is None else {k: np.round(v, 3) for k, v in r2.items() if k != "R"})
