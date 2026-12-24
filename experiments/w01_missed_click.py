"""W01 against a missed-click rival. Plan: experiments/w01-missed-click-plan.md.

A forecast is missed-click consistent when its trigger gap looks like two
ordinary gaps joined by an unmarked click. Remove those forecasts and rescore
the matched W01 comparison. Eligibility, trigger and peers come from closing.py.
"""
import argparse
import random
from collections import defaultdict
from pathlib import Path
from runpy import run_path
from statistics import mean, median

W01 = run_path(str(Path(__file__).resolve().with_name("closing.py")))


def consistent(g, k):
    """Return (flag, T/B, N/B or None). Trigger gap g[k-1], gap before g[k-2]."""
    t, b = g[k - 1], g[k - 2]
    if len(g) > k:
        n = g[k]
        return (n <= 1.25 * b and 0.8 <= t / (b + n) <= 1.2), t / b, n / b
    return 0.8 <= t / (2 * b) <= 1.2, t / b, None


def forecasts(source, path):
    by_day = defaultdict(list)
    for day, gaps, pace in W01["calls"](source, path):
        by_day[day].append((gaps, pace))
    out = []  # (day, hit, left, flag, tb, nb, reference or None)
    for day, group in sorted(by_day.items()):
        for g, pace in group:
            k = next((i + 1 for i in range(7, len(g)) if g[i] >= .100), None)
            if k is None:
                continue
            hit = len(g) - k <= 2
            elapsed = sum(g[:k])
            peers = []
            for h, other in group:
                if len(h) < k or max(h[7:k]) >= .100:
                    continue
                dt, dp = abs(sum(h[:k]) - elapsed), abs(other - pace)
                if dt <= .100 and dp <= .010:
                    peers.append((dt + 4 * dp, len(h) - k))
            ref = None
            if peers:
                near = sorted(peers, key=lambda x: x[0])[:3]
                ref = mean(left <= 2 for _, left in near)
            flag, tb, nb = consistent(g, k)
            out.append((day, hit, len(g) - k, flag, tb, nb, ref))
    return out


def summary(rows):
    m = [r for r in rows if r[6] is not None]
    o, e = sum(r[1] for r in m), sum(r[6] for r in m)
    return len(m), o, e, (o - e) / len(m) if m else float("nan")


def boot(rows, draws=2000, seed=1):
    by = defaultdict(float)
    for r in rows:
        if r[6] is not None:
            by[r[0]] += r[1] - r[6]
    days = sorted(by)
    rng = random.Random(seed)
    stats = sorted(sum(by[rng.choice(days)] for _ in days) for _ in range(draws))
    return stats[int(.025 * draws)], stats[int(.975 * draws) - 1], len(days)


def report(source, path, decide):
    rows = forecasts(source, path)
    flagged = [r for r in rows if r[3]]
    kept = [r for r in rows if not r[3]]
    print(f"{source}: {len(rows)} forecasts, {sum(r[1] for r in rows)} within two; "
          f"{len(flagged)} missed-click consistent")
    for left in range(4):
        sub = [r for r in rows if min(3, r[2]) == left]
        print(f"  remaining {left}{'+' if left == 3 else ''}: {sum(r[3] for r in sub)}/{len(sub)} consistent")
    print(f"  consistent among hits {sum(r[3] for r in rows if r[1])}/{sum(r[1] for r in rows)}, "
          f"among misses {sum(r[3] for r in rows if not r[1])}/{sum(not r[1] for r in rows)}")
    tb = [r[4] for r in rows]
    nb = [r[5] for r in rows if r[5] is not None]
    print(f"  T/B median {median(tb):.2f}, share in [1.6, 2.4] {sum(1.6 <= x <= 2.4 for x in tb)}/{len(tb)}")
    if nb:
        print(f"  N/B median {median(nb):.2f}, share N <= 1.25 B {sum(x <= 1.25 for x in nb)}/{len(nb)}")
    full, ret = summary(rows), summary(kept)
    print(f"  full matched {full[1]}/{full[0]} vs {full[2]:.2f}, advantage/case {full[3]:.4f}")
    print(f"  kept matched {ret[1]}/{ret[0]} vs {ret[2]:.2f}, advantage/case {ret[3]:.4f}")
    fl, fh, fd = boot(rows)
    kl, kh, kd = boot(kept)
    print(f"  date bootstrap sum(O-E): full [{fl:.2f}, {fh:.2f}] on {fd} dates; "
          f"kept [{kl:.2f}, {kh:.2f}] on {kd} dates")
    fd_days = defaultdict(int)
    for r in flagged:
        if r[6] is not None:
            fd_days[r[0]] += 1
    print(f"  matched consistent forecasts by date: {dict(sorted(fd_days.items()))}")
    if decide:
        share = ret[3] / full[3] if full[3] > 0 else float("nan")
        if fl <= 0:
            verdict = "NO VERDICT (full-set interval includes 0)"
        elif share >= .5 and kl > 0:
            verdict = "RIVAL DOES NOT ACCOUNT FOR THE ADVANTAGE"
        elif ret[3] <= 0 or (share < .5 and kl <= 0):
            verdict = "RIVAL ACCOUNTS FOR THE ADVANTAGE"
        else:
            verdict = "NO VERDICT"
        print(f"  retained share {share:.3f}. Verdict: {verdict}")


def sensitivity(path):
    """Exploratory, added after the frozen verdict was printed. Not in the plan."""
    rows = forecasts("pacific", path)
    full = summary(rows)
    variants = {
        "looser (+/-30%, snap N <= 1.5 B)": lambda r: (
            0.7 <= r[4] / (1 + r[5]) <= 1.3 and r[5] <= 1.5 if r[5] is not None
            else 0.7 <= r[4] / 2 <= 1.3),
        "one or two missed clicks (+/-20%)": lambda r: r[3] or (
            0.8 <= r[4] / (2 + r[5]) <= 1.2 and r[5] <= 1.25 if r[5] is not None
            else 0.8 <= r[4] / 3 <= 1.2),
        "drop any T/B >= 1.6": lambda r: r[4] >= 1.6,
    }
    for name, rule in variants.items():
        kept = [r for r in rows if not rule(r)]
        ret = summary(kept)
        lo, hi, nd = boot(kept)
        print(f"  sensitivity {name}: dropped {len(rows) - len(kept)}, kept matched "
              f"{ret[1]}/{ret[0]} vs {ret[2]:.2f}, adv/case {ret[3]:.4f} "
              f"({ret[3] / full[3]:.2f} of full), bootstrap [{lo:.2f}, {hi:.2f}] on {nd} dates")


def trigger(g):
    return next((i + 1 for i in range(7, len(g)) if g[i] >= .100), None)


def posthoc(path):
    """Post hoc after review: positive control, lattice test, date omission."""
    import math
    calls = list(W01["calls"]("pacific", path))
    # 1. Plant one omission in calls that never trigger: fuse gaps i and i+1
    # (the deleted click is click i+2, at least click ten, never the last).
    planted = 0
    fired = defaultdict(list)  # after-click (True/False) -> [(flag, T/B)]
    for day, g, pace in calls:
        if trigger(g) is not None:
            continue
        for i in range(8, len(g) - 1):
            h = g[:i] + [g[i] + g[i + 1]] + g[i + 2:]
            planted += 1
            k = trigger(h)
            if k == i + 1:
                flag, tb, _ = consistent(h, k)
                fired[len(h) > k].append((flag, tb))
    n_f = sum(map(len, fired.values()))
    print(f"  posthoc control: {planted} planted omissions in {sum(trigger(g) is None for _, g, _ in calls)} "
          f"untriggered calls, {n_f} create a trigger at the fused gap")
    for after, xs in sorted(fired.items()):
        print(f"    {'click follows' if after else 'fused gap is last'}: flag fires "
              f"{sum(f for f, _ in xs)}/{len(xs)}, median T/B {median(t for _, t in xs):.2f}")
    # 2. Intermittent dropout puts T and N on multiples of the local pace L
    # (median of the three gaps before the trigger). Mean cos(2 pi r) is near 1
    # on a lattice and near 0 for a continuous ratio.
    by = defaultdict(list)
    for day, g, pace in calls:
        k = trigger(g)
        if k is None:
            continue
        lp = median(g[k - 4:k - 1])
        by[day].append(("T", g[k - 1] / lp))
        if len(g) > k:
            by[day].append(("N", g[k] / lp))
    for kind in ("T", "N"):
        vals = [(d, math.cos(2 * math.pi * r)) for d, xs in by.items() for t, r in xs if t == kind]
        days = sorted({d for d, _ in vals})
        rng = random.Random(1)
        per = {d: [c for e, c in vals if e == d] for d in days}
        stats = []
        for _ in range(2000):
            pick = [c for d in (rng.choice(days) for _ in days) for c in per[d]]
            stats.append(mean(pick))
        stats.sort()
        near = sum(abs(r - round(r)) <= .1 for xs in by.values() for t, r in xs if t == kind)
        print(f"  posthoc lattice {kind}/L: n {len(vals)}, mean cos {mean(c for _, c in vals):+.3f} "
              f"[{stats[50]:+.3f}, {stats[1949]:+.3f}], within 0.1 of an integer {near} (uniform 20%)")
    # 3. Leave one date out, kept set; share of O-E from forecasts ending on the trigger.
    rows = forecasts("pacific", path)
    kept = [r for r in rows if not r[3]]
    full = summary(rows)
    worst = min((summary([r for r in kept if r[0] != d])[3], d)
                for d in sorted({r[0] for r in kept if r[6] is not None}))
    print(f"  posthoc leave-one-date-out, kept set: lowest advantage/case {worst[0]:.4f} "
          f"without {worst[1]} ({worst[0] / full[3]:.2f} of full)")
    m = [r for r in rows if r[6] is not None]
    z = [r for r in m if r[2] == 0]
    print(f"  posthoc matched forecasts ending on the trigger: {len(z)}/{len(m)}, "
          f"sum(O-E) {sum(r[1] - r[6] for r in z):.2f} of {sum(r[1] - r[6] for r in m):.2f}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pacific", type=Path, required=True)
    ap.add_argument("--galapagos", type=Path)
    ap.add_argument("--dominica", type=Path)
    ap.add_argument("--sensitivity", action="store_true",
                    help="exploratory variants added after the frozen result")
    ap.add_argument("--posthoc", action="store_true",
                    help="checks added after the blind review")
    a = ap.parse_args()
    report("pacific", a.pacific, True)
    if a.sensitivity:
        sensitivity(a.pacific)
    if a.posthoc:
        posthoc(a.pacific)
    if a.galapagos:
        report("galapagos", a.galapagos, False)
    if a.dominica:
        report("dominica", a.dominica, False)
