"""T-2126. Separate the movement term from the recent depths. See movement-plan.md."""

import argparse
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import pairwise, permutations, product
from pathlib import Path
from statistics import fmean, pstdev

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as s

U = s.SEC
EPS = 1e-9
OLD = {day: {a: 0, b: shift} for day, (a, b, shift) in s.PAIRS.items()}
NEW = {
    "2003-07-16": {"sw03_197a": 0, "sw03_197b": 4644},
    "2003-07-25": {"sw03_206a": 0, "sw03_206c": 4423},
    "2003-09-10": {"sw03_253a": 0, "sw03_253b": 582.55, "sw03_253c": 2363.91},
    "2014-04-16": {"sw14_106a": 0, "sw14_106b": 12898},
    "2014-04-24": {"sw14_114a": 0, "sw14_114b": 4286},
    "2015-04-10": {"sw15_100a": 0, "sw15_100b": 2751},
}
LINKS = {"2015-04-01": "2014-04-29", "2015-03-31": "2015-03-19", "2015-04-10": "2014-04-24"}
# T-1953 estimated releases. Shift the pressure clock on 091a.
CUT = {
    "sw14_106a": 30625,
    "sw14_106b": 32120,
    "sw14_114b": 23360,
    "sw14_119a": 33440,
    "sw14_119b": 31580,
    "sw15_061b": 26800,
    "sw15_061c": 21860,
    "sw15_078a": 35570,
    "sw15_090b": 32480,
    "sw15_091a": 31531.23,
    "sw15_091b": 29540,
    "sw15_100b": 33920,
}


def read(path):
    return s.read(path, (tag for group in NEW.values() for tag in group))


def clocks(group, stress=0):
    for day, offsets in group.items():
        if day in OLD:
            shift = 60 if day.startswith("2010") else 15
        else:
            shift = 15 if day == "2003-09-10" else 60 if day.startswith("2003") else 3600
        delta = (499 if day == "2003-07-16" else 0) if stress == "ward" else stress * shift
        times = {tag: round(val * U) + (delta * U if val else 0) for tag, val in offsets.items()}
        for a, b in permutations(times, 2):
            yield day, a, b, times[a] - times[b]


def screen(tracks, group, stress=0, admit=False):
    decisions = {}
    for day, a, b, shift in clocks(group, stress):
        for j in range(len(tracks[b].opens)):
            f = s.issue(day, tracks[a], tracks[b], j, shift, admit)
            decisions[b, j, a] = f
    return decisions


def margin(tracks, f):
    stop = tracks[f.a].opens[f.i].start / U + 180
    if f.history is not None:
        stop = max(stop, tracks[f.a].opens[f.history].start / U + 1200)
    ends = {f.a: stop, f.b: tracks[f.b].opens[f.j].start / U + 1200}
    return [CUT[tag] - end for tag, end in ends.items() if tag in CUT]


@dataclass(frozen=True)
class Prediction:
    day: str
    b: str
    j: int
    legs: tuple
    prior: float
    own: float
    usual: float
    depth: float
    move: float
    beat: float
    earlier: float | None

    @property
    def h(self):
        return self.own + self.depth

    @property
    def full(self):
        return self.h + self.move

    @property
    def conflict(self):
        return self.depth * self.move < 0

    @property
    def current(self):
        return all(f.history == f.i for f in self.legs)

    @property
    def opposite(self):
        return self.h - ((self.depth > 0) - (self.depth < 0)) * abs(self.move)


def movement(tr, i):
    return (tr.opens[i].movement - tr.opens[i - 1].movement) / 8


def combine(tracks, decisions):
    """All predictors here can be built from the two or three prefixes at decision."""
    groups = defaultdict(list)
    for (b, j, _), f in decisions.items():
        if isinstance(f, s.Forecast):
            groups[b, j].append(f)
    out = {}
    for (b, j), legs in sorted(groups.items()):
        tr = tracks[b]
        now = tr.opens[j].start + 180 * U
        prior = [tr.target(x) for x in tr.opens[:j] if x.start + 1200 * U <= now]
        last = legs[0].last
        usual = legs[0].own + (fmean([y for y in prior if y is not None][-3:]) - last) / 4
        depth = []
        for f in legs:
            a = tracks[f.a]
            layer = a.target(a.opens[f.history]) if f.history is not None else last
            depth.append((layer - last) / 4)
        older = [movement(tracks[f.a], f.i - 1) for f in legs if f.i > 1]
        pred = Prediction(
            legs[0].day,
            b,
            j,
            tuple(legs),
            last,
            legs[0].own,
            usual,
            fmean(depth),
            fmean(movement(tracks[f.a], f.i) for f in legs),
            50 * fmean(f.cue for f in legs),
            fmean(older) if len(older) == len(legs) else None,
        )
        if abs(pred.full - fmean(f.base for f in legs)) > EPS:
            raise ValueError("F disagrees with original code")
        out[b, j] = pred
    return out


def evaluate(tracks, predictions):
    """Only now reveal the target and the impossible future control."""
    rows = []
    for (b, j), p in predictions.items():
        op = tracks[b].opens[j]
        y = tracks[b].target(op)
        later = []
        for f in p.legs:
            a = tracks[f.a]
            # On A's clock, B began f.lag after the chosen opening.
            end = a.opens[f.i].start + f.lag + 1200 * U
            k = next((k for k, x in enumerate(a.opens) if x.start > end), None)
            if k is not None:
                later.append(movement(a, k))
        future = fmean(later) if len(later) == len(p.legs) else None
        rows.append((p, y, future))
    return rows


def signs(x):
    return (x > EPS) - (x < -EPS)


def by_day(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[row[0].day].append(row)
    return groups


def gain(r):
    p, y, _ = r
    return abs(y - p.h) - abs(y - p.full)


def mean(rows, measure):
    return fmean(fmean(map(measure, block)) for block in by_day(rows).values())


def show(label, rows):
    if not rows:
        print(label, "0")
        return

    def errors(r):
        p, y, _ = r
        return [
            abs(y - v)
            for v in (p.prior, p.own, p.usual, p.own + p.move, p.h, p.full, p.full + p.beat, p.opposite)
        ]

    costs = [mean(rows, lambda r, i=i: errors(r)[i]) for i in range(8)]
    counts = Counter(signs(gain(r)) for r in rows)
    print(
        label,
        len(rows),
        len(by_day(rows)),
        *(counts[s] for s in (1, 0, -1)),
        *(round(x, 6) for x in costs),
        round(mean(rows, gain), 6),
    )


def summarize(rows):
    groups = by_day(rows)
    for day, block in groups.items():
        show(day, block)
    g = {day: fmean(map(gain, block)) for day, block in groups.items()}
    linked = defaultdict(list)
    for d, x in g.items():
        linked[LINKS.get(d, d)].append(x)
    print("equal-case gain", round(fmean(map(gain, rows)), 6))
    print("deletion gains", {d: round(fmean(x for k, x in g.items() if k != d), 6) for d in g})
    print("date and linked tails", s.flips(list(g.values())), s.flips(list(map(fmean, linked.values()))))
    for label, rule in (
        ("conflict", lambda p: p.conflict),
        ("current", lambda p: p.current),
        ("waiting", lambda p: not p.current),
    ):
        part = [r for r in rows if rule(r[0])]
        show(label, part)
        if label == "conflict":
            print("conflicts by date (n, toward, gain)")
            for day, group in by_day(part).items():
                print(
                    day,
                    len(group),
                    sum((y - p.h) * p.move > 0 for p, y, _ in group),
                    round(fmean(map(gain, group)), 6),
                )
    for label, substitute in (("older", lambda r: r[0].earlier), ("future", lambda r: r[2])):
        part = [r for r in rows if substitute(r) is not None]
        if part:
            show(label + "-common", part)
            print(
                label,
                "substitute error",
                round(mean(part, lambda r, sub=substitute: abs(r[1] - r[0].h - sub(r))), 6),
            )
        else:
            print(label, "0")


def matches(a, b, f, displacement, marks=None, *, indices=False):
    """Signed differences (B minus A) at matched starts. Every B mark must be observable."""
    op = a.opens[f.i]
    marks = op.marks if marks is None else marks
    stop = b.opens[f.j].start + 180 * U
    shift = b.opens[f.j].start - f.lag - op.start + displacement * U
    found = set()
    for i, x in enumerate(marks[:-5]):
        u = x + shift
        lo = bisect_left(b.t, u - 2_500_000)
        hi = min(len(b.t) - 5, bisect_right(b.t, u + 2_500_000))
        if lo >= hi:
            continue
        d = [y - x for x, y in pairwise(marks[i : i + 6])]
        if min(d) < U // 5 or max(d) > 3 * U or pstdev(d) <= 25000:
            continue
        for k in range(lo, hi):
            if b.t[k + 5] <= stop and all(
                abs(b.t[k + j + 1] - b.t[k + j] - gap) <= 2000 for j, gap in enumerate(d)
            ):
                found.add((bisect_left(a.t, x), k) if indices else b.t[k] - u)
    return found


def arrival_check(tracks, decisions, admitted):
    for displacement in [0, -60, 60]:
        detected = Counter()
        leads = Counter()
        clean = 0
        for key, f in admitted.items():
            if isinstance(f, str):
                continue
            delays = matches(tracks[f.a], tracks[f.b], f, displacement)
            if delays:
                detected[f.day] += 1
                leads[tuple(sorted({signs(d) for d in delays}))] += 1
                clean += isinstance(decisions[key], s.Forecast)
        print(
            "match",
            displacement,
            sum(detected.values()),
            dict(detected),
            "lag signs",
            dict(leads),
            "clean",
            clean,
        )
        if displacement == 0 and clean:
            raise ValueError("A six-mark candidate evaded the five-mark exclusion")


def plant(rows, beat=False):
    """Three sensitivity diagnostics. Residual surrogates on the same cases, never test data."""
    groups = by_day(rows)
    draws = 10000
    flips = np.array(list(product([-1, 1], repeat=len(groups))))
    for method in ["rotate", "shuffle"]:
        rng = np.random.default_rng(2126)
        table = []
        for day in sorted(groups):
            cases = sorted(groups[day], key=lambda r: (r[0].b, r[0].j))
            residual = np.array([y - (p.full if beat else p.h) for p, y, _ in cases])
            correction = np.array([p.beat if beat else p.move for p, _, _ in cases])
            n = len(cases)
            if method == "rotate":
                ix = (np.arange(n) + rng.integers(n, size=(draws, 1))) % n
            else:
                ix = rng.permuted(np.tile(np.arange(n), (draws, 1)), axis=1)
            table.append((residual[ix], correction))
        for scale in [0, 1, 2]:
            results = []
            for noise, adjustment in table:
                err = noise + scale * adjustment
                results.append((np.abs(err) - np.abs(err - adjustment)).mean(axis=1))
            gains = np.column_stack(results)
            means = gains.mean(axis=1)
            tails = ((gains @ flips.T) / len(groups) >= means[:, None] - EPS).mean(axis=1)
            passed = (means >= 1) & (tails <= 0.05) & (gains.sum(axis=1) > gains.max(axis=1))
            print(
                "plant",
                "beat" if beat else "move",
                method,
                scale,
                round(means.mean(), 4),
                int(passed.sum()),
                "/",
                draws,
            )


def overview(tracks, group, cases=False):
    decisions = screen(tracks, group)
    print("directed", dict(Counter("issued" if isinstance(f, s.Forecast) else f for f in decisions.values())))
    pred = combine(tracks, decisions)
    print("sources per prediction", dict(Counter(len(p.legs) for p in pred.values())))
    all_rows = evaluate(tracks, pred)
    rows = [r for r in all_rows if r[1] is not None]
    print(
        "missing targets",
        len(all_rows) - len(rows),
        "gain limits",
        *(
            round(mean(all_rows, lambda r, sign=sign: gain(r) if r[1] is not None else sign * abs(r[0].move)), 6)
            for sign in [-1, 1]
        ),
    )
    if cases:
        print("local B and A openings, D M H F Y gain F+beat")
        for r in all_rows:
            p, y, _ = r
            if y is None:
                print(
                    "missing",
                    p.b,
                    p.j + 1,
                    "contributors",
                    len(p.legs),
                    "M and beat",
                    round(p.move, 6),
                    round(p.beat, 6),
                )
                continue
            print(
                "case",
                p.b,
                p.j + 1,
                ",".join(f"{f.a}/{f.i + 1}" for f in p.legs),
                *(round(x, 6) for x in (p.depth, p.move, p.h, p.full, y, gain(r), p.full + p.beat)),
            )
    print(
        "beat wins ties losses",
        dict(Counter(signs(abs(y - p.full) - abs(y - p.full - p.beat)) for p, y, _ in rows)),
    )
    print("label n dates wins ties losses prior O usual O+M H F F+beat opposite gain")
    show("all", rows)
    summarize(rows)
    for day in group:
        print(
            day,
            "directed",
            dict(
                Counter(
                    "issued" if isinstance(f, s.Forecast) else f
                    for (b, _, _), f in decisions.items()
                    if b in group[day]
                )
            ),
        )
    for stress in [-1, 1] if group == OLD else [-1, 1, "ward"]:
        other = combine(tracks, screen(tracks, group, stress))
        show("clock " + str(stress), [r for r in evaluate(tracks, other) if r[1] is not None])
        print(
            "clock lost gained changed A/history",
            len(pred.keys() - other.keys()),
            len(other.keys() - pred.keys()),
            sum(
                other[k].legs != pred[k].legs
                and [(f.a, f.i, f.history) for f in pred[k].legs]
                != [(f.a, f.i, f.history) for f in other[k].legs]
                for k in pred.keys() & other.keys()
            ),
        )
    admitted = screen(tracks, group, admit=True)
    show("admit", [r for r in evaluate(tracks, combine(tracks, admitted)) if r[1] is not None])
    arrival_check(tracks, decisions, admitted)
    for label, screen_result in (("main", decisions), ("admit", admitted)):
        margins = {k: margin(tracks, f) for k, f in screen_result.items() if isinstance(f, s.Forecast)}
        keep = {k: screen_result[k] for k, ms in margins.items() if not ms or min(ms) > 30}
        print(
            label,
            "known releases per direction",
            dict(Counter(map(len, margins.values()))),
            "flagged",
            len(margins) - len(keep),
        )
        show(label + "-release", [r for r in evaluate(tracks, combine(tracks, keep)) if r[1] is not None])
    plant(rows)
    if group == OLD:
        plant(rows, beat=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clicks", type=Path)
    parser.add_argument("--cases", action="store_true")
    args = parser.parse_args()
    tracks = read(args.clicks)
    for name, group in (("original", OLD), ("extension", NEW)):
        print(name)
        overview(tracks, group, args.cases)
