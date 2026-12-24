"""Can one whale read with two pulse spacings explain why "another whale" foretells a whale's pace? See plan.md.

    python3 other.py check DATA      counts, and the numbers that were known before the plan
    python3 other.py gates DATA      made-up worlds, before the score
    python3 other.py score DATA      the score and every check
DATA is the folder of fetch.sh. Needs numpy only."""
import csv
import sys
from pathlib import Path

import numpy as np

PACE = {"2022": ("sides-pace.csv", "aeon1"), "2023": ("pace.csv", "aeon1-nec"), "2024": ("last-pace.csv", "aeon1-nec"),
        "georges2022": ("inner-pace.csv", "aeon2"), "georges2023": ("sides-pace.csv", "aeon2-ecs"), "georges2024": ("inner-pace.csv", "aeon2-ecs"),
        "jordan2023": ("inner-pace.csv", "aeon4-job"), "wilkinson2024": ("inner-pace.csv", "aeon5-wib"), "basin2023": ("inner-pace.csv", "aeon3-geb"),
        "jordan2022": ("again-pace.csv", "aeon4"), "wilkinson2023": ("again-pace.csv", "aeon5-wib"), "basin2021": ("again-pace.csv", "aeon3")}
ENTRANCE = ["2022", "2023", "2024"]
INSIDE = ["georges2022", "georges2023", "georges2024", "jordan2023", "wilkinson2024", "basin2023"], ["jordan2022", "wilkinson2023", "basin2021"]
LOW, HIGH, STRONG, LEAD = 4.3, 9.0, 12.0, 2.0     # ms, ms, height of the best peak, times the next best
SAME, OTHER = 0.1, 0.3                            # ms
TRACE = 4.0, 0.15, 0.12                           # height, share of the best peak, ms
USUAL, NEAR, FAR, CLOSE = 180.0, (0.2, 1.5), (24.0, 72.0), 12.0      # hours, hours, hours, degrees
NONE = (0.0, 1.0), (0.0, 0.0)
B_ALL = 0.30                                      # the finding: another whale's earlier pace alone, three seasons (#2310)


def turn(x):
    return abs((x + 180) % 360 - 180)


def shows(p, best, x):
    return bool(((abs(p[:, 0] - x) < TRACE[2]) & (p[:, 1] >= max(TRACE[0], TRACE[1] * best))).any())


def load(data, names, near=NEAR, apart=0.0, gap=OTHER):
    """All pairs of tracks with a clear spacing, later track b and earlier track a, in the near and the far window.
    kind 1 one spacing, -1 two whales, 0 neither. anchor 1 if the other whale is heard beside b, or b beside the other whale"""
    P, z, bear, day, week, base = [], [], [], [], [], 0
    for name in names:
        file, station = PACE[name]
        peaks = {(r["recording"], r["whale"]): np.array([[float(v) for v in x.split("/")] for x in r["peaks"].split()]).reshape(-1, 2)
                 for r in csv.DictReader(open(data / "who" / f"{name}-peaks.csv"))}
        rows = [r for r in csv.DictReader(open(data / "aeon" / file)) if r["station_day"][:-8] == station]
        t, rec = np.array([float(r["hour"]) for r in rows]), np.array([r["recording"] for r in rows])
        pace, be = np.log([float(r["pace"]) for r in rows]), np.array([float(r["bearing"]) for r in rows])
        m = abs(t[:, None] - t) < USUAL
        z += list(pace - m @ pace / m.sum(1))
        bear += list(be)
        day += [name + " " + r.split(".")[1][:8] for r in rec]
        week += [f"{name} {int(x // 168)}" for x in t]
        pk, best = [], np.full((len(rows), 2), np.nan)
        for n, r in enumerate(rows):
            p = peaks.get((r["recording"], r["whale"]), np.zeros((0, 2)))
            pk.append(p)
            p = p[(p[:, 0] > LOW) & (p[:, 0] < HIGH)]
            if len(p) and p[0, 1] >= STRONG and (len(p) < 2 or p[0, 1] >= LEAD * p[1, 1]):
                best[n] = p[0]
        clear = np.flatnonzero(np.isfinite(best[:, 0]))
        beside = {}
        for k in clear:
            beside.setdefault(rec[k], []).append(k)
        for a in clear:
            for b in clear[(t[clear] - t[a] > min(near[0], FAR[0])) & (t[clear] - t[a] < FAR[1])]:
                dt = t[b] - t[a]
                w = 0 if near[0] < dt < near[1] else 1 if dt > FAR[0] else 2
                if w == 2 or rec[a] == rec[b]:
                    continue
                g = abs(best[a, 0] - best[b, 0])
                kind = 1 if g < SAME else 0
                if g > gap and not shows(pk[a], best[a, 1], best[b, 0]) and not shows(pk[b], best[b, 1], best[a, 0]):
                    kind = -1
                stay = any(c != b and abs(best[c, 0] - best[a, 0]) < SAME and turn(be[c] - be[b]) >= apart for c in beside[rec[b]])
                was = any(c != a and abs(best[c, 0] - best[b, 0]) < SAME and turn(be[c] - be[a]) >= apart for c in beside[rec[a]])
                could = len(beside[rec[b]]) > 1 or len(beside[rec[a]]) > 1
                P.append((base + b, base + a, w, kind, stay or was, could, dt))
        base += len(rows)
    P = np.array(P, float)
    return dict(b=P[:, 0].astype(int), a=P[:, 1].astype(int), far=P[:, 2] == 1, kind=P[:, 3].astype(int), anchor=P[:, 4] > 0, could=P[:, 5] > 0, dt=P[:, 6],
                z=np.array(z), bear=np.array(bear), day=np.unique(day, return_inverse=True)[1], week=np.unique(week, return_inverse=True)[1], names=np.array(day))


def background(d, unit, close):
    """Per date: pairs and close pairs of one spacing nearby, of two whales far apart in time, and the share of one spacing in both windows"""
    k = d[unit].max() + 1
    g = d[unit][d["b"]]
    near, far, same, two = ~d["far"], d["far"], d["kind"] == 1, d["kind"] == -1
    c = turn(d["bear"][d["b"]] - d["bear"][d["a"]]) < close
    return np.stack([np.bincount(g[m], minlength=k) for m in (near & same, near & same & c, far & two, far & two & c, near, far & same, far)], 1).astype(float)


def slopes(b, x, y, use, g, k):
    """Per date sums for the least squares through 0 of the pace of b on the mean of x over its pairs in use"""
    u, i = np.unique(b[use], return_inverse=True)
    if not len(u):
        return np.zeros((k, 2))
    m = np.bincount(i, x[use]) / np.bincount(i)
    yy = np.zeros(len(u))
    yy[i], gg = y[use], np.zeros(len(u), int)
    gg[i] = g[use]
    return np.stack([np.bincount(gg, m * yy, k), np.bincount(gg, m * m, k)], 1)


def table(b, x, y, close, anchor, g, k):
    """Per date: anchored pairs, close ones, unanchored pairs, close ones, then sums of the slopes for anchored, unanchored, all"""
    un = ~anchor
    return np.concatenate([np.stack([np.bincount(g[m], minlength=k) for m in (anchor, anchor & close, un, un & close)], 1).astype(float),
                           slopes(b, x, y, anchor, g, k), slopes(b, x, y, un, g, k), slopes(b, x, y, np.ones(len(b), bool), g, k)], 1)


def numbers(S, H, curve):
    """S: sums of table() over the drawn dates, H: sums of background(), curve: shares of misread pairs and the slope they make"""
    with np.errstate(all="ignore"):
        s_same, s_w, c = H[..., 1] / H[..., 0], H[..., 3] / H[..., 2], (H[..., 5] / H[..., 6]) / (H[..., 0] / H[..., 4])
        s_1 = (s_same - c * s_w) / (1 - c)
        s_a, s_u = S[..., 1] / S[..., 0], S[..., 3] / S[..., 2]
        lo, hi = np.clip((s_u - s_a) / (s_1 - s_a), 0, 1), np.clip((s_u - s_w) / (s_1 - s_w), 0, 1)
        lo = np.where(s_1 > s_a, lo, 0.0)
        return dict(s_same=s_same, s_w=s_w, c=c, s_1=s_1, s_a=s_a, s_u=s_u, m_lo=lo, m_hi=hi, E_lo=np.interp(lo, *curve), E_hi=np.interp(hi, *curve),
                    b_a=S[..., 4] / S[..., 5], b_u=S[..., 6] / S[..., 7], b_all=S[..., 8] / S[..., 9])


def draws(k, reps, seed=0):
    r = np.random.default_rng(seed)
    return r.multinomial(k, np.full(k, 1 / k), size=reps).astype(float)


def verdict(S, H, curve, W):
    """refuted, survives or undecided, with and without the date with most anchored pairs"""
    out = []
    drop = np.ones(len(S))
    drop[S[:, 0].argmax()] = 0
    for keep in (np.ones(len(S)), drop):
        v, q = numbers(keep @ S, keep @ H, curve), numbers((W * keep) @ S, (W * keep) @ H, curve)
        gap = v["s_1"] - v["s_a"]
        out.append("refuted" if gap >= .15 and np.nanpercentile(q["E_lo"], 2.5) >= B_ALL / 2 and v["b_u"] > v["b_a"] else
                   "survives" if np.nanpercentile(q["E_hi"], 97.5) <= B_ALL / 4 and v["b_a"] >= B_ALL / 2 else "undecided")
    return out[0] if out[0] == out[1] else "undecided"


def own_slope(d):
    m = ~d["far"] & (d["kind"] == 1)
    s = slopes(d["b"][m], d["z"][d["a"][m]], d["z"][d["b"][m]], np.ones(m.sum(), bool), d["day"][d["b"][m]], d["day"].max() + 1).sum(0)
    return s[0] / s[1]


def broken(data, names, near=(0.0, 6.0), gap=OTHER, strangers=False):
    """A track ends and another begins later in the same recording on nearly the same bearing: most often one whale lost and found.
    One row per later track, with the latest earlier one: date, kind (as in load), seconds between, degrees between"""
    out = []
    for name in names:
        file, station = PACE[name]
        peaks = {(r["recording"], r["whale"]): r["peaks"] for r in csv.DictReader(open(data / "who" / f"{name}-peaks.csv"))}
        R = {}
        for r in csv.DictReader(open(data / "aeon" / file)):
            if r["station_day"][:-8] != station:
                continue
            pk = np.array([[float(v) for v in x.split("/")] for x in peaks.get((r["recording"], r["whale"]), "").split()]).reshape(-1, 2)
            p = pk[(pk[:, 0] > LOW) & (pk[:, 0] < HIGH)]
            if len(p) and p[0, 1] >= STRONG and (len(p) < 2 or p[0, 1] >= LEAD * p[1, 1]):
                R.setdefault(r["recording"], []).append((float(r["start"]), float(r["end"]), float(r["bearing"]), pk, p[0], float(r["hour"])))
        every = [(k, x) for k, v in R.items() for x in v]
        for k, v in R.items():
            for y in v:
                if strangers:                      # real tracks wrongly aligned: the same bearing, 24 to 72 hours before
                    c = [x for q, x in every if 24 < y[5] - x[5] < 72 and near[0] <= turn(x[2] - y[2]) < near[1]]
                else:
                    c = [x for x in v if x[1] <= y[0] and near[0] <= turn(x[2] - y[2]) < near[1]]
                    c = [max(c, key=lambda x: (x[1], -turn(x[2] - y[2])))] if c else []
                for x in c:
                    g = abs(x[4][0] - y[4][0])
                    kind = 1 if g < SAME else -1 if g > gap and not shows(x[3], x[4][1], y[4][0]) and not shows(y[3], y[4][1], x[4][0]) else 0
                    out.append((name + k.split(".")[1][:8], kind, y[0] - x[1], turn(x[2] - y[2])))
    return out


def direct(data):
    """Counts only, no vote"""
    every = ENTRANCE + INSIDE[0] + INSIDE[1]
    print("LOST AND FOUND within a recording, no vote")
    for lab, names, kw, least in (("under 6 degrees, silent for a minute or more", every, {}, 60), ("  entrance", ENTRANCE, {}, 60), ("  inside the Gulf", INSIDE[0] + INSIDE[1], {}, 60),
                                  ("  under 3 degrees", every, dict(near=(0.0, 3.0)), 60), ("under 6 degrees, silent for 30 s or less", every, {}, -1),
                                  ("6 to 25 degrees, mostly other whales", every, dict(near=(6.0, 25.0)), 60), ("under 6 degrees, but 1 to 3 days before", every, dict(strangers=True), None)):
        r = [x for x in broken(data, names, **kw) if least is None or (x[2] >= 60 if least == 60 else x[2] < 60)]
        kind = [x[1] for x in r]
        one, two = kind.count(1), kind.count(-1)
        print(f"  {lab:48s} {len(r)} pairs on {len({x[0] for x in r})} dates: one spacing {one}, two whales {two}, neither {kind.count(0)}; two whales {two / (one + two):.0%} of the judged")


def known(d):
    m = ~d["far"] & (d["kind"] == -1)
    H = background(d, "day", CLOSE).sum(0)
    print(f"  two-whale pairs {m.sum()} on {len(np.unique(d['b'][m]))} foretold whales; anchored {(m & d['anchor']).sum()} on {len(np.unique(d['b'][m & d['anchor']]))} whales and "
          f"{len(np.unique(d['day'][d['b'][m & d['anchor']]]))} dates; far two-whale pairs {(d['far'] & (d['kind'] == -1)).sum()}, anchored {d['anchor'][d['far'] & (d['kind'] == -1)].mean():.1%}")
    v = numbers(np.ones(10), H, NONE)
    print(f"  one-spacing pairs {H[0]:.0f}, close {v['s_same']:.1%}; far two-whale pairs close {v['s_w']:.1%}; c {v['c']:.2f}; a true same whale close s_1 {v['s_1']:.1%}; own slope {own_slope(d):+.3f}")
    S = slopes(d["b"][m], d["z"][d["a"][m]], d["z"][d["b"][m]], np.ones(m.sum(), bool), d["day"][d["b"][m]], d["day"].max() + 1).sum(0)
    print(f"  the finding again: slope on another whale's earlier pace {S[0] / S[1]:+.3f}")


def swaps(d):
    """Made-up worlds: every nearby two-whale pair keeps its later whale, date and anchor label, its earlier whale is swapped for a surely different one of 24 to 72 hours before or after.
    Returns a function that makes one world: mis, the share of unanchored pairs that are the whale itself, with the change of pace and the closeness of a true same whale"""
    two = d["kind"] == -1
    near, far = np.flatnonzero(~d["far"] & two), np.flatnonzero(d["far"] & two)
    s1, k = numbers(np.ones(10), background(d, "day", CLOSE).sum(0), NONE)["s_1"], d["day"].max() + 1
    pool = {}
    for n in far:
        pool.setdefault(d["b"][n], []).append(d["a"][n])
        pool.setdefault(d["a"][n], []).append(d["b"][n])
    near = near[[x in pool for x in d["b"][near]]]
    b, anchor = d["b"][near], d["anchor"][near]
    g, y0 = d["day"][b], d["z"][b]
    # the same whale: one spacing and close in bearing, nine in ten of these are truly one whale
    same = np.flatnonzero(~d["far"] & (d["kind"] == 1) & (turn(d["bear"][d["b"]] - d["bear"][d["a"]]) < CLOSE))
    step = d["z"][d["a"][same]] - d["z"][d["b"][same]]
    u, i = np.unique(b, return_inverse=True)

    def world(r, mis=0, close_un=0, close_an=0, link=0):
        a = np.array([pool[x][r.integers(len(pool[x]))] for x in b])
        x, close = d["z"][a].copy(), turn(d["bear"][a] - d["bear"][b]) < CLOSE
        like = np.where(anchor, r.random(len(b)) < close_an, r.random(len(b)) < close_un)
        close = np.where(like, r.random(len(b)) < s1, close)
        y = y0 + link * (np.bincount(i, x) / np.bincount(i))[i] if link else y0
        m = ~anchor & (r.random(len(b)) < mis)
        x[m] = y[m] + r.choice(step, m.sum())
        close = np.where(m, r.random(len(b)) < s1, close)
        return table(b, x, y, close, anchor, g, k)
    return world, len(near)


def make_curve(d, worlds=2000):
    """Slope on all earlier other whales that a share of misread unanchored pairs makes, above the slope without any"""
    world, r = swaps(d)[0], np.random.default_rng(4)
    share = np.array([0, .05, .1, .2, .3, .4, .5, .65, .8, 1])
    out = []
    for m in share:
        v = [w[8] / w[9] for w in (world(r, m).sum(0) for _ in range(worlds // 4))]
        out.append(np.mean(v))
    return share, np.array(out) - out[0]


def gates(d, worlds=2000, reps=500):
    curve, (world, n) = make_curve(d), swaps(d)
    print("  share of unanchored pairs that are the whale itself, and the slope this makes: " + ", ".join(f"{a:.0%} {b:+.3f}" for a, b in zip(*curve)))
    H, W, r = background(d, "day", CLOSE), draws(d["day"].max() + 1, reps), np.random.default_rng(1)
    print(f"  {n} pairs can be swapped, {worlds} worlds each, {reps} draws of dates in each")
    at = lambda part: float(np.interp(part * B_ALL, curve[1], curve[0]))
    for lab, kw in (("1 null", {}), ("2 misreading makes a quarter of the finding", dict(mis=at(.25))), ("3 half", dict(mis=at(.5))), ("4 three quarters", dict(mis=at(.75))), ("5 all", dict(mis=at(1))),
                    ("6 all, and a third of the anchored close too", dict(mis=at(1), close_an=1 / 3)), ("7 companions on one bearing, no link", dict(close_un=1, close_an=1)),
                    ("8 a true finding, no misreading", dict(link=.30)), ("9 the same, companions half as close", dict(close_un=.5, close_an=.5, link=.30))):
        got, slope = [], []
        for _ in range(worlds):
            S = world(r, **kw)
            got.append(verdict(S, H, curve, W))
            t = S.sum(0)
            slope.append(t[8] / t[9])
        got = np.array(got)
        print(f"  {lab:46s} refuted {np.mean(got == 'refuted'):.1%}, survives {np.mean(got == 'survives'):.1%}, undecided {np.mean(got == 'undecided'):.1%}; slope {np.mean(slope):+.3f}", flush=True)


def report(lab, d, use=None, unit="day", close=CLOSE, curve=None):
    m = ~d["far"] & (d["kind"] == -1)
    if use is not None:
        m &= use
    b, a = d["b"][m], d["a"][m]
    k = d[unit].max() + 1
    S = table(b, d["z"][a], d["z"][b], turn(d["bear"][a] - d["bear"][b]) < close, d["anchor"][m], d[unit][b], k)
    H, W = background(d, unit, close), draws(k, 4000)
    v, q = numbers(S.sum(0), H.sum(0), curve or NONE), numbers(W @ S, W @ H, curve or NONE)
    t = lambda n: f"{v[n]:+.2f} ({np.nanpercentile(q[n], 2.5):+.2f} to {np.nanpercentile(q[n], 97.5):+.2f})"
    p = lambda n: f"{v[n]:.1%} ({np.nanpercentile(q[n], 2.5):.1%} to {np.nanpercentile(q[n], 97.5):.1%})"
    print(f"{lab}\n  pairs {S[:, 0].sum():.0f} anchored, {S[:, 2].sum():.0f} unanchored | close: anchored {p('s_a')}, unanchored {p('s_u')}, far {v['s_w']:.1%}, one whale {v['s_1']:.1%}\n"
          f"  share of the unanchored that may be the whale itself: at least {p('m_lo')}, at most {p('m_hi')} | slopes: anchored {t('b_a')}, unanchored {t('b_u')}, all {t('b_all')}")
    if curve:
        print(f"  slope this makes: E_lo {t('E_lo')}, E_hi {t('E_hi')}")
        diff = q["b_u"] - q["b_a"]
        obs, r, n = v["b_u"] - v["b_a"], np.random.default_rng(2), 0
        g, anchor = d[unit][b], d["anchor"][m]
        order = np.argsort(g, kind="stable")
        for _ in range(4000):
            lab2 = np.empty(len(g), bool)
            lab2[order] = anchor[np.lexsort((r.random(len(g)), g))]
            s = table(b, d["z"][a], d["z"][b], np.zeros(len(g), bool), lab2, g, k).sum(0)
            n += s[6] / s[7] - s[4] / s[5] >= obs - 1e-12
        print(f"  D = unanchored less anchored {obs:+.2f} ({np.nanpercentile(diff, 2.5):+.2f} to {np.nanpercentile(diff, 97.5):+.2f}), labels dealt anew within dates p {(n + 1) / 4001:.4f}")
        print(f"  VERDICT {verdict(S, H, curve, W)}")


def main(what, data):
    data = Path(data)
    d = load(data, ENTRANCE)
    if what == "check":
        print("entrance, three seasons")
        known(d)
    elif what == "gates":
        print("entrance, three seasons")
        gates(d)
    else:
        direct(data)
        report("MAIN entrance, three seasons, dates", d, curve=make_curve(d))
        big = np.bincount(d["day"][d["b"][~d["far"] & (d["kind"] == -1) & d["anchor"]]]).argmax()
        report("without the date with most anchored pairs", d, d["day"][d["b"]] != big, curve=make_curve(d))
        report("whole weeks", d, unit="week")
        report("close is 6 degrees", d, close=6.0)
        report("close is 25 degrees", d, close=25.0)
        report("only where an anchor was possible", d, d["could"])
        last = np.zeros(len(d["b"]), bool)
        m = np.flatnonzero(~d["far"] & (d["kind"] == -1))
        o = m[np.lexsort((d["dt"][m], d["b"][m]))]
        last[o[np.r_[True, np.diff(d["b"][o]) > 0]]] = True
        report("one pair for each whale, the nearest in time", d, last)
        report("anchor track 12 degrees or more from its partner", load(data, ENTRANCE, apart=12.0))
        report("two whales are 0.5 ms apart", load(data, ENTRANCE, gap=0.5))
        report("12 to 48 minutes", load(data, ENTRANCE, near=(0.2, 0.8)))
        report("0.8 to 3 hours", load(data, ENTRANCE, near=(0.8, 3.0)))
        report("test seasons only, 2023 to 2025", load(data, ENTRANCE[1:]))
        report("inside the Gulf, six recorders", load(data, INSIDE[0]))
        report("inside the Gulf, three more", load(data, INSIDE[1]))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
