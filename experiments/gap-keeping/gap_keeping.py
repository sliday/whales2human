#!/usr/bin/env python3
"""Gap keeping: does a clicking sperm whale steer towards a neighbour that is far and away from one that is near?

    python3 -I experiments/gap-keeping/gap_keeping.py design    support and precision; the neighbour's side is randomised, no real score
    python3 -I experiments/gap-keeping/gap_keeping.py score     the frozen test, writes results.json and days.csv
    python3 -I experiments/gap-keeping/gap_keeping.py after     added after the score: one 60 s horizon in both seasons, writes after.json
    python3 -I experiments/gap-keeping/gap_keeping.py corrected [FOLDER]
                                                                added 2026-12-24: the same test on the window tables with the right range (#2272),
                                                                writes corrected.json and corrected-days.csv

Standard library only. Reads four tables that are already in this repository (experiments/adeon). Every rule is in plan.md.
`corrected` takes heading-windows.csv and season-windows.csv from FOLDER, by default experiments/adeon/corrected, and checks their SHA-256.
The pair tables hold bearings only and stay. No rule or constant differs from `score`.
"""
import csv
import hashlib
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ADEON = HERE.parent / "adeon"
TABLES = (("heading", "2019-2020"), ("season", "2017-2018"))
SHA256 = {
    "heading-windows.csv": "e9d147c5c6b8e99d53247976b3c9cad66540e035f504f61ec2f83acab3ee814f",
    "heading-pairs.csv": "3f813fd2ca99ec8a6b8b51ea6d26f0ac3798aaf2a638c1e89e55c101c33c205d",
    "season-windows.csv": "824d28caaad9e8b7915c4d574960b28c49d918c91ab8cb3870b889269deb89e8",
    "season-pairs.csv": "3cd95b5064347bed11f4fcf9c7438d0b5420ecd4bd12ed7f4a194430b5afb1f0",
}
CORRECTED = {                              # window tables of #2272 at cbc4018815c2352561f97c9dd408af8d3bbcb016
    "heading-windows.csv": "e27b557b5d8a9e1a8f9698ca66ad5d2ea6bf81600e83a1adbaffa6476a41426e",
    "season-windows.csv": "3bf9c4681d8b36cad83f408a183c20fc38db1edcb81a79a0c5d183a96817ac44",
}
LOW, HIGH = math.pi / 12, math.pi / 2      # gap between 15 and 90 degrees of bearing
K_STAR = 1000.0 / 5400.0                   # (m/s) per km: a gap error corrected within 1.5 hours
BOOT, ROTATIONS, SEED = 4000, 200, 20261223
ONE, X0, X1, GAP, Y = range(5)             # columns of one event
FULL, BASE, RAW = (ONE, X0, X1, GAP), (ONE, X0, X1), (ONE, GAP)


class Lcg:
    """64-bit linear congruential generator, written out in plan.md so that a second program can repeat every draw."""

    def __init__(self, seed):
        self.state = seed

    def below(self, n):
        self.state = (self.state * 6364136223846793005 + 1442695040888963407) % 2 ** 64
        return (self.state >> 33) % n


def load(folder=None):
    """tracks[table][(recording, whale)][window] = (speed, bearing, range); day[recording]; pairs[table] = [(recording, a, b)]

    With `folder` the two window tables are the corrected ones of #2272 and come from there."""
    tracks, day, pairs = {}, {}, {}
    pins = dict(SHA256, **CORRECTED) if folder else SHA256
    where = lambda name: (folder if folder and name in CORRECTED else ADEON) / name
    for table, _ in TABLES:
        for name in (f"{table}-windows.csv", f"{table}-pairs.csv"):
            if not where(name).is_file():
                sys.exit(f"{where(name)} is not there. The corrected tables are in #2272: see experiments/README.md#gap-keeping")
            if hashlib.sha256(where(name).read_bytes()).hexdigest() != pins[name]:
                sys.exit(f"{name} differs from the version of the plan" if not folder else f"{where(name)} differs from the version of #2272 scored here")
        t = tracks[table] = {}
        with open(where(f"{table}-windows.csv"), newline="") as f:
            for r in csv.DictReader(f):
                t.setdefault((r["recording"], r["whale"]), {})[int(r["window"])] = (float(r["speed"]), float(r["bearing"]), float(r["range"]))
                day[r["recording"]] = r["station_day"]
        with open(ADEON / f"{table}-pairs.csv", newline="") as f:
            pairs[table] = [(r["recording"], r["whale_a"], r["whale_b"]) for r in csv.DictReader(f)]
    return tracks, day, pairs


def wrap(d):
    return d - 2 * math.pi * math.floor((d + math.pi) / (2 * math.pi))


def event(listener, neighbour, w, ahead, low=LOW, high=HIGH, angular=False):
    """One row (1, own approach now, neighbour's movement now, gap, approach in the windows `ahead`) or None."""
    if w not in listener or w not in neighbour or any(w + a not in listener for a in ahead):
        return None
    s, b, r = listener[w]
    sn, bn, rn = neighbour[w]
    d = wrap(bn - b)
    phi = abs(d)
    if not low <= phi <= high:
        return None
    sign = 1.0 if d > 0 else -1.0
    if angular:                                     # everything in bearing: mrad/s and rad
        y = sum(listener[w + a][0] / listener[w + a][2] for a in ahead) / len(ahead) * 1000
        return (1.0, sign * s / r * 1000, sign * sn / rn * 1000, phi, sign * y)
    y = sum(listener[w + a][0] for a in ahead) / len(ahead)
    return (1.0, sign * s, sign * sn, phi * (r + rn) / 2 / 1000, sign * y)


def events(tracks, day, pairs, ahead=(1, 2), **how):
    """Every real event: (id, table, station_day, row). Each listed pair counts in both directions."""
    out = []
    for table, _ in TABLES:
        t = tracks[table]
        for rec, a, b in pairs[table]:
            for i, j in ((a, b), (b, a)):
                listener, neighbour = t.get((rec, i)), t.get((rec, j))
                if listener is None or neighbour is None:
                    continue
                for w in sorted(listener):
                    z = event(listener, neighbour, w, ahead, **how)
                    if z:
                        out.append((f"{rec}|{i}|{j}|{w}", table, day[rec], z))
    return out


def sums(rows):
    s = [[0.0] * 5 for _ in range(5)]
    for z in rows:
        for i in range(5):
            zi = z[i]
            for j in range(i, 5):
                s[i][j] += zi * z[j]
    for i in range(5):
        for j in range(i):
            s[i][j] = s[j][i]
    return s


def add(a, b, sign=1.0):
    return [[a[i][j] + sign * b[i][j] for j in range(5)] for i in range(5)]


def by_day(evs):
    rows = {}
    for _, _, d, z in evs:
        rows.setdefault(d, []).append(z)
    return {d: sums(rows[d]) for d in sorted(rows)}


def total(per_day):
    s = [[0.0] * 5 for _ in range(5)]
    for m in per_day.values():
        s = add(s, m)
    return s


def solve(a, b):
    n = len(b)
    m = [row[:] + [b[i]] for i, row in enumerate(a)]
    for c in range(n):
        p = max(range(c, n), key=lambda i: abs(m[i][c]))
        if abs(m[p][c]) < 1e-12:
            return None
        m[c], m[p] = m[p], m[c]
        for i in range(c + 1, n):
            f = m[i][c] / m[c][c]
            for k in range(c, n + 1):
                m[i][k] -= f * m[c][k]
    x = [0.0] * n
    for i in reversed(range(n)):
        x[i] = (m[i][n] - sum(m[i][k] * x[k] for k in range(i + 1, n))) / m[i][i]
    return x


def fit(s, cols):
    return solve([[s[i][j] for j in cols] for i in cols], [s[i][Y] for i in cols])


def slope(s, cols=FULL):
    beta = fit(s, cols)
    return None if beta is None else beta[cols.index(GAP)]


def sse(s, cols, beta):
    return s[Y][Y] - 2 * sum(b * s[c][Y] for b, c in zip(beta, cols)) + sum(
        bi * bj * s[ci][cj] for bi, ci in zip(beta, cols) for bj, cj in zip(beta, cols))


def bootstrap(per_day, cols=FULL, reps=BOOT, seed=SEED):
    """Percentile interval over resampled station-days. Returns (low, high, usable resamples)."""
    days, rng, got = sorted(per_day), Lcg(seed), []
    for _ in range(reps):
        s = [[0.0] * 5 for _ in range(5)]
        for _ in days:
            s = add(s, per_day[days[rng.below(len(days))]])
        k = slope(s, cols)
        if k is not None:
            got.append(k)
    got.sort()
    n = len(got)
    return got[int(math.floor(0.025 * n))], got[int(math.ceil(0.975 * n)) - 1], n


def randomise(evs, rng):
    """Put the neighbour on a random side, one draw per recording and ordered pair. Breaks any link with the gap, keeps the rest."""
    flip, out = {}, []
    for key, table, d, z in evs:
        who = key.rsplit("|", 1)[0]
        if who not in flip:
            flip[who] = 1.0 if rng.below(2) else -1.0
        f = flip[who]
        out.append((key, table, d, (1.0, f * z[X0], f * z[X1], z[GAP], f * z[Y])))
    return out


def support(evs, label):
    days = sorted({d for _, _, d, _ in evs})
    per = {d: sum(1 for e in evs if e[2] == d) for d in days}
    top = sorted(per.values(), reverse=True)
    print(f"{label}: {len(evs)} events, {len({e[0].rsplit('|', 1)[0] for e in evs})} ordered pairs, "
          f"{len({tuple(e[0].split('|')[:2]) for e in evs})} listener tracks, {len({e[0].split('|')[0] for e in evs})} recordings, "
          f"{len(days)} station-days")
    for table, season in TABLES:
        sub = [e for e in evs if e[1] == table]
        sites = sorted({e[2][:3] for e in sub})
        print(f"  {season}: {len(sub)} events on {len({e[2] for e in sub})} station-days; " + ", ".join(
            f"{x} {sum(1 for e in sub if e[2][:3] == x)} on {len({e[2] for e in sub if e[2][:3] == x})}" for x in sites))
    print(f"  heaviest station-days: {top[:5]}, two heaviest hold {100 * sum(top[:2]) / len(evs):.1f}%, "
          f"days with 20 events or more: {sum(1 for v in top if v >= 20)}")
    return per


def design():
    tracks, day, pairs = load()
    evs = events(tracks, day, pairs)
    support(evs, "primary, 60 s ahead")
    support(events(tracks, day, pairs, ahead=(1,)), "30 s ahead")
    gaps = sorted(z[GAP] for _, _, _, z in evs)
    q = lambda p: gaps[int(p * (len(gaps) - 1))]
    print(f"gap, km: 5% {q(.05):.3f}, 25% {q(.25):.3f}, median {q(.5):.3f}, 75% {q(.75):.3f}, 95% {q(.95):.3f}")
    up = sum(1 for _, _, _, z in evs if z[Y] > 0)
    print(f"outcome classes, whatever the gap: towards the neighbour {up}, away {len(evs) - up}")
    med = q(.5)
    print(f"cue classes: gap above the median {sum(1 for g in gaps if g > med)}, at or below {sum(1 for g in gaps if g <= med)}")
    mean_gap = sum(gaps) / len(gaps)
    rng, runs = Lcg(SEED + 1), 100
    null, width, refuted, found, found_half = [], [], 0, 0, 0
    for _ in range(runs):
        fake = randomise(evs, rng)
        lo, hi, _ = bootstrap(by_day(fake), reps=1000, seed=SEED + 2)
        null.append(slope(total(by_day(fake))))
        width.append((hi - lo) / 2)
        refuted += hi < K_STAR
        for k, share in ((K_STAR, "full"), (K_STAR / 2, "half")):
            planted = [(a, b, c, (z[0], z[1], z[2], z[3], z[4] + k * (z[3] - mean_gap))) for a, b, c, z in fake]
            lo2, hi2, _ = bootstrap(by_day(planted), reps=1000, seed=SEED + 2)
            if share == "full":
                found += lo2 > 0
            else:
                found_half += lo2 > 0
    m = sum(null) / runs
    sd = math.sqrt(sum((x - m) ** 2 for x in null) / (runs - 1))
    width.sort()
    print(f"neighbour on a random side, {runs} runs: slope {m:+.4f}, sd {sd:.4f} (m/s per km); half-width of the 95% interval, median {width[runs // 2]:.4f}, "
          f"largest {width[-1]:.4f}")
    print(f"  no effect: interval ends below {K_STAR:.4f} in {refuted} of {runs}")
    print(f"  planted {K_STAR:.4f} (1.5 h): interval above 0 in {found} of {runs}; planted {K_STAR / 2:.4f} (3 h): {found_half} of {runs}")


def rotations(tracks, day, evs):
    """Decoy neighbours from another recording of the same site and season. One slope per rotation."""
    recs, index = {}, {}
    for table, _ in TABLES:
        for rec in sorted({rec for rec, _ in tracks[table]}):
            g = recs.setdefault((table, day[rec][:3]), [])
            index[rec] = len(g)
            g.append(rec)
    whales = {}
    for table, _ in TABLES:
        for rec, whale in tracks[table]:
            whales.setdefault(rec, []).append(whale)
    slots = sorted({(table, rec, i, int(w)) for key, table, _, _ in evs for rec, i, _, w in [key.split("|")]})
    out, counts = [], []
    for j in range(1, ROTATIONS + 1):
        rows = []
        for table, rec, i, w in slots:
            g = recs[(table, day[rec][:3])]
            if j % len(g) == 0:
                continue
            other = g[(index[rec] + j) % len(g)]
            for whale in sorted(whales[other]):
                z = event(tracks[table][(rec, i)], tracks[table][(other, whale)], w, (1, 2))
                if z:
                    rows.append(z)
        out.append(slope(sums(rows)))
        counts.append(len(rows))
    return out, counts


def describe(evs, cols=FULL):
    per = by_day(evs)
    s = total(per)
    lo, hi, n = bootstrap(per, cols)
    return dict(events=len(evs), station_days=len(per), slope=slope(s, cols), low=lo, high=hi, resamples=n)


def score(folder=None):
    """The frozen test. With `folder` (added 2026-12-24) the same on the corrected window tables, written to other files."""
    tracks, day, pairs = load(folder)
    evs = events(tracks, day, pairs)
    per = by_day(evs)
    s = total(per)
    beta = fit(s, FULL)
    k = beta[3]
    lo, hi, n = bootstrap(per)
    res = dict(inputs=dict(SHA256, **CORRECTED) if folder else SHA256, k_star=K_STAR, events=len(evs), station_days=len(per),
               ordered_pairs=len({e[0].rsplit("|", 1)[0] for e in evs}), listener_tracks=len({tuple(e[0].split("|")[:2]) for e in evs}),
               recordings=len({e[0].split("|")[0] for e in evs}),
               event_ids_sha256=hashlib.sha256("\n".join(sorted(e[0] for e in evs)).encode()).hexdigest(),
               coefficients=dict(intercept=beta[0], own_now=beta[1], neighbour_now=beta[2], gap=k),
               interval=dict(low=lo, high=hi, resamples=n))

    # the structural null
    rot, counts = rotations(tracks, day, evs)
    rot_ok = [x for x in rot if x is not None]
    mean = sum(rot_ok) / len(rot_ok)
    res["rotations"] = dict(n=len(rot_ok), mean=mean, sd=math.sqrt(sum((x - mean) ** 2 for x in rot_ok) / (len(rot_ok) - 1)),
                            at_least_observed=sum(1 for x in rot_ok if x >= k), at_most_observed=sum(1 for x in rot_ok if x <= k),
                            p_above=(1 + sum(1 for x in rot_ok if x >= k)) / (len(rot_ok) + 1),
                            lowest=min(rot_ok), highest=max(rot_ok), decoy_events_mean=sum(counts) / len(counts))

    # each station-day left out, and the forecast of that day from the others
    days, left, e_base, e_full = [], {}, 0.0, 0.0
    counts_day = {d: int(round(per[d][ONE][ONE])) for d in per}
    for d in per:
        rest = add(s, per[d], -1.0)
        left[d] = slope(rest)
        b0, b1 = fit(rest, BASE), fit(rest, FULL)
        base, full = sse(per[d], BASE, b0), sse(per[d], FULL, b1)
        e_base += base
        e_full += full
        own = slope(per[d]) if counts_day[d] >= 20 else None
        days.append(dict(station_day=d, events=counts_day[d], slope_without=left[d], slope_alone=own, squared_error_base=base, squared_error_gap=full))
    heavy = sorted(per, key=lambda d: (-counts_day[d], d))[:2]
    rest = add(add(s, per[heavy[0]], -1.0), per[heavy[1]], -1.0)
    light = {d: m for d, m in per.items() if d not in heavy}
    lo2, hi2, _ = bootstrap(light)
    res["leave_one_out"] = dict(lowest=min(left.values()), highest=max(left.values()), positive=sum(1 for v in left.values() if v > 0), of=len(left),
                                heaviest=heavy, without_two_heaviest=dict(slope=slope(rest), low=lo2, high=hi2, events=len(evs) - sum(counts_day[d] for d in heavy)))
    alone = [x["slope_alone"] for x in days if x["slope_alone"] is not None]
    res["days_alone"] = dict(with_20_events=len(alone), positive=sum(1 for v in alone if v > 0))
    res["forecast"] = dict(squared_error_base=e_base, squared_error_gap=e_full, gain=1 - e_full / e_base)
    res["days"] = days

    # seasons and sites
    res["seasons"] = {season: describe([e for e in evs if e[1] == table]) for table, season in TABLES}
    res["sites"] = {}
    for site in sorted({e[2][:3] for e in evs}):
        sub = [e for e in evs if e[2][:3] == site]
        res["sites"][site] = describe(sub) if len(sub) >= 50 and len({e[2] for e in sub}) >= 3 else dict(events=len(sub), station_days=len({e[2] for e in sub}))

    # two classes, and the ends of the range
    gaps = sorted(z[GAP] for _, _, _, z in evs)
    med = gaps[int(0.5 * (len(gaps) - 1))]
    table = dict(wide_towards=0, wide_away=0, narrow_towards=0, narrow_away=0)
    for _, _, _, z in evs:
        table[("wide" if z[GAP] > med else "narrow") + ("_towards" if z[Y] > 0 else "_away")] += 1
    order = sorted(evs, key=lambda e: (e[3][GAP], e[0]))
    third = len(order) // 3
    mean_y = lambda part: sum(e[3][Y] for e in part) / len(part)
    res["classes"] = dict(median_gap_km=med, **table)
    res["thirds"] = dict(n=third, narrow_mean_approach=mean_y(order[:third]), wide_mean_approach=mean_y(order[-third:]),
                         narrow_gap_below_km=order[third - 1][3][GAP], wide_gap_above_km=order[-third][3][GAP])

    # sensitivities without a vote
    res["sensitivity"] = dict(
        no_baseline=describe(evs, RAW),
        bearing_only=describe(events(tracks, day, pairs, angular=True)),
        ahead_30s=describe(events(tracks, day, pairs, ahead=(1,))),
        ahead_30_to_90s=describe(events(tracks, day, pairs, ahead=(2, 3))),
        opposite_sides=describe(events(tracks, day, pairs, low=HIGH + 1e-12, high=math.pi)),
        before_the_cue=describe(events(tracks, day, pairs, ahead=(-2, -1)), RAW),
        after_same_events_as_before=describe([e for e in events(tracks, day, pairs) if e[0] in {x[0] for x in events(tracks, day, pairs, ahead=(-2, -1, 1, 2))}], RAW))

    confirmed = (lo > 0 and res["rotations"]["p_above"] < 0.025 and res["leave_one_out"]["without_two_heaviest"]["slope"] > 0
                 and all(v["slope"] > 0 for v in res["seasons"].values()) and res["forecast"]["gain"] > 0)
    refuted = hi < K_STAR or (lo > 0 and res["rotations"]["p_above"] >= 0.025)
    res["verdict"] = "CONFIRMED" if confirmed else "REFUTED" if refuted else "INCONCLUSIVE"
    if folder:                                      # 60 s ahead in both seasons, as in `after`
        sixty = [e for e in evs if e[1] == "heading"] + [e for e in events(tracks, day, pairs, ahead=(1,)) if e[1] == "season"]
        res["sixty_seconds_ahead"] = dict(both_seasons_60s=describe(sixty), season_2017_2018_60s=describe([e for e in sixty if e[1] == "season"]),
                                          event_ids_sha256=hashlib.sha256("\n".join(sorted(e[0] for e in sixty)).encode()).hexdigest())

    with open(HERE / ("corrected.json" if folder else "results.json"), "w") as f:
        json.dump(res, f, indent=1, sort_keys=True)
        f.write("\n")
    with open(HERE / ("corrected-days.csv" if folder else "days.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["station_day", "events", "slope_without_this_day", "slope_this_day_alone", "squared_error_base", "squared_error_with_gap"])
        for x in days:
            w.writerow([x["station_day"], x["events"], f"{x['slope_without']:.6f}", "" if x["slope_alone"] is None else f"{x['slope_alone']:.6f}",
                        f"{x['squared_error_base']:.6f}", f"{x['squared_error_gap']:.6f}"])

    print(f"{len(evs)} events, {res['ordered_pairs']} ordered pairs, {res['listener_tracks']} listener tracks, {res['recordings']} recordings, {len(per)} station-days")
    print(f"approach per km of gap, given own and neighbour's movement now: {k:+.4f} m/s per km ({lo:+.4f} to {hi:+.4f}); place keeping within 1.5 h needs {K_STAR:.4f}")
    r = res["rotations"]
    print(f"decoy neighbours from other recordings, {r['n']} rotations: {r['mean']:+.4f}, sd {r['sd']:.4f}, {r['at_least_observed']} as high, p {r['p_above']:.4f}")
    lo_ = res["leave_one_out"]
    print(f"each station-day left out: {lo_['lowest']:+.4f} to {lo_['highest']:+.4f}, {lo_['positive']} of {lo_['of']} above 0; "
          f"without {', '.join(heavy)}: {lo_['without_two_heaviest']['slope']:+.4f} ({lo2:+.4f} to {hi2:+.4f})")
    print(f"station-days with 20 events or more, alone: {res['days_alone']['positive']} of {res['days_alone']['with_20_events']} above 0")
    print(f"forecast of each station-day from the others: squared error {e_base:.3f} without the gap, {e_full:.3f} with it, gain {100 * res['forecast']['gain']:+.3f}%")
    for name, v in list(res["seasons"].items()) + list(res["sites"].items()):
        print(f"{name}: " + (f"{v['slope']:+.4f} ({v['low']:+.4f} to {v['high']:+.4f}), " if "slope" in v else "too few, ") + f"{v['events']} events on {v['station_days']} station-days")
    c = res["classes"]
    print(f"gap above the median ({med:.3f} km): towards {c['wide_towards']}, away {c['wide_away']}; at or below: towards {c['narrow_towards']}, away {c['narrow_away']}")
    t = res["thirds"]
    print(f"mean approach, m/s: narrowest third {t['narrow_mean_approach']:+.4f}, widest third {t['wide_mean_approach']:+.4f} ({third} events each)")
    for name, v in res["sensitivity"].items():
        print(f"{name}: {v['slope']:+.4f} ({v['low']:+.4f} to {v['high']:+.4f}), {v['events']} events on {v['station_days']} station-days")
    for name, v in res.get("sixty_seconds_ahead", {}).items():
        if name != "event_ids_sha256":
            print(f"{name}: {v['slope']:+.4f} ({v['low']:+.4f} to {v['high']:+.4f}), {v['events']} events on {v['station_days']} station-days")
    print("verdict:", res["verdict"])


def after():
    """Not in the plan. A window is 30 s in 2019-2020 and 60 s in 2017-2018, which the plan missed. Here both seasons look 60 s ahead."""
    tracks, day, pairs = load()
    evs = [e for e in events(tracks, day, pairs) if e[1] == "heading"] + [e for e in events(tracks, day, pairs, ahead=(1,)) if e[1] == "season"]
    res = dict(both_seasons_60s=describe(evs), season_2017_2018_60s=describe([e for e in evs if e[1] == "season"]),
               event_ids_sha256=hashlib.sha256("\n".join(sorted(e[0] for e in evs)).encode()).hexdigest())
    res["window_check"] = {}
    for table, season in TABLES:                    # bearing change between two windows against speed / range times 30 s
        n = same = 0
        num = den = 0.0
        for track in tracks[table].values():
            for w in sorted(track):
                if w + 1 in track:
                    change = track[w + 1][1] - track[w][1]
                    expect = (track[w][0] / track[w][2] + track[w + 1][0] / track[w + 1][2]) / 2 * 30
                    n += 1
                    same += (change > 0) == (expect > 0)
                    num += change * expect
                    den += expect * expect
        res["window_check"][season] = dict(window_pairs=n, same_sign=same, ratio=num / den)
    with open(HERE / "after.json", "w") as f:
        json.dump(res, f, indent=1, sort_keys=True)
        f.write("\n")
    for name in ("both_seasons_60s", "season_2017_2018_60s"):
        v = res[name]
        print(f"{name}: {v['slope']:+.4f} ({v['low']:+.4f} to {v['high']:+.4f}), {v['events']} events on {v['station_days']} station-days")
    for season, v in res["window_check"].items():
        print(f"{season}: bearing change and speed agree in sign in {v['same_sign']} of {v['window_pairs']} window pairs, change is {v['ratio']:.3f} times speed / range x 30 s")


if __name__ == "__main__":
    modes = {"design": design, "score": score, "after": after}
    if len(sys.argv) in (2, 3) and sys.argv[1] == "corrected":
        score(Path(sys.argv[2]) if len(sys.argv) == 3 else ADEON / "corrected")
    else:
        modes[sys.argv[1] if len(sys.argv) == 2 and sys.argv[1] in modes else sys.exit(__doc__)]()
