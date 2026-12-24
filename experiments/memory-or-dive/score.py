"""Do a caller's older codas help forecast its next kind once dive phase is known?

Plan: experiments/memory-or-dive/plan.md. Needs NumPy and SciPy.
python3 -I score.py S19A.csv S06_DIR --count      # eligibility only, prints no kind
python3 -I score.py S19A.csv S06_DIR --score      # real result, run once after gate.py passes
"""
import argparse
import csv
import glob
import hashlib
import itertools
import re
from collections import Counter, defaultdict

import numpy as np

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
OFF = {"106a": 30625}                       # suspected release of this tag, T-298
MIN_TARGETS = 15
TAU, FLOOR = [5, 20, 80, 320, np.inf], [0, .1, .3]
LAM, OMEGA = [1, .3, .1, 0], [0, .1, .3, 1]  # weight across a change of phase; weight of codas before the last one
BETA, KAPPA = np.array([.05, .2, .8, 1.6, 3.2]), [5, 50]
BAR = .05
T975 = [np.nan, 12.706, 4.303, 3.182, 2.776, 2.571, 2.447, 2.365, 2.306, 2.262, 2.228, 2.201, 2.179, 2.160, 2.145]


def kind(g):
    """The kind of #1530: click count and which gaps are long."""
    n = len(g) + 1
    if n > 10:
        return "11+"
    if max(g) < 1.5 * min(g):
        return f"{n}R"
    cut = (max(g) * min(g)) ** .5
    return f"{n}" + "".join("L" if x > cut else "s" for x in g)


def calls(path):
    raw = open(path, "rb").read()
    assert hashlib.sha256(raw).hexdigest() == SHA, "unexpected table"
    out = []
    for r in csv.DictReader(raw.decode("utf-8-sig").splitlines()):
        n, t, tag = int(float(r["nClicks"])), float(r["TsTo"]), r["Tag"][2:].lstrip("0")
        if r["Focal"] != "1.0" or n < 3 or t >= OFF.get(tag, np.inf):
            continue
        g = [float(r[f"ICI{j}"] or 0) for j in range(1, min(n, 41))]  # the table lists at most 40 gaps
        if min(g) > 0:
            out.append(dict(tag=tag, day=r["Tag"][:-1], rec=r["REC"], who=r["Name"], t=t, g=g, kind=kind(g)))
    out.sort(key=lambda r: (r["tag"], r["t"]))
    # a coda credited to the wearers of two tags of one day is dropped on both, if at least 3 agree on the clock offset within 3 s
    bad = set()
    for i, j in itertools.combinations(sorted({(r["day"], r["tag"]) for r in out}), 2):
        if i[0] != j[0]:
            continue
        m = [(id(a), id(b), b["t"] - a["t"]) for a in out if a["tag"] == i[1] for b in out if b["tag"] == j[1]
             and len(a["g"]) == len(b["g"]) and max(abs(x - y) for x, y in zip(a["g"], b["g"])) < .003]
        if m:
            o = np.array([x[2] for x in m])
            best = max(o, key=lambda d: (abs(o - d) < 3).sum())
            if (abs(o - best) < 3).sum() >= 3:
                bad |= {q for x in m if abs(x[2] - best) < 3 for q in x[:2]}
    for r in out:
        r["bad"] = id(r) in bad
    return out


def dives(folder, tags):
    from scipy.io import loadmat
    d = {}
    for f in sorted(glob.glob(folder + "/sw*prh*.mat")):
        tag = re.search(r"sw\d\d_(\d+[a-z])", f)[1].lstrip("0")
        if tag in tags:
            m = loadmat(f, variable_names=["p", "pitch", "fs"])
            d[tag] = tuple(np.ravel(m[k]).astype(float) for k in ("p", "pitch")) + (float(np.squeeze(m["fs"])),)
    return d


def phase(d, t, fine=False):
    """Way down, way up, shallow or deep, from the ten seconds before the first click only."""
    z, tilt, fs = d
    j, w = int(t * fs), int(10 * fs)
    if j < w or j >= len(z) or not np.isfinite(z[[j - w, j]]).all():
        return None
    v, a = (z[j] - z[j - w]) / 10, np.degrees(np.nanmedian(tilt[j - w:j + 1]))
    s = "down" if v > .5 and a < -45 else "up" if v < -.5 and a > 45 else "shallow" if z[j] < 30 else "deep"
    if fine and s in ("down", "up", "deep"):
        s += "+" if z[j] > 100 else "-"
    if fine and s == "shallow":
        back = z[max(0, j - int(120 * fs)):j + 1]
        s += "+" if np.nanmax(back) < 30 else "-"  # settled above 30 m for two minutes, or just arrived
    return s


class Layout:
    def __init__(self, rows):
        self.rows, n = rows, len(rows)
        rec = defaultdict(list)
        for i, r in enumerate(rows):
            rec[r["tag"], r["rec"]].append(i)
        tgt, own = [], []
        for idx in rec.values():
            for p in range(2, len(idx)):
                if not rows[idx[p]]["bad"]:
                    tgt.append(idx[p])
                    own.append(idx[:p])
        c = Counter(rows[i]["day"] for i in tgt)
        self.days = sorted(d for d in c if c[d] >= MIN_TARGETS)
        keep = [x for x, i in enumerate(tgt) if rows[i]["day"] in self.days]
        self.tgt = np.array([tgt[x] for x in keep])
        self.flat = np.concatenate([own[x] for x in keep])
        size = [len(own[x]) for x in keep]
        self.owner = np.repeat(np.arange(len(keep)), size)
        self.last = np.concatenate([np.arange(s) == s - 1 for s in size])
        t = np.array([r["t"] for r in rows])
        self.dt = t[self.tgt][self.owner] - t[self.flat]
        self.day = np.array([self.days.index(rows[i]["day"]) for i in self.tgt])
        self.rday = np.array([r["day"] for r in rows])
        self.recs = list(rec.values())


def losses(lay, code, state, use_state):
    """Bits per target, averaged by day: [held-out day, day, omega, other settings].

    The mix of kinds for a day leaves out that day and the held-out day.
    """
    D, N, K, S = len(lay.days), len(lay.tgt), code.max() + 1, state.max() + 1
    st = state if use_state else np.zeros_like(state)
    same = code[lay.flat] == code[lay.tgt][lay.owner]
    crossed = st[lay.flat] != st[lay.tgt][lay.owner]
    days = sorted(set(lay.rday))
    per = np.zeros((len(days), S, K))
    np.add.at(per, ([days.index(d) for d in lay.rday], st, code), 1)
    back = np.empty((D, len(KAPPA), N))
    for a in range(D):
        for b in range(D):
            use = [i for i, d in enumerate(days) if d not in (lay.days[a], lay.days[b])]
            share = np.array([per[i].sum(0) + .5 for i in use])
            mix = (share / share.sum(1, keepdims=True)).mean(0)
            tab = per[use].sum(0)
            m = lay.day == b
            for k, kap in enumerate(KAPPA):
                q = (tab + kap * mix) / (tab.sum(1, keepdims=True) + kap) if use_state else np.tile(mix, (S, 1))
                back[a, k, m] = q[st[lay.tgt[m]], code[lay.tgt[m]]]
    avg = np.array([(lay.day == d) / (lay.day == d).sum() for d in range(D)])
    out = []
    for om in OMEGA:
        row = []
        for tau, fl, lam in itertools.product(TAU, FLOOR, LAM if use_state else [1]):
            w = (fl + (1 - fl) * np.exp(-lay.dt / tau)) * np.where(crossed, lam, 1) * np.where(lay.last, 1, om)
            h, s = np.bincount(lay.owner, w * same, N), np.bincount(lay.owner, w, N)
            for b in BETA:
                row.append(-np.log2((b * back + h) / (b + s)) @ avg.T)
        out.append(np.stack(row, -1))               # held-out, kappa, day, setting
    x = np.stack(out, 2)                            # held-out, kappa, omega, day, setting
    return np.moveaxis(x, 1, -1).transpose(0, 2, 1, 3, 4).reshape(D, D, len(OMEGA), -1)


def gain(loss):
    """Bits saved per held-out day by letting codas before the last one count. Settings come from the other days."""
    D = len(loss)
    out, pick = [], []
    for d in range(D):
        other = [e for e in range(D) if e != d]
        fit = loss[d][other].mean(0)
        a = np.argmin(fit[0])
        o, b = np.unravel_index(np.argmin(fit), fit.shape)
        out.append((loss[d, d, 0, a], loss[d, d, o, b]))
        pick.append(OMEGA[o])
    out = np.array(out)
    return out[:, 0] - out[:, 1], out, pick


def interval(g):
    h = T975[len(g) - 1] * g.std(ddof=1) / len(g) ** .5
    return g.mean(), g.mean() - h, g.mean() + h


def verdict(plain, state):
    m, lo, hi = interval(state)
    if m >= BAR and lo > 0:
        return "NOT ABSORBED"
    if hi < BAR and interval(plain)[1] > 0 and plain.mean() >= BAR:
        return "ABSORBED"
    return "NO ANSWER"


def encode(rows):
    c = Counter(r["kind"] for r in rows)
    k = [r["kind"] if c[r["kind"]] >= 10 else "other" for r in rows]
    names = sorted(set(k))
    return np.array([names.index(x) for x in k]), names


def plant(lay, code, state, rng, omega, tau=80., lam=.3, beta=.4):
    """Kinds drawn on the real timetable from phase, the last coda and, with weight omega, the older ones."""
    K, S = code.max() + 1, state.max() + 1
    tab = np.zeros((S, K))
    np.add.at(tab, (state, code), 1)
    mix = tab.sum(0) / tab.sum()
    tab = (tab + 5 * mix) / (tab.sum(1, keepdims=True) + 5)
    new, t = code.copy(), np.array([r["t"] for r in lay.rows])
    for idx in lay.recs:
        for p, i in enumerate(idx):
            past = np.array(idx[:p], int)
            w = np.exp(-(t[i] - t[past]) / tau) * np.where(state[past] != state[i], lam, 1.)
            w[:-1] *= omega
            q = beta * tab[state[i]] + np.bincount(new[past], w, K)
            new[i] = rng.choice(K, p=q / q.sum())
    return new


def elsewhere(rows, d, names, rng, fine=False):
    """Phase read at a common random offset on the same tag."""
    s = np.zeros(len(rows), int)
    for tag in sorted({r["tag"] for r in rows}):
        i, q = [x for x, r in enumerate(rows) if r["tag"] == tag], [None]
        span = len(d[tag][0]) / d[tag][2]
        while None in q:
            off = rng.uniform(600, span - 600)
            q = [phase(d[tag], (rows[x]["t"] + off) % span, fine) for x in i]
        s[i] = [names.index(x) if x in names else 0 for x in q]
    return s


def main():
    a = argparse.ArgumentParser()
    a.add_argument("table")
    a.add_argument("depth")
    a.add_argument("--count", action="store_true")
    a.add_argument("--score", action="store_true")
    a.add_argument("--fine", action="store_true", help="sensitivity: phases split by depth and time near the surface")
    a.add_argument("--placebo", type=int, default=200)
    a = a.parse_args()
    rows = calls(a.table)
    d = dives(a.depth, {r["tag"] for r in rows})
    for r in rows:
        r["state"] = phase(d[r["tag"]], r["t"], a.fine) if r["tag"] in d else None
    lost = Counter(r["tag"] for r in rows if r["state"] is None)
    rows = [r for r in rows if r["state"] is not None]
    lay = Layout(rows)
    names = sorted({r["state"] for r in rows})
    state = np.array([names.index(r["state"]) for r in rows])
    n = Counter(lay.day)
    print(f"{len(rows)} wearer codas with depth, {len({r['tag'] for r in rows})} tags; without depth {dict(lost)}; credited twice {sum(r['bad'] for r in rows)}")
    print(f"{len(lay.tgt)} targets with two earlier own codas in the file, {len({rows[i]['who'] for i in lay.tgt})} whales, {len(lay.days)} days: "
          + ", ".join(f"{e} {n[i]}" for i, e in enumerate(lay.days)))
    print("phase of targets:", dict(Counter(names[state[i]] for i in lay.tgt)),
          f"; phase differs from the last coda in {(state[lay.flat[lay.last]] != state[lay.tgt]).sum()}")
    code, kinds = encode(rows)
    if a.score:
        g0, b0, p0 = gain(losses(lay, code, state, False))
        g1, b1, p1 = gain(losses(lay, code, state, True))
        print(f"{len(kinds)} kinds")
        for name, g, b, p in (("without phase", g0, b0, p0), ("with phase", g1, b1, p1)):
            m, lo, hi = interval(g)
            print(f"{name}: last coda only {b[:, 0].mean():.3f} bits, with older codas {b[:, 1].mean():.3f}; gain {m:+.4f} [{lo:+.4f}, {hi:+.4f}], "
                  f"{(g > 0).sum()}/{len(g)} days; chosen weight of older codas {p}")
        print("by day:", ", ".join(f"{e} {x:+.3f} {y:+.3f}" for e, x, y in zip(lay.days, g0, g1)))
        print("leaving out each day, gain with phase:", " ".join(f"{np.delete(g1, i).mean():+.3f}" for i in range(len(g1))))
        print("VERDICT:", verdict(g0, g1))
        rest = [i for i, e in enumerate(lay.days) if e != "sw061"]
        print("without the largest day, sw061: gain without phase %+.4f [%+.4f, %+.4f], with phase %+.4f [%+.4f, %+.4f]"
              % (*interval(g0[rest]), *interval(g1[rest])), verdict(g0[rest], g1[rest]))
        rng, drop = np.random.default_rng(1), []
        for _ in range(a.placebo):                  # depth read elsewhere on the same tag
            s = elsewhere(rows, d, names, rng, a.fine)
            drop.append(g0.mean() - gain(losses(lay, code, s, True))[0].mean())
        drop, real = np.array(drop), g0.mean() - g1.mean()
        print(f"phase lowers the gain by {real:+.4f}; phase from elsewhere on the tag {drop.mean():+.4f}, "
              f"p {(1 + (drop >= real).sum()) / (1 + len(drop)):.3f} of {len(drop)}")


if __name__ == "__main__":
    main()
