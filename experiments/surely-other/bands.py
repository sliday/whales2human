"""Closeness in bearing band by band and season by season, after the review of #2671 by @siriusfreak. No vote.   python3 bands.py DATA

In the tables two whales heard at once are never less than 3 degrees apart (a beam is 6 degrees wide, far.py). In an anchored pair the later whale has a track beside it that carries
the earlier whale's spacing, most often on the earlier whale's bearing. So the two can seldom be very close, whatever the whales do."""
import sys
from pathlib import Path

import numpy as np

import other as O

BANDS = (0, 3, 6, 12, 25, 180.01)
data = Path(sys.argv[1])
q = lambda x, f="+.2f": f"({np.nanpercentile(x, 2.5):{f}} to {np.nanpercentile(x, 97.5):{f}})"


def groups(d):
    two, near = d["kind"] == -1, ~d["far"]
    return {"anchored": near & two & d["anchor"], "not anchored": near & two & ~d["anchor"], "strangers, 1 to 3 days": ~near & two, "one spacing": near & (d["kind"] == 1)}


def bands(d, title, curve):
    ang, day = O.turn(d["bear"][d["b"]] - d["bear"][d["a"]]), d["day"][d["b"]]
    k = d["day"].max() + 1
    W = O.draws(k, 4000)
    print(title)
    G = groups(d)
    N = {g: np.stack([np.bincount(day[m & (ang >= lo) & (ang < hi)], minlength=k) for lo, hi in zip(BANDS, BANDS[1:])], 1).astype(float) for g, m in G.items()}
    for g, n in N.items():
        t = n.sum(0)
        print(f"  {g:24s} {t.sum():6.0f} pairs  " + "  ".join(f"{lo:.0f}-{min(hi, 180):.0f}: {x / t.sum():6.1%}" for lo, hi, x in zip(BANDS, BANDS[1:], t)))
    a, u = N["anchored"], N["not anchored"]
    gap = lambda c, lab: print(f"    not anchored less anchored, {lab:22s} " + (lambda v, r: f"{100 * v:+.1f} points {q(100 * r, '+.1f')}")(
        (u[:, c].sum() / u.sum() - a[:, c].sum() / a.sum()), (W @ u[:, c].sum(1)) / (W @ u.sum(1)) - (W @ a[:, c].sum(1)) / (W @ a.sum(1))))
    for c, lab in (([0], "under 3 degrees"), ([1], "3 to 6"), ([0, 1], "under 6"), ([2], "6 to 12"), ([0, 1, 2], "under 12, the plan")):
        gap(c, lab)
    s = N["strangers, 1 to 3 days"]
    for g, n in (("anchored", a), ("not anchored", u)):
        for c, lab in (([0, 1], "under 6"), ([2], "6 to 12")):
            v, r = n[:, c].sum() / n.sum() - s[:, c].sum() / s.sum(), (W @ n[:, c].sum(1)) / (W @ n.sum(1)) - (W @ s[:, c].sum(1)) / (W @ s.sum(1))
            print(f"    {g} over strangers, {lab}: {100 * v:+.1f} points {q(100 * r, '+.1f')}")
    could = (G["anchored"] | G["not anchored"]) & d["could"]
    print(f"    share anchored where an anchor was possible: under 6 degrees {d['anchor'][could & (ang < 6)].mean():.2f}, above {d['anchor'][could & (ang >= 6)].mean():.2f}")
    gap2 = u[:, 2].sum() / u[:, 2:].sum() - a[:, 2].sum() / a[:, 2:].sum()
    r2 = (W @ u[:, 2]) / (W @ u[:, 2:].sum(1)) - (W @ a[:, 2]) / (W @ a[:, 2:].sum(1))
    print(f"    the same for 6 to 12 among pairs 6 degrees or more apart: {100 * gap2:+.1f} points {q(100 * r2, '+.1f')}")
    H, S = O.background(d, "day", O.CLOSE), np.zeros((k, 10))
    m = G["anchored"] | G["not anchored"]
    b, x = d["b"][m], d["a"][m]
    S = O.table(b, d["z"][x], d["z"][b], O.turn(d["bear"][x] - d["bear"][b]) < O.CLOSE, d["anchor"][m], d["day"][b], k)
    v, r = O.numbers(S.sum(0), H.sum(0), curve), O.numbers(W @ S, W @ H, curve)
    print(f"    one whale among the not anchored, against anchored {v['m_lo']:.1%} {q(r['m_lo'], '.1%')}, against strangers {v['m_hi']:.1%} {q(r['m_hi'], '.1%')}; s_1 {v['s_1']:.0%}")
    print(f"    slope this makes, by the curve of the plan: E_lo {v['E_lo']:+.3f} {q(r['E_lo'])}, E_hi {v['E_hi']:+.3f} {q(r['E_hi'])}; by the rule of the plan {one(S, H, W, curve)} on all dates, {O.verdict(S, H, curve, W)} also without the date with most anchored pairs; dates with an anchored pair {(S[:, 0] > 0).sum()}")
    print(f"    slopes: all {v['b_all']:+.2f} {q(r['b_all'])}, anchored {v['b_a']:+.2f} {q(r['b_a'])}, not anchored {v['b_u']:+.2f} {q(r['b_u'])}, difference {v['b_u'] - v['b_a']:+.2f} {q(r['b_u'] - r['b_a'])}")


def one(S, H, W, curve):
    """The rule of the plan on all dates, without the second look that leaves out a date"""
    v, r = O.numbers(S.sum(0), H.sum(0), curve), O.numbers(W @ S, W @ H, curve)
    if np.nanpercentile(r["E_lo"], 2.5) >= O.B_ALL / 2 and v["b_u"] > v["b_a"] and v["s_1"] - v["s_a"] >= .15:
        return "refuted"
    return "survives" if np.nanpercentile(r["E_hi"], 97.5) <= O.B_ALL / 4 and v["b_a"] >= O.B_ALL / 2 else "undecided"


def beside(names):
    """Smallest angle between two tracks of one recording that are heard at once for a minute or more"""
    import csv
    least, apart = [], []
    for n in names:
        f, st = O.PACE[n]
        R = {}
        for r in csv.DictReader(open(data / "aeon" / f)):
            if r["station_day"][:-8] == st:
                R.setdefault(r["recording"], []).append((float(r["start"]), float(r["end"]), float(r["bearing"])))
        for v in R.values():
            least += [O.turn(x[2] - y[2]) for i, x in enumerate(v) for y in v[:i] if min(x[1], y[1]) - max(x[0], y[0]) >= 60]
            apart += [O.turn(x[2] - y[2]) for i, x in enumerate(v) for y in v[:i] if min(x[1], y[1]) < max(x[0], y[0])]
    least, apart = np.array(least), np.array(apart)
    print(f"tracks of one recording that do not overlap: {len(apart)} pairs, under 3 degrees {(apart < 3).sum()}")
    print(f"tracks heard at once for a minute: {len(least)} pairs, least angle {least.min():.1f} degrees, under 6 degrees {(least < 6).sum()}, 6 to 12 {((least >= 6) & (least < 12)).sum()}, 12 to 18 {((least >= 12) & (least < 18)).sum()}")


beside(O.ENTRANCE)
main = O.load(data, O.ENTRANCE)
curve = O.make_curve(main)
bands(main, "entrance, three seasons", curve)
bands(O.load(data, O.ENTRANCE, apart=O.CLOSE), "entrance, anchor 12 degrees or more from its partner", curve)
strict = O.load(data, O.ENTRANCE, apart=O.CLOSE)
m = groups(main)["anchored"] & ~strict["anchor"]
print(f"pairs that lose their anchor with the stricter rule: {m.sum()}, less than 12 degrees apart {(O.turn(main['bear'][main['b'][m]] - main['bear'][main['a'][m]]) < 12).mean():.0%}")
for n in O.ENTRANCE:
    bands(O.load(data, [n]), "season " + n, curve)
bands(O.load(data, ["2023"], apart=O.CLOSE), "season 2023, anchor 12 degrees or more from its partner", curve)

# the rule of the plan with half of this season's own link as the mark, in place of half of +0.30
d = O.load(data, ["2023"], apart=O.CLOSE)
m = ~d["far"] & (d["kind"] == -1)
b, a, k = d["b"][m], d["a"][m], d["day"].max() + 1
S = O.table(b, d["z"][a], d["z"][b], O.turn(d["bear"][a] - d["bear"][b]) < O.CLOSE, d["anchor"][m], d["day"][b], k)
H, W = O.background(d, "day", O.CLOSE), O.draws(k, 4000)
t, drop = S.sum(0), np.ones(k)
drop[S[:, 0].argmax()] = 0
O.B_ALL = t[8] / t[9]
low = [np.nanpercentile(O.numbers((W * x) @ S, (W * x) @ H, curve)["E_lo"], 2.5) for x in (np.ones(k), drop)]
print(f"season 2023, anchor 12 degrees or more, mark {O.B_ALL / 2:+.3f}: lower end of E_lo {low[0]:+.3f} on all dates, {low[1]:+.3f} without the date with most anchored pairs; {one(S, H, W, curve)} on all dates, {O.verdict(S, H, curve, W)} also without it")
