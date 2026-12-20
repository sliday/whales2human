"""T02. Compare opening shapes at the first click of a recorded return."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import accumulate, product
from pathlib import Path
from statistics import mean, median

S = 1_000_000_000
TOL = 2_000_000
DEV = ["106a", "114b", "119b", "061b", "078a", "085a", "090a"]
LATER = ["091a", "097a", "100b", "103a", "115b", "133a", "134a"]
TABLE = "dswp-2014-2016-retagged-maor-2025.csv"
SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


@dataclass(frozen=True)
class Call:
    row: int
    tag: str
    rec: str
    role: str
    start: int
    length: int
    gaps: tuple
    pulse: float | None

    def usable(self):
        return len(self.gaps) >= 4 and all(15_000_000 <= g <= 600_000_000 for g in self.gaps[:4])

    @property
    def span(self):
        return sum(self.gaps[:4])

    @property
    def shape(self):
        return tuple(g/self.span for g in self.gaps[:4])


def pulse(r, length):
    values = [float(r[f"IPI{i}"] or 0) for i in range(1, min(length, 5)+1)]
    values = [v for v in values if 0 < v < 65535]
    if len(values) >= 3:
        m = median(values)
        if sum(abs(v-m) <= .1 + 1e-10 for v in values) >= 3:
            return m


def read(root):
    path = root / TABLE
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError(f"Expected the S19A release of {TABLE}")
    records, wearers = defaultdict(list), defaultdict(list)
    with path.open(newline="") as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            tag = r["Tag"][2:]
            n = int(r["nClicks"])
            role = {("1.0", True): "B", ("0.0", False): "A"}.get(
                (r["Focal"], r["Whale"] == "1"), "?")
            gaps = tuple(round(float(r[f"ICI{k}"])*S) for k in range(1, min(n, 41)))
            c = Call(i, tag, r["REC"], role, round(float(r["TsTo"])*S), n, gaps, pulse(r, n))
            records[tag, c.rec].append(c)
            if role == "B" and n <= 41:
                wearers[tag[:3], n].append(c)
    disputed = set()
    for group in wearers.values():
        for i, a in enumerate(group):
            for b in group[:i]:
                if a.tag != b.tag and all(abs(x-y) <= TOL for x, y in zip(a.gaps, b.gaps)):
                    disputed.update((a.row, b.row))
    return records, disputed


def difference(q, r):
    moved = [y > x for x, y in zip(q.shape, r.shape)]

    def share(call, delta):
        perturbed = [g + (delta if up else -delta) for up, g in zip(moved, call.gaps)]
        return sum(g for up, g in zip(moved, perturbed) if up) / sum(perturbed)

    return share(r, 0) - share(q, 0), max(0, share(r, -TOL) - share(q, TOL))


@dataclass(frozen=True)
class Case:
    p: Call
    q: Call
    r: Call
    a: Call | None
    steady: bool
    change: float
    bound: float
    same_length: bool
    same_span: bool
    clear: bool
    stable: bool


def select(records, disputed, tags, veto, details):
    cases = []
    for tag in tags:
        refs = [c for (t, _), group in records.items() if t == tag for c in group
                if c.role == "B" and c.row not in disputed and c.pulse is not None]
        counts = Counter()
        for (t, rec), group in sorted(records.items()):
            if t != tag:
                continue
            calls = sorted(group, key=lambda c: (c.start, c.row))
            times = Counter(c.start for c in calls)
            clicks = [(x, c.row) for c in calls for x in accumulate(c.gaps, initial=c.start)]
            external = [c.pulse for c in refs if c.rec != rec]
            ref = median(external) if len(external) >= 5 else None
            wearer = [c for c in calls if c.role == "B"]
            counts.update(records=1, calls=len(calls), wearers=len(wearer),
                          triples=max(0, len(wearer)-2))
            for p, q, r in zip(wearer, wearer[1:], wearer[2:]):
                trio = (p, q, r)
                old, new = q.start-p.start, r.start-q.start
                if veto and any(c.row in disputed for c in trio):
                    counts["disputed"] += 1
                elif any(c.role == "?" or times[c.start] > 1 for c in calls if p.start <= c.start <= r.start):
                    counts["ambiguous"] += 1
                elif not (2*S <= old <= 8*S and 2*S <= new <= 8*S):
                    counts["period"] += 1
                elif not (p.usable() and q.usable() and p.span < old and q.span < new):
                    counts["history"] += 1
                elif not r.usable():
                    counts["unusable_return"] += 1
                else:
                    steady = abs(new-old) <= S//2
                    key = "steady" if steady else "off"
                    others = [c for c in calls if c.role == "A" and q.start < c.start < r.start]
                    a = others[-1] if others else None
                    reason = "cue"
                    if a is None:
                        reason = "absent"
                    elif not a.usable():
                        reason = "short_or_invalid"
                    elif a.start + a.span > r.start - S//10:
                        reason = "too_late"
                    counts[key + "_" + reason] += 1
                    change, bound = difference(q, r)
                    stable = ref is not None and all(c.pulse is not None and abs(c.pulse-ref) <= .1+1e-10
                                                     for c in trio)
                    clear = not any(abs(x-y) <= TOL for c in trio
                                    for x in accumulate(c.gaps[:4], initial=c.start)
                                    for y, row in clicks if row != c.row)
                    case = Case(p, q, r, a if reason == "cue" else None, steady, change, bound,
                                all(c.length == 5 for c in trio), 10*abs(r.span-q.span) <= q.span,
                                clear, stable)
                    cases.append(case)
                    if details:
                        print("case", tag, p.row, q.row, r.row, key, old/S, new/S, reason,
                              a.row if a else 0, q.span/S, r.span/S, f"{change:.9f}", f"{bound:.9f}",
                              int(case.same_length), int(case.same_span), int(clear), int(stable))
        if veto:
            print("selection", tag, dict(counts))
    return cases


def changes(label, rows):
    near = [c for c in rows if c.change >= .1-1e-12]
    fixed = [c for c in rows if c.same_length and c.same_span]
    checked = [c for c in fixed if c.clear and c.stable]
    large = [c for c in fixed if c.change >= .1-1e-12]
    robust = [c for c in large if c.bound >= .1-1e-12]
    clear = [c for c in robust if c.clear]
    kept = [c for c in clear if c.stable]
    print("shape", label, "n", len(rows), "change", len(near), "fixed", len(fixed),
          "large", len(large), "robust", len(robust), "clear", len(clear), "kept", len(kept),
          "dates", len({c.r.tag for c in kept}), "checked", len(checked),
          "max_bound", max((c.bound for c in checked), default=None))
    if checked:
        top = max(checked, key=lambda c: c.bound)
        print("strongest", label, top.r.tag, top.p.row, top.q.row, top.r.row, top.change, top.bound)


def mix(x, y, weight):
    return tuple(i + weight*(j-i) for i, j in zip(x, y))


def loss(y, prediction):
    return sum((i-j)**2 for i, j in zip(y, prediction))


def scores(rows, details):
    groups = defaultdict(list)
    for c in rows:
        groups[c.r.rec].append(c.a.shape)
    values = []
    for c in rows:
        a, y = c.a.shape, c.r.shape
        x = c.q.shape
        avg = mix(x, c.p.shape, .5)
        rotated = mean(loss(y, mix(x, alt, .25)) for alt in groups[c.r.rec])
        errors = [loss(y, x), loss(y, mix(x, a, .25)), loss(y, avg), loss(y, mix(avg, a, .25)), rotated]
        if details:
            print("forecast", c.r.tag, c.r.row, c.a.row, *(f"{v:.12f}" for v in errors))
        for base in (x, avg):
            errors.extend((2*sum((i-j)*(k-j) for i, j, k in zip(y, base, a)), loss(a, base)))
        values.append(errors)
    return [mean(col) for col in zip(*values)], sum(len(g) for g in groups.values() if len(set(g)) > 1)


def evaluate(label, cases, tags, details):
    forecasts = [c for c in cases if c.a]
    by_day, movable = [], 0
    for tag in tags:
        rows = [c for c in forecasts if c.r.tag == tag]
        if rows:
            values, count = scores(rows, details)
            by_day.append(values)
            movable += count
            print("date", label, tag, len(rows), count, *(f"{v:.9f}" for v in values[:5]))
    if not by_day:
        print(label, "no forecasts")
        return
    avg = [mean(col) for col in zip(*by_day)]
    print("average", label, len(forecasts), len(by_day), movable, *(f"{v:.10f}" for v in avg[:5]))
    savings = [x[0]-x[1] for x in by_day]
    tail = mean(sum(x*s for x, s in zip(savings, signs)) >= sum(savings)-1e-14
                for signs in product((-1, 1), repeat=len(savings)))
    omitted = [(sum(savings)-x)/(len(savings)-1) for x in savings] if len(savings) > 1 else [None]
    print("saving", label, mean(savings), "tail", tail, "omit", min(omitted), max(omitted))
    for start, i in [("repeat", 5), ("average", 7)]:
        linear, quadratic = avg[i:i+2]
        w = min(1., max(0., linear/(2*quadratic))) if quadratic else 0.
        print("ceiling", label, start, w, w*linear - w*w*quadratic)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--later", action="store_true")
    args = parser.parse_args()
    records, disputed = read(args.root)
    print("Forecast errors: repeat, quarter, average, average-quarter, rotation")
    for name, tags in [("development", DEV), ("later", LATER)]:
        if name == "later" and not args.later:
            break
        rows = select(records, disputed, tags, True, args.details)
        for tag in tags:
            changes(tag, [c for c in rows if c.steady and c.r.tag == tag])
        for on, label in [(True, name), (False, name+"-off")]:
            sample = [c for c in rows if c.steady == on]
            changes(label, sample)
            evaluate(label, sample, tags, args.details)
            if on:
                evaluate(label+"-pulse", [c for c in sample if c.stable], tags, False)
        raw = select(records, disputed, tags, False, False)
        changes(name+"-allow-disputes", [c for c in raw if c.steady])


if __name__ == "__main__":
    main()
