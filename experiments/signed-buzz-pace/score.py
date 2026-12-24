"""Replay the frozen signed feeding-pace forecast on pinned Norwegian tables."""
import argparse
import csv
import hashlib
import io
import json
import math
import os
import zipfile
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from itertools import permutations, product
from pathlib import Path
from statistics import median

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
import rdata

MIN = 60_000
GROUPS = (("199a", "199b", "199c"), ("182a", "182b"), ("186a", "186b"))
ORIGIN = {
    "199a": "2005-07-18T11:05:47", "199b": "2005-07-18T12:43:15",
    "199c": "2005-07-18T14:57:12", "182a": "2017-07-01T16:55:53",
    "182b": "2017-07-01T17:17:16", "186a": "2017-07-05T17:03:51",
    "186b": "2017-07-05T23:08:58",
}
DIGESTS = {
    "buzz.zip": "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5",
    "mtab.Rd": "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb",
}


def ms(value):
    return round(1000 * float(value))


@dataclass
class Tag:
    minutes: list
    marks: list
    ids: list
    minute_ids: list
    depths: list
    strokes: list
    runs: list

    def history(self, tick, marks):
        end = bisect_left(marks, tick)
        if end < 5:
            return None
        recent = marks[end-5:end]
        gaps = [(b - a) / 1000 for a, b in zip(recent, recent[1:])]
        if not all(0 < gap <= 600 for gap in gaps):
            return None
        last = min(bisect_right(self.minutes, tick - MIN) - 1, len(self.minutes)-1)
        if last < 2:
            return None
        oldest = bisect_right(self.minutes, min(recent[0], tick-3*MIN)) - 1
        run = self.runs[last]
        if oldest < 0 or run < 0 or run > min(oldest, last-2):
            return None
        prior = median(gaps[:3])
        age = (tick - recent[-1]) / 1000
        features = (
            math.log(prior), math.log1p(age),
            end - bisect_left(marks, tick-3*MIN), self.depths[last],
            self.depths[last] - self.depths[last-1],
            sum(self.strokes[last-2:last+1]) / 3, math.log1p(last-run+1),
        )
        return age, run, tuple(self.ids[end-5:end]), features, gaps[-1], prior

    def covered(self, start, stop):
        first = bisect_right(self.minutes, start) - 1
        last = bisect_left(self.minutes, stop) - 1
        return (first >= 0 and last >= first and stop <= self.minutes[last]+MIN
                and 0 <= self.runs[last] <= first)


@dataclass
class Case:
    a: str
    b: str
    t: int
    run_a: int
    run_b: int
    a_ids: tuple
    b_ids: tuple
    next_b: int | None
    x: float
    features: tuple
    y: int

    @property
    def key(self):
        return self.a, self.b, self.b_ids[-1]

    @property
    def bucket(self):
        return self.a, self.b, self.run_a, self.run_b, self.t//(30*MIN)


def read_tags(root):
    for name, digest in DIGESTS.items():
        if hashlib.sha256((root/name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Unexpected release for {name}")
    labels = {("sw05_" if tag.startswith("199") else "sw17_")+tag: tag for tag in ORIGIN}
    marks = defaultdict(list)
    with zipfile.ZipFile(root/"buzz.zip") as archive:
        with archive.open("IsojunnoMiller_2018_btab.csv") as stream:
            rows = csv.DictReader(io.TextIOWrapper(stream, newline=""))
            for row_id, row in enumerate(rows, 1):
                if row["ind"] in labels:
                    marks[labels[row["ind"]]].append((ms(row["sfromtot"]), row_id))
    classes = {**rdata.conversion.DEFAULT_CLASS_MAP, "POSIXct": lambda data, attrs: data}
    mtab = rdata.read_rda(root/"mtab.Rd", constructor_dict=classes)["mtab"]
    tags = {}
    for label, key in labels.items():
        rows = [(row_id, row) for row_id, row in enumerate(mtab.itertuples(), 1)
                if row.Tag_ID == label]
        rows.sort(key=lambda record: record[1].Start_UTC)
        times = [ms(row.Start_UTC) for _, row in rows]
        origins = {t-ms(row.sfromtot) for t, (_, row) in zip(times, rows)}
        expected = datetime.fromisoformat(ORIGIN[key]).replace(tzinfo=timezone.utc).timestamp()
        if origins != {ms(expected)} or any(b-a != MIN for a, b in zip(times, times[1:])):
            raise ValueError(f"Unexpected origin or spacing for {label}")
        elapsed, locators = zip(*sorted(marks[key]))
        starts = [ms(expected)+s for s in elapsed]
        depths = [float(row.depth_first) for _, row in rows]
        strokes = [float(row.fl_rate) for _, row in rows]
        runs = []
        run = -1
        for i, (t, (_, row)) in enumerate(zip(times, rows)):
            count = float(row.nBUZZ)
            exact = bisect_left(starts, t+MIN)-bisect_left(starts, t)
            valid = (str(row.Session) == "Baseline" and math.isfinite(depths[i])
                     and depths[i] >= 20 and math.isfinite(strokes[i]) and strokes[i] >= 0
                     and math.isfinite(count) and count == exact)
            run = (i if run < 0 else run) if valid else -1
            runs.append(run)
        tags[key] = Tag(times, starts, list(locators), [r[0] for r in rows], depths, strokes, runs)
    return tags


def cases_for_direction(tags, a, b, shift, gates, check_prefix=False):
    A, B = tags[a], tags[b]
    delay = shift * 1000
    seen = set()
    direction = f"{a}>{b}"
    cases = []
    for minute in A.minutes:
        tick = minute + MIN
        actual = tick + delay
        gates[direction, "boundaries"] += 1
        ha = A.history(tick, A.marks)
        if ha is None or not 30 <= ha[0] < 90:
            gates[direction, "A history or age"] += 1
            continue
        hb = B.history(actual, B.marks)
        if hb is None or not 0 < hb[0] <= 600:
            gates[direction, "B history or age"] += 1
            continue
        if hb[2][-1] in seen:
            gates[direction, "B interval already issued"] += 1
            continue
        seen.add(hb[2][-1])
        if check_prefix:
            assert ha == A.history(tick, A.marks[:bisect_left(A.marks, tick)])
            assert hb == B.history(actual, B.marks[:bisect_left(B.marks, actual)])
        x = math.log(ha[4]/ha[5])
        sign = "shorter" if x < 0 else "longer" if x > 0 else "equal"
        if not B.covered(actual, actual+90_000):
            gates[direction, "uncovered " + sign] += 1
            continue
        next_index = bisect_left(B.marks, actual)
        next_key = (B.ids[next_index] if next_index < len(B.marks)
                    and B.marks[next_index] < actual+90_000 else None)
        cases.append(Case(a, b, actual, ha[1], hb[1], ha[2], hb[2], next_key,
                          x, (*ha[3], *hb[3], math.log(hb[4])), int(next_key is not None)))
        gates[direction, "kept " + sign] += 1
    return cases


def fit(train, targets):
    y = np.array([case.y for case in train], dtype=float)
    if len(set(y)) < 2:
        raise ArithmeticError("One-class or empty training fold")
    x = np.array([case.features for case in train])
    mean, scale = x.mean(axis=0), x.std(axis=0)
    scale[scale == 0] = 1
    model = np.column_stack((np.ones(len(x)), (x-mean)/scale))
    slopes = np.zeros(model.shape[1])
    ridge = np.eye(len(slopes))
    ridge[0, 0] = 0
    for _ in range(50):
        odds = model @ slopes
        p = np.exp(-np.logaddexp(0, -odds))
        step = np.linalg.solve((model.T * (p*(1-p))) @ model + ridge,
                               model.T @ (p-y) + ridge @ slopes)
        slopes -= step
        if np.max(np.abs(step)) < 1e-9:
            pred = np.column_stack((np.ones(len(targets)),
                                    (np.array([c.features for c in targets])-mean)/scale))
            return pred @ slopes, dict(mean=mean.tolist(), scale=scale.tolist(), coeff=slopes.tolist())
    raise ArithmeticError("No convergence within 50 steps")


def update(x):
    return -math.log(1.5)*max(-1, min(1, x/math.log(2)))


def loss(logit, outcome):
    signed = logit if outcome else -logit
    return float(np.logaddexp(0, -signed))


def panel(cases, logits):
    buckets = defaultdict(list)
    for c in cases:
        buckets[c.bucket].append(c)
    decoys = {}
    for bucket in buckets.values():
        if len(bucket) >= 4:
            bucket.sort(key=lambda c: (c.t, c.a_ids[-1], c.b_ids[-1]))
            for i, c in enumerate(bucket):
                decoys[c.key] = bucket[(i+len(bucket)//2) % len(bucket)]
    rows = []
    for c in cases:
        logit = logits.get(c.key)
        d = decoys.get(c.key)
        row = asdict(c)
        row["decoy_key"] = d.key if d is not None else None
        row["logit"] = logit
        if logit is not None:
            row["loss_c"] = loss(logit, c.y)
            row["loss_f"] = loss(logit+update(c.x), c.y)
            row["loss_d"] = loss(logit+update(d.x), c.y) if d is not None else None
            row["prob_c"] = math.exp(-float(np.logaddexp(0, -logit)))
            row["prob_f"] = math.exp(-float(np.logaddexp(0, -logit-update(c.x))))
        rows.append(row)
    return rows


def average(values):
    return sum(values)/len(values) if values else None


def counts(rows):
    return [len(rows), sum(r["y"] for r in rows), sum(r["x"] < 0 for r in rows),
            sum(r["x"] > 0 for r in rows)]


def stats(rows, decoy=False):
    usable = [r for r in rows if r.get("logit") is not None
              and (not decoy or r["loss_d"] is not None)]
    result = {"counts": counts(usable)}
    for name in ("c", "f", "d") if decoy else ("c", "f"):
        result[name] = average([r["loss_"+name] for r in usable])
    result["saving_c"] = average([r["loss_c"]-r["loss_f"] for r in usable])
    if decoy:
        result["saving_d"] = average([r["loss_d"]-r["loss_f"] for r in usable])
    return result


def sign_tail(values):
    observed = sum(values)
    signs = list(product((-1, 1), repeat=len(values)))
    return sum(sum(x*s for x, s in zip(values, scenario)) >= observed
               for scenario in signs)/len(signs)


def summarize(rows, decoy=False):
    groups = sorted({r["a"][:-1] for r in rows})
    directions = sorted({(r["a"], r["b"]) for r in rows})
    result = {
        "group": {g: stats([r for r in rows if r["a"][:-1] == g], decoy) for g in groups},
        "direction": {f"{a}>{b}": stats([r for r in rows if (r["a"], r["b"]) == (a,b)], decoy)
                      for a, b in directions},
    }
    available = {g: v for g, v in result["group"].items() if v["counts"][0]}
    fields = list(next(iter(available.values()), {}))[1:]
    result["mean"] = {name: average([v[name] for v in available.values()]) for name in fields}
    result["drop"] = {
        g: {name: average([v[name] for h, v in available.items() if h != g]) for name in fields}
        for g in available
    }
    result["tail"] = {name: sign_tail([v[name] for v in available.values()])
                      for name in fields if name.startswith("saving")}
    return result


def assess(full, decoy, common):
    support = set()
    winning = set()
    for direction, result in decoy["direction"].items():
        a, b = direction.split(">")
        reverse = decoy["direction"].get(f"{b}>{a}", {})
        for entry in (result, reverse):
            n, positive, short, long = entry.get("counts", (0, 0, 0, 0))
            if min(positive, n-positive, short, long) < 8:
                break
        else:
            support.add(a[:-1])
            if all(e[name] > 0 for e in (result, reverse) for name in ("saving_c", "saving_d")):
                winning.add(a[:-1])
    gains = ("saving_c", "saving_d")
    full_gain = full["mean"].get("saving_c", -math.inf)
    meets = len(support) >= 2
    nominal = decoy["mean"]
    clock = all(sum(v["counts"][0] > 0 for v in p["group"].values()) >= 2
                and all(p["mean"].get(g, -math.inf) > 0 for g in gains)
                for p in common.values())
    decoy_groups = [g for g, entry in decoy["group"].items() if entry["counts"][0]]
    largest = min(decoy_groups, key=lambda g: (-decoy["group"][g]["counts"][0], g),
                  default=None)
    lead = (meets and len(winning) >= 2 and all(nominal.get(g, -math.inf) >= .005 for g in gains)
            and full_gain > 0 and clock and all(
                value[g] is not None and value[g] > 0 for value in decoy["drop"].values() for g in gains))
    retired = meets and any(nominal.get(g, math.inf) <= 0 for g in gains)
    return {"verdict": "lead" if lead else "retired" if retired else "inconclusive",
            "supported_groups": sorted(support), "winning_groups": sorted(winning),
            "largest_group": largest, "clock_pass": clock}


def run(root, out):
    tags = read_tags(root)
    decks, logits, fits, flows = {}, {}, {}, {}
    for shift in (0, -15, 15):
        gates = Counter()
        deck = [case for group in GROUPS for a, b in permutations(group, 2)
                for case in cases_for_direction(tags, a, b, shift, gates, check_prefix=shift == 0)]
        decks[shift] = deck
        flows[shift] = [{"direction": d, "gate": g, "n": n} for (d,g), n in sorted(gates.items())]
        logits[shift], fits[shift] = {}, {}
        for group in GROUPS:
            train = [c for c in deck if c.a not in group]
            test = [c for c in deck if c.a in group]
            if test:
                try:
                    pred, parameters = fit(train, test)
                except ArithmeticError as error:
                    fits[shift][group[0][:-1]] = {"error": str(error)}
                else:
                    logits[shift].update({c.key: float(p) for c,p in zip(test, pred)})
                    fits[shift][group[0][:-1]] = parameters
    common = set.intersection(*({c.key for c in deck} for deck in decks.values()))
    all_rows = {shift: panel(deck, logits[shift]) for shift, deck in decks.items()}
    shared_rows = {shift: panel([c for c in deck if c.key in common], logits[shift])
                   for shift, deck in decks.items()}
    main, decoy = summarize(all_rows[0]), summarize(all_rows[0], True)
    shared = {shift: summarize(rows, True) for shift, rows in shared_rows.items()}
    nominal = {c.key:c for c in decks[0]}
    changes = {shift: [sum(getattr(c, field) != getattr(nominal[c.key], field)
                           for c in deck if c.key in common)
                       for field in ("a_ids", "t", "y")] for shift, deck in decks.items()}
    context = {}
    for sign, flag in (("shorter", -1), ("longer", 1), ("equal", 0)):
        selected = [c for c in decks[0] if (c.x > 0)-(c.x < 0) == flag]
        context[sign] = {"n": len(selected), "means": [
            average([math.expm1(c.features[8]) for c in selected]),
            average([math.exp(c.features[-1]) for c in selected]),
            *[average([c.features[i] for c in selected]) for i in (3,4,5,10,11,12)],
        ]}
    result = {"decision": assess(main, decoy, shared), "full": main, "decoy": decoy,
              "common": shared, "common_full": {s: summarize(r) for s,r in shared_rows.items()},
              "common_changes": changes, "context": context,
              "shifts": {s: summarize(r) for s,r in all_rows.items()}, "flows": flows}
    out.mkdir(parents=True, exist_ok=True)
    (out/"summary.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
    for name, data in (("rows.json", all_rows), ("common.json", shared_rows), ("fits.json", fits)):
        (out/name).write_text(json.dumps(data)+"\n", encoding="utf-8")
    misses = [dict(shift=s, **r) for s, rows in all_rows.items() for r in rows
              if r.get("loss_f", 0) > r.get("loss_c", 0)]
    (out/"misses.json").write_text(json.dumps(misses)+"\n", encoding="utf-8")
    print(json.dumps({k:result[k] for k in ("decision","common_changes","context")}, indent=2))
    for name, p in (("full", main), ("decoy", decoy), *[(str(s), r) for s,r in shared.items()]):
        print(name, {g: v["counts"] for g,v in p["group"].items()}, p["mean"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    run(args.input, args.out)
