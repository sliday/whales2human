"""Second analyst's recount of the Gulf codas, from the written plan and the tables only.

    python3 -I experiments/gulf_codas_recount.py [folder of the tables]

Choices made where gulf-codas-plan.md leaves room
 1. KIND. The table's column `kind` decides what is a run or a coda. It does not follow the plan's
    words (median of ALL gaps <= 75 ms) but the median of the FIRST SIX gaps. The plan's literal
    rule is run as a variant ("literal kinds": 6+ clicks and median <= 75 ms is a run, otherwise up
    to 10 clicks is a coda, otherwise unscored).
 2. ECHO. Click times are start + running sum of gaps. A call is dropped if any call of the same
    hour that started before it, by at most 8 s, shares with it one offset at which at least 3 clicks
    and at least 75% of the shorter call agree. "Within 1.5 ms" means +-1.5 ms around an offset
    set by one pair of clicks. Every row can be the original: any kind, any lead, itself dropped or not.
    The plan's words also allow a freely chosen offset (differences fit a 3 ms window). I ran that
    first, on all tables. Only the pair-set offset gives the plan's own 7 July numbers (9 joins,
    17 waits, 0.42 of 31, 22 runs, 5 of 5 against 3.00), so it became the main reading after I had
    seen both. The free offset, offsets above zero only (the later-starting call can also match
    with clicks shifted earlier), and originals only among codas and runs are printed as variants.
    How often the rule fires by chance is shown with originals 10-18 s and 30-38 s earlier.
 3. CLEAR is lead >= 2. TWO CALLERS differ by >= 0.20 ms (after rounding to 0.01 ms). Pairs are
    made only inside one file. Lags are start to start: 0.15 <= lag < 1, 1 <= lag < 3, and so on.
 4. INTERVALS leave out blocks (jackknife). 12 fixed blocks of 5 min per file, 480 in all; a pair
    belongs to the block of its earlier call. C is on the log scale, the share of test 2 is linear.
    Normal quantiles: 2.2414 for 97.5%, 1.96 for 95%. For dates the t quantile is shown as well.
 5. MOVED CALLERS. In each file calls are grouped by spacing in 0.2 ms bins (two callers are thus
    never in one bin); each bin moves by 10-30 s, uniform, random sign, wrapping round the hour.
 6. TEST 3. Runs are rows of kind "run" that pass opening() of closing.py. The date is the UTC date
    of the file's start. Right means at most two clicks after the crossing. The gain pools all matched
    forecasts; the equal weight per date of closing.py is printed beside it. Dates left out are those
    with a matched forecast.
 7. FIRST LOOK. "Share judged yes" is the mean over both judges' answers; "both said yes" beside it.
 8. CONFIRMED CALLS. The echo rule is applied to the whole table first, then rows are restricted to
    those that both judges accepted. Codas per hour are given with and without the echo rule.
"""
import csv
import sys
from collections import Counter, defaultdict
from itertools import accumulate
from math import exp, log, sqrt
from pathlib import Path
from statistics import mean, median

import numpy as np

Z975, Z95 = 2.241403, 1.959964
T95 = {n: t for n, t in zip(range(1, 41), (
    12.706, 4.303, 3.182, 2.776, 2.571, 2.447, 2.365, 2.306, 2.262, 2.228, 2.201, 2.179, 2.160, 2.145,
    2.131, 2.120, 2.110, 2.101, 2.093, 2.086, 2.080, 2.074, 2.069, 2.064, 2.060, 2.056, 2.052, 2.048,
    2.045, 2.042, 2.040, 2.037, 2.035, 2.032, 2.030, 2.028, 2.026, 2.024, 2.023, 2.021))}
JOIN, WAIT = (.15, 1), (1, 3)


def table(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def read_calls(path, encounters=None):
    calls = []
    for row in table(path):
        gaps = [float(g) for g in row["gaps_ms"].split()]
        start = float(row["start"])
        assert len(gaps) == int(row["clicks"]) - 1
        calls.append({
            "hour": row["hour"], "start": start, "n": len(gaps) + 1, "kind": row["kind"], "gaps": gaps,
            "times": np.array([start + t / 1000 for t in accumulate(gaps, initial=0)]),
            "spacing": float(row["spacing_ms"]), "lead": float(row["lead"]), "yes": None,
            "encounter": encounters[row["hour"]] if encounters else row["hour"]})
    return sorted(calls, key=lambda c: (c["hour"], c["start"], c["n"]))


def literal_kind(call):
    if call["n"] >= 6 and median(call["gaps"]) <= 75:
        return "run"
    return "coda" if call["n"] <= 10 else "unscored"


# ---------------------------------------------------------------- echo rule
def agreeing(a, b, free=False, positive=False):
    """Most clicks of a and b that agree at one offset. Returns (count, offset in s)."""
    d = np.sort((b["times"][:, None] - a["times"][None, :]).ravel())
    if free:
        k = np.searchsorted(d, d + .0030 + 1e-9) - np.arange(len(d))
    else:
        k = np.searchsorted(d, d + .0015 + 1e-9) - np.searchsorted(d, d - .0015 - 1e-9)
    if positive:
        k = np.where(d > 0, k, 0)
    i = int(np.argmax(k))
    return int(k[i]), float(d[i])


def mark_echoes(calls, free=False, positive=False, originals=("coda", "run", "train", "long"), nearest=0, farthest=8):
    """Return {index: offset} for the calls that repeat an earlier one."""
    out = {}
    for j, b in enumerate(calls):
        for i in range(j - 1, -1, -1):
            a = calls[i]
            if a["hour"] != b["hour"] or b["start"] - a["start"] > farthest:
                break
            if a["kind"] not in originals or b["start"] - a["start"] < nearest:
                continue
            k, offset = agreeing(a, b, free, positive)
            if k >= 3 and k >= .75 * min(a["n"], b["n"]):
                out[j] = offset
                break
    return out


# ---------------------------------------------------------------- pairs
def by_hour(calls):
    groups = defaultdict(list)
    for c in calls:
        groups[c["hour"]].append(c)
    return groups


def pairs(calls, limit=60.0):
    """(lag, earlier, later) for all pairs of two callers in one file."""
    out = []
    for group in by_hour(calls).values():
        group = sorted(group, key=lambda c: c["start"])
        for i, a in enumerate(group):
            for b in group[i + 1:]:
                lag = round(b["start"] - a["start"], 4)
                if lag > limit:
                    break
                if round(abs(a["spacing"] - b["spacing"]), 2) >= .2:
                    out.append((lag, a, b))
    return out


def ratio(joins, waits):
    return ((joins + .5) / (JOIN[1] - JOIN[0])) / ((waits + .5) / (WAIT[1] - WAIT[0]))


def block(call):
    return call["hour"], int(call["start"] // 300)


def jackknife(full, left_out, z):
    n = len(left_out)
    se = sqrt((n - 1) / n * sum((v - mean(left_out)) ** 2 for v in left_out))
    return full - z * se, full + z * se


def leave_one(total, parts, keys):
    """Totals with the pairs of each key removed; total and parts[key] are tuples of counts."""
    zero = (0,) * len(total)
    return {k: tuple(t - p for t, p in zip(total, parts.get(k, zero))) for k in keys}


def tally(items, key):
    """items: (call that owns the pair, tuple of counts) -> {key: summed tuple}"""
    out = {}
    for call, counts in items:
        k = key(call)
        out[k] = tuple(x + y for x, y in zip(out.get(k, (0,) * len(counts)), counts))
    return out


def moved_callers(calls, sets=1000, seed=20261222):
    rng = np.random.default_rng(seed)
    hours = []
    for group in by_hour(calls).values():
        t = np.array([c["start"] for c in group])
        s = np.array([c["spacing"] for c in group])
        _, label = np.unique(np.floor(s / .2 + 1e-6).astype(int), return_inverse=True)
        i, j = np.triu_indices(len(t), 1)
        two = np.round(np.abs(s[i] - s[j]), 2) >= .2
        hours.append((t, label, i[two], j[two]))
    result = np.empty(sets)
    for r in range(sets):
        joins = waits = 0
        for t, label, i, j in hours:
            if not len(i):
                continue
            m = label.max() + 1
            shift = rng.uniform(10, 30, m) * rng.choice([-1, 1], m)
            u = (t + shift[label]) % 3600
            lag = np.abs(u[i] - u[j])
            joins += int(((lag >= JOIN[0]) & (lag < JOIN[1])).sum())
            waits += int(((lag >= WAIT[0]) & (lag < WAIT[1])).sum())
        result[r] = ratio(joins, waits)
    return result


def test1(calls, blocks, sets=1000):
    items = [(a, (int(JOIN[0] <= lag < JOIN[1]), int(WAIT[0] <= lag < WAIT[1])))
             for lag, a, b in pairs(calls, 3)]
    total = tuple(map(sum, zip(*(c for _, c in items)))) if items else (0, 0)
    c = ratio(*total)
    out = leave_one(total, tally(items, block), blocks)
    lo, hi = jackknife(log(c), [log(ratio(*v)) for v in out.values()], Z975)
    enc = leave_one(total, tally(items, lambda x: x["encounter"]), sorted({x["encounter"] for x in calls}))
    loo = {k: ratio(*v) for k, v in enc.items()}
    null = moved_callers(calls, sets) if sets else None
    return {"joins": total[0], "waits": total[1], "C": c, "lo": exp(lo), "hi": exp(hi), "loo": loo,
            "null": null, "point": float(np.quantile(null, .9875)) if sets else None}


def test2(calls, blocks):
    near, far = [], []
    for lag, a, b in pairs(calls, 60):
        if {a["kind"], b["kind"]} != {"run", "coda"} or lag < .15:
            continue
        (near if lag < 10 else far).append((a, (int(a["kind"] == "run"), 1)))
    share = lambda v: v[0] / v[1] if v[1] else float("nan")
    total = tuple(map(sum, zip(*(c for _, c in near)))) if near else (0, 0)
    control = tuple(map(sum, zip(*(c for _, c in far)))) if far else (0, 0)
    lo, hi = jackknife(share(total), [share(v) for v in leave_one(total, tally(near, block), blocks).values()], Z975)
    enc = leave_one(total, tally(near, lambda x: x["encounter"]), sorted({x["encounter"] for x in calls}))
    return {"first": total[0], "n": total[1], "share": share(total), "lo": lo, "hi": hi,
            "control": share(control), "control_n": control[1], "loo": {k: share(v) for k, v in enc.items()}}


def reading1(r, real):
    if r["lo"] > 1 and r["C"] > r["point"] and min(r["loo"].values()) > 1:
        return "Transfers"
    if r["hi"] < 1.88:
        return "Does not transfer" if real >= .8 else \
            "Undetermined ('does not transfer' by the numbers, withheld: share of real calls < 0.8)"
    return "Undetermined"


def reading2(r, real):
    loo = r["loo"].values()
    if r["lo"] > max(.5, r["control"]) and min(loo) > .5:
        return "The run comes first"
    if r["hi"] < min(.5, r["control"]) and max(loo) < .5:
        return "The coda comes first"
    if r["lo"] >= .4 and r["hi"] <= .6:
        return "No order" if real >= .8 else \
            "Undetermined ('no order' by the numbers, withheld: share of real calls < 0.8)"
    return "Undetermined"


# ---------------------------------------------------------------- test 3, W01
def opening(gaps):
    """closing.py: eligibility and pace from the first eight gaps (s)."""
    q = gaps[:8]
    if len(q) < 8 or min(q) < .015 - 1e-8 or max(q[:2]) > .23 + 1e-7:
        return None
    k = 1 if q[1] > q[0] else 0
    pace = median(q[k + 1:k + 7] if q[k] >= .1 - 1e-10 else q[:6])
    return pace if .030 <= pace <= .060 else None


def forecasts(runs, skip_doubles=False):
    """Eligible runs and one record per forecast, following closing.score_calls."""
    days, records = defaultdict(list), []
    for c in runs:
        gaps = [g / 1000 for g in c["gaps"]]
        pace = opening(gaps)
        if pace is not None:
            days[c["hour"][:10]].append((gaps, pace, c))
    for day, group in sorted(days.items()):
        for gaps, pace, c in group:
            k = next((i + 1 for i in range(7, len(gaps)) if gaps[i] >= .100), None)
            if k is None or (skip_doubles and 1.8 <= gaps[k - 1] / gaps[k - 2] <= 2.2):
                continue
            elapsed, peers = sum(gaps[:k]), []
            for other, other_pace, _ in group:
                if len(other) < k or max(other[7:k]) >= .100:
                    continue
                dt, dp = abs(sum(other[:k]) - elapsed), abs(other_pace - pace)
                if dt <= .100 and dp <= .010:
                    peers.append((dt + 4 * dp, len(other) - k))
            near = sorted(peers, key=lambda p: p[0])[:3]
            records.append({"day": day, "call": c, "right": len(gaps) - k <= 2,
                            "peers": mean(left <= 2 for _, left in near) if near else None})
    return sum(map(len, days.values())), records


def test3(runs, label, skip_doubles=False):
    eligible, records = forecasts(runs, skip_doubles)
    matched = [r for r in records if r["peers"] is not None]
    print(f"  {label}: {len(runs)} runs, {eligible} qualify on {len({c['hour'][:10] for c in runs if opening([g / 1000 for g in c['gaps']])})} dates, "
          f"{sum(r['right'] for r in records)} of {len(records)} forecasts right")
    if not matched:
        return matched
    gain = lambda rows: mean(r["right"] - r["peers"] for r in rows)
    dates = sorted({r["day"] for r in matched})
    print(f"    matched {len(matched)} on {len(dates)} dates, right {sum(r['right'] for r in matched)}, "
          f"peers give {sum(r['peers'] for r in matched):.2f}, gain {gain(matched):+.3f}")
    if len(dates) > 2:
        left = [gain([r for r in matched if r["day"] != d]) for d in dates]
        a, b = jackknife(gain(matched), left, Z95), jackknife(gain(matched), left, T95[len(dates) - 1])
        print(f"    95% interval {a[0]:+.3f} to {a[1]:+.3f} (with t: {b[0]:+.3f} to {b[1]:+.3f}); "
              f"without any one date {min(left):+.3f} to {max(left):+.3f}")
        daily = [gain([r for r in matched if r["day"] == d]) for d in dates]
        e = jackknife(mean(daily), [mean(daily[:i] + daily[i + 1:]) for i in range(len(daily))], Z95)
        print(f"    equal weight per date: gain {mean(daily):+.3f} ({e[0]:+.3f} to {e[1]:+.3f})")
        verdict = ("Holds" if a[0] > 0 and min(left) > 0 else "Fails" if gain(matched) <= 0 else "Undetermined")
        print(f"    reading 3: {verdict}")
    return matched


# ---------------------------------------------------------------- report
def show1(r):
    print(f"  pairs at 0.15-1 s: {r['joins']}, at 1-3 s: {r['waits']}, C = {r['C']:.3f} "
          f"(97.5%: {r['lo']:.3f} to {r['hi']:.3f})")
    if r["null"] is not None:
        print(f"  callers moved apart, 1,000 sets: median {np.median(r['null']):.3f}, 98.75% point {r['point']:.3f}")
    low, high = min(r["loo"], key=r["loo"].get), max(r["loo"], key=r["loo"].get)
    print(f"  C without one encounter: {r['loo'][low]:.3f} (without {low}) to {r['loo'][high]:.3f} (without {high})")


def show2(r):
    print(f"  run/coda pairs at 0.15-10 s: {r['n']}, run first in {r['first']} = {r['share']:.3f} "
          f"(97.5%: {r['lo']:.3f} to {r['hi']:.3f}); control 10-60 s: {r['control']:.3f} of {r['control_n']}; "
          f"without one encounter {min(r['loo'].values()):.3f} to {max(r['loo'].values()):.3f}")


def scored(calls, echoes):
    return [c for i, c in enumerate(calls)
            if i not in echoes and c["kind"] in ("coda", "run") and c["lead"] >= 2]


def rhythm(calls):
    four = [c for c in calls if c["kind"] == "coda" and c["n"] == 4]
    hits = [c for c in four if 36 <= c["gaps"][0] <= 65 and 215 <= c["gaps"][1] <= 300 and 170 <= c["gaps"][2] <= 290]
    return four, hits


def main(folder):
    encounters = {r["hour"]: r["encounter"] for r in table(folder / "gulf-codas-hours.csv")}
    calls = read_calls(folder / "gulf-codas.csv", encounters)
    july = read_calls(folder / "gulf-codas-7july.csv")
    blocks = [(h, b) for h in encounters for b in range(12)]
    index = defaultdict(list)
    for c in calls:
        index[c["hour"], c["n"]].append(c)

    print("1. FIRST LOOK")
    cards = defaultdict(list)
    for r in table(folder / "gulf-codas-cards.csv"):
        cards[r["what"]].append((r["judge_a"] == "yes", r["judge_b"] == "yes"))
    vote = {k: mean(mean(v) for v in rows) for k, rows in cards.items()}
    both = {k: mean(all(v) for v in rows) for k, rows in cards.items()}
    formula = lambda s: (s["call"] - s["sham"]) / (s["hidden"] - s["sham"])
    real = formula(vote)
    for k, rows in cards.items():
        print(f"  {k}: {len(rows)} cards, share judged yes {vote[k]:.3f}, by both {both[k]:.3f}")
    judged = [formula({k: mean(v[i] for v in rows) for k, rows in cards.items()}) for i in (0, 1)]
    print(f"  share of real calls {real:.3f} (judge A {judged[0]:.3f}, judge B {judged[1]:.3f}, both must agree {formula(both):.3f})")

    print("2. TESTS 1 AND 2")
    echoes = mark_echoes(calls)
    main_set = scored(calls, echoes)
    print(f"  table {len(calls)} rows; echo rule drops {len(echoes)} "
          f"({sum(abs(o) < .002 for o in echoes.values())} at zero offset); among codas and runs "
          f"{sum(calls[i]['kind'] in ('coda', 'run') for i in echoes)} of {sum(c['kind'] in ('coda', 'run') for c in calls)}")
    chance = [len(mark_echoes(calls, nearest=t, farthest=t + 8)) for t in (10, 30)]
    print(f"  the same rule with originals 10-18 s earlier would drop {chance[0]}, 30-38 s earlier {chance[1]}")
    print(f"  after echo rule and clear: {len(main_set)} calls, {sum(c['kind'] == 'run' for c in main_set)} runs, "
          f"{len({c['hour'] for c in main_set})} hours, {len({c['encounter'] for c in main_set})} encounters")
    one, two = test1(main_set, blocks), test2(main_set, blocks)
    show1(one)
    print(f"  reading 1: {reading1(one, real)}")
    show2(two)
    print(f"  reading 2: {reading2(two, real)}")

    print("  Variants")
    literal = [dict(c, kind=literal_kind(c)) for c in calls]
    for label, rows, dropped in (
            ("no echo rule", calls, {}),
            ("echo offset free, 3 ms window", calls, mark_echoes(calls, free=True)),
            ("echo offset later in time only", calls, mark_echoes(calls, positive=True)),
            ("echo originals only codas and runs", calls, mark_echoes(calls, originals=("coda", "run"))),
            ("literal kinds of the plan", literal, echoes)):
        s = scored(rows, dropped)
        a, b = test1(s, blocks, 0), test2(s, blocks)
        print(f"   {label}: {len(s)} calls, {sum(c['kind'] == 'run' for c in s)} runs; {a['joins']}/{a['waits']}, "
              f"C {a['C']:.3f} ({a['lo']:.3f} to {a['hi']:.3f}); run first {b['first']}/{b['n']} = {b['share']:.3f} "
              f"({b['lo']:.3f} to {b['hi']:.3f}), control {b['control']:.3f}")
    j = scored(july, mark_echoes(july))
    jb = [(h, b) for h in sorted({c["hour"] for c in july}) for b in range(12)]
    a, b = test1(j, jb, 0), test2(j, jb)
    print(f"   check on 7 July (plan: 9/17, C 1.28 (0.21 to 7.87); 0.42 of 31, control 0.38): {a['joins']}/{a['waits']}, "
          f"C {a['C']:.2f} ({a['lo']:.2f} to {a['hi']:.2f}); {b['share']:.2f} of {b['n']}, control {b['control']:.2f}")

    # second look: attach the number of judges who said yes
    second = table(folder / "gulf-codas-second.csv")
    lost = 0
    for r in second:
        if r["what"] in ("loud", "run", "both"):
            found = [c for c in index[r["hour"], int(r["clicks"])] if abs(c["start"] - float(r["start"])) <= .001 + 1e-9]
            lost += len(found) != 1
            for c in found:
                c["yes"], c["what"] = int(r["yes"]), r["what"]

    print("3. TEST 3")
    runs = [c for i, c in enumerate(calls) if c["kind"] == "run" and i not in echoes]
    matched = test3(runs, "all runs after the echo rule")
    for v in (2, 1, 0, None):
        rows = [r for r in matched if r["call"]["yes"] == v]
        if rows or v is not None:
            right, peers = sum(r["right"] for r in rows), sum(r["peers"] for r in rows)
            print(f"    accepted by {v}: {len(rows)} matched, right {right}, peers {peers:.2f}, excess {right - peers:+.2f}"
                  + (f", per forecast {(right - peers) / len(rows):+.3f}" if rows else ""))
    test3(runs, "without gaps 1.8-2.2 times the one before", True)
    test3([c for c in runs if c["yes"] == 2], "only runs accepted by both, peers too")
    test3([c for c in calls if c["kind"] == "run"], "no echo rule")
    test3([c for i, c in enumerate(calls) if i not in echoes], "rows of any kind")
    test3([c for i, c in enumerate(literal) if i not in echoes and c["kind"] == "run"], "literal kinds")
    test3([c for i, c in enumerate(july) if c["kind"] == "run" and i not in mark_echoes(july)],
          "7 July (plan: 22 runs, 5 of 6, matched 5 of 5 against 3.00)")

    print("4. SECOND LOOK (accepted by both / one / none)")
    for label, keep in (("loud calls", lambda r: r["what"] in ("loud", "both")),
                        ("runs of test 3", lambda r: r["what"] in ("run", "both")),
                        ("sham", lambda r: r["what"] == "sham"),
                        ("hidden at 16 dB", lambda r: r["what"] == "hidden" and r["hidden_db"] == "16"),
                        ("hidden at 20 dB", lambda r: r["what"] == "hidden" and r["hidden_db"] == "20")):
        n = Counter(int(r["yes"]) for r in second if keep(r))
        print(f"  {label}: {n[2]} / {n[1]} / {n[0]} of {sum(n.values())}")
    print(f"  rows without exactly one call in the table: {lost}")

    print("5. CONFIRMED CALLS (both judges)")
    confirmed = [c for c in calls if c["yes"] == 2]
    kept = [c for c in main_set if c["yes"] == 2 and c["n"] >= 4]
    r = test1(kept, blocks, 0)
    print(f"  confirmed {len(confirmed)} ({Counter(c['kind'] for c in confirmed)}); after echo rule, clear, 4+ clicks: "
          f"{len(kept)} in {len({c['hour'] for c in kept})} hours; joins {r['joins']}, waits {r['waits']}")
    alive = {id(c) for i, c in enumerate(calls) if i not in echoes}
    total = Counter(c["hour"] for c in confirmed if c["kind"] == "coda")
    after = Counter(c["hour"] for c in confirmed if c["kind"] == "coda" and id(c) in alive)
    print(f"  confirmed codas {sum(total.values())} in {len(total)} hours ({sum(after.values())} after the echo rule):")
    print("   " + ", ".join(f"{h} {n} ({after[h]})" for h, n in total.most_common()))

    print("6. RHYTHM: codas of exactly four clicks with gaps 36-65, 215-300, 170-290 ms")
    for label, rows in (("forty hours", calls), ("7 July", july)):
        four, hits = rhythm(rows)
        per, base = Counter(c["hour"] for c in hits), Counter(c["hour"] for c in four)
        print(f"  {label}: {len(hits)} of {len(four)} four-click codas, in {len(per)} of {len({c['hour'] for c in rows})} hours")
        print("   " + ", ".join(f"{h} {n}/{base[h]}" for h, n in per.most_common()))


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent)
