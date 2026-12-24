"""What stations 14 and 16 showed before the test: every number of the section "Development" in plan.md.

  python3 development.py TABLES counts      how many recordings have shots, a whale, or both
  python3 development.py TABLES pauses      how many planted pauses are found again, with the search of T-2184 and with ours
  python3 development.py TABLES delays      how clearly a delay of 5 ms stands out, by the number of parts of the shot cycle
  python3 development.py TABLES kept        how much of a planted delay is left after the complete search, against the click times as found
  python3 development.py TABLES sizes       how clearly the rule excludes a reaction of each size if nothing happens
  python3 development.py TABLES check       how often the check of the click band fires at made-up shot times (opens 300 recordings, 3 GB)
  python3 development.py TABLES two         how often a second whale clicks, and what is left of a reaction of both
  python3 development.py TABLES drift       how far the moment can move at which a shot reaches the whale and its answer the recorder

TABLES is the folder with the scan of the development stations. No whale is compared with the shots of its own recording.
"""

import collections
import concurrent.futures
import itertools
import re
import sys

import numpy as np

import air_gun_pause as g
import rule

SEED = 24


def counts(rows):
    def days(v):
        return len({r["station"] + r["day"] for r in v})

    shots, whales = [r for r in rows if g.has_shots(r)], [r for r in rows if any(r["pieces"])]
    none = sum(len(r["shots"]) < g.FEW for r in rows)
    print(f"{len(rows)} recordings: {len(shots)} with shots, {none} without, {len(rows) - len(shots) - none} unclear. {len(whales)} with a whale")
    both = [r for r in rows if g.takes_part(r)]
    quiet = [r for r in both if r["leak"] <= g.LEAK]
    enough = [r for r in quiet if g.beats(r)]
    print(
        f"{len(both)} with both, in {len(both) - len(quiet)} the shots are heard in the click band. Enough of both in {len(enough)} of the others, on {days(enough)} station days"
    )
    pace = np.median(np.concatenate([np.diff(tc) for r in enough for tc in g.trains(r)]))
    n = sum(len(tc) for r in enough for tc in g.trains(r)), sum(len(r["shots"]) for r in enough)
    print(f"In these {n[0]} clicks, {pace:.2f} s apart in the middle, and {n[1]} shots, in {len({g.week(r) for r in enough})} calendar weeks")
    for name, test in (("with shots and no whale", g.is_stage), ("without shots, a whale over four minutes", g.is_donor)):
        v = [r for r in rows if test(r)]
        print(f"{len(v)} {name}, on {days(v)} station days")


def pause(r):
    """In each piece the whale falls silent once for 1.5 to 5 s. Is this pause in the chain that is found then?"""
    rng, out = np.random.default_rng([SEED, g.number(r["file"])]), []
    for i, k in enumerate(r["peaks"]):
        if not k:
            continue
        t, q = map(np.array, k)
        at, long = rng.random(), rng.uniform(1.5, 5)
        for name, zero, scale, with_echoes in (
            ("T-2184", 0, 1, False),
            ("T-2184, echoes silent too", 0, 1, True),
            ("ours, echoes silent too", g.ZERO, g.SCALE, True),
        ):
            g.ZERO, g.SCALE, ours = zero, scale, (g.ZERO, g.SCALE)
            found = g.whale(t, q, i)
            if found:
                tc = found[0]
                start = tc[0] + 5 + at * max(tc[-1] - tc[0] - 15, 1)
                before = tc[tc < start][-1]
                own = np.isin(t, tc)
                of = np.searchsorted(tc, t)
                of[~own] = g.echoes(tc, t[~own]) if with_echoes else -1
                again = g.whale(*(v[np.r_[(tc < start) | (tc > start + long), True][of]] for v in (t, q)), i)
                if not np.any(np.abs(g.a.beat(tc)[2] - before) < 0.6):  # it paused there by itself
                    out.append((name, bool(again) and bool(np.any(np.abs(g.a.beat(again[0])[2] - before) < 0.6)), len(g.a.beat(tc)[2])))
            g.ZERO, g.SCALE = ours
    return out


def pauses(rows):
    rows = [r for r in rows if "peaks" in r]
    np.random.default_rng(SEED).shuffle(rows)
    got = collections.defaultdict(list)
    with concurrent.futures.ProcessPoolExecutor(4) as pool:
        for part in pool.map(pause, rows[:200], chunksize=2):
            for name, again, own in part:
                got[name].append((again, own))
    for name, v in got.items():
        print(f"{name}: {np.mean([a for a, _ in v]):.0%} of {len(v)} planted pauses found again, {np.mean([n for _, n in v]):.2f} other pauses in a piece")


def delays(rows):
    rng, got = np.random.default_rng(SEED), collections.defaultdict(list)
    for whale in rule.WHALES + rule.DONORS:
        r = rule.with_shots_of(whale, rng)
        for ms in (0, 5):
            found = g.beats(rule.quick(r, ms / 1000 / rule.KEPT, 0.0, rng) if ms else r)
            if found:
                y, u, _ = found
                most = 2 * 1.4826 * np.median(np.abs(y))
                for parts in (8, 12, 24):
                    g.PARTS, ours = parts, g.PARTS
                    for name, v in (("all intervals", y), ("outliers limited", np.clip(y, -most, most))):
                        d = g.uneven(g.beside(u, np.ptp(u)), v)
                        got[parts, name, ms].append(((d[0] - d[1:].mean()) * len(y), len(y)))
                    g.PARTS = ours
    for parts, name in dict.fromkeys(k[:2] for k in got):
        none, planted = (np.array(got[parts, name, ms]).T for ms in (0, 5))
        error = np.sqrt(np.sum((none[0] - none[0].sum() / none[1].sum() * none[1]) ** 2)) / none[1].sum()
        print(
            f"{parts} parts, {name}: 5 ms stand out by {(planted[0].sum() / planted[1].sum() - none[0].sum() / none[1].sum()) / error:.1f} errors ({len(none[0])} whales)"
        )


def keep(r):
    """What a delay of 8 ms adds to the delay score: in the click times as found, and after a new search."""
    before, out = g.score(r), []
    if not before:
        return None
    for k in range(3):
        rng = np.random.default_rng([g.a.SEED, g.number(r["file"]), SEED, k])  # as in g.plant
        arrive = g.arrivals(np.array(r["shots"]), np.array(r["numbers"]), rng)
        quick = r | {"pieces": [p and {"tc": g.late(np.array(p["tc"]), arrive, 0.008)} for p in r["pieces"]]}
        out.append([s[0] / s[1] - before[0] / before[1] if s else 0.0 for s in (g.score(quick), g.score(g.plant(r, 0.008, 0.0, SEED, k)))])
    return before[1], *np.mean(out, axis=0)


def kept(rows):
    rng = np.random.default_rng(SEED)
    pick = [rule.with_shots_of(rule.WHALES[k], rng) for k in rng.choice(len(rule.WHALES), 800, replace=False)]
    with concurrent.futures.ProcessPoolExecutor(4) as pool:
        got = np.array([v for v in pool.map(keep, pick, chunksize=4) if v])
    found, again = (np.sum(got[:, 0] * got[:, k]) / got[:, 0].sum() for k in (1, 2))
    print(
        f"a delay of 8 ms adds {found:.3f} in the click times as found and {again:.3f} after a new search ({len(got)} whales near ships). As much as {8 * (again / found) ** 0.5:.1f} ms"
    )


def size(job):
    delay, share, seed = job
    g.REACTIONS = ((0.0, 0.0), (delay, 0.0), (0.0, share))
    text = rule.study(("nothing", seed))[2]
    errors = [float(m[1]) for m in (re.search(r"planted adds more.*, ([+-][\d.]+) errors", line) for line in text) if m]
    return min(errors[:2]), min(errors[2:])  # the rule asks for both, over nothing and over deaf whales


def sizes(rows, folder, studies=20):
    jobs = [(d / 1000, 1 / n, k) for d, n in ((4, 50), (5, 40), (6, 33), (8, 25), (10, 20)) for k in range(studies)]
    with concurrent.futures.ProcessPoolExecutor(4, initializer=rule.load, initargs=(folder,)) as pool:
        got = np.array(list(pool.map(size, jobs))).reshape(-1, studies, 2)
    for (d, share, _), v in zip(jobs[::studies], got):
        for name, x in ((f"{d * 1000:.0f} ms", v[:, 0]), (f"a pause after 1 shot in {1 / share:.0f}", v[:, 1])):
            print(f"{name}: excluded by {x.mean():.1f} errors on average, {np.mean(x > g.Z):.0%} of {studies} studies say no")


def alarm(r):
    rng, (_, mid) = np.random.default_rng([SEED, g.number(r["file"])]), g.levels(*g.read(r["file"]))
    out = []
    for _ in range(12):
        shots = np.arange(1.5 + rng.uniform(0, 14), 677, rng.uniform(8, 14))
        out.append(g.leak(*mid, shots + rng.normal(0, 0.1, len(shots)), np.arange(len(shots))))
    return out


def loud(r):
    q = [v for p in r["pieces"] if p for v in p["q"]]
    return float(np.median(q)) if q else 0.0


def check(rows):
    rows, rng = [r for r in rows if len(r["shots"]) < g.FEW], np.random.default_rng(SEED)
    height = np.array([loud(r) for r in rows])
    with concurrent.futures.ProcessPoolExecutor(4) as pool:
        for name, lo, hi in (("no whale", -1, 1), ("clicks under 12 dB", 1, 12), ("12 to 16 dB", 12, 16), ("16 to 22 dB", 16, 22), ("over 22 dB", 22, 99)):
            pick = rng.choice(np.flatnonzero((height >= lo) & (height < hi)), 60, replace=False)
            v = np.array(list(pool.map(alarm, [rows[k] for k in pick])))
            print(f"{name}: over {g.LEAK} dB at {np.mean(v > g.LEAK):.1%} of made-up shot times ({len(pick)} recordings, 12 each)")


def second(r):
    """For each piece with a whale: is there another one, apart from its echoes? How much lower are its clicks?"""
    out = []
    for i, (p, k) in enumerate(zip(r["pieces"], r["peaks"])):
        if p:
            t, q = map(np.array, k)
            rest = np.flatnonzero(~np.isin(t, p["tc"]))
            rest = rest[g.echoes(np.array(p["tc"]), t[rest]) < 0]
            found = g.whale(t[rest], q[rest], i) if len(rest) > 25 else None
            out.append(float(np.median(p["q"]) - np.median(found[1])) if found else np.nan)
    return out


def merged(r, other):
    """Both whales in one recording, with a new search."""
    new = r | {"pieces": [], "peaks": []}
    for i, ks in enumerate(itertools.zip_longest(r["peaks"], other["peaks"])):
        t, q = (np.concatenate([k[n] for k in ks if k] or [[]]) for n in (0, 1))
        t, q = g.highest(t, q)
        found = g.whale(t, q, i) if len(t) else None
        new["pieces"].append(found and {"tc": found[0], "q": found[1]})
        new["peaks"].append((t, q) if len(t) else None)
    return new


def reaction_of_both(job):
    """What a strong reaction adds: of both whales, each at its own moment, and planted as in the test in the chain that is found."""
    r, other = job
    both = merged(r, other)
    before = g.score(both)
    if not before:
        return None
    out = []
    for delay, share, col in ((0.016, 0.0, 0), (0.0, 0.12, 2)):
        real = [g.score(merged(g.plant(r, delay, share, 7, k), g.plant(other, delay, share, 7, k))) for k in range(2)]
        ours = [g.score(g.plant(both, delay, share, 9, k)) for k in range(2)]
        out.append(
            [np.mean([(s[col] / (s[1] if col == 0 else 1) * (before[1] if col == 0 else 1) - before[col]) if s else 0.0 for s in v]) for v in (real, ours)]
        )
    return out


def two(rows):
    rows, rng = [r for r in rows if "peaks" in r], np.random.default_rng(SEED)
    rng.shuffle(rows)
    rows = rows[:500]
    with concurrent.futures.ProcessPoolExecutor(4) as pool:
        lower = list(pool.map(second, rows, chunksize=5))
        all_ = np.concatenate(lower)
        print(
            f"a second whale in {np.mean(~np.isnan(all_)):.0%} of {len(all_)} pieces with one. In the middle its clicks are {np.nanmedian(all_):.0f} dB lower"
        )
        single = [r for r, v in zip(rows, lower) if len(v) >= 4 and np.all(np.isnan(v))]
        jobs = []
        while len(jobs) < 240:
            r, other = (single[k] for k in rng.choice(len(single), 2, replace=False))
            if abs(loud(r) - loud(other)) < 4:
                r = rule.with_shots_of(r, rng, other["day"])
                jobs.append((r, other | {k: r[k] for k in ("shots", "numbers")}))
        got = np.array([v for v in pool.map(reaction_of_both, jobs, chunksize=2) if v])
    for name, v in (("16 ms", got[:, 0]), ("a pause after 1 shot in 8", got[:, 1])):
        draws = [np.divide(*v[rng.integers(0, len(v), len(v))].mean(axis=0)) for _ in range(2000)]
        print(
            f"{name}: two equally loud whales that both react add {np.divide(*v.mean(axis=0)):.2f} times what we plant ({len(v)} pairs, 95%: {np.quantile(draws, 0.025):.2f} to {np.quantile(draws, 0.975):.2f})"
        )


def drift(rows, n=200000):
    """A whale within 6 km of the recorder and 500 m above it swims 0.5 to 2 m/s, a ship moves 2.2 to 2.6 m/s, both straight on for 678 s."""
    rng, t = np.random.default_rng(SEED), np.array([0.0, 678.0])[:, None]
    along = lambda v: v * np.exp(2j * np.pi * rng.random(n))
    for near, far in ((5, 20), (20, 50), (50, 150)):
        whale = along(6000 * np.sqrt(rng.random(n))) + along(rng.uniform(0.5, 2, n)) * t
        ship = along(1000 * np.sqrt(rng.uniform(near**2, far**2, n))) + along(rng.uniform(2.2, 2.6, n)) * t
        later = (np.abs(ship - whale) + np.hypot(np.abs(whale), 500) - np.abs(ship)) / 1480
        moved = np.abs(later[1] - later[0])
        print(
            f"ship {near} to {far} km away: the moment moves by {np.median(moved):.1f} s in the middle, {np.quantile(moved, 0.95):.1f} s in one case of 20, over {g.DRIFT} s in {np.mean(moved > g.DRIFT):.0%} of cases, root mean square {np.sqrt(np.mean(moved**2)):.2f} s"
        )
    print(f"planted: evenly up to {g.DRIFT} s up or down, root mean square {g.DRIFT / np.sqrt(3):.2f} s")


if __name__ == "__main__":
    folder, step = (sys.argv[1:] + ["", ""])[:2]
    if step not in ("counts", "pauses", "delays", "kept", "sizes", "check", "two", "drift"):
        sys.exit(__doc__)
    rows = rule.load(folder, True)
    sizes(rows, folder) if step == "sizes" else globals()[step](rows)
