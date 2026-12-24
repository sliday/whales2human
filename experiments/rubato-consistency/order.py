"""Does the frozen onset model need the latest duration? See plan.md."""
import itertools
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run import issue, parent  # noqa: E402


def opportunities(recs):
    first = {}
    for rec in sorted(recs):
        if rec[:6] != first.setdefault(rec[:5], rec[:6]):
            continue
        series = recs[rec]
        prior = {}
        for t in series:
            row = issue(prior.values(), t["role"], t["t0"], .3)
            if not isinstance(row, str):
                p, h, a, x, z = row
                old = [c for c in prior.values() if c["role"] == a and c["n"] == x[4]
                       and c["dur"] > 0 and t["t0"] - 60 <= c["t0"] + c["dur"] < prior[p]["t0"]]
                o = max(old, key=lambda c: c["t0"] + c["dur"], default=None)
                reason = "scored"
                if prior[h]["t0"] < prior[p]["t0"] + prior[p]["dur"]:
                    reason = "overlap"
                elif not o:
                    reason = "no O"
                if t["dur"] > 0:
                    yield (t["date"], x, z, math.log(t["dur"]), reason,
                           math.log(o["dur"]) if o else None, (t["line"], p, h, o and o["line"]))
            prior[t["line"]] = t


def error(beta, features, y):
    return (y - sum(b * x for b, x in zip(beta, features))) ** 2


def contrast(values):
    total = math.fsum(values)
    signs = itertools.product((-1, 1), repeat=len(values))
    hits = sum(math.fsum(s * d for s, d in zip(sign, values)) >= total for sign in signs)
    deleted = [(total - d) / (len(values) - 1) for d in values]
    print(f"mean {mean(values):+.9f} omissions [{min(deleted):+.9f}, {max(deleted):+.9f}]",
          f"sign reference {hits}/{2**len(values)}")
    return hits / 2**len(values), min(deleted)


def main():
    rows = list(opportunities(parent.load(Path(sys.argv[1]))))
    if len(rows) != 630:
        raise ValueError("Different onset panel")
    audit = Counter()
    gains, paired = [], defaultdict(list)
    for day in sorted({r[0] for r in rows}):
        train = [r for r in rows if r[0] != day]
        targets = [r[3] for r in train]
        base = parent.ols([r[1] for r in train], targets)
        rich = parent.ols([r[1] + (r[2],) for r in train], targets)
        full = []
        for date, x, z, y, reason, old, lines in rows:
            if date != day:
                continue
            history = error(base, x, y)
            recent = error(rich, x + (z,), y)
            full.append(history - recent)
            audit[reason, "longer" if z > x[1] else "other"] += 1
            if reason == "scored":
                earlier = error(rich, x + (old,), y)
                average = error(rich, x + ((z+old)/2,), y)
                paired[day].append((history, recent, earlier, average, lines))
        gains.append(mean(full))
    if round(mean(gains), 6) != .003601:
        raise ValueError("Different onset fit")
    print("original", len(rows), f"{mean(gains):+.9f}", dict(sorted(audit.items())))
    print("date n history latest earlier pair-mean latest-worse-than-earlier largest-loss (T P H O)")
    scores = []
    for day, group in paired.items():
        means = [mean(col) for col in list(zip(*group))[:4]]
        scores.append(means)
        losses = [(h-o, loc) for _, h, o, _, loc in group if h > o]
        worst, loc = max(losses, default=(0., ()))
        print(day, len(group), *(f"{v:.9f}" for v in means), len(losses), f"{worst:.9f}", loc)
        if "--details" in sys.argv:
            for b, h, o, m, loc in group:
                print("T P H O", *loc, "squared errors", b, h, o, m)
    if len(scores) < 2:
        print("inconclusive")
        return
    b, h, o, m = map(mean, zip(*scores))
    print("equal dates", *(f"{v:.9f}" for v in (b, h, o, m)))
    print("earlier minus latest", end=" ")
    ref, lower = contrast([r[2] - r[1] for r in scores])
    print("pair-mean minus latest", end=" ")
    contrast([r[3] - r[1] for r in scores])
    verdict = "inconclusive"
    if len(scores) >= 5 and h >= o:
        verdict = "recency failed"
    elif len(scores) >= 5 and h < min(b, o, m) and lower > 0 and ref <= .05:
        verdict = "timing lead"
    print(verdict)


if __name__ == "__main__":
    main()
