"""Usage: python3 -I experiments/hawaii_codas_second.py [TASK DATA_DIR] [--others] [--procs N] [--out DIR] [--s02 FILE]

A second finder for the codas off Hawaii, beside array_codas.py, and the checks of hawaii-codas-second-plan.md.
Without a task: self-tests and every number of the plan and of the card's "Known bias", from the committed tables, no audio.
Tasks, on the five development encounters of hawaii-codas-card.md:
  causes  which rule of the first finder drops which published coda: perfect clicks, needs --s02 only
  table   every row of the second finder, with the columns of hawaii-codas.csv, `group` and `keep`
  plant   hides published Pacific codas (S02) in every full minute and counts what both finders return
  trains  hides ordinary clicking in every full minute and counts the rows made of it, all of them false
  draw    the blind sample: pictures and their key
  score   the plan's reading of the four files that table, plant, trains and draw left in --out, with the verdicts filled in
--others runs the same on the 37 detections of the 24 other encounters. Allowed only after the plan is public. DATA_DIR is filled by hawaii_codas.py --fetch.
Needs numpy, scipy and flac; draw also needs matplotlib.
"""

import argparse
import csv
import multiprocessing
import sys
from collections import Counter, defaultdict
from contextlib import contextmanager
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import hawaii_codas_quality as q  # noqa: E402

hc, ac = q.hc, q.ac
FIRST = {"gap": 0.45, "slow": 0.33, "fast": 0.06, "least": 4}  # array_codas.py: s, s, s, clicks
WIDE = {"gap": 0.80, "slow": 0.50, "fast": 0.04, "least": 3}
SAME = 0.3  # ms: one direction, when two rows are compared
TRAIN = (1.0, 0.2)  # ms around a row's direction, and share of its middle gap, where the next click of a train is looked for
CLANS = {"REG": "Regular", "PALI": "Palindrome", "PO": "Plus-One", "RI": "Rapid Increasing", "SH": "Short", "SI": "Slow Increasing", "FP": "Four-Plus"}
FINDERS = ("first", "second", "kept", "clean")
LONGEST, SLOT = 6.0, 14.0  # s: longest coda that is hidden; time between two of them
SEED = 1539


# ---------------------------------------------------------------- the finder


@contextmanager
def limits(gap, slow, fast):
    old = ac.GAP, ac.SLOW, ac.FAST
    ac.GAP, ac.SLOW, ac.FAST = gap, slow, fast
    try:
        yield
    finally:
        ac.GAP, ac.SLOW, ac.FAST = old


def find(c, gap, slow, fast, least):
    """array_codas.table under these limits: the runs that it calls codas, from `least` clicks."""
    with limits(gap, slow, fast):
        return [r for r in PLAIN(c) if r[5] in ("coda", "three") and r[2] >= least]


PLAIN = ac.table


def middle(r):
    return sorted(r[7])[len(r[7]) // 2]


def second(c):
    """[(row, group)] in time order. A row under the wide limits replaces the first finder's rows that it overlaps in the
    same direction. The first finder's other rows stay. Groups: "same" is a row of the first finder, "longer" replaces one,
    "three" has three clicks, "fast" and "slow" lie outside the first finder's gap limits, "lone" is the rest."""
    first, new, out = find(c, **FIRST), find(c, **WIDE), []
    touch = lambda a, b: a[0] <= b[1] and a[1] >= b[0] and abs(a[3] - b[3]) < SAME  # noqa: E731
    for r in new:
        hit = [f for f in first if touch(r, f)]
        if any(f[2] == r[2] and abs(f[0] - r[0]) < 1e-6 for f in hit):
            group = "same"
        elif hit:
            group = "longer"
        elif r[2] == 3:
            group = "three"
        elif middle(r) < FIRST["fast"]:
            group = "fast"
        else:
            group = "slow" if max(r[7]) > FIRST["gap"] or middle(r) > FIRST["slow"] else "lone"
        out.append((r, group))
    out += [(f, "same") for f in first if not any(touch(f, r) for r in new)]
    return sorted(out, key=lambda x: x[0][:2])


def carries_on(c, r):
    """Does a click from about there come one middle gap before or after the row, as in a click train?"""
    near, g = c[np.abs(c[:, 2] - r[3]) < TRAIN[0], 0], middle(r)
    return any(((near > t - TRAIN[1] * g) & (near < t + TRAIN[1] * g)).any() for t in (r[0] - g, r[1] + g))


def keep(c, r, group):
    """The first finder's rows, and new ones unless four or more clicks are all slow or the train carries on."""
    return group == "same" or not (r[2] > 3 and middle(r) > FIRST["slow"]) and not carries_on(c, r)


def finders(c):
    """What each finder lists. "clean" drops kept new rows with the flags `loose` or `echo`; added after the second sample was judged."""
    rows = second(c)
    kept = [(r, g) for r, g in rows if keep(c, r, g)]
    clean = [r for r, g in kept if g == "same" or r[6] <= hc.STRAY and not hc.echoed(r[7])]
    return {"first": find(c, **FIRST), "second": [r for r, _ in rows], "kept": [r for r, _ in kept], "clean": clean}


def table(data, names, pool):
    """hawaii_codas.build with the second finder in place of the first."""
    group, out = {}, []

    def both(c):
        ac.table = PLAIN
        try:
            old, new = PLAIN(c), second(c)
        finally:
            ac.table = both
        for r, g in new:
            group[f"{r[0]:.4f}", f"{r[1]:.4f}", f"{r[3]:.3f}"] = g, int(keep(c, r, g))
        return sorted([(*r[:5], "coda", *r[6:]) for r, _ in new] + [r for r in old if r[5] != "coda"], key=lambda r: r[:2])

    for name in names:
        ac.table = both
        group.clear()
        try:
            rows, _ = hc.build(data, hc.encounters()[name], pool)
        finally:
            ac.table = PLAIN
        out += [[*r, *group[r[1], r[2], r[4]]] for r in rows]
        print(name, len(rows), "rows", flush=True)
    return out


# ---------------------------------------------------------------- hidden codas and hidden clicking


def published(path):
    """{clan: [(type, repertoire, gaps)]} from pacific_coda_data.csv (S02), codas of 3 to 31 clicks shorter than LONGEST."""
    out = defaultdict(list)
    with open(path, encoding="utf-8-sig", newline="") as f:
        for x in csv.DictReader(f):
            if x["clan_name"] in CLANS and 3 <= int(x["nclicks"]) <= 31:
                g = np.array([float(x[f"ICI{i}"]) for i in range(1, int(x["nclicks"]))])
                if (g > 0).all() and g.sum() < LONGEST:
                    out[x["clan_name"]].append((x["coda_type"], x["grpvar"], g))
    return out


def causes(pub):
    """Shares of each clan's codas, as perfect clicks: listed by the first finder, dropped by which rule, listed by the second."""
    rules = ("gap over 0.45 s", "three clicks", "middle gap over 0.33 s", "middle gap under 0.06 s", "other")
    print(f"{'clan':18}{'codas':>6}  listed | " + ", ".join(rules) + " | second, kept")
    for clan, name in CLANS.items():
        n = Counter()
        for _, _, g in pub[clan]:
            t = 10 + np.r_[0, np.cumsum(g)]
            got, mid = finders(np.array([(x, 20.0, 5.0, 0.0) for x in t])), np.median(g)
            why = 1 if len(g) < 3 else 0 if g.max() > ac.GAP else 2 if mid > ac.SLOW else 3 if mid < ac.FAST else 4
            n["listed" if whole(got["first"], t[0], g, 5.0) else rules[why]] += 1
            for f in ("second", "kept"):
                n[f] += whole(got[f], t[0], g, 5.0)
        k = len(pub[clan])
        print(f"{name:18}{k:6}  {n['listed'] / k:.2f} | " + "  ".join(f"{n[r] / k:.2f}" for r in rules) + f" | {n['second'] / k:.2f}  {n['kept'] / k:.2f}")


def full_minutes(data, e):
    some = [n for part in hc.stretches(data, e["files"]) for n in ac.neighbours(part)]
    return [n for n in some if hc.length(data / "S08C" / f"{n[0]}.flac") > ac.MINUTE - 0.1]


def lay(x, e, donor, gaps, t, level, noise, own_delay):
    """Adds one coda with these gaps, made of a donor's clicks in turn. Returns its delay."""
    at, waves, top, delay = donor
    delay = delay if own_delay is None else own_delay
    at = np.r_[0, np.cumsum(gaps)]
    q.transplant(x, e, (at, [waves[i % len(waves)] for i in range(len(at))], top, delay), t, level, noise)
    return delay


def whole(rows, t, gaps, delay):
    return any(abs(r[0] - t) < 0.02 and abs(r[1] - t - gaps.sum()) < 0.02 and r[2] == len(gaps) + 1 and abs(r[3] - delay) < 0.3 for r in rows)


def hide(job):
    """Four codas in one minute: (encounter, clan, type, loudness, directions in the minute, drawn by type?, all clicks heard?,
    found whole by each finder)."""
    data, e, (stem, *around), stock, pub, k, others = job
    x = ac.audio(data, stem, *around)
    before = ac.clicks(x.copy(), e["wire"])[0]
    many = hc.directions(before[before[:, 3] < ac.HIGH, 2]) if len(before) else 0
    rng = np.random.default_rng([SEED, int(e["encounter"].replace("-", "")), k])
    noise, true = ac.energy(ac.bandpass(x), e["wire"][0])[1], []
    for i in range(4):
        t = ac.MARGIN + 1 + SLOT * i + rng.uniform(0, 7)
        clan = list(CLANS)[rng.integers(len(CLANS))]
        some = pub[clan]
        if k % 2:  # every second minute each type of the clan has the same chance
            types = sorted({r[0] for r in some if r[0] != "#N/A"})
            kind = types[rng.integers(len(types))]
            some = [r for r in some if r[0] == kind]
        kind, _, gaps = some[rng.integers(len(some))]
        level = rng.uniform(*q.LEVELS)
        donor = stock[rng.integers(len(stock))]
        delay = lay(x, e, donor, gaps, t, level, noise, rng.uniform(-0.85, 0.85) * e["full"] if others else None)
        true.append((clan, kind, t, gaps, delay, level))
    c = ac.clicks(x, e["wire"])[0]
    got, out = finders(c), []
    for clan, kind, t, gaps, delay, level in true:
        there = c[np.abs(c[:, 2] - delay) < 0.3, 0]
        heard = len(there) > 0 and all(np.abs(there - u).min() < 0.004 for u in t + np.r_[0, np.cumsum(gaps)])
        out.append((e["encounter"], clan, kind, level, many, k % 2, heard, *(whole(got[f], t, gaps, delay) for f in FINDERS)))
    return out


def click_on(job):
    """One whale's ordinary clicking for 50 s in one minute. Returns its first gap, its loudness, the rows made of it by each
    finder, how many directions click in the minute, and the rows each finder lists there without it."""
    data, e, (stem, *around), stock, _, k, others = job
    x, rng = ac.audio(data, stem, *around), np.random.default_rng([77, k, int(e["encounter"].replace("-", ""))])
    own = ac.clicks(x.copy(), e["wire"])[0]
    noise = ac.energy(ac.bandpass(x), e["wire"][0])[1]
    donor = stock[rng.integers(len(stock))]
    pace = g = rng.uniform(0.4, 1.2)
    t = [ac.MARGIN + 3.0]
    while t[-1] < ac.MARGIN + 53:
        g = np.clip(g * (1 + 0.05 * rng.normal()), 0.35, 1.5)
        t.append(t[-1] + g)
    base = level = rng.uniform(*q.LEVELS)
    _, waves, top, delay = donor
    delay = rng.uniform(-0.85, 0.85) * e["full"] if others else delay
    for i, u in enumerate(t):
        level = np.clip(level + 2 * rng.normal(), base - 6, base + 6)
        q.transplant(x, e, (np.zeros(1), [waves[i % len(waves)]], top, delay), u, level, noise)
    t, made = np.array(t), {}
    for f, rows in finders(ac.clicks(x, e["wire"])[0]).items():
        clicks = [(r, r[0] + np.r_[0, np.cumsum(r[7])]) for r in rows if abs(r[3] - delay) < 0.3]
        made[f] = sum(np.mean([np.abs(t - z).min() < 0.004 for z in at]) > 0.5 for _, at in clicks)
    many = hc.directions(own[own[:, 3] < ac.HIGH, 2]) if len(own) else 0
    return pace, base, made, many, {f: len(v) for f, v in finders(own).items()}


def run(data, names, work, pool, pub, others):
    """One job per full minute. The donors are loud codas of the encounter itself, or for the other detections, where loud
    clicks are rare, of all five development encounters; those come from a random direction."""
    everywhere, enc = [], hc.encounters()
    if others:
        for name in q.DEVELOPMENT:
            everywhere += q.donors(data, enc[name], q.all_runs(data, enc[name], pool))
    out = []
    for name in names:
        e = enc[name]
        stock = everywhere or q.donors(data, e, q.all_runs(data, e, pool))
        jobs = [(data, e, n, stock, pub, k, others) for k, n in enumerate(full_minutes(data, e))]
        out += pool.map(work, jobs, chunksize=1)
        print(name, len(stock), "donors,", len(jobs), "minutes", flush=True)
    return out


def plant(rows, path):
    """Counts of hidden codas by clan, type, draw, loudness and crowding: hidden, all clicks heard, whole by each finder."""
    cells = defaultdict(lambda: [0] * (2 + len(FINDERS)))
    for r in (r for some in rows for r in some):
        _, clan, kind, level, many, by_type, *found = r
        cell = cells[clan, kind, "type" if by_type else "use", min(int(level // 6) * 6, 18), "6+" if many > 5 else "0-5"]
        for i, v in enumerate((1, *found)):
            cell[i] += int(v)
    head = "clan type drawn_by level_db_from directions hidden heard".split() + [*FINDERS]
    write(path, [head, *([*k, *v] for k, v in sorted(cells.items()))])


def trains(rows, path):
    """Rows made of hidden ordinary clicking, by its pace and loudness; and rows in minutes where no direction has five clicks."""
    out = [["what", "from", "to", "hours", *FINDERS]]
    line = lambda what, a, b, some, k, h: out.append([what, a, b, f"{h:.3f}", *(sum(r[k][f] for r in some) for f in FINDERS)])  # noqa: E731
    line("hidden clicking", "", "", rows, 2, len(rows) * 50 / 3600)
    for what, i, edges in (("pace_s", 0, (0.4, 0.6, 0.8, 1.2)), ("level_db", 1, (6, 12, 18, 24))):
        for a, b in zip(edges, edges[1:]):
            some = [r for r in rows if a <= r[i] < b]
            line(what, a, b, some, 2, len(some) * 50 / 3600)
    quiet = [r for r in rows if r[3] == 0]
    line("quiet minutes", "", "", quiet, 4, len(quiet) / 60)
    write(path, out)


# ---------------------------------------------------------------- the blind sample

BAD = {"endfire", "loose", "echo", "double"}  # new rows with one of these flags are not used on the other detections
WANT = (("three", 60), ("longer", 22), ("slow", 30), ("fast", 15))  # new kept rows with likely of 0.5 or more
ASIDE = (("low", 15), ("same", 12), ("hidden", 16), ("empty", 20))


def picture(job):
    data, out, number, item, donor, gaps, level = job
    if item[0] == "hidden":

        def put(x, wire, _, rng, times):
            noise = ac.energy(ac.bandpass(x), wire[0])[1]
            delay = lay(x, hc.encounters()[item[1]], donor, gaps, times[0], level, noise, item[4])
            return [(times[0], times[0] + sum(gaps), len(gaps) + 1, delay, level)]

        ac.plant, q.stock_wave = put, lambda _: 1
    return q.picture((data, out, number, item))


def draw(data, out, rows, names, pub, pool, others):
    """Up to WANT rows of each group, at most ten of one date and group on the other detections, mixed with ASIDE."""
    (out / "pictures").mkdir(parents=True, exist_ok=True)
    rng, items, enc = np.random.default_rng(20261223), [], hc.encounters()
    rows = [dict(zip([*hc.CODA, "group", "keep"], r, strict=True)) for r in rows]
    rows = [r for r in rows if int(r["keep"]) and not (others and set(r["flags"].split()) & BAD)]
    new = lambda r: r["group"] != "same"  # noqa: E731
    pools = {g: [r for r in rows if r["group"] == g and float(r["likely"]) >= 0.5] for g in ("three", "longer", "slow", "fast", "same")}
    pools["low"] = [r for r in rows if new(r) and float(r["likely"]) < 0.5]
    for g, n in (*WANT, *ASIDE[:2]):
        used, days = 0, Counter()
        for k in rng.permutation(len(pools[g])):
            r = pools[g][k]
            if used < n and not (others and days[r["encounter"][:10]] >= 10):
                used, days[r["encounter"][:10]] = used + 1, days[r["encounter"][:10]] + 1
                spot = r["encounter"], float(r["start"]), float(r["end"]), float(r["delay_ms"])
                items.append((("coda", *spot, r["group"], r["flags"], r["likely"]), None, None, None))
    some = [r[2] for clan in ("SH", "SI", "FP") for r in pub[clan] if len(r[2]) < 8]
    kinds = [g for g in some if len(g) > 2 and 0.45 < max(g) < 0.8], [g for g in some if len(g) == 2 and max(g) < 0.8]
    stock = [d for name in q.DEVELOPMENT for d in q.donors(data, enc[name], q.all_runs(data, enc[name], pool))]
    places = [(name, n[0]) for name in names for n in full_minutes(data, enc[name])]
    for what, m in ASIDE[2:]:
        for k in range(m):
            name, stem = places[rng.integers(len(places))]
            gaps = kinds[k % 2][rng.integers(len(kinds[k % 2]))]
            t = q.start_of(enc[name], stem) + rng.uniform(6, 50)
            spot = name, t, t + gaps.sum(), rng.uniform(-0.85, 0.85) * enc[name]["full"]
            items.append(((what, *spot, what, "", ""), stock[rng.integers(len(stock))], gaps, float(rng.uniform(12, 22))))
    items = [items[k] for k in rng.permutation(len(items))]
    write(out / "key.csv", [q.KEY, *pool.map(picture, [(data, out, k + 1, *x) for k, x in enumerate(items)], chunksize=1)])


# ---------------------------------------------------------------- numbers from the committed tables


def write(path, rows):
    with open(path, "w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)


def read(name, folder=HERE):
    with (folder / name).open(newline="") as f:
        return list(csv.DictReader(f))


def wilson(k, n, z=1.959964):
    p, w = k / n, z * z / n
    half = z * np.sqrt(p * (1 - p) / n + w / 4 / n)
    return (p + w / 2 - half) / (1 + w), (p + w / 2 + half) / (1 + w)


def recall(rows):
    """{clan: (hidden, share heard, share whole by each finder)}"""
    out = {}
    for clan in CLANS:
        n = np.sum([[int(r[k]) for k in ("hidden", "heard", *FINDERS)] for r in rows if r["clan"] == clan], axis=0)
        out[clan] = (int(n[0]), *(n[1:] / n[0]))
    return out


def judged(rows, sizes):
    """Real: both judges gave C, B or T. The share of all new rows weights each group by its number of rows."""
    yes = lambda r, k: r[k] in ("C", "B", "T")  # noqa: E731
    a, b = (np.array([yes(r, k) for r in rows]) for k in ("judge_1", "judge_2"))
    chance = a.mean() * b.mean() + (1 - a.mean()) * (1 - b.mean())
    print(f"  {len(rows)} pictures; the judges agree whether it is real in {(a == b).mean():.1%}, kappa {((a == b).mean() - chance) / (1 - chance):.2f}")
    real = {}
    for r in rows:
        low = r["class"] == "coda" and r["kind"] != "same" and float(r["likely"]) < 0.5
        real.setdefault("new, likely below 0.5" if low else r["kind"], []).append(yes(r, "judge_1") and yes(r, "judge_2"))
    for g, v in real.items():
        lo, hi = wilson(sum(v), len(v))
        print(f"  {g:22} {sum(v):3} of {len(v):3} real ({lo:.0%} to {hi:.0%})" + (f", {sizes[g]} rows" if g in sizes else ""))
    rng, total = np.random.default_rng(1), sum(sizes.values())
    share = lambda f: sum(f(np.array(real[g])) * n for g, n in sizes.items() if n) / total  # noqa: E731
    again = [share(lambda v: rng.choice(v, len(v)).mean()) for _ in range(10000)]
    lo, hi = np.percentile(again, (2.5, 97.5))
    some = [yes(r, "judge_1") and yes(r, "judge_2") for r in rows if r["kind"] in sizes and float(r["likely"]) >= 0.5 and not BAD & set(r["flags"].split())]
    print(f"  of the new likely rows, without a flag of BAD: {sum(some)} of {len(some)} real ({' to '.join(f'{v:.0%}' for v in wilson(sum(some), len(some)))})")
    print(f"  all {total} new rows, weighted by group: {share(np.mean):.1%} real ({lo:.0%} to {hi:.0%})")
    return share(np.mean), lo, hi


BAR = {"real": 0.80, "lower": 0.65, "of_heard": 0.65, "gain": 0.10, "trains": 12.0, "quiet": 2.0, "rows": 30, "encounters": 4}
CUT_MOST = ("SH", "SI", "FP")  # the clans that the first finder misses most


def reading(real, lower, upper, rows, encounters, found, false_trains, false_quiet):
    """The plan's words. found: {clan: (hidden, heard, first, second, kept, clean)}, false_*: clean new finder, rows per hour."""
    gain = {c: found[c][5] - found[c][2] for c in CUT_MOST}
    if rows < BAR["rows"] or encounters < BAR["encounters"]:
        return "too few rows"
    if upper < BAR["real"] or min(gain.values()) < BAR["gain"] / 2:
        return "dead end"
    fine = real >= BAR["real"] and lower > BAR["lower"] and min(gain.values()) >= BAR["gain"]
    fine = fine and all(v[5] >= BAR["of_heard"] * v[1] for v in found.values())
    return "publish 2.0" if fine and false_trains <= BAR["trains"] and false_quiet <= BAR["quiet"] else "undecided"


def score(folder):
    enc = hc.encounters()
    rows = [r for r in read("hawaii-codas-second.csv", folder) if r["encounter"] in q.new_detections()]
    if not rows:
        raise SystemExit("no rows of the other encounters: this reading is for them only")
    rows = [r for r in rows if r["keep"] == "1" and r["group"] in SIZES and float(r["likely"]) >= 0.5 and not BAD & set(r["flags"].split())]
    sizes = Counter(r["group"] for r in rows)
    places = {enc[r["encounter"]]["field_encounter"] for r in rows}
    seen = read("hawaii-codas-second-judged.csv", folder)
    both = lambda what: sum(r["judge_1"] in ("C", "B", "T") and r["judge_2"] in ("C", "B", "T") for r in seen if r["class"] == what)  # noqa: E731
    if both("empty") > 2 or both("hidden") < 12 or set(sizes) - {r["kind"] for r in seen}:
        return print("READING: void sample")
    real = judged(seen, sizes)
    loud = [r for r in read("hawaii-codas-second-planted.csv", folder) if r["drawn_by"] == "use" and int(r["level_db_from"]) >= 12]
    found, wrong = recall(loud), {r["what"]: int(r["clean"]) / float(r["hours"]) for r in read("hawaii-codas-second-trains.csv", folder) if float(r["hours"])}
    for clan, (n, *shares) in found.items():
        print(f"  {CLANS[clan]:18}{n:5}  " + "  ".join(f"{v:.2f}" for v in shares))
    print("READING:", reading(*real, len(rows), len(places), found, wrong["hidden clicking"], wrong["quiet minutes"]))

def self_test():
    click = lambda times, delay=5.0: np.array([(t, 20.0, delay, 0.0) for t in times])  # noqa: E731
    at = lambda *gaps: 10 + np.r_[0, np.cumsum(gaps)]  # noqa: E731
    got = lambda c: [(r[2], g, keep(c, r, g)) for r, g in second(c)]  # noqa: E731
    assert got(click(at(0.2, 0.2, 0.2))) == [(4, "same", True)]
    assert got(click(at(0.2, 0.3))) == [(3, "three", True)]
    assert got(click(at(0.2, 0.2, 0.7))) == [(4, "slow", True)]
    assert got(click(at(0.15, 0.15, 0.15, 0.6))) == [(5, "longer", True)]
    assert got(click(at(0.05, 0.05, 0.05))) == [(4, "fast", True)]
    assert got(click(at(0.47, 0.47, 0.47))) == [(4, "slow", False)]
    train = np.concatenate([click(at(0.4, 0.4)), click([11.2], 5.5)])  # the next click of the train, measured 0.5 ms off
    assert got(train) == [(3, "three", False)]
    assert (ac.GAP, ac.SLOW, ac.FAST) == (0.45, 0.33, 0.06) and ac.table is PLAIN
    good = {c: (250, 0.6, 0.2, 0.5, 0.5, 0.45) for c in CLANS}
    assert reading(0.85, 0.7, 0.92, 60, 5, good, 9.5, 1.0) == "publish 2.0"
    assert reading(0.85, 0.64, 0.95, 60, 5, good, 9.5, 1.0) == reading(0.85, 0.7, 0.92, 60, 5, good, 13, 1.0) == "undecided"
    assert reading(0.6, 0.45, 0.75, 60, 5, good, 9.5, 1.0) == reading(0.85, 0.7, 0.92, 60, 5, good | {"FP": (250, 0.6, 0.2, 0.5, 0.5, 0.24)}, 9.5, 1.0) == "dead end"
    assert reading(0.85, 0.7, 0.92, 29, 5, good, 9.5, 1.0) == "too few rows"
    print("self-tests passed")


def show():
    self_test()
    rows = [r for r in read("hawaii-codas-second-planted.csv") if r["drawn_by"] == "use"]
    for name, some in (("12 dB or more", [r for r in rows if int(r["level_db_from"]) >= 12]), ("all, 6 to 24 dB", rows),
                       ("12 dB or more, six or more directions", [r for r in rows if int(r["level_db_from"]) >= 12 and r["directions"] == "6+"])):  # fmt: skip
        print(f"== Hidden codas, {name}: number, all clicks heard, found whole by the first finder, the second, its kept rows, those without a flag")
        for clan, (n, *shares) in recall(some).items():
            print(f"  {CLANS[clan]:18}{n:5}  " + "  ".join(f"{v:.2f}" for v in shares))
    print("== False rows per hour: hidden ordinary clicking, and quiet minutes")
    for r in read("hawaii-codas-second-trains.csv"):
        print(f"  {r['what']:16}{r['from']:>4} {r['to']:>4}{float(r['hours']):6.1f} h  " + "  ".join(f"{f} {int(r[f]) / float(r['hours']):.1f}" for f in FINDERS))
    print("== Blind sample of new rows, development encounters")
    judged(read("hawaii-codas-second-judged.csv"), SIZES)


SIZES = {"three": 656, "longer": 52, "slow": 89, "fast": 28}  # kept rows with likely of 0.5 or more on development


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("task", nargs="?", choices=("causes", "table", "plant", "trains", "draw", "score"))
    ap.add_argument("data", nargs="?", type=Path)
    ap.add_argument("--others", action="store_true")
    ap.add_argument("--procs", type=int, default=1)
    ap.add_argument("--out", type=Path, default=Path("."))
    ap.add_argument("--s02", type=Path)
    args = ap.parse_args()
    if not args.task:
        return show()
    if args.task == "causes" and args.s02:
        return causes(published(args.s02))
    if args.task == "score":
        return score(args.out)
    if not args.data:
        ap.error("a task needs DATA_DIR")
    names = sorted(q.new_detections()) if args.others else list(q.DEVELOPMENT)
    pub = published(args.s02) if args.task in ("plant", "draw") else None
    with multiprocessing.get_context("fork").Pool(args.procs) as pool:
        if args.task == "plant":
            plant(run(args.data, names, hide, pool, pub, args.others), args.out / "hawaii-codas-second-planted.csv")
        elif args.task == "trains":
            trains(run(args.data, names, click_on, pool, None, args.others), args.out / "hawaii-codas-second-trains.csv")
        else:
            rows = table(args.data, names, pool)
            write(args.out / "hawaii-codas-second.csv", [[*hc.CODA, "group", "keep"], *rows])
            if args.task == "draw":
                draw(args.data, args.out, rows, names, pub, pool, args.others)


if __name__ == "__main__":
    main()
