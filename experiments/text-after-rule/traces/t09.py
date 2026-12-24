"""Plan 9: change one rule of the published program at a time. Usage: t09.py EXPERIMENTS_FOLDER CLALL"""
import sys, math
import numpy as np
sys.argv, args = [sys.argv[0]], sys.argv[1:]
sys.path.insert(0, args[0] + "/one-sonar")
import score as p
cs, ht = p.cs, p.ht
clicks = cs.read(args[1])
QUIET, SPAN = dict(cs.QUIET), dict(cs.SPAN)


def line(name, wins):
    r = p.Test(wins).run()
    print(f"{name:58s} {r['windows']:3d} stretches {r['hours']:5.2f} h kept | both silent {r['seen']:6.0f} vs {r['expected']:7.1f} s | "
          f"ratio {r['ratio']:.4f}, p high {r['high']:.4f}", flush=True)


def whole(wins_dates):
    """Only dives whose start and end are both seen, the reader's guess afterwards."""
    keep = cs.Whale.__init__
    def init(self, t, z):
        keep(self, t, z); self.hunt = self.whole
    cs.Whale.__init__ = init
    try:
        return p.windows(clicks, wins_dates)
    finally:
        cs.Whale.__init__ = keep



def by_dive(dates, usual=False):
    """Whole dives are kept or dropped at a clock skip, where the program cuts them; sw15_091a: the overlap begins at 6,432 s."""
    out = []
    for date, groups in dates.items():
        for number, g in enumerate(groups):
            for a, b in p.combinations(g, 2):
                time, plain, hunts = {}, {}, {}
                for tag in (a, b):
                    t, z = clicks[tag]
                    w = cs.Whale(t, z)
                    lo, hi = cs.SPAN.get((date, number, tag), (-np.inf, np.inf))
                    time[tag] = t + g[tag]; plain[tag] = (w.t if usual else t) + g[tag]
                    hunts[tag] = [(s + g[tag], e + g[tag]) for s, e, h in zip(w.start, w.end, w.hunt) if h and s >= lo and e <= hi]
                late = max(p.LATE.get(x, -np.inf) + g[x] for x in (a, b))
                twice = np.unique(np.r_[cs.shared(plain[a], plain[b]), cs.shared(plain[b], plain[a])])
                for s, e in hunts[a]:
                    for s2, e2 in hunts[b]:
                        lo, hi = math.ceil(max(s, s2, late)), math.floor(min(e, e2))
                        if hi - lo >= p.SHORTEST:
                            when = np.arange(lo, hi); clear = np.ones(len(when), bool)
                            for x in twice[(twice > lo - p.BESIDE) & (twice < hi + p.BESIDE)]:
                                clear[max(0, int(x - lo) - p.BESIDE):int(x - lo) + p.BESIDE + 1] = False
                            out.append((date, a + b[-1], [p.silent(time[t], when) for t in (a, b)], clear))
    return out


def drop_first(wins):
    """The seconds beside shared clicks leave the stretch before the record is rolled, not after."""
    return [(d, n, [x[c], y[c]], np.ones(c.sum(), bool)) for d, n, (x, y), c in wins]


per = lambda wins: " ".join(f"{d[4:]}:{sum(w[0] == d for w in wins)}" for d in sorted({w[0] for w in wins}))
w = p.windows(clicks, ht.NEAR)
line("published program", w); print("   ", per(w))
line("left-out seconds dropped before rolling", drop_first(w))
line("only complete dives", whole(ht.NEAR))
cs.QUIET.clear()
w = p.windows(clicks, ht.NEAR)
line("the hours with air guns stay in", w); print("   ", per(w))
line("  and dives not cut at a clock skip", by_dive(ht.NEAR)); print("   ", per(by_dive(ht.NEAR)))
line("  and seconds dropped before rolling", drop_first(by_dive(ht.NEAR)))
line("  and shared clicks looked for among usual clicks only", drop_first(by_dive(ht.NEAR, True)))
line("air guns stay, only complete dives", whole(ht.NEAR)); cs.QUIET.update(QUIET)
