"""Do tagged whales of one day hunt at one pace, and is it only the depth?

    day_pace.py CLALL TAGS --planted     made-up likeness, real days shuffled first (plan)
    day_pace.py CLALL TAGS --rehearse    everything --score prints, on shuffled days
    day_pace.py CLALL TAGS --score [SIZES]       the real days, once. SIZES: ACCURATE_spermwhale_sizefromIPIs.xlsx
"""
import hashlib, re, sys, zipfile
import numpy as np
from collections import defaultdict

CLICKS = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
TAGS = "4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6"
FROM, UNTIL = {"sw02_254a": 15 * 3600 + 1200 - (11 * 3600 + 564), "sw02_254b": 15 * 3600 + 1200 - (10 * 3600 + 1731), "sw02_254c": 15 * 3600 + 1200 - (10 * 3600 + 2055)}, {"sw14_106a": 30625}
SHUFFLES = 4999
FAMILY = {"sw15_061b": "A", "sw15_078a": "U", "sw15_078b": "N", "sw15_078c": "F", "sw15_085a": "U", "sw15_090a": "F", "sw15_090b": "U", "sw15_091a": "S", "sw15_091b": "S",
          "sw15_097a": "S", "sw15_100a": "J", "sw15_100b": "J"}                # column Unit of S19A


def minutes(clicks, tags):
    """One row a minute of hunting: tag, hunt, log of the middle gap, log of the middle depth."""
    for path, digest in ((clicks, CLICKS), (tags, TAGS)):
        assert hashlib.file_digest(open(path, "rb"), "sha256").hexdigest() == digest, path
    lines = [[x.strip('"') for x in l.split()] for l in open(tags)]
    place = {r[1]: r[2] + r[3] for r in lines[1:]}
    T, Z = defaultdict(list), defaultdict(list)
    with open(clicks) as f:
        next(f)
        for l in f:
            _, s, k, z = l.split()
            k = k.strip('"')
            if k in place and z != "NA" and FROM.get(k, -1e9) <= float(s) <= UNTIL.get(k, 1e9):
                T[k].append(float(s)); Z[k].append(float(z))
    rows = []
    for k in sorted(T):
        t, i = np.unique(T[k], return_index=True)
        z, g = np.array(Z[k])[i], np.diff(t)
        for h, a in enumerate(np.split(np.arange(len(t)), np.flatnonzero(g > 300) + 1)):
            if len(a) < 200:
                continue
            gap, s, d = np.diff(t[a]), t[a][1:] - t[a[0]], z[a][1:]
            ok = (gap > 0.3) & (gap < 2) & (d > 150) & (s >= 300)
            m = (s // 60).astype(int)
            for q in np.unique(m[ok]):
                j = ok & (m == q)
                if j.sum() >= 15:
                    rows.append((k, h, np.log(np.median(gap[j])), np.log(np.median(d[j])), t[a[0]] + 60 * q))
    return rows, place


def table(rows, place):
    """Pace of every tag with two hunts of ten minutes or more, as it is and at equal depth, in places and years with three days."""
    n = defaultdict(int)
    for r in rows:
        n[r[:2]] += 1
    rows = [r for r in rows if n[r[:2]] >= 10]
    hunts = defaultdict(set)
    for r in rows:
        hunts[r[0]].add(r[1])
    tags = sorted(k for k in hunts if len(hunts[k]) >= 2)
    days = defaultdict(set)
    for k in tags:
        days[place[k]].add(k[:-1])
    tags = [k for k in tags if len(days[place[k]]) >= 3]
    rows = [r for r in rows if r[0] in set(tags)]
    who = np.array([tags.index(r[0]) for r in rows]); y, x = (np.array([r[i] for r in rows]) for i in (2, 3))
    hunt = np.unique([f"{r[0]}/{r[1]}" for r in rows], return_inverse=True)[1]
    of = np.array([who[hunt == h][0] for h in range(hunt.max() + 1)])
    mean = lambda v: np.array([np.mean([v[hunt == h].mean() for h in np.flatnonzero(of == i)]) for i in range(len(tags))])
    X = np.c_[x - 6, (x - 6) ** 2]
    inside = lambda V: V - (np.array([V[who == i].mean(0) for i in range(len(tags))]))[who]
    curve = X @ np.linalg.lstsq(inside(X), inside(y), rcond=None)[0]           # how the pace of one whale changes with its own depth
    sea = np.unique([place[k] for k in tags], return_inverse=True)[1]
    day = np.unique([k[:-1] for k in tags], return_inverse=True)[1]
    return tags, sea, day, mean(y), mean(y - curve), mean(x)


def level(v, sea):
    return v - np.array([v[sea == s].mean() for s in range(sea.max() + 1)])[sea]


def without(v, x, sea):
    v, x = level(v, sea), level(x, sea)
    return v - x * (x @ v) / (x @ x)


def even(v, sea):
    """Every place and year on one scale: divided by its own spread, drawn toward the usual one as if by three more whales."""
    v = level(v, sea); usual = (1.4826 * np.median(np.abs(v))) ** 2
    return v / np.array([np.sqrt((v[sea == s] @ v[sea == s] + 3 * usual) / ((sea == s).sum() + 3)) for s in range(sea.max() + 1)])[sea]


def weights(day, by="day"):
    W = np.triu(day[:, None] == day, 1).astype(float)
    return W / W.sum(1).sum() if by == "pair" else sum(((day[:, None] == d) & (day == d) & (W > 0)) / max(((day == d).sum() * ((day == d).sum() - 1) / 2), 1) for d in np.unique(day)) / sum((day == d).sum() > 1 for d in np.unique(day))


def shuffles(sea, rng, n):
    out = np.tile(np.arange(len(sea)), (n, 1))
    for s in range(sea.max() + 1):
        i = np.flatnonzero(sea == s)
        out[:, i] = i[np.argsort(rng.random((n, len(i))), axis=1)]
    return out


def likeness(v, W):
    v = np.atleast_2d(v)
    return np.einsum("ki,ij,kj->k", v, W, v) / (v ** 2).mean(1)


def test(v, W, sea, rng, n=SHUFFLES):
    got, null = likeness(v, W)[0], likeness(v[shuffles(sea, rng, n)], W)
    return got - null.mean(), (1 + (null >= got - 1e-12).sum()) / (n + 1), null.std()


def planted(sea, day, equal, deep, tries=500):
    """A part of the spread is made common to each day. The spread of the common part is the same everywhere, or goes with that of the place."""
    rng, W = np.random.default_rng(1), weights(day, "pair")
    print(f"{len(sea)} tags, {len(set(day))} days, {sum((day == d).sum() > 1 for d in set(day))} with two or more, {int(np.triu(day[:, None] == day, 1).sum())} pairs")
    base = level(equal, sea); by = {"the same everywhere": 1.4826 * np.median(np.abs(base)), "as the place": np.array([base[sea == s].std() for s in range(sea.max() + 1)])[sea]}
    for name, m in by.items():
        for like in (0, .3, .5, .7):
            r = []
            for _ in range(tries):
                v = np.sqrt(1 - like) * base[shuffles(sea, rng, 1)[0]] + np.sqrt(like) * m * rng.standard_normal(day.max() + 1)[day]
                r.append(test(even(without(v, deep, sea), sea), W, sea, rng, 499)[:2])
            r = np.array(r); print(f"  common spread {name}, likeness {like}: reads {r[:, 0].mean():+.2f} (spread {r[:, 0].std():.2f}), found in {np.mean(r[:, 1] <= .05):.0%}", flush=True)


def lengths(path):
    """Body length (Growcott) of the tags that have one. Plain reading of the sheet, no macros, no links."""
    z = zipfile.ZipFile(path); text = lambda p: z.read(p).decode("utf-8")
    words = ["".join(re.findall(r"<t[^>]*>([^<]*)</t>", s)) for s in re.findall(r"<si>(.*?)</si>", text("xl/sharedStrings.xml"), re.S)]
    out = {}
    for row in re.findall(r"<row .*?</row>", text("xl/worksheets/sheet1.xml"), re.S):
        cell = {c: (words[int(v)] if 't="s"' in a else v) for c, a, v in re.findall(r'<c r="([A-Z]+)\d+"([^>]*)>(?:<f>.*?</f>)?<v>([^<]*)</v>', row)}
        try:
            out[cell["B"]] = float(cell["O"])
        except (KeyError, ValueError):
            pass
    return out


def report(tags, sea, day, plain, equal, deep, sizes):
    rng, W = np.random.default_rng(20261223), weights(day, "pair")
    names = np.array([k[:-1] for k in tags])
    votes = (("VOTE 1, the pace as it is", even(plain, sea)), ("VOTE 2, at equal depth", even(without(equal, deep, sea), sea)))
    for name, v in votes:
        got, p, _ = test(v, W, sea, rng)
        out = [test(v[day != q], weights(day[day != q], "pair"), np.unique(sea[day != q], return_inverse=True)[1], rng, 499)[0] for q in np.unique(day) if (day == q).sum() > 1]
        worlds = []
        for _ in range(1000):
            u = v[shuffles(sea, rng, 1)[0]]
            worlds.append(test(level(np.sqrt(.5) * u / u.std() + np.sqrt(.5) * rng.standard_normal(day.max() + 1)[day], sea), W, sea, rng, 99)[0])
        print(f"{name}: likeness {got:+.2f}, one-sided p {p:.4f}; without any one day {min(out):+.2f} to {max(out):+.2f}; a true 0.5 reads this low or lower in {np.mean(np.array(worlds) <= got):.1%}")
        got, p, _ = test(v, weights(day), sea, rng); print(f"    every day counted once: {got:+.2f}, p {p:.4f}")
    v = votes[1][1] / votes[1][1].std()
    print("Beside the votes, no decision")
    print("    days:", ", ".join(f"{names[day == q][0]} {likeness(v, (np.triu(day[:, None] == day, 1) & (day == q)) / max(np.triu((day == q)[:, None] & (day == q), 1).sum(), 1))[0]:+.1f}" for q in np.unique(day) if (day == q).sum() > 1))
    same, other = [], []
    for i in range(len(tags)):
        for j in range(i + 1, len(tags)):
            a, b = FAMILY.get(tags[i]), FAMILY.get(tags[j])
            if a and b and (a == b) != (day[i] == day[j]):
                (other if a == b else same).append(v[i] * v[j])
    print(f"    Dominica 2015: one day, two families {np.mean(same):+.2f} ({len(same)} pairs); one family, two days {np.mean(other):+.2f} ({len(other)} pairs)")
    if sizes:
        L = lengths(sizes); k = np.array([t in L for t in tags]); s2, d2 = (np.unique(q[k], return_inverse=True)[1] for q in (sea, day)); W2 = weights(d2, "pair")
        size = np.log([L[t] for t in np.array(tags)[k]]); e, x = without(equal[k], deep[k], s2), without(size, deep[k], s2)
        for name, u in (("depth held", even(e, s2)), ("depth and length held", even(without(e, x, s2), s2))):
            got, p, _ = test(u, W2, s2, rng); print(f"    {k.sum()} whales of known length, {int((W2 > 0).sum())} pairs, {name}: {got:+.2f}, p {p:.3f}")


if __name__ == "__main__":
    rows, place = minutes(*sys.argv[1:3])
    tags, sea, day, plain, equal, deep = table(rows, place)
    if "--planted" in sys.argv:
        planted(sea, day, equal, deep)
    if "--rehearse" in sys.argv or "--score" in sys.argv:
        if "--rehearse" in sys.argv:
            i = shuffles(sea, np.random.default_rng(7), 1)[0]; plain, equal, deep = plain[i], equal[i], deep[i]; print("REHEARSAL, the days are shuffled")
        report(tags, sea, day, plain, equal, deep, next((a for a in sys.argv[3:] if a.endswith(".xlsx")), None))
