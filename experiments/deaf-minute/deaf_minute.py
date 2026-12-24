"""Another whale's coda and leaving the surface: a call that holds, a tag that lists little, or an exchange long over?

deaf_minute.py S06 retag.csv --plan   counts and power on turned codas only; prints nothing about the true timing
deaf_minute.py S06 retag.csv          the planned score
Rules: plan.md
"""
import csv
import hashlib
import sys
from pathlib import Path

import numpy as np

DEEP, SURFACE, TOP, LAST = 200.0, 10.0, 2.0, 60
EDGE, LISTED = [.5, 1., 2.], [.10, .50, .85, .96]     # share of codas a tag lists, by its depth (T-1487)
END = {"sw078c": 16346}                               # the tag came off
WHO = ("any whale", "another whale")
CLOCKS = ("every second equal", "by listing")
BEFORE = (300, 60)                                    # one to five minutes before leaving
DRAWS = 4000


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load(folder, table):
    """per tag: depth once a second, and (start, 1 wearer / 0 other / -1 unknown) of each listed coda"""
    from scipy.io import loadmat
    want = dict(reversed(x.split()) for x in Path(__file__).with_name("inputs.sha256").read_text().splitlines())
    assert digest(table) == want["retag.csv"], "a different coda table"
    out = {}
    for name, known in want.items():
        if not name.startswith("S06/"):
            continue
        f = Path(folder) / name[4:]
        assert digest(f) == known, name
        m = loadmat(f, variable_names=["p", "fs"])
        fs, p = float(m["fs"].ravel()[0]), m["p"].ravel().astype(float)
        tag = "sw" + name[9:13]
        z = np.nan_to_num(p[np.round(np.arange(int((len(p) - 1) / fs)) * fs).astype(int)])
        out[tag] = [z[:END.get(tag, len(z))], []]
    with open(table, newline="", encoding="utf-8-sig") as h:
        for r in csv.DictReader(h):
            if r["Tag"] in out:
                out[r["Tag"]][1].append((float(r["TsTo"]), float(r["Focal"] or -1)))
    return {t: (z, np.array(sorted(c)).reshape(-1, 2)) for t, (z, c) in out.items()}


def rests(z, onset=True):
    """(end of one dive below 200 m, start of the next): first and last second above 2 m, or with onset=False the crossings of 10 m"""
    e = np.flatnonzero(np.diff(np.r_[0, (z >= SURFACE).astype(int), 0]))
    dive = [(a, b) for a, b in zip(e[::2], e[1::2]) if z[a:b].max() >= DEEP]
    out = [(b, a) for (_, b), (a, _) in zip(dive, dive[1:])]
    if onset:
        up = [np.flatnonzero(z[b:a] < TOP) for b, a in out]
        out = [(b + u[0], b + u[-1] + 1) for (b, _), u in zip(out, up) if len(u)]
    return [(b, a) for b, a in out if a - b > LAST]


def share(z, listed=LISTED):
    return np.asarray(listed, float)[np.searchsorted(EDGE, z, "right")]


class Rest:
    """codas of one rest, in seconds after its start, and the two clocks on which chance may turn them"""

    def __init__(self, tag, z, a, b, when, listed=LISTED):
        self.tag, self.size, self.when = tag, b - a, when - a
        second = np.arange(b - a + 1.)
        self.clock = {"every second equal": (second, second), "by listing": (np.r_[0, np.cumsum(share(z[a:b], listed))], second)}

    def turn(self, how, rng, n):
        """n rows: the same codas turned round inside the rest on the chosen clock"""
        h, s = self.clock[how]
        x = np.interp(self.when, s, h)
        return np.interp((x + rng.random((n, 1)) * h[-1]) % h[-1], h, s)


def build(D, who, listed=LISTED, onset=True):
    out = []
    for tag, (z, c) in D.items():
        t = c[:, 0] if who == "any whale" else c[c[:, 1] == 0, 0]
        for a, b in rests(z, onset):
            k = t[(t >= a) & (t < b)]
            if len(k):
                out.append(Rest(tag, z, a, b, k, listed(tag) if callable(listed) else listed))
    return out


def recent(r, when, window):
    """does a coda start within the window (seconds before leaving, far end first)"""
    far, near = window
    before = r.size - when
    return ((before <= far) & (before > near)).any(-1)


def chance(R, how, window, rng, n=DRAWS):
    """number of rests with a coda in the window, n times"""
    return sum(recent(r, r.turn(how, rng, n), window).astype(int) for r in R)


def p_low(null, real):
    return (1 + (null <= real).sum()) / (len(null) + 1)


def verdict(p_minute, p_before):
    if p_minute > .05:
        return "the last minute is not shown to be short of codas"
    return "silence starts long before leaving" if p_before <= .05 else "only the last minute is short of codas"


def planted(r, how, world, x, rng):
    """one turned rest from a made-up sea: 'hold' = leaving within a minute of a coda is x times as likely,
    'over' = the same for any coda of the last five minutes"""
    window = (LAST, -1) if world == "hold" else (BEFORE[0], -1)
    while True:
        w = r.turn(how, rng, 1)
        if not recent(r, w, window)[0] or rng.random() < x:
            return w


def plan(D, onset):
    rng = np.random.default_rng(1)
    print("== rest ends at", "the last second above 2 m (planned)" if onset else "the 10 m crossing (comparison)")
    z = np.concatenate([z[a:b] for z, _ in D.values() for a, b in rests(z, onset)])
    print(f"{len(D)} tags, {sum(len(rests(z, onset)) for z, _ in D.values())} rests, {len(z) / 3600:.1f} h; share of rest time by depth <.5, .5-1, 1-2, 2+ m:", np.round(np.bincount(np.searchsorted(EDGE, z, 'right'), minlength=4) / len(z), 2))
    for who in WHO:
        R = build(D, who, onset=onset)
        print(f"{who}: {len(R)} rests with a listed coda, {sum(len(r.when) for r in R)} codas, {len({r.tag for r in R})} tags, {len({r.tag[:-1] for r in R})} dates")
        for how in CLOCKS:
            null = [chance(R, how, w, rng) for w in ((LAST, -1), BEFORE)]
            print(f"   {how}: expected rests with a coda in the last minute {null[0].mean():.2f}, one to five minutes before {null[1].mean():.2f}")
            if not onset:
                continue
            for world, x in (("hold", 1), ("hold", .5), ("hold", .19), ("over", .19), ("over", .05)):
                said = {}
                for _ in range(500):
                    W = [(r, planted(r, how, world, x, rng)) for r in R]
                    k = [sum(recent(r, w, win)[0] for r, w in W) for win in ((LAST, -1), BEFORE)]
                    v = verdict(*(p_low(n, i) for n, i in zip(null, k)))
                    said[v] = said.get(v, 0) + 1
                print(f"      made-up sea '{world}' x{x}:", "; ".join(f"{v} {n / 5:.0f}%" for v, n in sorted(said.items(), key=lambda q: -q[1])))


def main():
    D = load(sys.argv[1], sys.argv[2])
    if "--plan" in sys.argv:
        plan(D, True)
        return plan(D, False)
    rng = np.random.default_rng(2)
    for who in WHO:
        R = build(D, who)
        print(f"{who}: {len(R)} rests")
        for how in CLOCKS:
            p = []
            for name, window in (("last minute", (LAST, -1)), ("one to five minutes before", BEFORE)):
                real, null = sum(bool(recent(r, r.when, window)) for r in R), chance(R, how, window, rng)
                p.append(p_low(null, real))
                print(f"   {how}, {name}: {real} rests with a coda, by chance {null.mean():.2f} ({np.percentile(null, 2.5):.0f} to {np.percentile(null, 97.5):.0f}), p {p[-1]:.4f}")
            print(f"   {how} -> {verdict(*p)}" + ("   <- DECIDES" if (who, how) == ("another whale", "by listing") else ""))
        end, start = [np.array([v for r in R for v in [f(r)]]) for f in (lambda r: r.size - r.when.max(), lambda r: r.when.min())]
        turned = [r.turn("by listing", rng, DRAWS) for r in R]
        e0 = np.median([r.size - w.max(1) for r, w in zip(R, turned)], 0)
        s0 = np.median([w.min(1) for w in turned], 0)
        print(f"   no decision: median silence before leaving {np.median(end) / 60:.1f} min, by chance {e0.mean() / 60:.1f}; median silence after coming up {np.median(start) / 60:.1f} min, by chance {s0.mean() / 60:.1f}; longer before leaving in {(end > start).sum()} of {len(R)} rests")
        for d in sorted({r.tag[:-1] for r in R}):
            Q = [r for r in R if r.tag[:-1] != d]
            print(f"   without {d} ({len(R) - len(Q)} rests):", ", ".join(f"{sum(bool(recent(r, r.when, w)) for r in Q)} against {(c := chance(Q, 'by listing', w, rng)).mean():.2f}, p {p_low(c, sum(bool(recent(r, r.when, w)) for r in Q)):.3f}" for w in ((LAST, -1), BEFORE)))


if __name__ == "__main__":
    main()
