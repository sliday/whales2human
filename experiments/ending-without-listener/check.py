"""Second calculation for the plan "Does the ending rule need a listener?".

Written by a second agent from the text alone (plan.md and closing.md). No program, result or note
of the first calculation was opened. Only the folder of the inputs was made an argument afterwards. Needs NumPy.

    python3 -I experiments/ending-without-listener/check.py INPUTS

Conventions
    gaps[0] is the first gap and ends at click 2, so gaps[i] ends at click i + 2
    and the gap "ending at click nine" is gaps[7]. A piece of n clicks has n - 1 gaps.
    A forecast is right if at most two clicks are left: n - (click of the forecast) <= 2.
    "Whales equally": a share is computed within each whale, then averaged over whales.
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

DATA = Path(sys.argv[1])
EPS = 1e-9  # seconds: a gap of exactly 100 ms must not miss the limit by a rounding error

DATES = {
    "sw106a": "2014-04-16", "sw106b": "2014-04-16",
    "sw114a": "2014-04-24", "sw114b": "2014-04-24",
    "sw119a": "2014-04-29", "sw119b": "2014-04-29",
    "sw061b": "2015-03-02",
    "sw078a": "2015-03-19", "sw078b": "2015-03-19", "sw078c": "2015-03-19",
    "sw085a": "2015-03-26",
    "sw090a": "2015-03-31", "sw090b": "2015-03-31",
}


# ================================================================ the calls

def literal_rule(gaps):
    """closing.md, steps 1 to 3, one gap after another.

    Returns (qualifies, pace in s, click of the forecast or 0 if it abstains).
    """
    if len(gaps) < 8:                                       # never reaches click nine
        return False, None, 0
    if min(gaps[:8]) < 0.015 - EPS or max(gaps[:2]) > 0.230 + EPS:
        return False, None, 0
    larger = 0 if gaps[0] >= gaps[1] else 1                 # a tie goes to the first
    six = gaps[larger + 1:larger + 7] if gaps[larger] >= 0.100 - EPS else gaps[:6]
    six = sorted(six)
    pace = (six[2] + six[3]) / 2
    if not 0.030 - EPS <= pace <= 0.060 + EPS:
        return False, pace, 0
    for i in range(7, len(gaps)):
        if gaps[i] >= 0.100 - EPS:
            return True, pace, i + 2
    return True, pace, 0


# the page's own example: fires at click nine, right for 9, 10 or 11 clicks, wrong for 12
example = [x / 1000 for x in (42, 44, 41, 46, 45, 50, 67, 110)]
assert literal_rule(example)[2] == 9
assert [n - literal_rule(example + [0.05] * (n - 9))[2] <= 2 for n in (9, 10, 11, 12)] \
    == [True, True, True, False]


def read_calls(also_within_a_tag=False):
    """Calls of the listed tags. A call seen on two tags of one date counts once, first in file order."""
    kept, calls = defaultdict(list), []
    with open(DATA / "S01.csv", newline="") as f:
        for row in csv.DictReader(f):
            tag = row["REC"][:6]
            if tag not in DATES:
                continue
            gaps = [float(row[f"ICI{i}"]) for i in range(1, int(row["nClicks"]))]
            twin = any(
                len(g) == len(gaps) and (t != tag or also_within_a_tag)
                and all(abs(a - b) <= 0.002 + EPS for a, b in zip(g, gaps))
                for t, g in kept[DATES[tag]])
            if not twin:
                kept[DATES[tag]].append((tag, gaps))
                calls.append((DATES[tag], gaps))
    return calls


def counting_table(lengths):
    """share[c]: of the calls that reach click c, those that end at c, c + 1 or c + 2."""
    share = np.zeros(lengths.max() + 1)
    for c in range(9, lengths.max() + 1):
        share[c] = np.mean(lengths[lengths >= c] <= c + 2)
    return share


# ================================================================ the rule on many pieces at once
#
# G is a matrix, pieces x gaps. Each version returns
#   ok     which pieces qualify,
#   click  the click of the forecast, 0 if it abstains.

def six_after(G):
    """The larger of the first two gaps (a tie goes to the first), and the median of the six after it."""
    second = G[:, 1] > G[:, 0]
    larger = np.where(second, G[:, 1], G[:, 0])
    after = np.where(second, np.median(G[:, 2:8], axis=1), np.median(G[:, 1:7], axis=1))
    return larger, after


def first_six(G):
    return np.median(G[:, :6], axis=1)


def passes_step_1(G):
    return (G[:, :8].min(axis=1) >= 0.015 - EPS) & (G[:, :2].max(axis=1) <= 0.230 + EPS)


def first_long_gap(G, limit):
    long = G[:, 7:] >= np.reshape(limit, (-1, 1)) - EPS
    return np.where(long.any(axis=1), long.argmax(axis=1) + 9, 0)


def pace_units(G, r, step1=False):
    """plan.md, "The score", 1 and 2. My reading: no condition on the piece, so every piece counts."""
    larger, after = six_after(G)
    pace = np.where(larger >= r * after - EPS, after, first_six(G))
    ok = passes_step_1(G) if step1 else np.ones(len(G), bool)
    return ok, first_long_gap(G, r * pace)


def own_numbers(G, r, step1=True):
    """W01 as it stands, 30 to 60 ms and 100 ms. My reading: steps 1 to 3 all apply."""
    larger, after = six_after(G)
    pace = np.where(larger >= 0.100 - EPS, after, first_six(G))
    ok = (pace >= 0.030 - EPS) & (pace <= 0.060 + EPS)
    if step1:
        ok &= passes_step_1(G)
    return ok, first_long_gap(G, np.full(len(G), 0.100))


def any_opening(G, r, steps=False):
    """100 ms after a median up to 60 ms. My reading: literally the first six gaps, no other condition."""
    pace = first_six(G)
    ok = np.ones(len(G), bool)
    if steps:                                               # other reading: steps 1 and 2 as well
        larger, after = six_after(G)
        pace, ok = np.where(larger >= 0.100 - EPS, after, pace), passes_step_1(G)
    return ok & (pace <= 0.060 + EPS), first_long_gap(G, np.full(len(G), 0.100))


def lay(rule, series, n_t, r_t, **options):
    """Lay every template over the last n clicks of every series. Returns ok and click, series x template."""
    ok, click = np.zeros((2, len(series), len(n_t)), int)
    pieces = {n: np.stack([g[len(g) - (n - 1):] for g in series]) for n in set(n_t.tolist())}
    for j, (n, r) in enumerate(zip(n_t.tolist(), r_t.tolist())):
        ok[:, j], click[:, j] = rule(pieces[n], r, **options)
    return ok > 0, np.where(ok, click, 0)


# ================================================================ scoring

def per_whale(ok, click, whale, n_t, count):
    """One row per whale: pieces, forecasts, fires, right, counting, skill."""
    fired = click > 0

    def total(x):
        return np.bincount(whale, weights=x.sum(axis=1), minlength=whale.max() + 1)

    P, F, R = total(ok), total(fired), total(fired & (n_t - click <= 2))
    C = total(np.where(fired, count[click], 0.0))
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.column_stack([P, F, F / P, R / F, C / F, (R - C) / (F - C)])


def report(label, table, need=20):
    """Means over whales with at least 20 forecasts; 95% intervals from drawing whales anew."""
    t = table[table[:, 1] >= need][:, 2:]
    m = t.mean(axis=0)
    draws = np.random.default_rng(1).integers(0, len(t), (10_000, len(t)))
    low, high = np.percentile(t[draws].mean(axis=1), [2.5, 97.5], axis=0)
    print(f"   {label:<52} {len(t)} whales: fires {m[0]:.1%} [{low[0]:.1%}, {high[0]:.1%}], right {m[1]:.1%}, "
          f"counting {m[2]:.1%}, skill {m[3]:.3f} [{low[3]:.3f}, {high[3]:.3f}]; "
          f"skill of the mean shares {(m[1] - m[2]) / (1 - m[2]):.3f}")
    return m, low, high


def each_buzz_equally(click, whale, n_t, count):
    """Other reading: right and counting within each buzz first, then over buzzes, then over whales."""
    fired = click > 0
    some = fired.sum(axis=1) > 0
    F = fired.sum(axis=1)[some]
    R = (fired & (n_t - click <= 2)).sum(axis=1)[some] / F
    C = np.where(fired, count[click], 0).sum(axis=1)[some] / F
    rows = np.array([(R[whale[some] == w].mean(), C[whale[some] == w].mean()) for w in range(whale.max() + 1)])
    return *rows.mean(axis=0), np.mean((rows[:, 0] - rows[:, 1]) / (1 - rows[:, 1]))


def counting_among_qualifying(ok, click, whale, n_t):
    """Right, counting and skill when counting knows which templates' pieces qualify for this whale."""
    rows = []
    for w in range(whale.max() + 1):
        weight, z = ok[whale == w].sum(axis=0), click[whale == w]
        if np.sum(z > 0) < 20:
            continue
        share = np.zeros(n_t.max() + 1)
        for c in range(9, n_t.max() + 1):
            reach = weight[n_t >= c].sum()
            share[c] = weight[(n_t >= c) & (n_t <= c + 2)].sum() / reach if reach else 0
        right, base = np.mean((n_t - z)[z > 0] <= 2), np.mean(share[z[z > 0]])
        rows.append((right, base, (right - base) / (1 - base)))
    return np.mean(rows, axis=0)


# ================================================================ the buzzes

def read_buzzes():
    """Every buzz of 60 clicks or more with a known silence after it: (whale, silence in s, gaps)."""
    times = defaultdict(list)
    with open(DATA / "buzz_clicks.csv", newline="") as f:
        rows = csv.reader(f)
        assert next(rows) == ["event_id", "click_index", "click_time_from_buzz_start_s"]
        for event, _, t in rows:
            times[event].append(float(t))
    with open(DATA / "buzz_events.csv", newline="") as f:
        return [(row["individual_id"], float(row["post_buzz_pause_s"]), np.diff(times[row["event_id"]]))
                for row in csv.DictReader(f)
                if len(times[row["event_id"]]) >= 60 and row["post_buzz_pause_s"].strip()]


def late(gaps, k):
    """The k-th gap from the end (the last is the 1st) over the median of the five before it."""
    i = len(gaps) - k
    return gaps[i] / np.median(gaps[i - 5:i])


def longest_of_ten(gaps, k=1):
    """My own measure. Is the k-th gap from the end the longest of the ten gaps that end with it?"""
    i = len(gaps) - k
    return gaps[i] >= gaps[i - 9:i + 1].max()


def cut_in_the_middle(gaps, rng):
    """The series up to a random click of its middle third, click 25 at the earliest so that templates fit."""
    clicks = len(gaps) + 1
    return gaps[:rng.integers(max(25, -(-clicks // 3)), 2 * clicks // 3 + 1) - 1]


def isolated(gaps, k):
    """Is the k-th gap from the end about twice as long as its neighbours? One lost click looks like this."""
    i = len(gaps) - k
    return 1.6 <= gaps[i] / np.sqrt(max(gaps[i - 1], 1e-6) * max(gaps[i + 1], 1e-6)) <= 2.6


def without_isolated(gaps):
    """Running median of three; the first and last gap stay. A steady slowdown passes through unchanged."""
    out = np.array(gaps, float)
    out[1:-1] = np.median(np.lib.stride_tricks.sliding_window_view(out.copy(), 3), axis=1)
    return out


def run_along(gaps, limit):
    """The rule in ms without templates and without knowing where the end is.

    Armed by the first six gaps in a row with a median up to 60 ms. From the 8th gap of that
    stretch on, the first gap of at least `limit` is the forecast. Clicks left, or -1 if none.
    """
    slow = np.median(np.lib.stride_tricks.sliding_window_view(gaps, 6), axis=1)
    armed = np.flatnonzero(slow <= 0.060 + EPS)
    if len(armed):
        start = armed[0] + 7
        hit = np.flatnonzero(gaps[start:] >= limit - EPS)
        if len(hit):
            return len(gaps) - 1 - (start + hit[0])
    return -1


# ================================================================ the run

if __name__ == "__main__":
    print("1. CALLS")
    for label, flag in (("twins on two tags of one date dropped (the text)", False),
                        ("twins on the same tag dropped too", True)):
        found = [(date, gaps, *literal_rule(gaps)) for date, gaps in read_calls(flag)]
        q = [x for x in found if x[2]]
        f = [x for x in q if x[4]]
        print(f"   {label}: qualify {len(q)}, forecasts {len(f)}, "
              f"right {sum(len(x[1]) + 1 - x[4] <= 2 for x in f)}, dates with forecasts {len({x[0] for x in f})}")

    calls = [(gaps, *literal_rule(gaps)[1:]) for _, gaps in read_calls() if literal_rule(gaps)[0]]
    n_t = np.array([len(gaps) + 1 for gaps, _, _ in calls])
    r_t = np.array([0.100 / pace for _, pace, _ in calls])
    in_ms = np.array([click for _, _, click in calls])
    in_pace = np.array([pace_units(np.array([gaps]), r)[1][0] for (gaps, _, _), r in zip(calls, r_t)])
    count, over_11 = counting_table(n_t), n_t >= 12
    count_12 = counting_table(n_t[over_11])
    print(f"   templates: {len(n_t)}, n {n_t.min()} to {n_t.max()}, r {r_t.min():.2f} to {r_t.max():.2f}, "
          f"{np.sum(~over_11)} of them with 9 to 11 clicks")

    def score_calls(label, click, n, table):
        fired = click > 0
        right, base = np.mean((n - click)[fired] <= 2), np.mean(table[click[fired]])
        print(f"   {label:<52} fires {fired.sum()} of {len(n)} = {fired.mean():.1%}, right {right:.1%}, "
              f"counting {base:.1%}, skill {(right - base) / (1 - base):.3f}")

    score_calls("W01 in ms", in_ms, n_t, count)
    score_calls("in units of the pace, each call its own template", in_pace, n_t, count)

    everyone = read_buzzes()
    names = sorted({w for w, _, _ in everyone})
    usable = [b for b in everyone if b[1] >= 1.0]
    whale = np.array([names.index(w) for w, _, _ in usable])
    gaps = [g for _, _, g in usable]

    def equally(values, whales=None):
        whales = whale if whales is None else whales
        values = np.asarray(values)
        return np.mean([values[whales == w].mean() for w in range(len(names))])

    def typical(values):
        """Median within a whale, then the mean of the logarithms over whales."""
        values = np.asarray(values)
        return np.exp(np.mean([np.log(np.median(values[whale == w])) for w in range(len(names))]))

    print(f"\n2. BUZZES of 60 clicks or more with at least 1 s of silence after: "
          f"{len(usable)} of {len(set(whale))} whales")

    print("\n3. THE THREE VERSIONS, whales equally")
    versions = (("in units of the pace", pace_units, {}),
                ("own numbers: 30 to 60 ms and 100 ms", own_numbers, {}),
                ("any opening up to 60 ms, limit 100 ms", any_opening, {}))
    laid = [lay(rule, gaps, n_t, r_t, **options) for _, rule, options in versions]
    tables = [per_whale(ok, click, whale, n_t, count) for ok, click in laid]
    results = []
    for (label, _, _), table, (ok, click) in zip(versions, tables, laid):
        results.append(report(label, table))
        left = n_t - click
        right, base, skill = each_buzz_equally(click, whale, n_t, count)
        print(f"      pieces that qualify {ok.mean():.1%}, fires in {equally((click > 0).mean(axis=1)):.1%} of all pieces; "
              f"each buzz equally within its whale: right {right:.1%}, counting {base:.1%}, skill {skill:.3f}")
        in_whale = [left[whale == w][click[whale == w] > 0] for w in range(len(names))]
        print("      clicks left when it fires, 0 / 1 / 2 / 3 / 4 or more: "
              + " / ".join(f"{np.mean([np.mean(x == k) if k < 4 else np.mean(x >= 4) for x in in_whale]):.0%}"
                           for k in range(5)))
    print("   other readings")
    for label, rule, options in (("in units of the pace, only pieces that pass step 1", pace_units, dict(step1=True)),
                                 ("own numbers without step 1", own_numbers, dict(step1=False)),
                                 ("any opening, steps 1 and 2 applied too", any_opening, dict(steps=True))):
        report(label, per_whale(*lay(rule, gaps, n_t, r_t, **options), whale, n_t, count))
    print("\n   (pace: median gap of the middle third of a buzz, ms)")
    print("   whale buzzes pace | units of the pace            | own numbers                  | any opening up to 60 ms")
    print("                     " + "| fired fires right count skill " * 3)
    middle_gap = np.array([np.median(g[len(g) // 3:2 * len(g) // 3]) for g in gaps])
    for w, name in enumerate(names):
        print(f"   {name}  {np.sum(whale == w):6d} {1000 * np.median(middle_gap[whale == w]):4.0f} " + "".join(
            f"| {t[w, 1]:5.0f} {t[w, 2]:5.0%} {t[w, 3]:5.0%} {t[w, 4]:5.0%} {t[w, 5]:5.2f} " for t in tables))

    print("\n4. A GAP over the median of the five before it (median within a whale, mean log over whales)")
    for label, k in (("last gap", 1), ("12th from the end, the last being the 1st", 12),
                     ("other reading, the last being the 0th", 13)):
        ratio = typical([late(g, k) for g in gaps])
        print(f"   {label}: {ratio - 1:+.1%} (the mean logarithm itself: {np.log(ratio):+.3f})")

    print("\n5. MY MEASURE: how often is a gap the longest of the ten that end with it? Chance: 10%")
    rng = np.random.default_rng(1)
    middle = [cut_in_the_middle(g, rng) for g in gaps]
    for label, values in (("last gap", [longest_of_ten(g) for g in gaps]),
                          ("12th from the end", [longest_of_ten(g, 12) for g in gaps]),
                          ("30th from the end", [longest_of_ten(g, 30) for g in gaps]),
                          ("at a random click of the middle third", [longest_of_ten(g) for g in middle])):
        print(f"   {label}: {equally(values):.1%}")
    long_calls = [np.array(g) for g, _, _ in calls if len(g) >= 11]
    print(f"   last gap of the {len(long_calls)} calls of 12 clicks or more: "
          f"{np.mean([longest_of_ten(g) for g in long_calls]):.1%}")
    print("   typical last 12 gaps in ms, oldest first")
    print("      buzzes", *(f"{1000 * typical([g[-k] for g in gaps]):4.0f}" for k in range(12, 0, -1)))
    print("      calls      ", *(f"{1000 * np.median([g[-k] for g in long_calls]):4.0f}" for k in range(11, 0, -1)))

    print("\n6. DOUBTS IN NUMBERS (mine, not in the plan)")
    print("   a. A forecast in a piece of 9 to 11 clicks cannot be wrong.")
    print(f"      calls: {np.sum(in_ms[~over_11] > 0)} of the {np.sum(~over_11)} short ones fire, "
          f"{np.mean(n_t[in_ms > 0] < 12):.1%} of the forecasts")
    for (label, _, _), (ok, click) in zip(versions, laid):
        short_ok, short_fired = ok[:, ~over_11].sum(axis=1), (click[:, ~over_11] > 0).sum(axis=1)
        fires = np.mean([short_fired[whale == w].sum() / short_ok[whale == w].sum() for w in range(len(names))])
        share = np.mean([short_fired[whale == w].sum() / np.sum(click[whale == w] > 0) for w in range(len(names))])
        print(f"      buzzes, {label}: {fires:.1%} of the short pieces fire, {share:.1%} of the forecasts")
    print("      only templates of 12 clicks or more, counting among the calls of 12 or more")
    score_calls("calls", in_ms[over_11], n_t[over_11], count_12)
    for (label, _, _), (ok, click) in zip(versions, laid):
        report(label, per_whale(ok[:, over_11], click[:, over_11], whale, n_t[over_11], count_12))
    print("   b. own numbers: which pieces qualify depends on their length, so counting among those that qualify")
    for label, keep in (("all templates", n_t > 0), ("12 clicks or more", over_11)):
        right, base, skill = counting_among_qualifying(laid[1][0] & keep, np.where(keep, laid[1][1], 0), whale, n_t)
        print(f"      {label}: right {right:.1%}, counting {base:.1%}, skill {skill:.3f}")
    in_middle = [np.nanmean(per_whale(*lay(rule, middle, n_t, r_t), whale, n_t, count)[:, 2]) for _, rule, _ in versions]
    print("   c. cut at a random click of the middle third: fires in " + ", ".join(f"{x:.2%}" for x in in_middle))
    whole = np.array([g.max() < 0.2785 for g in gaps])
    print(f"   d. {np.sum(~whole)} usable buzzes contain a gap of 0.2785 s or more, against the definition "
          f"(the longest: {max(g.max() for g in gaps):.1f} s). Without them")
    for label, rule, _ in versions:
        kept = [g for g, k in zip(gaps, whole) if k]
        report(label, per_whale(*lay(rule, kept, n_t, r_t), whale[whole], n_t, count))

    print("   e. the rule in ms run along the whole buzz, no templates, end unknown")
    all_whale = np.array([names.index(w) for w, _, _ in everyone])
    quiet = np.array([silence >= 1.0 for _, silence, _ in everyone])

    def share_right(left, whales, good):
        return np.mean([np.mean(good[(whales == w) & (left >= 0)]) for w in range(len(names))])

    for limit in (0.060, 0.080, 0.100, 0.120, 0.150):
        left = np.array([run_along(g, limit) for g in gaps])
        print(f"      limit {1000 * limit:3.0f} ms: fires in {equally(left >= 0):.1%} of the buzzes, "
              f"right in {share_right(left, whale, left <= 2):.1%}", end="")
        click = np.array([first_long_gap(np.array([g]), limit)[0] for g, _, _ in calls])
        print(f"   | the 115 calls: fires in {np.mean(click > 0):.1%}, right in {np.mean((n_t - click)[click > 0] <= 2):.1%}")
    print(f"   f. buzzes of 60 clicks or more: {len(everyone)} with a known pause, "
          f"{np.sum(~quiet)} of them go on clicking within 1 s and are left out by the plan")
    ok, click = lay(any_opening, [g for _, _, g in everyone], n_t, r_t)
    fired, left = click > 0, n_t - click

    def over_whales(good):
        return np.mean([np.sum(good[all_whale == w]) / np.sum(fired[all_whale == w]) for w in range(len(names))])

    print(f"      any opening, limit 100 ms, right by the clock in all of them: {over_whales(fired & (left <= 2)):.1%}")
    print(f"      if every buzz that goes on is a miss: {over_whales(fired & (left <= 2) & quiet[:, None]):.1%}; "
          f"if it has just one more click: "
          f"{over_whales(fired & (left <= np.where(quiet, 2, 1)[:, None])):.1%}")

    print("   g. isolated long gaps, 1.6 to 2.6 times their neighbours (lost or uneven clicks), by place from the end: "
          + ", ".join(f"{a} to {b}: {np.mean([equally([isolated(g, k) for g in gaps]) for k in range(a, b + 1)]):.1%}"
                      for a, b in ((2, 3), (4, 5), (6, 7), (8, 10), (26, 50))))
    print("      with such gaps removed by a running median of three")
    smooth = [without_isolated(g) for g in gaps]
    for label, rule, _ in (versions[0], versions[2]):
        ok, click = lay(rule, smooth, n_t, r_t)
        report(label, per_whale(ok, click, whale, n_t, count))
        report("   templates of 12 clicks or more",
               per_whale(ok[:, over_11], click[:, over_11], whale, n_t[over_11], count_12))

    print("\n7. THE PLAN'S VERDICT, first step that holds (intervals: mean of the whales' skills, whales drawn anew)")
    (m, low, high), _, (m_ms, low_ms, _) = results
    ladder = ((high[0] <= 0.16, "1, belongs to calls"),
              (in_middle[0] > m[0] / 2, "2, no verdict"),
              (low[3] >= 0.446 and m[0] >= 0.32, "3, works without a listener"),
              (low_ms[3] >= 0.446 and m_ms[0] >= 0.32, "4, in between: step 3 holds only in milliseconds"),
              (high[3] <= 0.223, "5, belongs to calls"),
              (True, "6, in between"))
    print("   step " + next(label for holds, label in ladder if holds))
