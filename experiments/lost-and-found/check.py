"""Reviewer's own count and attacks for T-2418, written from the text of plan.md. No code from lost.py, after.py or recount.py.

  python3 -I check.py swss.csv GPS.csv ARGOS.csv

Standard library only, about a minute. Everything after part 2 was chosen after the score and is a check, not a result.
"""
import csv, random, sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from itertools import combinations
from math import asin, cos, radians, sin, sqrt

HOUR, DAY = 3600.0, 86400.0
ZERO = datetime(2000, 1, 1)
SHIFTS = [12 * i for i in range(-6, 7)]
DRAWS = 1999


def dist(p, q):
    a, b, c, d = map(radians, (p[1], p[2], q[1], q[2]))
    return 12742 * asin(sqrt(sin((c - a) / 2) ** 2 + cos(a) * cos(c) * sin((d - b) / 2) ** 2))


def read(swss, gps, argos):
    w = defaultdict(set)
    with open(swss) as f:
        for r in csv.DictReader(f):
            t = (datetime.fromisoformat(r["time"]) - ZERO).total_seconds()
            w[r["whale"]].add((t, float(r["lat"]), float(r["lon"])))
    for name in (gps, argos):
        with open(name) as f:
            for r in csv.DictReader(f):
                if r["visible"] != "true" or r["manually-marked-outlier"] == "true" or not r["location-lat"]:
                    continue
                if name == argos and r["argos:lc"] not in {"0", "1", "2", "3"}:
                    continue
                t = (datetime.fromisoformat(r["timestamp"][:19]) - ZERO).total_seconds()
                w[r["individual-local-identifier"] + "/" + r["timestamp"][:4]].add(
                    (t, float(r["location-lat"]), float(r["location-long"])))
    seasons = defaultdict(dict)
    for k, v in w.items():
        v = sorted(v)
        seasons[(ZERO + timedelta(seconds=v[0][0])).year][k] = v
    return seasons


def joint_days(A, B, shift=0, limit=2.5, by_b=False):
    """Two-pointer walk. B is moved later by `shift` days. The day is that of A, or of B when by_b."""
    s, lim, best, lo = shift * DAY, limit * HOUR, {}, 0
    for p in A:
        while lo < len(B) and B[lo][0] + s < p[0] - lim:
            lo += 1
        i = lo
        while i < len(B) and B[i][0] + s <= p[0] + lim:
            when = B[i][0] + s if by_b else p[0]
            key, gap = int(when // DAY), abs(B[i][0] + s - p[0])
            if key not in best or gap < best[key][0]:
                best[key] = (gap, when / DAY, dist(p, B[i]))
            i += 1
    return [best[k][1:] for k in sorted(best)]


def follow(obs, need=2, span=0, near=16, far=40, watch=60, pause=30):
    """Losses, meetings, watched days, list of (loss day, meeting day)."""
    phase, run, since, before = "apart", [], 0, None
    losses = watched = 0
    met = []
    for t, d in obs:
        if before is not None and t - before > pause:
            phase, run = "apart", []
        before = t
        if phase == "lost" and t - since > watch:
            phase, run = "apart", []
        if phase == "lost":
            watched += 1
            if d <= near:
                met.append((since, t))
        if d <= near:
            phase, run = "together", []
        elif phase == "together":
            if d > far:
                run.append(t)
                if len(run) >= need and t - run[0] >= span:
                    phase, since, losses = "lost", t, losses + 1
            else:
                run = []
    return losses, len(met), watched, met


def loss_days(obs, need=2, span=0):
    """Days of the losses alone, by running the rules on longer and longer pieces."""
    out, n = [], 0
    for i in range(1, len(obs) + 1):
        m = follow(obs[:i], need, span)[0]
        if m > n:
            out.append(obs[i - 1][0])
            n = m
    return out


def table(seasons, limit=2.5, by_b=False, **kw):
    return {(y, a, b): {s: follow(joint_days(ws[a], ws[b], s, limit, by_b), **kw) for s in SHIFTS}
            for y, ws in seasons.items() for a, b in combinations(sorted(ws), 2)}


def add(rows):
    n = [0, 0, 0]
    for r in rows:
        for i in range(3):
            n[i] += r[i]
    return n


def draw(tab, rng):
    clock = {}
    n = [0, 0, 0]
    for (y, a, b), r in tab.items():
        for k in ((y, a), (y, b)):
            if k not in clock:
                clock[k] = 12 * rng.randrange(7)
        s = clock[y, b] - clock[y, a]
        if s:
            for i in range(3):
                n[i] += r[s][i]
    return n


def chance(tab, seed):
    """Pooled as planned: observed, expected, range, p."""
    rng = random.Random(seed)
    true = add(r[0] for r in tab.values())
    ds = [draw(tab, rng) for _ in range(DRAWS)]
    rate = true[1] / true[2] if true[2] else 0
    rs = sorted(d[1] / d[2] if d[2] else 0 for d in ds)
    mean = sum(d[1] for d in ds) / max(1, sum(d[2] for d in ds))
    cut = DRAWS // 40
    return true, mean * true[2], rs[cut] * true[2], rs[-1 - cut] * true[2], (1 + sum(r >= rate for r in rs)) / (1 + DRAWS), rs


def by_season(tab, seed, empty="mean"):
    """Season by season. `empty`: what a draw without any watched day counts as: the season mean, or nothing."""
    rng = random.Random(seed)
    parts = defaultdict(dict)
    for k, r in tab.items():
        parts[k[0]][k] = r
    met, exp, sims = 0, 0.0, [0.0] * DRAWS
    for y, g in sorted(parts.items()):
        _, m, w = add(r[0] for r in g.values())
        if not w:
            continue
        ds = [draw(g, rng) for _ in range(DRAWS)]
        mean = sum(d[1] for d in ds) / max(1, sum(d[2] for d in ds))
        met, exp = met + m, exp + mean * w
        for i, d in enumerate(ds):
            sims[i] += w * (d[1] / d[2] if d[2] else (mean if empty == "mean" else 0))
    q = sorted(sims)
    return met, exp, q[DRAWS // 40], q[-1 - DRAWS // 40], (1 + sum(s >= met for s in sims)) / (1 + DRAWS)


def show(name, x):
    true, e, lo, hi, p = x[:5]
    print(f"   {name:50s} losses {true[0]:3d}  watched {true[2]:4d}  meetings {true[1]:3d}  by accident {e:5.1f} ({lo:.1f} to {hi:.1f})"
          f"  ratio {true[1]/e if e else float('inf'):.2f}  p {p:.3f}")


def main():
    data = read(*sys.argv[1:4])
    main_t, long_t = table(data), table(data, need=4, span=14)

    print("1. The planned counts and the planned comparison (own code, own draws)")
    planned, lasting = chance(main_t, 11), chance(long_t, 12)
    show("all losses", planned)
    show("lasting losses", lasting)
    print("   season by season (post hoc): all  meetings %d, by accident %.1f (%.1f to %.1f), p %.3f" % by_season(main_t, 13))
    print("   season by season (post hoc): lasting  meetings %d, by accident %.1f (%.1f to %.1f), p %.3f" % by_season(long_t, 14))

    print("\n2. Something the plan leaves open: whose calendar day makes the joint day (it matters only near midnight)")
    show("day of the second whale instead of the first", chance(table(data, by_b=True), 15))

    print("\n3. How much of the archive the chance is made of")
    for y in sorted(data):
        g = {k: r for k, r in main_t.items() if k[0] == y}
        t = add(r[0] for r in g.values())
        if not t[0]:
            continue
        m = add(r[s] for r in g.values() for s in SHIFTS if s)
        rng = random.Random(16)
        ds = [draw(g, rng) for _ in range(DRAWS)]
        print(f"   {y}: true clock losses {t[0]}, watched {t[2]}, meetings {t[1]}; moved clocks, mean of a draw: losses {sum(d[0] for d in ds)/DRAWS:.1f}, "
              f"watched {sum(d[2] for d in ds)/DRAWS:.1f}, meetings {sum(d[1] for d in ds)/DRAWS:.2f}; draws with no watched day {sum(not d[2] for d in ds)/DRAWS:.0%}; "
              f"pairs that ever give a moved meeting {sum(any(r[s][1] for s in SHIFTS if s) for r in g.values())}")
        if not m[1]:
            print(f"      no moved meeting at all in {m[2]} watched days: the rate by accident is unknown here, up to about {300/m[2]:.1f} per 100 days (rule of three), {3/m[2]*t[2]:.1f} meetings")

    print("\n4. Do the 38 meetings happen one by one? Meetings of one season on days at most 2 apart that share a whale are one reunion")
    events = []
    for (y, a, b), r in main_t.items():
        for lost, met in r[0][3]:
            events.append((y, met, a, b))
    parent = list(range(len(events)))

    def root(i):
        while parent[i] != i:
            i = parent[i]
        return i
    for i, j in combinations(range(len(events)), 2):
        e, f = events[i], events[j]
        if e[0] == f[0] and abs(e[1] - f[1]) <= 2 and {e[2], e[3]} & {f[2], f[3]}:
            parent[root(i)] = root(j)
    groups = Counter(root(i) for i in range(len(events)))
    print(f"   {len(events)} pair meetings are {len(groups)} separate reunions; by season",
          dict(sorted(Counter(events[g][0] for g in groups).items())), "; sizes", sorted(groups.values(), reverse=True))

    print("\n5. Is the test able to say yes? Meetings of each draw multiplied, BOTH planned lines required (main p .025, lasting p .05)")
    rng, both = random.Random(17), []
    for _ in range(DRAWS):
        state = rng.getstate()
        a = draw(main_t, rng)
        rng.setstate(state)                      # the same clocks for the harder rule
        c = draw(long_t, rng)
        both.append((a[1] / a[2] if a[2] else 0, c[1] / c[2] if c[2] else 0))
    line1, line2 = sorted(x for x, _ in both)[-1 - DRAWS // 40], sorted(x for _, x in both)[-1 - DRAWS // 20]
    for f in (1, 2, 3):
        print(f"   times {f}: main line alone {sum(f*x > line1 for x, _ in both)/DRAWS:.0%}, lasting line alone {sum(f*x > line2 for _, x in both)/DRAWS:.0%},"
              f" both, as the decision asks {sum(f*x > line1 and f*z > line2 for x, z in both)/DRAWS:.0%}")
    e_mean = sum(x for x, _ in both) / DRAWS
    print(f"   and able to say no? share of draws, all by accident, with a ratio of 1.25 or less: {sum(x <= 1.25*planned[1]/planned[0][2] for x, _ in both)/DRAWS:.0%}")

    print("\n6. Positions that need an impossible speed (over 10 km/h to and from both neighbours at least 1 h away), archive of 2002 to 2005")
    clean, bad, total = {}, 0, 0
    for y, ws in data.items():
        clean[y] = {}
        for k, v in ws.items():
            if y > 2005:
                clean[y][k] = v
                continue
            keep = []
            for i, p in enumerate(v):
                total += 1
                sp = []
                for j in (i - 1, i + 1):
                    if 0 <= j < len(v):
                        h = max(1.0, abs(v[j][0] - p[0]) / HOUR)
                        sp.append(dist(p, v[j]) / h)
                if len(sp) == 2 and min(sp) > 10:
                    bad += 1
                else:
                    keep.append(p)
            clean[y][k] = keep
    print(f"   {bad} of {total} positions dropped")
    show("without them, all losses", chance(table(clean), 18))
    show("without them, lasting losses", chance(table(clean, need=4, span=14), 19))

    fast = pairs_n = 0
    for y, ws in data.items():
        for v in ws.values() if y <= 2005 else ():
            for p, q in zip(v, v[1:]):
                h, d = (q[0] - p[0]) / HOUR, dist(p, q)
                pairs_n += 1
                fast += d - 23 > (6 if h < 12 else 3.5) * h      # 23 km: two buffers of 11.5 km, as in the SWSS report
    print(f"   steps between positions that break the speed limit printed in the SWSS Synthesis Report (6 or 3.5 km/h after 11.5 km of slack for each position): {fast} of {pairs_n}")

    print("\n7. Other clock steps, seven clocks each, all losses. Most tags report every 4th day, so 16, 20 and 24 fit them as 12 does")
    for step in (8, 10, 14, 16, 20, 24):
        global SHIFTS
        keep_s = SHIFTS
        SHIFTS = [step * i for i in range(-6, 7)]
        t = table(data)
        SHIFTS = keep_s
        t = {k: {s: r[step * (s // 12)] for s in keep_s} for k, r in t.items()}
        show(f"step {step} days", chance(t, 20 + step))
        print("      season by season: meetings %d, by accident %.1f (%.1f to %.1f), p %.3f" % by_season(t, 40 + step))

    print("\n8. The same pairs in the same weeks: after each true loss, how often is the other whale's track within 16 km when moved by 12 to 72 days?")
    for name, tab in (("all losses", main_t), ("lasting losses", long_t)):
        got = exp = 0
        for y in sorted(data):
            losses, m_true, w_true, hit, seen = 0, 0, 0, 0, 0
            for k, r in tab.items():
                if k[0] != y or not r[0][0]:
                    continue
                m_true, w_true = m_true + r[0][1], w_true + r[0][2]
                A, B = data[y][k[1]], data[y][k[2]]
                kw = dict(need=4, span=14) if tab is long_t else {}
                starts = loss_days(joint_days(A, B), **kw)
                losses += len(starts)
                for s in SHIFTS:
                    if not s:
                        continue
                    obs = joint_days(A, B, s)
                    for t0 in starts:
                        away = False
                        for t, d in obs:
                            if t0 < t <= t0 + 60:
                                if away:
                                    seen += 1
                                    if d <= 16:
                                        hit += 1
                                        break
                                away = away or d > 40
            if losses:
                got, exp = got + m_true, exp + hit / max(1, seen) * w_true
                print(f"   {name}, {y}: true {m_true} in {w_true} days, moved {hit} in {seen} days = {hit/max(1,seen)*w_true:.1f} expected")
        print(f"   {name}, sum: {got} against {exp:.1f} expected (no p value: the moved copies are not independent)")

    print("\n9. The most frequent pair: days from the loss to each meeting, and the largest distance in between")
    k = max(main_t, key=lambda q: main_t[q][0][1])
    obs = joint_days(data[k[0]][k[1]], data[k[0]][k[2]])
    for lost, met in main_t[k][0][3]:
        print(f"   {k[1]} {k[2]}  {met-lost:.0f} days, up to {max(d for t, d in obs if lost <= t < met):.0f} km")


main()
