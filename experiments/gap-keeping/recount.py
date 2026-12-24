#!/usr/bin/env python3
"""Independent recount of the gap-keeping test (research/gap-keeping).

    python3 -I recount.py PATH_TO_REPOSITORY [OUTPUT.json] [--corrected FOLDER]

Written from experiments/gap-keeping/plan.md, without importing or copying the primary program.
Differences on purpose: the tables are split by hand (no csv module), every event is a vector of exact
integers (pi to 40 decimals), the equations are solved exactly by Cramer's rule on integer determinants,
and only the final values become floats.
It rebuilds every value of results.json, days.csv and after.json and prints PASS or FAIL. With a second argument it also writes its own values there.

Added 2026-12-24: the same recount of corrected.json and corrected-days.csv, the score on the window tables with the right range (#2272).
Those two tables are read from FOLDER, or from experiments/adeon/corrected when they are there. Without them the line says NOT RUN.
"""
import hashlib
import json
import math
import sys
from fractions import Fraction as F
from pathlib import Path

PI = 31415926535897932384626433832795028841971          # pi * 10**40, truncated
UNIT = 10 ** 40                                         # bearings are kept in 1e-40 rad
SPEED = 10 ** 4                                         # speeds in 1e-4 m/s
GAP_DEN = 2000 * UNIT                                   # gap integer / GAP_DEN = km
KSTAR = F(1000, 5400)
EXPECT = {
    "heading-windows.csv": "e9d147c5c6b8e99d53247976b3c9cad66540e035f504f61ec2f83acab3ee814f",
    "heading-pairs.csv": "3f813fd2ca99ec8a6b8b51ea6d26f0ac3798aaf2a638c1e89e55c101c33c205d",
    "season-windows.csv": "824d28caaad9e8b7915c4d574960b28c49d918c91ab8cb3870b889269deb89e8",
    "season-pairs.csv": "3cd95b5064347bed11f4fcf9c7438d0b5420ecd4bd12ed7f4a194430b5afb1f0",
}
RIGHT_RANGE = {                                         # window tables of #2272 at cbc4018815c2352561f97c9dd408af8d3bbcb016
    "heading-windows.csv": "e27b557b5d8a9e1a8f9698ca66ad5d2ea6bf81600e83a1adbaffa6476a41426e",
    "season-windows.csv": "3bf9c4681d8b36cad83f408a183c20fc38db1edcb81a79a0c5d183a96817ac44",
}
SEASON = {"heading": "2019-2020", "season": "2017-2018"}


def scaled(text, scale):
    v = F(text) * scale
    assert v.denominator == 1, text
    return v.numerator


def read(folder, right_range=None):
    """With `right_range`, a folder, the two window tables come from there and must be those of #2272."""
    whale, day, pairs = {}, {}, {}
    for t in ("heading", "season"):
        for kind in ("windows", "pairs"):
            name = f"{t}-{kind}.csv"
            swap = right_range is not None and kind == "windows"
            raw = ((right_range if swap else folder) / name).read_bytes()
            assert hashlib.sha256(raw).hexdigest() == (RIGHT_RANGE if swap else EXPECT)[name], name
            lines = raw.decode().splitlines()
            head = lines[0].split(",")
            for line in lines[1:]:
                r = dict(zip(head, line.split(",")))
                if kind == "windows":
                    whale.setdefault((t, r["recording"], r["whale"]), {})[int(r["window"])] = (
                        scaled(r["speed"], SPEED), scaled(r["bearing"], UNIT), scaled(r["range"], 1))
                    day[r["recording"]] = r["station_day"]
                else:
                    pairs.setdefault(t, []).append((r["recording"], r["whale_a"], r["whale_b"]))
    return whale, day, pairs


class Rows:
    """Events as integer vectors (1, x0, x1, gap, y). Column c divided by den[c] is the value in real units."""

    def __init__(self, den):
        self.den, self.ids, self.table, self.day, self.z = den, [], [], [], []

    def add(self, key, table, day, z):
        self.ids.append(key)
        self.table.append(table)
        self.day.append(day)
        self.z.append(z)

    def pick(self, keep):
        out = Rows(self.den)
        for i in range(len(self.ids)):
            if keep(i):
                out.add(self.ids[i], self.table[i], self.day[i], self.z[i])
        return out

    def real(self, i, col):
        return F(self.z[i][col]) / self.den[col]


def one_event(lis, nei, w, ahead, lo, hi, lcm=None):
    """lo and hi bound phi as (numerator, denominator), compared in integers. With `lcm`, speeds are divided by their range."""
    if w not in lis or w not in nei:
        return None
    for a in ahead:
        if w + a not in lis:
            return None
    s, b, r = lis[w]
    sn, bn, rn = nei[w]
    d = bn - b
    d -= 2 * PI * ((d + PI) // (2 * PI))
    phi = abs(d)
    if phi * lo[1] < lo[0] or phi * hi[1] > hi[0]:
        return None
    side = 1 if d > 0 else -1
    if lcm is not None:                              # speed / range, as an integer multiple of 1 / lcm
        return (1, side * s * (lcm // r), side * sn * (lcm // rn), phi, side * sum(lis[w + a][0] * (lcm // lis[w + a][2]) for a in ahead))
    return (1, side * s, side * sn, phi * (r + rn), side * sum(lis[w + a][0] for a in ahead))


NEAR, SAME_SIDE = (PI, 12), (PI, 2)


def build(whale, day, pairs, ahead=(1, 2), lo=NEAR, hi=SAME_SIDE, angular=False):
    lcm = None
    den = (1, SPEED, SPEED, GAP_DEN, len(ahead) * SPEED)
    if angular:                                      # mrad/s and rad
        lcm = math.lcm(*{row[2] for track in whale.values() for row in track.values()})
        den = (1, F(SPEED * lcm, 1000), F(SPEED * lcm, 1000), UNIT, F(len(ahead) * SPEED * lcm, 1000))
    rows = Rows(den)
    for t in ("heading", "season"):
        for rec, a, b in pairs[t]:
            for i, j in ((a, b), (b, a)):
                lis, nei = whale.get((t, rec, i)), whale.get((t, rec, j))
                if lis is None or nei is None:
                    continue
                for w in sorted(lis):
                    z = one_event(lis, nei, w, ahead, lo, hi, lcm)
                    if z is not None:
                        rows.add(f"{rec}|{i}|{j}|{w}", t, day[rec], z)
    return rows


def moment(zs):
    m = [[0] * 5 for _ in range(5)]
    for z in zs:
        for i in range(5):
            for j in range(i, 5):
                m[i][j] += z[i] * z[j]
    for i in range(5):
        for j in range(i):
            m[i][j] = m[j][i]
    return m


def moments_by_day(rows):
    group = {}
    for d, z in zip(rows.day, rows.z):
        group.setdefault(d, []).append(z)
    return {d: moment(group[d]) for d in sorted(group)}


def combine(parts, weights=None):
    m = [[0] * 5 for _ in range(5)]
    for n, p in enumerate(parts):
        w = 1 if weights is None else weights[n]
        if w:
            for i in range(5):
                for j in range(5):
                    m[i][j] += w * p[i][j]
    return m


def det(a):
    if len(a) == 1:
        return a[0][0]
    return sum((-1) ** c * a[0][c] * det([row[:c] + row[c + 1:] for row in a[1:]]) for c in range(len(a)) if a[0][c])


def exact_fit(m, cols, den):
    """Coefficients in real units, exact, by Cramer's rule. None when the equations are singular."""
    a = [[m[i][j] for j in cols] for i in cols]
    b = [m[i][4] for i in cols]
    d = det(a)
    if d == 0:
        return None
    beta = []
    for k in range(len(cols)):
        top = det([row[:k] + [b[i]] + row[k + 1:] for i, row in enumerate(a)])
        beta.append(F(top, d) * den[cols[k]] / den[4])
    return beta


def gap_slope(m, cols, den):
    beta = exact_fit(m, cols, den)
    return None if beta is None else beta[cols.index(3)]


def squared_error(m, cols, beta, den):
    """Sum of (y - prediction)^2 in real units from a moment matrix."""
    b = [x * den[4] / den[c] for x, c in zip(beta, cols)]
    e = m[4][4] - 2 * sum(x * m[c][4] for x, c in zip(b, cols)) + sum(x * y * m[c][d] for x, c in zip(b, cols) for y, d in zip(b, cols))
    return F(e) / den[4] ** 2


class Generator:
    def __init__(self):
        self.state = 20261223

    def index(self, n):
        self.state = (self.state * 6364136223846793005 + 1442695040888963407) & (2 ** 64 - 1)
        return (self.state >> 33) % n


def interval(per_day, cols, den):
    names, gen, slopes = sorted(per_day), Generator(), []
    parts = [per_day[d] for d in names]
    for _ in range(4000):
        times = [0] * len(names)
        for _ in names:
            times[gen.index(len(names))] += 1
        k = gap_slope(combine(parts, times), cols, den)
        if k is not None:
            slopes.append(k)
    slopes.sort()
    n = len(slopes)
    return slopes[math.floor(0.025 * n)], slopes[math.ceil(0.975 * n) - 1], n


FULL, BASE, RAW = (0, 1, 2, 3), (0, 1, 2), (0, 3)


def summary(rows, cols=FULL):
    per = moments_by_day(rows)
    lo, hi, n = interval(per, cols, rows.den)
    return dict(events=len(rows.ids), station_days=len(per), slope=float(gap_slope(combine(per.values()), cols, rows.den)),
                low=float(lo), high=float(hi), resamples=n)


def recount(repo, right_range=None):
    whale, day, pairs = read(repo / "experiments" / "adeon", right_range)
    rows = build(whale, day, pairs)
    den = rows.den
    per = moments_by_day(rows)
    allm = combine(per.values())
    beta = exact_fit(allm, FULL, den)
    k = beta[3]
    lo, hi, n = interval(per, FULL, den)
    out = dict(inputs=EXPECT if right_range is None else dict(EXPECT, **RIGHT_RANGE), k_star=float(KSTAR), events=len(rows.ids), station_days=len(per),
               ordered_pairs=len({x.rsplit("|", 1)[0] for x in rows.ids}), listener_tracks=len({tuple(x.split("|")[:2]) for x in rows.ids}),
               recordings=len({x.split("|")[0] for x in rows.ids}),
               event_ids_sha256=hashlib.sha256("\n".join(sorted(rows.ids)).encode()).hexdigest(),
               coefficients=dict(intercept=float(beta[0]), own_now=float(beta[1]), neighbour_now=float(beta[2]), gap=float(k)),
               interval=dict(low=float(lo), high=float(hi), resamples=n))

    # decoy neighbours: rotation of recordings within table and site
    order, place, members = {}, {}, {}
    for (t, rec, w_) in sorted(whale):
        g = order.setdefault((t, day[rec][:3]), [])
        if rec not in place:
            place[rec] = len(g)
            g.append(rec)
        members.setdefault((t, rec), []).append(w_)
    slots = sorted({(t, x.split("|")[0], x.split("|")[1], int(x.split("|")[3])) for x, t in zip(rows.ids, rows.table)})
    decoy, sizes = [], []
    for j in range(1, 201):
        zs = []
        for t, rec, lis, w in slots:
            g = order[(t, day[rec][:3])]
            if j % len(g) == 0:
                continue
            other = g[(place[rec] + j) % len(g)]
            for cand in members[(t, other)]:
                z = one_event(whale[(t, rec, lis)], whale[(t, other, cand)], w, (1, 2), NEAR, SAME_SIDE)
                if z is not None:
                    zs.append(z)
        decoy.append(gap_slope(moment(zs), FULL, den))
        sizes.append(len(zs))
    ok = [x for x in decoy if x is not None]
    mean = sum(ok) / len(ok)
    above = sum(1 for x in ok if x >= k)
    out["rotations"] = dict(n=len(ok), mean=float(mean), sd=math.sqrt(float(sum((x - mean) ** 2 for x in ok) / (len(ok) - 1))),
                            at_least_observed=above, at_most_observed=sum(1 for x in ok if x <= k),
                            p_above=float(F(1 + above, len(ok) + 1)), lowest=float(min(ok)), highest=float(max(ok)),
                            decoy_events_mean=float(F(sum(sizes), len(sizes))))

    # leave one station-day out, and forecast it from the rest
    count = {d: per[d][0][0] for d in per}
    days, without, e0, e1 = [], {}, F(0), F(0)
    for d in per:
        rest = combine([allm, per[d]], [1, -1])
        without[d] = gap_slope(rest, FULL, den)
        base = squared_error(per[d], BASE, exact_fit(rest, BASE, den), den)
        full = squared_error(per[d], FULL, exact_fit(rest, FULL, den), den)
        e0 += base
        e1 += full
        alone = gap_slope(per[d], FULL, den) if count[d] >= 20 else None
        days.append(dict(station_day=d, events=count[d], slope_without=float(without[d]), slope_alone=None if alone is None else float(alone),
                         squared_error_base=float(base), squared_error_gap=float(full)))
    heavy = sorted(per, key=lambda d: (-count[d], d))[:2]
    light = {d: m for d, m in per.items() if d not in heavy}
    l2, h2, _ = interval(light, FULL, den)
    out["leave_one_out"] = dict(lowest=float(min(without.values())), highest=float(max(without.values())),
                                positive=sum(1 for v in without.values() if v > 0), of=len(without), heaviest=heavy,
                                without_two_heaviest=dict(slope=float(gap_slope(combine(light.values()), FULL, den)), low=float(l2), high=float(h2),
                                                          events=len(rows.ids) - sum(count[d] for d in heavy)))
    alone = [x["slope_alone"] for x in days if x["slope_alone"] is not None]
    out["days_alone"] = dict(with_20_events=len(alone), positive=sum(1 for v in alone if v > 0))
    out["forecast"] = dict(squared_error_base=float(e0), squared_error_gap=float(e1), gain=float(1 - e1 / e0))
    out["days"] = days

    out["seasons"] = {SEASON[t]: summary(rows.pick(lambda i, t=t: rows.table[i] == t)) for t in ("heading", "season")}
    out["sites"] = {}
    for site in sorted({d[:3] for d in rows.day}):
        sub = rows.pick(lambda i, site=site: rows.day[i][:3] == site)
        nd = len(set(sub.day))
        out["sites"][site] = summary(sub) if len(sub.ids) >= 50 and nd >= 3 else dict(events=len(sub.ids), station_days=nd)

    idx = sorted(range(len(rows.ids)), key=lambda i: (rows.z[i][3], rows.ids[i]))
    med = rows.z[sorted(range(len(rows.ids)), key=lambda i: rows.z[i][3])[(len(idx) - 1) // 2]][3]
    cls = dict(wide_towards=0, wide_away=0, narrow_towards=0, narrow_away=0)
    for z in rows.z:
        cls[("wide" if z[3] > med else "narrow") + ("_towards" if z[4] > 0 else "_away")] += 1
    third = len(idx) // 3
    avg = lambda part: float(sum(rows.real(i, 4) for i in part) / len(part))
    out["classes"] = dict(median_gap_km=float(F(med, GAP_DEN)), **cls)
    out["thirds"] = dict(n=third, narrow_mean_approach=avg(idx[:third]), wide_mean_approach=avg(idx[-third:]),
                         narrow_gap_below_km=float(rows.real(idx[third - 1], 3)), wide_gap_above_km=float(rows.real(idx[-third], 3)))

    both = set(build(whale, day, pairs, ahead=(-2, -1, 1, 2)).ids)
    out["sensitivity"] = dict(
        no_baseline=summary(rows, RAW),
        bearing_only=summary(build(whale, day, pairs, angular=True)),
        ahead_30s=summary(build(whale, day, pairs, ahead=(1,))),
        ahead_30_to_90s=summary(build(whale, day, pairs, ahead=(2, 3))),
        opposite_sides=summary(build(whale, day, pairs, lo=(PI + 2 * (UNIT // 10 ** 12), 2), hi=(PI, 1))),
        before_the_cue=summary(build(whale, day, pairs, ahead=(-2, -1)), RAW),
        after_same_events_as_before=summary(rows.pick(lambda i: rows.ids[i] in both), RAW))

    r = out["rotations"]
    confirmed = (lo > 0 and r["p_above"] < 0.025 and out["leave_one_out"]["without_two_heaviest"]["slope"] > 0
                 and all(v["slope"] > 0 for v in out["seasons"].values()) and out["forecast"]["gain"] > 0)
    refuted = hi < KSTAR or (lo > 0 and r["p_above"] >= 0.025)
    out["verdict"] = "CONFIRMED" if confirmed else "REFUTED" if refuted else "INCONCLUSIVE"
    if right_range is not None:
        later = after(repo, right_range)
        out["sixty_seconds_ahead"] = {key: later[key] for key in ("both_seasons_60s", "season_2017_2018_60s", "event_ids_sha256")}
    return out


def after(repo, right_range=None):
    """The run added after the score: 60 s ahead in both seasons, and the check that showed the window lengths."""
    whale, day, pairs = read(repo / "experiments" / "adeon", right_range)
    two, one = build(whale, day, pairs), build(whale, day, pairs, ahead=(1,))
    rows = Rows(two.den)                                 # y of the one-window rows is doubled to share the denominator
    for i in range(len(two.ids)):
        if two.table[i] == "heading":
            rows.add(two.ids[i], two.table[i], two.day[i], two.z[i])
    for i in range(len(one.ids)):
        if one.table[i] == "season":
            z = one.z[i]
            rows.add(one.ids[i], one.table[i], one.day[i], (z[0], z[1], z[2], z[3], 2 * z[4]))
    out = dict(both_seasons_60s=summary(rows), season_2017_2018_60s=summary(rows.pick(lambda i: rows.table[i] == "season")),
               event_ids_sha256=hashlib.sha256("\n".join(sorted(rows.ids)).encode()).hexdigest(), window_check={})
    for t in ("heading", "season"):
        n = same = 0
        num = den = F(0)
        for (table, _, _), track in whale.items():
            if table != t:
                continue
            for w in track:
                if w + 1 in track:
                    change = F(track[w + 1][1] - track[w][1], UNIT)
                    expect = (F(track[w][0], track[w][2]) + F(track[w + 1][0], track[w + 1][2])) / (2 * SPEED) * 30
                    n += 1
                    same += (change > 0) == (expect > 0)
                    num += change * expect
                    den += expect * expect
        out["window_check"][SEASON[t]] = dict(window_pairs=n, same_sign=same, ratio=float(num / den))
    return out


def compare(a, b, path, bad, stats):
    if isinstance(a, dict) and isinstance(b, dict):
        for key in sorted(set(a) | set(b)):
            if key not in a or key not in b:
                bad.append(f"{path}/{key}: missing on one side")
            else:
                compare(a[key], b[key], f"{path}/{key}", bad, stats)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            bad.append(f"{path}: {len(a)} items against {len(b)}")
        for i, (x, y) in enumerate(zip(a, b)):
            compare(x, y, f"{path}[{i}]", bad, stats)
    elif isinstance(a, float) or isinstance(b, float):
        stats["floats"] += 1
        if a is None or b is None or isinstance(a, (str, bool)) or isinstance(b, (str, bool)):
            bad.append(f"{path}: {a!r} against {b!r}")
            return
        diff = abs(a - b) / max(1.0, abs(a), abs(b))
        stats["worst"] = max(stats["worst"], diff)
        if diff > 1e-9:
            bad.append(f"{path}: {a!r} against {b!r}")
    else:
        stats["exact"] += 1
        if a != b:
            bad.append(f"{path}: {a!r} against {b!r}")


def check_days(path, days, bad, stats):
    lines = path.read_text().splitlines()
    if len(lines) - 1 != len(days):
        bad.append(f"{path.name}: number of rows")
    for line, d in zip(lines[1:], days):
        want = [d["station_day"], str(d["events"]), f"{d['slope_without']:.6f}", "" if d["slope_alone"] is None else f"{d['slope_alone']:.6f}",
                f"{d['squared_error_base']:.6f}", f"{d['squared_error_gap']:.6f}"]
        got = line.split(",")
        stats["exact"] += 2
        if got[:2] != want[:2] or len(got) != 6:
            bad.append(f"{path.name} {got[0]}: {got} against {want}")
            continue
        for g, w in zip(got[2:], want[2:]):
            stats["floats"] += 1
            if (g == "") != (w == "") or (g and abs(float(g) - float(w)) > 2e-6):
                bad.append(f"{path.name} {got[0]}: {g} against {w}")


def tell(mine):
    print(f"events {mine['events']}, station-days {mine['station_days']}, ordered pairs {mine['ordered_pairs']}, event IDs sha256 {mine['event_ids_sha256'][:16]}")
    print(f"slope {mine['coefficients']['gap']:+.6f} ({mine['interval']['low']:+.6f} to {mine['interval']['high']:+.6f}), K* {mine['k_star']:.6f}, "
          f"decoys {mine['rotations']['mean']:+.6f} sd {mine['rotations']['sd']:.6f} p {mine['rotations']['p_above']:.6f}")
    print(f"left out {mine['leave_one_out']['lowest']:+.6f} to {mine['leave_one_out']['highest']:+.6f}, gain {mine['forecast']['gain']:+.6f}, verdict {mine['verdict']}")


def main():
    args, folder = sys.argv[1:], None
    if "--corrected" in args:
        at = args.index("--corrected")
        if at + 1 >= len(args):
            sys.exit(__doc__)
        folder = Path(args[at + 1])
        del args[at:at + 2]
    if len(args) not in (1, 2):
        sys.exit(__doc__)
    repo = Path(args[0])
    here = repo / "experiments" / "gap-keeping"
    if folder is None and all((repo / "experiments" / "adeon" / "corrected" / name).is_file() for name in RIGHT_RANGE):
        folder = repo / "experiments" / "adeon" / "corrected"

    mine = recount(repo)
    bad, stats = [], dict(floats=0, exact=0, worst=0.0)
    compare(json.loads((here / "results.json").read_text()), mine, "results.json", bad, stats)
    later = after(repo)
    compare(json.loads((here / "after.json").read_text()), later, "after.json", bad, stats)
    mine["after"] = later
    check_days(here / "days.csv", mine["days"], bad, stats)
    tell(mine)
    print(f"after the score, 60 s ahead in both seasons: {later['both_seasons_60s']['slope']:+.6f} ({later['both_seasons_60s']['low']:+.6f} to {later['both_seasons_60s']['high']:+.6f}), "
          f"{later['both_seasons_60s']['events']} events")
    print(f"first score: compared {stats['exact']} exact values and {stats['floats']} numbers, largest relative difference {stats['worst']:.2e}")

    if folder is None:
        print("corrected score: NOT RUN, the window tables of #2272 are not in experiments/adeon/corrected and no --corrected FOLDER was given")
    else:
        right = recount(repo, folder)
        first = dict(stats)
        compare(json.loads((here / "corrected.json").read_text()), right, "corrected.json", bad, stats)
        check_days(here / "corrected-days.csv", right["days"], bad, stats)
        mine["corrected"] = right
        print("corrected score, the range taken once:")
        tell(right)
        sixty = right["sixty_seconds_ahead"]["both_seasons_60s"]
        print(f"60 s ahead in both seasons: {sixty['slope']:+.6f} ({sixty['low']:+.6f} to {sixty['high']:+.6f}), {sixty['events']} events")
        print(f"corrected score: compared {stats['exact'] - first['exact']} exact values and {stats['floats'] - first['floats']} numbers, "
              f"largest relative difference of both {stats['worst']:.2e}")

    if len(args) == 2:
        Path(args[1]).write_text(json.dumps(mine, indent=1, sort_keys=True) + "\n")
    for line in bad[:40]:
        print("  differs:", line)
    done = "first score and corrected score" if folder is not None else "first score only"
    print(f"PASS ({done})" if not bad else f"FAIL ({len(bad)} differences)")
    sys.exit(0 if not bad else 1)


if __name__ == "__main__":
    main()
