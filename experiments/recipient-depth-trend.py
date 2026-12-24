"""T-49. Does prior sender motion improve a recipient depth forecast?"""

import argparse
from collections import Counter, defaultdict
import csv
from itertools import product
from pathlib import Path
from runpy import run_path
from statistics import mean, median
import sys


HERE = Path(__file__).resolve().parent
PAIRS = {
    "119": ("119a", "119b"),
    "078": ("078a", "078c"),
    "090": ("090a", "090b"),
}
TAG_FILES = {
    tag: f"S06/sw{'14' if day == '119' else '15'}_{tag}prh10.mat"
    for day, pair in PAIRS.items() for tag in pair
}
VARIANTS = {"real": (0, 0), "earlier": (-100, 0), "A-0.2": (0, -2), "A+0.2": (0, 2)}


def read(data, ref):
    manifest = dict(line.split()[::-1] for line in (HERE / "inputs.sha256").read_text().splitlines()
                    if len(line.split()) == 2)
    names = ["S01/sperm-whale-dialogues.csv", *TAG_FILES.values()]
    for name in names:
        ref["check"](data / name, manifest[name])
    roles = data / "Assayag/roles.csv"
    ref["check"](roles, ref["ROLES"])
    calls, labels = defaultdict(list), defaultdict(list)
    with (data / names[0]).open(encoding="utf-8-sig", newline="") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            tag = row["REC"][2:6]
            if tag in TAG_FILES:
                calls[tag].append(ref["Call"](tag, line, int(row["Whale"]),
                                              ref["ticks"](row["TsTo"]),
                                              ref["gaps"](row, int(row["nClicks"]))))
    with roles.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            tag = row["Tag"][2:]
            if tag in TAG_FILES and int(row["nClicks"]) >= 5:
                labels[tag, ref["ticks"](row["TsTo"]), ref["gaps"](row, 5)].append(float(row["Focal"]))
    return calls, labels, {tag: data / name for tag, name in TAG_FILES.items()}


def depth(trace, tick):
    return float(max(0, median(trace[tick-9:tick+1, 0])))


def forecast(ref, a, b, traces, offset, a_shift):
    tick = ref["SEC"] // 10
    a_last = (a.t - 1)//tick + offset + a_shift
    b_last = (b.t - 1)//tick + offset
    origin = b.t//tick + 20 + offset
    a_trace, b_trace = traces[a.tag], traces[b.tag]
    da = depth(a_trace, a_last) - depth(a_trace, a_last-50)
    db = depth(b_trace, b_last) - depth(b_trace, b_last-50)
    current, future = depth(b_trace, origin), depth(b_trace, origin+50)
    own = max(-current, db)
    blend = max(-current, .75*db + .25*da)
    return da, db, future-current, own, blend


def absolute_errors(values):
    _, _, actual, own, blend = values
    return abs(actual-own), abs(actual-blend), abs(actual)


def scores(records):
    losses = [absolute_errors(record) for record in records]
    return tuple(mean(column) for column in zip(*losses))


def report(rows):
    all_scores = {}
    for variant in VARIANTS:
        print(variant, "date n own_MAE blend_MAE stay_MAE gain")
        day_scores = []
        for day in sorted({row["day"] for row in rows}):
            selected = [row[variant] for row in rows if row["day"] == day]
            own, blend, stay = scores(selected)
            day_scores.append((own, blend, stay))
            print(day, len(selected), *(f"{x:.9f}" for x in (own, blend, stay, own-blend)))
        if not day_scores:
            continue
        own, blend, stay = map(mean, zip(*day_scores))
        gains = [x-y for x, y, _ in day_scores]
        all_scores[variant] = own-blend, blend, stay
        print("equal-date", *(f"{x:.9f}" for x in (own, blend, stay, own-blend)))
        if variant == "real" and len(day_scores) > 1:
            omitted = [mean(gains[:i]+gains[i+1:]) for i in range(len(gains))]
            flips = [mean(x*y for x, y in zip(signs, gains))
                     for signs in product((-1, 1), repeat=len(gains))]
            print("omit-date gains", *(f"{x:.9f}" for x in omitted))
            print("sign flips at least observed", sum(x >= mean(gains)-1e-12 for x in flips), len(flips))
    support = Counter(row["day"] for row in rows)
    for label, subset in (
        ("fast", [row for row in rows if row["fast"]]),
        ("slower", [row for row in rows if not row["fast"]]),
        ("different trend", [row for row in rows if abs(row["real"][0]-row["real"][1]) >= .25]),
    ):
        print(label, len(subset), "pooled MAE", *(f"{x:.9f}" for x in scores([row["real"] for row in subset])) if subset else ())
    direction = Counter((row["a"], row["b"]) for row in rows)
    print("sender to recipient counts", sorted(direction.items()))
    if rows:
        wins = Counter((gain > 1e-12)-(gain < -1e-12) for row in rows
                       for own, blend, _ in [absolute_errors(row["real"])] for gain in [own-blend])
        print("opening wins/ties/losses", wins[1], wins[0], wins[-1])
    if len(rows) < 20 or len(support) != 3 or min(support.values()) < 2:
        print("verdict: inconclusive (support)")
        return
    gain, blend, stay = all_scores["real"]
    if gain <= 0:
        print("verdict: retire the fixed blend on these encounters")
    elif (gain >= .05 and gain-all_scores["earlier"][0] >= .05 and min(omitted) > 0
          and all_scores["A-0.2"][0] > 0 and all_scores["A+0.2"][0] > 0 and blend < stay):
        print("verdict: exploratory candidate")
    else:
        print("verdict: inconclusive (comparison guards)")


def write_details(rows):
    header = ["day", "a", "b", "a_row", "b_row", "fast"]
    fields = ["A_prior", "B_prior", "actual", "own", "blend"]
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["event", *header, *(f"{variant}_{field}" for variant in VARIANTS for field in fields)])
    for row in rows:
        out.writerow(["event", *(row[name] for name in header),
                      *(f"{x:.12g}" for variant in VARIANTS for x in row[variant])])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--details", action="store_true")
    opts = parser.parse_args()
    ref = run_path(str(HERE / "convergence.py"))
    calls, labels, sensors = read(opts.data, ref)
    traces, retained = ref["select"](ref["links"](calls), calls, labels, sensors)
    rejected = Counter()
    rows = []
    for x, y, _, agreed in retained:
        if (x.role == 1) == (y.role == 1):
            rejected["no sole focal"] += 1
            continue
        if not agreed:
            rejected["no unique focal agreement"] += 1
            continue
        if max(sum(v.ici[:4]) for v in (x, y)) > 2*ref["SEC"]:
            rejected["prefix still open"] += 1
            continue
        a, b = (x, y) if x.role == 1 else (y, x)
        rows.append(dict(day=ref["DAY"][a.tag[:3]], a=a.tag, b=b.tag,
                         a_row=a.line, b_row=b.line, fast=a.fast,
                         **{name: forecast(ref, a, b, traces, offset, shift)
                            for name, (offset, shift) in VARIANTS.items()}))
    print("post-link exclusions", len(retained), dict(rejected), "scored", len(rows))
    report(rows)
    if opts.details:
        write_details(rows)


if __name__ == "__main__":
    main()
