"""H09. At A3 forecast the annotated remainder, then B's next marked start."""

import argparse
from collections import Counter
import csv
from dataclasses import dataclass
from functools import lru_cache
from heapq import nsmallest
import json
from math import exp, log
from pathlib import Path
from statistics import mean
import sys

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1] / "second-gap-surprise")]
import forecast as fc
import surprise as h2

LIMIT = 5 * h2.SEC
TAGS = h2.DEV + h2.TEST


@dataclass(frozen=True)
class Opening:
    call: h2.Call
    bout: str
    past: tuple

    @property
    def tag(self):
        return self.call.tag

    @property
    def row(self):
        return self.call.row

    @property
    def tail(self):
        return min(LIMIT, sum(self.call.gaps[2:])) / h2.SEC

    @property
    def span(self):
        return self.call.t - self.call.start


def past_rows(a, clean):
    # Do not let a short preceding call qualify earlier than a long one.
    past = [c for c in clean if c.rec == a.rec and c.role == a.role and c.t + LIMIT < a.start]
    return tuple(c.row for c in sorted(past, key=lambda c: (c.t, c.row))[-5:])


def select(inputs):
    calls, other = (h2.read(inputs / name) for name in h2.HASH)
    with (inputs / "retag.csv").open(encoding="utf-8-sig", newline="") as stream:
        meta = {i: (int(r["nClicks"]), r["Bout"]) for i, r in enumerate(csv.DictReader(stream), 2)}
    counts = {name: Counter() for name, _ in fc.PANELS}
    library = {}
    for rec, seq in h2.group((c for c in calls if c.tag in TAGS), lambda c: c.rec).items():
        count = counts[fc.panel(seq[0])]
        eligible = []
        for a in h2.openings(seq, count):
            if len(a.gaps) + 1 != meta[a.row][0]:
                count["incomplete"] += 1
            elif a.tag in fc.FLAGS and a.t + LIMIT >= (fc.FLAGS[a.tag] - 30) * h2.SEC:
                count["release"] += 1
            else:
                eligible.append(a)
        for a in eligible:
            library[a.row] = Opening(a, meta[a.row][1], past_rows(a, eligible))
        count["eligible"] += len(eligible)
    core = h2.select(calls, other)
    if len(core) != 186:
        raise ValueError("H02 case selection changed")
    cases = []
    for c in core:
        count = counts[fc.panel(c)]
        if c.f.a.row not in library:
            count["lost_A"] += 1
        elif fc.released(*c.f.prior, c.target):
            count["lost_B"] += 1
        else:
            cases.append(c)
            count["retained_B"] += 1
    return library, cases, counts


def allowed(tags, tag):
    pair = next((p for p in h2.SAME if tag in p), (tag,))
    return tuple(t for t in tags if t in h2.DEV and t not in pair)


def crps(mass, y):
    """Integral of the squared CDF error for a finite distribution."""
    prev = cum = result = 0.0
    for t in sorted(set(mass) | {y}):
        result += (t - prev) * (cum - int(prev >= y)) ** 2
        cum += mass.get(t, 0.0)
        prev = t
    return result


class Endings:
    def __init__(self, library):
        self.library = library
        self.logs = {k: tuple(log(x) for x in r.call.gaps[:2]) for k, r in library.items()}
        self.tails = {k: r.tail for k, r in library.items()}

    @lru_cache(maxsize=128)
    def pool(self, tags):
        ids = [k for k, r in self.library.items() if r.tag in tags]
        if not ids:
            raise ValueError("No training dates")
        return ids, Counter(self.tails[i] for i in ids), mean(self.tails[i] for i in ids)

    @lru_cache(maxsize=8192)
    def forecast(self, row, tags):
        a = self.library[row]
        if tags != allowed(tags, a.tag):
            raise ValueError("A held-out date or wearer entered the training set")
        ids, _, prior = self.pool(tags)
        u, v = self.logs[row]

        def distance(i):
            x, y = self.logs[i]
            return round((x - u) ** 2 + (y - v) ** 2, 12), i

        neighbors = tuple(nsmallest(32, ids, key=distance))
        h = (sum(self.tails[i] for i in a.past) + 2 * prior) / (len(a.past) + 2)
        n = mean(self.tails[i] for i in neighbors)
        return h, n, neighbors

    def score(self, row, tags):
        a = self.library[row]
        h, n, neighbors = self.forecast(row, tags)
        ids, counts, _ = self.pool(tags)
        history = Counter(self.tails[i] for i in a.past)
        for z, count in counts.items():
            history[z] += 2 * count / len(ids)
        history = {z: w / (len(a.past) + 2) for z, w in history.items()}
        full = Counter({z: w / 2 for z, w in history.items()})
        for i in neighbors:
            full[self.tails[i]] += 0.5 / len(neighbors)
        return dict(
            tag=a.tag,
            rec=a.call.rec,
            role=a.call.role,
            bout=a.bout,
            A=row,
            training=" ".join(tags),
            past=" ".join(map(str, a.past)),
            neighbors=" ".join(map(str, neighbors)),
            tail=a.tail,
            H=h,
            N=n,
            F=(h + n) / 2,
            history=crps(history, a.tail),
            full=crps(full, a.tail),
        )


def features(c, h, n):
    base = c.f.features(2) + (h,)
    return c.f.pace, base, base + (n,)


def fit(cases, endings, tags):
    """Cross-fit each training row *inside* the current outer training set."""
    x, y = [], []
    for c in cases:
        if c.tag in tags:
            h, n, _ = endings.forecast(c.f.a.row, allowed(tags, c.tag))
            x.append(features(c, h, n))
            y.append(log(c.seconds))
    return [h2.ridge(list(design), y) for design in zip(*x)]


def decoy(a, pool):
    candidates = [
        b
        for b in pool
        if b.tag == a.tag
        and b.bout != a.bout
        and b.call.rec != a.call.rec
        and 5 * max(a.span, b.span) <= 6 * min(a.span, b.span)
    ]
    return min(candidates, key=lambda b: (abs(log(b.span / a.span)), b.row), default=None)


def returns(cases, endings, tag, train, openings):
    models = fit(cases, endings, train)
    block = [c for c in cases if c.tag == tag]
    pool = [endings.library[k] for k in openings]

    def key(c):
        a = c.f.a
        return a.rec, openings[a.row]["bout"], a.role

    for group in h2.group(block, key).values():
        cues = [openings[c.f.a.row]["N"] for c in group]
        for i, c in enumerate(group):
            a = c.f.a
            r = openings[a.row]
            x = features(c, r["H"], r["N"])
            pred = [h2.clip(model(v)) for (model, _), v in zip(models, x)]

            def replace(n):
                return h2.clip(models[2][0](x[1] + (n,)))

            y = log(c.seconds)
            shift = None
            if len(set(cues)) > 1:
                shift = mean((replace(z) - y) ** 2 for j, z in enumerate(cues) if i != j)
            fake = decoy(endings.library[a.row], pool)
            yield dict(
                tag=tag,
                rec=a.rec,
                bout=r["bout"],
                role=a.role,
                A=a.row,
                B_before=c.f.prior[0].row if len(c.f.prior) == 2 else "",
                B_last=c.f.prior[-1].row,
                B_next=c.target.row,
                seconds=c.seconds,
                agree=int(c.agree),
                H=r["H"],
                N=r["N"],
                pace_s=exp(pred[0]),
                base_s=exp(pred[1]),
                full_s=exp(pred[2]),
                pace=(pred[0] - y) ** 2,
                base=(pred[1] - y) ** 2,
                full=(pred[2] - y) ** 2,
                slope=models[-1][1],
                shift=shift,
                decoy_id=fake.row if fake else "",
                decoy=(replace(openings[fake.row]["N"]) - y) ** 2 if fake else None,
            )


def analyze(cases, endings, omit=None):
    dev = tuple(t for t in h2.DEV if t != omit)
    caller, wearer = [], []
    for tag in dev + h2.TEST:
        train = allowed(dev, tag)
        openings = {i: endings.score(i, train) for i, a in endings.library.items() if a.tag == tag}
        caller.extend(openings.values())
        wearer.extend(returns(cases, endings, tag, train, openings))
    return caller, wearer, fit(cases, endings, dev)[-1][1]


def compare(rows, base, full="full"):
    if not rows:
        return {"n": 0}
    dates = {}
    for t, block in fc.by_date(rows).items():
        a, b = (mean(r[k] for r in block) for k in (base, full))
        dates[t] = dict(n=len(block), base=a, full=b, gain=a - b)
    a, b = (mean(d[k] for d in dates.values()) for k in ("base", "full"))
    gains = [d["gain"] for d in dates.values()]
    drop = [(sum(gains) - v) / (len(gains) - 1) for v in gains] if len(gains) > 1 else []
    return dict(
        n=len(rows),
        segments=len({r["rec"] for r in rows}),
        base=a,
        full=b,
        gain_pct=100 * (1 - b / a) if a else None,
        wins=sum(g > 0 for g in gains),
        deletion=[min(drop), max(drop)] if drop else [],
        dates=dates,
    )


def summarize(series, reduced, quiet):
    caller, wearer, slope = series
    a2, b2, slope2 = reduced
    result = dict(slope=slope, refit_slope=slope2)
    for label, tags in fc.PANELS:
        a, b, ra, rb = [
            [r for r in block if r["tag"] in tags] for block in (caller, wearer, a2, b2)
        ]
        ids = {r["A"] for r in b}
        result[label] = dict(
            caller=compare(a, "history"),
            wearer=compare(b, "base"),
            zeros=sum(r["tail"] == 0 for r in a),
            capped=sum(r["tail"] == 5 for r in a),
            no_past=sum(not r["past"] for r in a),
            caller_mae=[fc.equal(a, lambda r: abs(r[k] - r["tail"])) for k in ("H", "F")],
            wearer_mae=[
                fc.equal(b, lambda r: abs(r[k] - r["seconds"]))
                for k in ("pace_s", "base_s", "full_s")
            ],
            conditional=compare([r for r in a if r["A"] in ids], "history"),
            pace=compare(b, "pace"),
            refit_A=compare(ra, "history"),
            refit_B=compare(rb, "base"),
            shift=compare([r for r in b if r["shift"] is not None], "shift"),
            decoy=compare([r for r in b if r["decoy"] is not None], "decoy"),
            longer=compare([r for r in b if r["seconds"] > 0.3], "base"),
            agree=compare([r for r in b if r["agree"]], "base"),
            quiet=compare([r for r in b if r["A"] in quiet], "base"),
        )
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    library, cases, counts = select(args.inputs)
    with (args.inputs / "retag.csv").open(encoding="utf-8-sig", newline="") as stream:
        sizes = {i: int(r["nClicks"]) for i, r in enumerate(csv.DictReader(stream), 2)}
    quiet = {
        c.f.a.row
        for c in cases
        if all(len(b.marks) == sizes[b.row] and b.marks[-1] < c.f.a.start for b in c.f.prior)
    }
    largest = Counter(c.tag for c in cases if c.tag in h2.DEV).most_common(1)[0][0]
    endings = Endings(library)
    run = analyze(cases, endings)
    reduced = analyze(cases, endings, largest)
    report = summarize(run, reduced, quiet)
    report.update(selection=counts, omitted=largest)
    args.out.mkdir(parents=True, exist_ok=True)
    for suffix, data in [("", run), ("-refit", reduced)]:
        for name, rows in zip(("openings", "returns"), data[:2]):
            fc.write(args.out / f"ending-{name}{suffix}.csv", rows)
    (args.out / "ending.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    print("H09", counts, "slope", run[2], "without", largest, reduced[2])
    for label, _ in fc.PANELS:
        for name, d in report[label].items():
            if isinstance(d, dict):
                print(label, name, {k: v for k, v in d.items() if k != "dates"})
            else:
                print(label, name, d)


if __name__ == "__main__":
    main()
