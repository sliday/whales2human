"""When a companion has just made a feeding buzz, does a hunting whale swim toward the depth of that buzz?

python -I towards_buzz.py D --plan     counts and power; the true buzz times are never put beside the listener's movement
python -I towards_buzz.py D            the score
python -I towards_buzz.py D --checks   planned checks
D holds clall.txt (S429C) and, for the baseline minutes off Norway, Manuscript_mtab_etab.Rd (S148M) and
Supplementary_data.Rdata (S160W). Rules: plan.md
"""
import hashlib
import sys
import warnings
from pathlib import Path

import numpy as np

warnings.filterwarnings("ignore")
SHA = {"clall.txt": "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2",
       "Manuscript_mtab_etab.Rd": "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb",
       "Supplementary_data.Rdata": "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"}
# Seconds to add to each tag's clock, from T-1284 (2003), T-1229 (2018, 2021) and T-1328 (2017, 2019).
NEAR = {"2003-09-10 Mediterranean": {"sw03_253a": 0, "sw03_253b": 582.55, "sw03_253c": 2363.91},
        "2018-05-20 Dominica": {"sw18_140a": 0, "sw18_140b": 2093.46},
        "2019-08-29 Norway": {"sw19_241a": 1567067565.2, "sw19_241b": 1567071795.2},
        "2021-08-03 Azores": {"sw21_215a": 0, "sw21_215b": 13570.05}}
FAR = {"2017-07-05 Norway, 40 to 54 km": {"sw17_186a": 1499274231.0, "sw17_186b": 1499296138.0}}
GRID, TRAVEL, AHEAD, DEEP, APART, NEAREST, TURNS = 5, 5, 60, 200, 30, 24, 4999


def read(folder):
    for name, digest in SHA.items():
        with open(folder / name, "rb") as f:
            assert hashlib.file_digest(f, "sha256").hexdigest() == digest, "a different " + name
    want = {k for g in (NEAR | FAR).values() for k in g}
    rows = {k: [] for k in want}
    with open(folder / "clall.txt") as f:
        next(f)
        for line in f:
            _, t, tag, z = line.split()
            if tag[1:-1] in want:
                rows[tag[1:-1]].append((float(t), float(z)))
    clicks = {k: np.array(sorted(v)).T for k, v in rows.items()}
    import rdata
    base = {}
    old = rdata.read_rda(folder / "Manuscript_mtab_etab.Rd")["mtab"]
    new = rdata.read_rda(folder / "Supplementary_data.Rdata")
    mask = np.asarray(new["fitBool_baseline"], bool)
    new = new["mtab"]
    for k in ("sw17_186a", "sw17_186b"):
        r = old[old["Tag_ID"].astype(str) == k]
        base[k] = r["Start_UTC"].to_numpy(float), (r["Session"].astype(str) == "Baseline").to_numpy()
    for k in ("sw19_241a", "sw19_241b"):
        i = (new["ind"].astype(str) == k).to_numpy()
        base[k] = new["datetime"].to_numpy(float)[i], mask[i]
    return clicks, base


def buzzes(t, z):
    """Runs of at least ten gaps under 0.1 s, joined when less than 1 s apart: start, end, median depth."""
    fast = np.diff(np.r_[0, np.diff(t) < .1, 0].astype(int))
    a, b = np.flatnonzero(fast == 1), np.flatnonzero(fast == -1)
    a, b = a[b - a >= 10], b[b - a >= 10]
    new = np.r_[True, t[a[1:]] - t[b[:-1]] > 1]
    a, b = a[new], b[np.r_[new[1:], True]]
    return np.array([(t[i], t[j], np.median(z[i:j + 1])) for i, j in zip(a, b)]).reshape(-1, 3)


class Whale:
    def __init__(self, tz, shift, base):
        t, z = tz
        self.t, self.z = t + shift, z
        self.buzz = buzzes(self.t, z)
        cut = np.flatnonzero(np.diff(self.t) >= 480)                 # a silence of eight minutes ends a hunt
        a, b = np.r_[0, cut + 1], np.r_[cut, len(t) - 1]
        keep = [(self.t[j] - self.t[i] >= 600) and np.median(z[i:j + 1]) >= DEEP for i, j in zip(a, b)]
        self.start, self.end = self.t[a[keep]], self.t[b[keep]]
        self.base = base
        self.usual = np.median(z[z >= DEEP])

    def depth(self, when):
        """Depth between the clicks on both sides, if one of them is within 10 s."""
        i = np.clip(np.searchsorted(self.t, when), 1, len(self.t) - 1)
        near = np.minimum(abs(when - self.t[i - 1]), abs(self.t[i] - when)) <= 10
        return np.where(near, np.interp(when, self.t, self.z), np.nan)

    def hunt(self, when):
        """Start of the hunt that holds a moment, else nan. Off Norway only in baseline minutes."""
        i = np.searchsorted(self.start, when, "right") - 1
        ok = (i >= 0) & (when <= self.end[np.maximum(i, 0)])
        if self.base is not None:
            m, good = self.base
            j = np.searchsorted(m, when, "right") - 1
            ok &= (j >= 0) & good[np.maximum(j, 0)] & (when - m[np.maximum(j, 0)] < 60)
        return np.where(ok, self.start[np.maximum(i, 0)], np.nan)

    def learn(self, ahead):
        """The whale's own forecast of its next depth change, from every 5 s of its own hunts."""
        g = np.concatenate([np.arange(a + 60, b - ahead, GRID) for a, b in zip(self.start, self.end)])
        X, y = self.past(g), self.depth(g + ahead) - self.depth(g)
        k = np.isfinite(X).all(1) & np.isfinite(y) & (self.depth(g) >= DEEP)
        self.w = np.linalg.lstsq(X[k], y[k], rcond=None)[0]

    def past(self, when):
        now, one, half = self.depth(when), self.depth(when - 60), self.depth(when - 20)
        age = np.log((when - self.hunt(when)) / 60)
        d = (now - self.usual) / 100
        return np.c_[np.ones(len(when)), now - one, now - half, d, d ** 2, age, age ** 2]


class Pair:
    """Listener b and sender a on a line of moments, every 5 s, at which both hunt deep. Each moment has a score:
    metres the listener moves toward the sender's depth in the next minute beyond its own forecast."""

    def __init__(self, date, a, b, ahead=AHEAD, travel=TRAVEL, near=(APART, np.inf), idle=False):
        self.date = date
        lo, hi = max(a.t[0], b.t[0]), min(a.t[-1], b.t[-1])
        g = np.arange(lo + 70, hi - ahead - 70, GRID)                # g is when the listener's minute begins
        za, now = a.depth(g - travel), b.depth(g)
        ok = np.isfinite(a.hunt(g - travel)) & np.isfinite(b.hunt(g)) & (b.hunt(g) == b.hunt(g + ahead)) & (za >= DEEP) & (now >= DEEP)
        ok &= g - b.hunt(g) >= 60
        gap = za - now
        ok &= (abs(gap) >= near[0]) & (abs(gap) < near[1])
        rest = b.depth(g + ahead) - now - b.past(g) @ b.w
        # the same for the minute that ends when the buzz begins, for a buzz as long as this whale's median one
        long = np.median(np.diff(a.buzz[:, :2])) if len(a.buzz) else 0
        e = g - travel - long - 60
        before = b.depth(e + 60) - b.depth(e) - b.past(e) @ b.w
        ok &= np.isfinite(rest)
        if idle:                                                     # the listener is not buzzing itself
            i = np.searchsorted(b.buzz[:, 0], g, "right") - 1
            ok &= ~((i >= 0) & (b.buzz[np.maximum(i, 0), 1] > g - 10))
        self.g, self.s = g[ok], (np.sign(gap) * rest)[ok]
        self.early = (np.sign(a.depth(e + 60) - b.depth(e)) * before)[ok]
        when = a.buzz[:, 1] + travel
        i = np.searchsorted(self.g, when)
        i = np.minimum(i, len(self.g) - 1)
        hit = (self.g[i] - when >= 0) & (self.g[i] - when < GRID) if len(self.g) else np.zeros(0, bool)
        self.at = i[hit]

    def turned(self, k):
        return (self.at + k) % len(self.g)


def group(clicks, base, dates, **k):
    out = []
    for date, tags in dates.items():
        W = {n: Whale(clicks[n], o, base.get(n)) for n, o in tags.items()}
        for w in W.values():
            w.learn(k.get("ahead", AHEAD))
        for a in tags:
            for b in tags:
                if a != b:
                    p = Pair(date, W[a], W[b], **k)
                    p.name = f"{a[2:]} buzzes, {b[2:]} moves"
                    if len(p.g) > 4 * NEAREST and len(p.at):
                        out.append(p)
    return out


def mean(pairs, ks, what="s"):
    v = np.concatenate([getattr(p, what)[p.turned(k)] for p, k in zip(pairs, ks)])
    return np.nanmean(v)


def deal(pairs, rng):
    return [int(rng.integers(NEAREST, len(p.g) - NEAREST)) for p in pairs]


def test(pairs, rng, turns=TURNS):
    zero = [0] * len(pairs)
    deals = [deal(pairs, rng) for _ in range(turns)]
    seen, luck = mean(pairs, zero), np.array([mean(pairs, d) for d in deals])
    early, lucky = mean(pairs, zero, "early"), np.array([mean(pairs, d, "early") for d in deals])
    p = lambda x, c: (1 + (c >= x).sum()) / (len(c) + 1)
    return dict(seen=seen, luck=luck.mean(), lo=seen - np.quantile(luck, .975), hi=seen - np.quantile(luck, .025), p=p(seen, luck),
                early=early - lucky.mean(), pe=p(early, lucky), pd=p(seen - early, luck - lucky))


def say(name, pairs, rng, turns=TURNS):
    if not pairs:
        return print(f"   {name:44s} no cases")
    r = test(pairs, rng, turns)
    n = sum(len(p.at) for p in pairs)
    print(f"   {name:44s} {n:5d} buzzes  {r['seen'] - r['luck']:+6.2f} m (95% {r['lo']:+.2f} to {r['hi']:+.2f}) p {r['p']:.4f}"
          f"   minute before {r['early']:+.2f} m, p {r['pe']:.3f}, after beyond before p {r['pd']:.3f}", flush=True)
    return r


def main():
    clicks, base = read(Path(sys.argv[1]))
    rng = np.random.default_rng(20031)
    pairs = group(clicks, base, NEAR)
    if "--plan" in sys.argv:
        for p in pairs + group(clicks, base, FAR):
            print(f"   {p.date:32s} {p.name:34s} {len(p.g) * GRID / 3600:5.1f} h both hunting deep, {len(p.at):4d} buzzes, spread of a score {p.s.std():.1f} m")
        print("power: metres added toward the depth after falsely turned buzzes, 400 worlds")
        null = [[p.turned(k) for p, k in zip(pairs, deal(pairs, rng))] for _ in range(499)]
        for extra in (0, 2, 3, 4, 6, 8):
            hit = 0
            for _ in range(400):
                true = [p.turned(k) for p, k in zip(pairs, deal(pairs, rng))]
                s = [p.s.copy() for p in pairs]
                for x, p, i in zip(s, pairs, true):
                    touched = np.zeros(len(p.g), bool)               # the pull lasts a minute, so nearby moments feel part of it
                    x_add = np.zeros(len(p.g))
                    for d in range(-11, 12):
                        j = np.clip(i + d, 0, len(p.g) - 1)
                        same = abs(p.g[j] - p.g[i]) == abs(d) * GRID
                        x_add[j[same]] = np.maximum(x_add[j[same]], extra * (1 - abs(d) / 12))
                    x += x_add
                seen = np.concatenate([x[i] for x, i in zip(s, true)]).mean()
                luck = [np.concatenate([x[(i + k) % len(x)] for x, i, k in zip(s, true, deal(pairs, rng))]).mean() for _ in range(199)]
                hit += (1 + sum(v >= seen for v in luck)) / 200 <= .05
            print(f"   {extra} m -> {hit / 400:.0%}", flush=True)
        return
    if "--checks" in sys.argv:
        for d in NEAR:
            say("only " + d, [p for p in pairs if p.date == d], rng, 1999)
        for d in NEAR:
            say("without " + d, [p for p in pairs if p.date != d], rng, 1999)
        for name, k in (("next 30 s", dict(ahead=30)), ("next 120 s", dict(ahead=120)), ("starting 15 s after the buzz", dict(travel=15)),
                        ("30 to 150 m apart in depth", dict(near=(30, 150))), ("150 m or more apart", dict(near=(150, np.inf))),
                        ("listener not buzzing itself", dict(idle=True))):
            say(name, group(clicks, base, NEAR, **k), rng, 1999)
        for d in FAR:
            say("far pair, " + d, group(clicks, base, FAR), rng, 1999)
        for p in pairs:
            say(p.name, [p], rng, 999)
        return
    say("four near groups, the score", pairs, rng)


if __name__ == "__main__":
    main()
