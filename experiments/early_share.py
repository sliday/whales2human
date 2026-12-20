"""At a steady return, forecast the fraction of opening time before click three."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import accumulate, product
from math import ceil, log
from pathlib import Path
from runpy import run_path

import numpy as np

HERE = Path(__file__).resolve().parent
beat = run_path(str(HERE / "steady_beat.py"))
motion = run_path(str(HERE / "late_return.py"))
S = beat["S"]


def share(c):
    return sum(c.gaps[:2]) / c.span


def features(p, q, a, start, calls, sensors, lead):
    x, fs = sensors
    k = ceil((a.start - lead*S) * fs / S) - 1
    j = k - round(2*fs)
    if j < 0 or k >= len(x) or not np.isfinite(x[j:k+1]).all():
        return None
    counts = Counter(c.role for c in calls if a.start - 10*S <= c.start < a.start)
    return (share(p), share(q), log(p.span/S), log(q.span/S), log(a.span/S),
            (q.start-p.start)/S, (start-q.start)/S, (start-a.start)/S,
            counts["A"], counts["B"], *x[k], *(x[k] - x[j]))


@dataclass(frozen=True)
class Trial:
    case: object
    x: tuple
    separated: bool
    distinct: bool

    @property
    def tag(self):
        return self.case.r.tag

    @property
    def rows(self):
        c = self.case
        return c.p.row, c.q.row, c.a.row, c.r.row


def collect(root, records, cases):
    by_tag, groups = defaultdict(list), [[], []]
    for c in cases:
        if c.steady and c.a:
            by_tag[c.r.tag].append(c)
    for tag, rows in by_tag.items():
        if tag == "133a":
            print("clock exclusion", tag, len(rows))
            continue
        data = motion["sensors"](root, tag)
        for c in rows:
            q, a = c.q, c.a
            separated = q.start + sum(q.gaps) < a.start and all(
                abs(u-v) > beat["TOL"] for u in accumulate(q.gaps[:4], initial=q.start)
                for v in accumulate(a.gaps[:4], initial=a.start))
            distinct = c.stable and a.pulse is not None and abs(a.pulse-q.pulse) > .2 + 1e-10
            for lead, group in enumerate(groups):
                x = features(c.p, q, a, c.r.start, records[tag, c.r.rec], data, lead)
                if x is None:
                    print("missing motion", tag, c.r.row, lead)
                else:
                    group.append(Trial(c, x, separated, distinct))
    return groups


def predict(train, test):
    if {r.tag for r in train} & {r.tag for r in test}:
        raise ValueError("Recording dates must be disjoint")
    x = np.array([r.x for r in train + test])
    ref = x[:len(train)]
    sd = ref.std(axis=0)
    z = (x - ref.mean(axis=0)) / np.where(sd > 0, sd, 1)
    y = np.array([(share(t.case.r) - share(t.case.q), share(t.case.a)) for t in train])
    design = np.column_stack((np.ones(len(z)), z))
    fit = design[:len(train)]
    penalty = np.diag([0] + [5] * z.shape[1])
    beta = np.linalg.solve(fit.T @ fit + penalty, fit.T @ y)
    return design[len(train):] @ beta


def forecasts(dev, later):
    results = {}
    for tag in dict.fromkeys(t.tag for t in dev + later):
        train = [t for t in dev if t.tag != tag]
        test = [t for t in dev + later if t.tag == tag]
        for t, (change, expected) in zip(test, predict(train, test), strict=True):
            results[t] = (t.x[1] + change, expected)
    return results


def donors(t, group):
    a = t.case.a
    for other in group:
        b = other.case.a
        if (b.rec == a.rec and set(t.rows).isdisjoint(other.rows)
                and 10*abs(b.span-a.span) <= a.span):
            yield share(b)


def evaluate(label, rows, fits, details=False, controls=False):
    daily, alternatives = defaultdict(list), defaultdict(list)
    if not rows:
        print(label, "no cases")
        return
    for t in rows:
        base, expected = fits[t]
        y = share(t.case.r)
        z = share(t.case.a) - expected
        update = base + .10*z
        losses = [(v-y)**2 for v in (t.x[1], sum(t.x[:2])/2, base, update)]
        gain = losses[2] - losses[3]
        daily[t.tag].append((*losses, gain, 2*z*(y-base), z*z))
        if controls:
            other = [(base + .10*(h-expected) - y)**2 for h in donors(t, rows)]
            if other:
                alternatives[t.tag].append((losses[3], np.mean(other)))
        if details:
            print("case", label, t.tag, *t.rows, y, base, expected, z, update, gain,
                  int(t.separated), int(t.distinct))
    means = np.array([np.mean(group, axis=0) for group in daily.values()])
    if controls:
        for tag, values in zip(daily, means):
            print("date", tag, len(daily[tag]), *values[:5])
        if alternatives:
            print("matched", label, sum(map(len, alternatives.values())), len(alternatives),
                  *np.mean([np.mean(v, axis=0) for v in alternatives.values()], axis=0))
        else:
            print("matched", label, 0)
    scores = means.mean(axis=0)
    print("summary", label, len(rows), len(daily), *scores[:5])
    savings = means[:, 4]
    w = np.clip(scores[5]/(2*scores[6]), 0, 1) if scores[6] else 0.
    print("ceiling", label, w, w*scores[5] - w*w*scores[6])
    if len(daily) > 1:
        omit = (savings.sum()-savings)/(len(daily)-1)
        tail = np.mean([np.dot(sign, savings) >= savings.sum()-1e-14
                        for sign in product((-1, 1), repeat=len(daily))])
        print("omit", label, min(omit), max(omit), "sign", tail)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    records = beat["read"](args.root)
    cases = beat["select"](records, beat["conflicts"](records), beat["DEV"] + beat["LATER"], True, False)
    print("Scores: Q, mean, baseline, update, saving. Matched: update, substituted.")
    for lead, rows in enumerate(collect(args.root, records, cases)):
        dev = [t for t in rows if t.tag in beat["DEV"]]
        later = [t for t in rows if t.tag in beat["LATER"]]
        fits = forecasts(dev, later)
        for name, group in (("development", dev), ("later", later)):
            if lead:
                evaluate(name+"-earlier", group, fits)
                continue
            evaluate(name, group, fits, args.details, True)
            for flag in ("separated", "distinct"):
                evaluate(name+"-"+flag, [t for t in group if getattr(t, flag)], fits)
        if not lead:
            reduced = [t for t in dev if t.tag != "061b"]
            evaluate("without-061b", reduced, forecasts(reduced, []))


if __name__ == "__main__":
    main()
