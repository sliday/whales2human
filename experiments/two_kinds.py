"""Do coda clicks jump between two sounds as depth changes, or slide? See two-kinds-plan.md.

python experiments/two_kinds.py INPUTS counts           # depth only, no spectra
python experiments/two_kinds.py INPUTS ends             # spectra of the two ends only
python experiments/two_kinds.py INPUTS control WORLD    # made-up scores (slide, coda, half, ...)
python experiments/two_kinds.py INPUTS blend            # blends of real end spectra
python experiments/two_kinds.py INPUTS score            # the planned test
"""
import collections
import csv
import hashlib
import math
import pathlib
import sys

import numpy as np
from scipy import io

PRIMARY = "sw061b", "sw085a", "sw090a"
SHALLOW, DEEP = 5., 30.
LOW, HIGH = .3, .7
SEED = 20261222
HERE = pathlib.Path(__file__).parent


def checked(root, name):
    want = dict(line.split()[::-1] for line in (HERE / "two-kinds.sha256").read_text().splitlines())
    path = pathlib.Path(root) / name
    assert hashlib.sha256(path.read_bytes()).hexdigest() == want[name], name
    return path


def table(root, name):
    return list(csv.DictReader(open(checked(root, name), encoding="utf-8-sig")))


def codas(root, tags=PRIMARY):
    """Wearer codas of the tags that pass the rules, in time order, with depth and bout."""
    wearer = [r for r in table(root, "S19A/retag.csv") if r["Focal"] == "1.0"]
    for r in wearer:
        r["k"], r["n"], r["start"] = int(float(r["codaNUM2018"])), int(r["nClicks"]), float(r["TsTo"])
        r["gaps"] = np.array([float(r[f"ICI{i}"]) for i in range(1, 41)])
    same, twice = collections.defaultdict(list), set()
    for r in wearer:
        same[r["Tag"][2:5], r["n"]].append(r)
    for x in same.values():
        for i, p in enumerate(x):
            for q in x[:i]:
                if p["Tag"] != q["Tag"] and p["n"] > 1 and np.abs(p["gaps"] - q["gaps"])[:p["n"] - 1].max() <= .002:
                    twice |= {p["k"], q["k"]}
    length = {int(r["codanum"]): (float(r["Duration"]), r["codatype"], r["handv"]) for r in table(root, "S58B/codamd.csv")}
    out = []
    for tag in tags:
        depth = io.loadmat(checked(root, FILES[tag]), variable_names=["p", "fs"])
        p, fs = depth["p"].ravel(), float(depth["fs"].ravel()[0])
        assert fs == 10
        bout, end = -1, -math.inf
        for r in sorted((r for r in wearer if r["Tag"] == tag), key=lambda r: r["start"]):
            bout += r["start"] - end >= 10
            end = r["start"] + float(r["Duration"])
            k = r["k"]
            if k in twice or k not in length or abs(length[k][0] - float(r["Duration"])) > .001:
                continue
            j = int(10 * r["start"])
            out.append(dict(k=k, tag=tag, bout=bout, n=r["n"], z=float(p[j]), start=r["start"], end=end,
                            type=length[k][1], hand=length[k][2],
                            speed=float(p[min(j + 25, len(p) - 1)] - p[max(j - 25, 0)]) / 5, before=float(p[max(j - 600, 0)])))
    return out


FILES = dict(sw061b="S06/sw15_061bprh10.mat", sw085a="S06/sw15_085aprh10.mat", sw090a="S06/sw15_090aprh10.mat",
             sw078a="S06/sw15_078aprh10.mat")


def spectra(root, cs, keep=lambda c: True):
    """Log spectrum from 1 to 10 kHz, minus the click's own mean, for the clicks of the codas in keep only."""
    at = {c["k"]: i for i, c in enumerate(cs) if keep(c)}
    rows, owner, order = [], [], []
    with open(checked(root, "S182C/clickspec.csv"), encoding="utf-8-sig") as f:
        head = f.readline().strip().split(",")
        cols = [i for i, h in enumerate(head) if i > 1 and 1000 <= float(h) < 10000]
        assert head[:2] == ["codanum", "clicknum"] and len(cols) == 38
        for line in f:
            k = int(float(line[:line.index(",")]))
            if k in at:
                v = line.rstrip("\n").split(",")
                rows.append([float(v[i]) for i in cols])
                owner.append(at[k])
                order.append(int(float(v[1])))
    x, owner = np.log(np.array(rows)), np.array(owner)
    have = np.bincount(owner, minlength=len(cs))
    bad = {i for i in at.values() if have[i] != cs[i]["n"]}
    ok = np.array([o not in bad for o in owner])
    return (x - x.mean(1, keepdims=True))[ok], owner[ok], np.array(order)[ok], sorted(cs[i]["k"] for i in bad)


class Tag:
    """Clicks of one tag: coda index, bout, depth, score."""

    def __init__(self, coda, bout, z, s):
        self.coda, self.bout, self.z, self.s = np.asarray(coda), np.asarray(bout), np.asarray(z, float), np.asarray(s, float)
        self.S, self.D = self.z < SHALLOW, self.z >= DEEP

    def u(self):
        lo, hi = self.s[self.S].mean(), self.s[self.D].mean()
        return (self.s - lo) / (hi - lo)


def axis(x, z):
    a = x[z >= DEEP].mean(0) - x[z < SHALLOW].mean(0)
    return x @ a / (a @ a)


def middle(u, low=LOW, high=HIGH):
    return (u >= low) & (u <= high)


def changing(t, u, cut=.2):
    """Depth of the shallowest and deepest click with a fitted chance of u > .5 between cut and 1 - cut."""
    X = np.column_stack([np.ones(len(u)), np.log1p(t.z / 10)])
    y, b = (u > .5).astype(float), np.zeros(2)
    for _ in range(40):
        q = 1 / (1 + np.exp(-np.clip(X @ b, -30, 30)))
        step = np.linalg.solve(X.T @ (X * (q * (1 - q) + 1e-9)[:, None]) + 1e-6 * np.eye(2), X.T @ (y - q) - 1e-6 * b)
        b = b + step
        if np.abs(step).max() < 1e-9:
            break
    q = 1 / (1 + np.exp(-np.clip(X @ b, -30, 30)))
    inside = (q >= cut) & (q <= 1 - cut)
    return (t.z[inside].min(), t.z[inside].max()) if inside.any() else None


def slide_share(t, u, R, low=LOW, high=HIGH):
    """Share of range clicks in the middle if each coda sits at the mean of up to 4 codas on each side in depth."""
    ids, inv = np.unique(t.coda, return_inverse=True)
    n = np.bincount(inv)
    mean, z = np.bincount(inv, u) / n, np.bincount(inv, t.z) / n
    order = np.lexsort((ids, z))
    m = mean[order]
    local = np.empty(len(ids))
    for j, c in enumerate(order):
        near = np.r_[m[max(j - 4, 0):j], m[j + 1:j + 5]]
        local[c] = near.mean()
    rest = np.r_[u[t.S] - u[t.S].mean(), u[t.D] - u[t.D].mean()]
    c = inv[R]
    share = middle(local[:, None] + rest, low, high).mean(1)
    return share[c].mean(), local[inv]


def tag_result(t, low=LOW, high=HIGH, cut=.2):
    if t.S.sum() < 30 or t.D.sum() < 30:
        return None
    u = t.u()
    lim = changing(t, u, cut)
    if lim is None:
        return None
    R = (t.z >= lim[0]) & (t.z <= lim[1])
    if R.sum() < 40:
        return None
    mid = middle(u, low, high)
    w = (u[R] > .5).mean()
    two = (1 - w) * mid[t.S].mean() + w * mid[t.D].mean()
    slide, _ = slide_share(t, u, R, low, high)
    return dict(n=int(R.sum()), M=mid[R].mean(), two=two, slide=slide, w=w, lim=lim, R=R, PS=mid[t.S].mean(), PD=mid[t.D].mean())


def redraw(t, res, rng, draws, low, high):
    """M - M_two of one tag for bouts drawn with replacement. NaN where an end or the range has under 5 clicks."""
    ids, inv = np.unique(t.bout, return_inverse=True)
    B = len(ids)
    out = np.empty(draws)
    ends = [np.bincount(inv[m], minlength=B).astype(float) for m in (t.S, t.D, res["R"])]
    sums = [np.bincount(inv[m], t.s[m], minlength=B) for m in (t.S, t.D)]
    part = [(t.s[m], inv[m]) for m in (t.S, t.D, res["R"])]
    for a in range(0, draws, 1000):
        k = min(1000, draws - a)
        c = np.stack([np.bincount(r, minlength=B) for r in rng.integers(B, size=(k, B))]).astype(float)
        nS, nD, nR = (c @ e for e in ends)
        with np.errstate(all="ignore"):
            lo, hi = c @ sums[0] / nS, c @ sums[1] / nD
            share = []
            for s, b in part:
                u = (s - lo[:, None]) / (hi - lo)[:, None]
                share.append((c[:, b] * middle(u, low, high)).sum(1))
                last = u, b
            w = (c[:, last[1]] * (last[0] > .5)).sum(1) / nR
            d = share[2] / nR - (1 - w) * share[0] / nS - w * share[1] / nD
        d[(nS < 5) | (nD < 5) | (nR < 5)] = np.nan
        out[a:a + k] = d
    return out


def test(tags, rng, draws, low=LOW, high=HIGH, cut=.2):
    """The planned test. A tag with too few clicks leaves it. Under two tags there is no answer."""
    res = [tag_result(t, low, high, cut) for t in tags]
    used = [i for i, r in enumerate(res) if r is not None]
    if len(used) < 2:
        return None
    tags, res = [tags[i] for i in used], [res[i] for i in used]
    n = np.array([r["n"] for r in res], float)
    n /= n.sum()
    D = sum(a * (r["M"] - r["two"]) for a, r in zip(n, res))
    G = sum(a * (r["slide"] - r["two"]) for a, r in zip(n, res))
    d = sum(a * redraw(t, r, rng, draws, low, high) for a, t, r in zip(n, tags, res))
    good = d[~np.isnan(d)]
    lo, hi = np.quantile(good, [.025, .975]) / G
    side = ["none" if r["slide"] - r["two"] < .10 else "two" if r["M"] < (r["two"] + r["slide"]) / 2 else "slide" for r in res]
    if hi < .4 and side.count("two") >= 2 and "slide" not in side:
        v = "two kinds"
    elif lo > .6 and side.count("slide") >= 2 and "two" not in side:
        v = "slide"
    else:
        v = "undetermined"
    return dict(K=D / G, lo=lo, hi=hi, D=D, G=G, side=side, verdict=v, tags=res, used=used, skipped=len(d) - len(good))


def show(name, tags, names, r):
    if r is None:
        print(f"{name}: fewer than two tags have enough clicks in the ends and in the range")
        return
    print(f"{name}: K {r['K']:+.3f} [{r['lo']:+.3f}, {r['hi']:+.3f}], D {r['D']:.4f}, G {r['G']:.4f}, {r['verdict']}, skipped draws {r['skipped']}")
    for i, q, s in zip(r["used"], r["tags"], r["side"]):
        t, w = tags[i], names[i]
        inside = q["R"]
        print(f"   {w}: {q['n']} clicks, {len(set(t.coda[inside]))} codas, {len(set(t.bout[inside]))} bouts between {q['lim'][0]:.1f} and "
              f"{q['lim'][1]:.1f} m; in the middle {q['M']:.3f}, two kinds predict {q['two']:.3f}, a slide {q['slide']:.3f}; "
              f"ends {q['PS']:.3f} and {q['PD']:.3f}; above .5 {q['w']:.3f}; side {s}")


def zone(c):
    return "surface" if c["z"] < SHALLOW else "deep" if c["z"] >= DEEP else "between"


def counts(root):
    cs = codas(root, tuple(FILES))
    for tag in FILES:
        x = [c for c in cs if c["tag"] == tag]
        print(tag, len({c["bout"] for c in x}), "bouts;", "; ".join(
            f"{w} {len(y)} codas {sum(c['n'] for c in y)} clicks {len({c['bout'] for c in y})} bouts"
            for w in ("deep", "surface", "between") for y in [[c for c in x if zone(c) == w]]))


def spread(t, u):
    """Moments: SD of bout, coda and click terms of the scores at the two ends."""
    click, coda, bout, inv_n, inv_c = [], [], [], [], []
    for m in (t.S, t.D):
        r = u[m] - u[m].mean()
        cid, bid = t.coda[m], t.bout[m]
        cm = {c: r[cid == c] for c in np.unique(cid)}
        click += [(((v - v.mean()) ** 2).sum(), len(v) - 1) for v in cm.values()]
        inv_n += [1 / len(v) for v in cm.values()]
        of = {c: bid[cid == c][0] for c in cm}
        bm = []
        for b in np.unique(bid):
            v = np.array([cm[c].mean() for c in cm if of[c] == b])
            coda.append((((v - v.mean()) ** 2).sum(), len(v) - 1))
            inv_c.append(1 / len(v))
            bm.append(v.mean())
        bout.append((((np.array(bm) - np.mean(bm)) ** 2).sum(), len(bm) - 1))
    ms = [sum(a for a, _ in x) / sum(b for _, b in x) for x in (bout, coda, click)]
    e = ms[2]
    c = max(ms[1] - e * np.mean(inv_n), 0)
    b = max(ms[0] - ms[1] * np.mean(inv_c), 0)
    return np.sqrt([b, c, e])


ASSUMED = dict(sw061b=(.15, .14, .08), sw085a=(.08, .10, .045), sw090a=(.15, .14, .08))


def endclicks(root):
    cs = codas(root)
    x, owner, _, bad = spectra(root, cs, lambda c: zone(c) != "between")
    out = {}
    for tag in PRIMARY:
        m = np.array([cs[o]["tag"] == tag for o in owner])
        o = owner[m]
        z = np.array([cs[i]["z"] for i in o])
        out[tag] = x[m], o, np.array([cs[i]["bout"] for i in o]), z
    return cs, out, bad


def ends(root):
    cs, data, bad = endclicks(root)
    print("end codas left out, spectra and click count differ:", bad)
    noise = {}
    for tag, (x, o, b, z) in data.items():
        t = Tag(o, b, z, axis(x, z))
        u = t.u()
        sd = u[t.S].std(ddof=1), u[t.D].std(ddof=1)
        part = spread(t, u)
        noise[tag] = np.maximum(part, ASSUMED[tag])
        print(f"{tag}: surface {t.S.sum()} clicks sd {sd[0]:.3f} middle {middle(u)[t.S].mean():.3f}; deep {t.D.sum()} sd {sd[1]:.3f} middle "
              f"{middle(u)[t.D].mean():.3f}; separation {1 / math.sqrt((sd[0] ** 2 + sd[1] ** 2) / 2):.2f} SD; "
              f"bout, coda, click SD {np.round(part, 3)}; used in the controls {np.round(noise[tag], 3)}")
    return cs, data, noise


def curve(z):
    return 1 / (1 + np.exp(-(np.log1p(z / 10) - math.log(2)) / .18))


def control(root, kind, tables=400, draws=300):
    cs, _, noise = ends(root)
    rng = np.random.default_rng([SEED, sum(map(ord, kind))])
    n = np.array([c["n"] for c in cs])
    z = np.array([c["z"] for c in cs])
    names = [(c["tag"], c["bout"]) for c in cs]
    bid = np.array([sorted(set(names)).index(v) for v in names])
    coda = np.repeat(np.arange(len(cs)), n)
    sd = np.array([noise[c["tag"]] for c in cs])
    chance = curve(z)
    if kind == "impure":
        chance = np.clip(chance, .08, .95)
    tally, K, short, fewer = collections.Counter(), [], 0, 0

    def states():
        st = np.zeros(len(cs))
        for i in range(len(cs)):
            st[i] = st[i - 1] if i and bid[i] == bid[i - 1] and rng.random() < .6 else rng.random() < chance[i]
        return st

    for _ in range(tables):
        if kind == "slide":
            m = chance[coda]
        elif kind in ("coda", "impure"):
            m = states()[coda]
        elif kind == "click":
            m = (rng.random(len(coda)) < chance[coda]).astype(float)
        elif kind in ("half", "quarter"):
            m = np.where(rng.random(len(cs)) < (.5 if kind == "half" else .25), chance, states())[coda]
        elif kind in ("step", "wander"):
            shift = rng.normal(0, .25, bid.max() + 1)[bid] if kind == "wander" else 0
            m = (1 / (1 + np.exp(-np.clip((np.log1p(z / 10) - math.log(2) - shift) / .03, -50, 50))))[coda]
        e = rng.normal(0, 1, bid.max() + 1)[bid] * sd[:, 0] + rng.normal(0, 1, len(cs)) * sd[:, 1]
        e += (rng.random(len(cs)) < .05) * rng.normal(0, .3, len(cs))
        s = m + e[coda] + rng.normal(0, 1, len(coda)) * sd[coda, 2]
        tags = [Tag(coda[q], bid[coda][q], z[coda][q], s[q]) for t in PRIMARY for q in [np.array([cs[c]["tag"] == t for c in range(len(cs))])[coda]]]
        r = test(tags, rng, draws)
        if r is None:
            short += 1
            tally["undetermined"] += 1
        else:
            tally[r["verdict"]] += 1
            K.append(r["K"])
            fewer += len(r["used"]) < 3
    print(f"world {kind}: two kinds {tally['two kinds'] / tables:.3f}, slide {tally['slide'] / tables:.3f}, undetermined "
          f"{tally['undetermined'] / tables:.3f} (no answer possible {short / tables:.3f}), two tags left {fewer / tables:.3f}, mean K {np.mean(K):.2f}, sd {np.std(K):.2f}")


def blend(root, tables=200):
    cs, data, _ = ends(root)
    for kind in ("slide", "coda"):
        rng = np.random.default_rng([SEED, len(kind)])
        K, short = [], collections.Counter()
        for _ in range(tables):
            num = den = 0
            for tag, (x, o, b, z) in data.items():
                donor = [[np.flatnonzero(o == c) for c in np.unique(o[m])] for m in (z < SHALLOW, z >= DEEP)]
                X, O, B, Z = [x], [o], [b], [z]
                for i, c in enumerate(cs):
                    if c["tag"] == tag and zone(c) == "between":
                        s, d = (x[rng.choice(v[rng.integers(len(v))], c["n"])] for v in donor)
                        w = curve(c["z"])
                        X.append((1 - w) * s + w * d if kind == "slide" else d if rng.random() < w else s)
                        O.append(np.full(c["n"], i)), B.append(np.full(c["n"], c["bout"])), Z.append(np.full(c["n"], c["z"]))
                X, Z = np.vstack(X), np.concatenate(Z)
                r = tag_result(Tag(np.concatenate(O), np.concatenate(B), Z, axis(X, Z)))
                if r is None:
                    short[tag] += 1
                    continue
                num += r["n"] * (r["M"] - r["two"])
                den += r["n"] * (r["slide"] - r["two"])
            K.append(num / den)
        print(f"blend {kind}: {len(K)} of {tables} tables, tags with too few range clicks left out, mean K {np.mean(K):.3f} ({np.quantile(K, .025):.3f} to {np.quantile(K, .975):.3f}), left out {dict(short)}")


def load(root, tags=PRIMARY):
    cs = codas(root, tags)
    x, owner, order, bad = spectra(root, cs)
    return cs, x, owner, order, bad


def build(cs, x, owner, tags=PRIMARY, use=None, score=axis):
    out = []
    for tag in tags:
        m = np.array([cs[o]["tag"] == tag for o in owner])
        if use is not None:
            m &= use
        z = np.array([cs[o]["z"] for o in owner[m]])
        out.append(Tag(owner[m], [cs[o]["bout"] for o in owner[m]], z, score(x[m], z)))
    return out


def score(root):
    cs, x, owner, _, bad = load(root)
    print("codas left out, spectra and click count differ:", bad)
    tags = build(cs, x, owner)
    r = test(tags, np.random.default_rng(SEED), 20000)
    show("primary", tags, PRIMARY, r)
    print("VERDICT:", r["verdict"])


if __name__ == "__main__":
    dict(counts=counts, ends=ends, control=control, blend=blend, score=score)[sys.argv[2]](sys.argv[1], *sys.argv[3:])
