"""Audit of T-1832 and retest with a cue learned inside the recording. See local-plan.md."""

import argparse
import random
import sys
from collections import Counter
from math import log2
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as s

KINDS = 23
MIN_DATE = 5


def panel(tag):
    return "development" if tag in s.DEV else "later"


def cases_of(calls):
    disputed = s.disputes(calls)
    cases = []
    for _, tags in s.PANELS:
        for seq in s.group((c for c in calls if c.tag in tags), lambda c: c.rec).values():
            cases.extend(s.select(seq, disputed, Counter()))
    return cases


# ---------- retest ----------

def local_bits(seq, case):
    """Surprise of (type of p, type of a) from earlier pairs of the same role. None if no pair."""
    a, p = case.a, case.p
    earlier = [c for c in seq if c.role == a.role and c.row != a.row and c.end < a.start]
    pairs = []
    for c in earlier:
        q = s.predecessor(seq, c)
        if q is not None:
            pairs.append((q.kind, c.kind))
    if not pairs:
        return None
    m = (sum(c.kind == a.kind for c in earlier) + 0.5) / (len(earlier) + 0.5 * KINDS)
    same = [cur for prev, cur in pairs if prev == p.kind]
    return -log2((same.count(a.kind) + 4 * m) / (len(same) + 4))


def one_voice(seq, case):
    a = case.a
    return all(c.role == a.role for c in seq
               if c.role > 1 and a.start - 10 * s.SEC <= c.start < a.start)


def run(cases, cue, outcome=lambda c: c.y):
    """Leave-date-out Brier with and without one cue. cue maps a case to a number."""
    out = []
    for tag in sorted({c.tag for c in cases}, key=(s.DEV + s.LATER).index):
        train = [c for c in cases if c.tag in s.training(tag)]
        y = [outcome(c) for c in train]
        base, _ = s.ridge([c.base() for c in train], y)
        full, _ = s.ridge([c.base() + (cue(c),) for c in train], y)
        test = [c for c in cases if c.tag == tag]
        for block in s.group(test, lambda c: c.block).values():
            values = [cue(c) for c in block]
            for i, c in enumerate(block):
                t, x = outcome(c), c.base()
                shift = None
                if len(set(values)) > 1:
                    shift = mean((full(x + (v,)) - t) ** 2 for j, v in enumerate(values) if j != i)
                out.append(dict(tag=tag, y=t, base=(base(x) - t) ** 2,
                                full=(full(x + (values[i],)) - t) ** 2, shift=shift,
                                change=int(c.a.kind != c.p.kind), a=c.a.row))
    return out


def slope(cases, cue, outcome=lambda c: c.y):
    dev = [c for c in cases if c.tag in s.DEV]
    return s.ridge([c.base() + (cue(c),) for c in dev], [outcome(c) for c in dev])[1]


def by_date(rows):
    return s.group(rows, lambda r: r["tag"])


def gains(rows):
    """Percent gain under the three averages of the plan, and dates with a positive gain."""
    dates = by_date(rows)
    big = {t: b for t, b in dates.items() if len(b) >= MIN_DATE}

    def pct(blocks):
        base = mean(mean(r["base"] for r in b) for b in blocks)
        return 100 * (1 - mean(mean(r["full"] for r in b) for b in blocks) / base) if base else 0.0
    per = [mean(r["base"] - r["full"] for r in b) for b in big.values()]
    return dict(primary=pct(big.values()) if big else 0.0, all_dates=pct(dates.values()),
                per_case=pct([rows]), positive=sum(v > 0 for v in per), dates=len(big))


def supported(rows):
    big = [b for b in by_date(rows).values() if len(b) >= MIN_DATE]
    return (len(rows) >= 30 and len(big) >= 3
            and min(sum(r["y"] == v for r in rows) for v in (0, 1)) >= 5
            and sum(r["change"] for r in rows) >= 5)


def beats_shift(rows):
    moved = [r for r in rows if r["shift"] is not None]
    if not moved:
        return None, 0
    blocks = by_date(moved).values()
    actual = mean(mean(r["full"] for r in b) for b in blocks)
    shifted = mean(mean(r["shift"] for r in b) for b in blocks)
    return (actual, shifted), len(moved)


def show(title, rows):
    g = gains(rows)
    print(f"\n{title}: cases {len(rows)}, dates {len(by_date(rows))} ({g['dates']} with at "
          f"least {MIN_DATE}), B next {sum(r['y'] for r in rows)}, changes "
          f"{sum(r['change'] for r in rows)}, supported {supported(rows)}")
    print("date n B_next changes change&B base full")
    for tag, b in by_date(rows).items():
        print(tag, len(b), sum(r["y"] for r in b), sum(r["change"] for r in b),
              sum(r["change"] and r["y"] for r in b),
              f"{mean(r['base'] for r in b):.5f} {mean(r['full'] for r in b):.5f}")
    print(f"gain: dates of {MIN_DATE}+ {g['primary']:+.3f}%  all dates {g['all_dates']:+.3f}%  "
          f"per case {g['per_case']:+.3f}%  positive dates {g['positive']}/{g['dates']}")
    pair, n = beats_shift(rows)
    if pair:
        print(f"shift control, {n} movable cases: actual {pair[0]:.6f} shifted {pair[1]:.6f}")
    return g


def verdict(cases, cue, rows):
    dev = [r for r in rows if r["tag"] in s.DEV]
    later = [r for r in rows if r["tag"] in s.LATER]
    b = slope(cases, cue)
    gd, gl = gains(dev), gains(later)
    if (supported(dev) and (gd["primary"] <= 0 or b <= 0)) or (
            supported(later) and gl["primary"] <= 0):
        return "FAIL", b
    ok = True
    for part, g in ((dev, gd), (later, gl)):
        pair, _ = beats_shift(part)
        ok &= (supported(part) and g["primary"] >= 2 and 2 * g["positive"] > g["dates"]
               and bool(pair) and pair[0] < pair[1])
    return ("PASS" if ok and b > 0 else "INCONCLUSIVE"), b


def retest(calls, cases):
    seqs = s.group(calls, lambda c: c.rec)
    bits = {c.a.row: local_bits(seqs[c.a.rec], c) for c in cases}
    kept = [c for c in cases if bits[c.a.row] is not None]
    print("cases", len(cases), "without local history", len(cases) - len(kept),
          {p: sum(panel(c.tag) == p for c in kept) for p in ("development", "later")})
    return seqs, bits, kept


def main_retest(calls, cases):
    seqs, bits, kept = retest(calls, cases)
    for name, cue in (("LOCAL SURPRISE", lambda c: bits[c.a.row]),
                      ("TYPE CHANGE", lambda c: float(c.a.kind != c.p.kind))):
        print(f"\n===== {name} =====")
        rows = run(kept, cue)
        show("development", [r for r in rows if r["tag"] in s.DEV])
        show("later", [r for r in rows if r["tag"] in s.LATER])
        v, b = verdict(kept, cue, rows)
        print(f"slope on all development rows {b:+.6f}")
        print("VERDICT" if name.startswith("LOCAL") else "same rule, second cue:", v)
        solo = [c for c in kept if one_voice(seqs[c.a.rec], c)]
        r1 = run(solo, cue)
        for title, tags in s.PANELS:
            part = [r for r in r1 if r["tag"] in tags]
            if part:
                g = gains(part)
                print(f"one voice only, {title}: {len(part)} cases, {sum(r['change'] for r in part)}"
                      f" changes, gain dates of {MIN_DATE}+ {g['primary']:+.3f}%, per case "
                      f"{g['per_case']:+.3f}%")
    change = [(bits[c.a.row], c.a.kind != c.p.kind) for c in kept]
    print("\nmean local bits: changes", f"{mean(b for b, ch in change if ch):.2f}",
          "repeats", f"{mean(b for b, ch in change if not ch):.2f}")


def main_power(calls, cases, tries=200, seed=20261224):
    _, bits, kept = retest(calls, cases)
    dev = [c for c in kept if c.tag in s.DEV]
    cue = lambda c: bits[c.a.row]
    rng = random.Random(seed)
    print("development cases", len(dev), "changes", sum(c.a.kind != c.p.kind for c in dev))
    for lift in (0.0, 0.2, 0.4):
        passed = failed = 0
        for _ in range(tries):
            fake = {c.a.row: int(rng.random() < 0.35 + lift * (c.a.kind != c.p.kind))
                    for c in dev}
            out = lambda c: fake[c.a.row]
            rows = run(dev, cue, out)
            g, b = gains(rows), slope(dev, cue, out)
            pair, _ = beats_shift(rows)
            passed += (g["primary"] >= 2 and 2 * g["positive"] > g["dates"] and b > 0
                       and bool(pair) and pair[0] < pair[1])
            failed += g["primary"] <= 0 or b <= 0
        print(f"planted lift {lift:.1f}: development pass conditions met {passed}/{tries}, "
              f"fail condition met {failed}/{tries}")


# ---------- audit of the published cue ----------

def nested(cases, calls):
    """Published model, but each training case is coded without its own date."""
    out = []
    for tag in sorted({c.tag for c in cases}, key=(s.DEV + s.LATER).index):
        tags = s.training(tag)
        train = [c for c in cases if c.tag in tags]
        coders = {t: s.cues(calls, tuple(u for u in tags if u != t)) for t in tags}
        x = [c.base() + (coders[c.tag](c)[0],) for c in train]
        y = [c.y for c in train]
        base, _ = s.ridge([v[:-1] for v in x], y)
        full, _ = s.ridge(x, y)
        encode = s.cues(calls, tags)
        for c in cases:
            if c.tag == tag:
                out.append(dict(tag=tag, y=c.y, base=(base(c.base()) - c.y) ** 2, shift=None,
                                full=(full(c.base() + (encode(c)[0],)) - c.y) ** 2,
                                change=int(c.a.kind != c.p.kind), a=c.a.row))
    return out


def main_audit(calls, cases, tries=200, seed=20261223):
    rows = s.score(cases, calls)
    kind = {c.a.row: (c.p.kind, c.a.kind) for c in cases}
    print("1. What the published flag marks")
    for title, tags in s.PANELS:
        part = [r for r in rows if r["tag"] in tags and r["flag"]]
        rep = [r for r in part if kind[r["a"]][0] == kind[r["a"]][1]]
        pairs = Counter((r["tag"], *kind[r["a"]]) for r in rep)
        print(f"   {title}: flagged {len(part)}, repeats of the previous type {len(rep)}, "
              f"changes {len(part) - len(rep)}", dict(pairs))
        every = [r for r in rows if r["tag"] in tags]
        ch = [r for r in every if kind[r["a"]][0] != kind[r["a"]][1]]
        print(f"   {title}: changes of type {len(ch)}, of which flagged "
              f"{sum(r['flag'] for r in ch)}")
    print("2. Nested coding of training cases")
    nest = nested(cases, calls)
    for title, tags in s.PANELS:
        part = [r for r in nest if r["tag"] in tags]
        print(f"   {title}: gain over all dates {gains(part)['all_dates']:+.3f}%")
    print("3. Later panel of the published cue under other averages")
    later = [dict(r, full=r["between"], change=0) for r in rows if r["tag"] in s.LATER]
    g = gains(later)
    print(f"   all dates {g['all_dates']:+.3f}%  per case {g['per_case']:+.3f}%  "
          f"dates of {MIN_DATE}+ {g['primary']:+.3f}% ({g['dates']} dates)")
    print("4. Cases with more than one non-wearer role in the 10 s before the call")
    seqs = s.group(calls, lambda c: c.rec)
    many = [c for c in cases if not one_voice(seqs[c.a.rec], c)]
    print(f"   {len(many)} of {len(cases)}", dict(Counter(panel(c.tag) for c in many)))
    print("   all A calls have IDN 0: not readable from the case list; see local_check.py")
    print("5. Planted effect on the flags that were scored (published pass rule for development)")
    dev = [c for c in cases if c.tag in s.DEV]
    flag = {r["a"]: r["flag"] for r in rows}
    rng = random.Random(seed)
    for lift in (0.0, 0.2, 0.4):
        hits = fails = 0
        for _ in range(tries):
            fake = {c.a.row: int(rng.random() < 0.35 + lift * flag[c.a.row]) for c in dev}
            out = lambda c: fake[c.a.row]
            g = s.gain(s.score(dev, calls, outcome=out))
            b = s.slope(dev, calls, out)
            hits += g >= 2 and b > 0
            fails += g <= 0 or b <= 0
        print(f"   lift {lift:.1f}: 2% gain with positive slope {hits}/{tries}, "
              f"fail condition {fails}/{tries}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", type=Path)
    parser.add_argument("--audit", action="store_true")
    parser.add_argument("--power", action="store_true")
    args = parser.parse_args()
    calls = s.read(args.table)
    cases = cases_of(calls)
    if args.audit:
        main_audit(calls, cases)
    elif args.power:
        main_power(calls, cases)
    else:
        main_retest(calls, cases)


if __name__ == "__main__":
    main()
