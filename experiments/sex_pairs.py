"""T-196. Test same-sex updates on the next observed day in two social units."""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from itertools import combinations, product
from pathlib import Path
from statistics import fmean, median

from later_repertoire import clean, load, weights


# Field accounts, not acoustic classifications. See sex-pairs-plan.md.
UNITS = {"F": "5130 5560 5561 5563 5722 5703 5727".split(),
         "U": "5151 5562 6058 6035".split()}
MALE = {"5703", "5727", "6035"}
YOUNG = MALE | {"6058"}


def rate(calls, prior=.5, k=2):
    return (sum(len(c.gaps) == 4 for c in calls) + k * prior) / (len(calls) + k)


@dataclass
class Forecast:
    b: str
    day: date
    p: float
    q: dict
    r: dict

    def mix(self, values):
        return .75 * self.p + .25 * fmean(values)

    def gated(self, labels, same=True):
        # Retain each excluded companion's own prior and its original weight.
        def use_today(a):
            matches_b = (a in labels) == (self.b in labels)
            return matches_b == same

        return self.mix(self.r[a] if use_today(a) else self.q[a] for a in self.q)

    def predictions(self):
        before, after = self.mix(self.q.values()), self.mix(self.r.values())
        return dict(own=self.p, prior=before, all=after, half=(before + after) / 2,
                    other=self.gated(MALE, False), stage=self.gated(YOUNG),
                    sex=self.gated(MALE))

    def same_sex(self, a):
        return (a in MALE) == (self.b in MALE)


def issue(calls):
    calendar = defaultdict(list)
    for c in calls:
        calendar[c.whale, c.day].append(c)
    for (b, day), today in calendar.items():
        files = {c.rec for c in today}
        shared = defaultdict(list)
        for c in calls:
            if c.whale != b and c.unit == today[0].unit and c.day == day and c.rec in files:
                shared[c.whale].append(c)
        if not shared:
            continue
        past = [c for c in calls if c.day < day and c.unit == today[0].unit]
        p = rate(today, rate([c for c in past if c.whale == b]), 4)
        unit = rate([c for c in past if c.whale != b])
        q = {a: rate([c for c in past if c.whale == a], unit, 5) for a in shared}
        r = {a: rate(shared[a], q[a], 5) for a in shared}
        yield Forecast(b, day, p, q, r), shared


@dataclass
class Trial:
    forecast: Forecast
    target: date
    hits: int
    n: int
    predictions: dict

    def error(self, prediction):
        return (prediction - self.hits / self.n) ** 2

    def saving(self, reference="all"):
        return self.error(self.predictions[reference]) - self.error(self.predictions["sex"])


def follow(calls):
    calendar = defaultdict(lambda: defaultdict(list))
    for c in calls:
        calendar[c.whale][c.day].append(c)
    scored, missing, shared_files = [], [], set()
    for f, shared in issue(calls):
        shared_files.update((c.day, c.rec) for group in shared.values() for c in group)
        days = calendar[f.b]
        target = min((d for d in days if d > f.day), default=None)
        if target is None:
            missing.append((f.b, f.day.isoformat()))
            continue
        later = days[target]
        scored.append(Trial(f, target, sum(len(c.gaps) == 4 for c in later),
                            len(later), f.predictions()))
    total = sum(map(len, calendar.values()))
    issued = len(missing) + len(scored)
    print("calls clicks dates whales shared-files", len(calls),
          sum(len(c.gaps) + 1 for c in calls), len({c.day for c in calls}),
          len(calendar), len(shared_files))
    print("B-days alone issued missing scored", total, total-issued, issued,
          len(missing), len(scored), missing)
    return sorted(scored, key=lambda t: (t.target, t.forecast.b))


def mean_save(group, reference="all"):
    return sum(w * t.saving(reference) for w, t in zip(weights(group), group))


def relabel(group):
    """Every allocation with the original number of males in each unit."""
    choices = [list(combinations(ids, len(MALE.intersection(ids)))) for ids in UNITS.values()]
    observed = mean_save(group)
    tail = within = within_tail = 0
    weighted = list(zip(weights(group), group))
    for f, u in product(*choices):
        male = set(f + u)
        gain = sum(w * (t.error(t.predictions["all"]) - t.error(t.forecast.gated(male)))
                   for w, t in weighted)
        extreme = gain >= observed - 1e-12
        tail += extreme
        if male <= YOUNG:  # all three observed males are young
            within += 1
            within_tail += extreme
    print("tail/all, within-stage tail/all", tail, len(choices[0])*len(choices[1]),
          within_tail, within)


def summary(group, name):
    scores = {key: sum(w * t.error(t.predictions[key]) for w, t in zip(weights(group), group))
              for key in group[0].predictions}
    print(name, "n dates gain", len(group), len({t.target for t in group}),
          f"{mean_save(group):+.8f}", "MSE", " ".join(f"{k}={v:.8f}" for k, v in scores.items()))


def challenge(group):
    # Bound improvements from partially retaining cross-sex updates.
    # For all + x*(sex-all), saving = 2*x*linear - x*x*quadratic.
    linear = quadratic = 0.
    by_context = defaultdict(list)
    for w, t in zip(weights(group), group):
        f = t.forecast
        step = t.predictions["sex"] - t.predictions["all"]
        linear += w * step * (t.hits / t.n - t.predictions["all"])
        quadratic += w * step**2
        match = {f.same_sex(a) for a in f.q}
        context = "both" if len(match) == 2 else ("same" if True in match else "other")
        by_context[context].append(t)
    x = max(0., min(1., linear / quadratic)) if quadratic else 0.
    print(f"oracle fraction {x:.8f} max gain {2*x*linear - x*x*quadratic:.8f}")
    for context, subset in sorted(by_context.items()):
        summary(subset, context)
    for male in (False, True):
        summary([t for t in group if (t.forecast.b in MALE) == male],
                "male B" if male else "female B")
    for unit, ids in UNITS.items():
        subset = [t for t in group if t.forecast.b in ids]
        if subset:
            summary(subset, unit)
    drops = [(mean_save([t for t in group if t.forecast.day != d]), d.isoformat())
             for d in {t.forecast.day for t in group}]
    print("without issue date, extremes", min(drops), max(drops))


def report(group, details):
    summary(group, "primary")
    lags = [(t.target - t.forecast.day).days for t in group]
    print("target fives, calls, lag min median max, cross-boundary",
          sum(t.hits for t in group), sum(t.n for t in group),
          min(lags), median(lags), max(lags),
          sum(t.forecast.day.year < 2008 <= t.target.year for t in group))
    print("B and companion sexes by forecast", Counter(
        ("M" if t.forecast.b in MALE else "F") + "/" +
        "".join(sorted({"M" if a in MALE else "F" for a in t.forecast.q}))
        for t in group))
    changed = [t for t in group if not all(t.forecast.same_sex(a) for a in t.forecast.q)]
    print("opposite present, dates, improved, worse, predictions differing from stage",
          len(changed), len({t.target for t in changed}),
          sum(t.saving() > 1e-12 for t in group), sum(t.saving() < -1e-12 for t in group),
          sum(abs(t.predictions["sex"] - t.predictions["stage"]) > 1e-12 for t in group))
    both = [t for t in changed if any(t.forecast.same_sex(a) for a in t.forecast.q)]
    print("both present, same-sex and stage rules differ",
          sum(abs(t.predictions["sex"] - t.predictions["stage"]) > 1e-12 for t in both))
    if both:
        for same in (True, False):
            mse = 0
            for w, t in zip(weights(both), both):
                f = t.forecast
                mse += w * t.error(f.mix(v for a, v in f.r.items() if f.same_sex(a) == same))
            print("both present n dates, same group only, MSE", len(both),
                  len({t.target for t in both}), same, f"{mse:.8f}")
    for label, key in [("target", lambda t: t.target), ("B", lambda t: t.forecast.b)]:
        for k in sorted({key(t) for t in group}):
            keep = [t for t in group if key(t) == k]
            rest = [t for t in group if key(t) != k]
            print(label, k, len(keep),
                  f"gain {mean_save(keep):+.8f} without {mean_save(rest):+.8f}",
                  f"vs prior {mean_save(keep, 'prior'):+.8f} without {mean_save(rest, 'prior'):+.8f}")
    challenge(group)
    relabel(group)
    summary([t for t in group if (t.target-t.forecast.day).days <= 30], "short")
    if details:
        print("B issue target A:Q>R fives/n", *group[0].predictions, "all_err sex_err gain")
        for t in group:
            f = t.forecast
            donors = ",".join(f"{a}:{f.q[a]:.5f}>{f.r[a]:.5f}" for a in sorted(f.q))
            errors = [t.error(t.predictions[k]) for k in ("all", "sex")]
            print(f.b, f.day, t.target, donors, f"{t.hits}/{t.n}",
                  *(f"{v:.8f}" for v in [*t.predictions.values(), *errors, t.saving()]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--early-only", action="store_true")
    args = parser.parse_args()
    known, _ = load(args.folder)
    selected = [c for c in known if c.whale in UNITS.get(c.unit, ())]
    for tolerance in (0, 2000):
        kept = clean(known, tolerance)
        calls = [c for c in kept if c.whale in UNITS.get(c.unit, ())]
        print("tolerance us, outside roster, removed keys", tolerance,
              len(known)-len(selected), sorted({c.key for c in selected}-{c.key for c in calls}))
        if args.early_only:
            calls = [c for c in calls if c.day.year < 2008]
        trials = follow(calls)
        for late in ([False] if args.early_only else [False, True]):
            group = [t for t in trials if (t.target.year >= 2008) == late]
            print("late" if late else "early")
            if tolerance:
                summary(group, "near-copy check")
            else:
                report(group, args.details)


if __name__ == "__main__":
    main()
