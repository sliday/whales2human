"""How much independent coverage can changing recorders buy in #474?"""
import argparse
import csv
import hashlib
import itertools
import math
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from decimal import Decimal
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat
from scipy.ndimage import median_filter


PRIMARY = "106a 114b 119b 061b 078a 085a 090b".split()
RELEASE = dict(zip("061b 078a 085a 090b 106a 106b 114b 119a 119b".split(),
                   (26830, 35600, 34260, 32485, 30655, 32175, 23390, 33470, 31620)))
CSV = "S14/dswp-2014-2016-retagged-maor-2025.csv"
MODES = ("end", "full", "close", "close-full")
POSSIBLE_END = {"133b": 16320, "103a": 21700}
DEPLOYMENTS = "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"


def sources():
    known = {}
    for name in ("inputs.sha256", "recipient-pace.sha256"):
        for line in Path(__file__).with_name(name).read_text().splitlines():
            if not line.strip():
                continue
            digest, key = line.split()
            if key == CSV or key.startswith("S06/"):
                if known.setdefault(key, digest) != digest:
                    raise ValueError(f"Conflicting hashes for {key}")
    return known


def check(path, want):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != want:
            raise ValueError(f"Checksum mismatch: {path.name}")


def read_calls(path, known):
    check(path, known[CSV])
    groups, dates = defaultdict(list), {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for i, row in enumerate(csv.DictReader(stream), 2):
            tag = row["Tag"].removeprefix("sw")
            day, month, year = row["Date"].replace("מרץ", "03").replace("מאי", "05").split("-")
            date = f"{year}-{month}-{day}"
            if dates.setdefault(tag, date) != date:
                raise ValueError("Check date assignment")
            t = float(row["TsTo"])
            groups[tag].append((t, t+float(row["Duration"]), row["guy_coda_type"].strip(),
                                row["Focal"].strip() == "0.0", i))
    if len(groups["114a"]) != 1 or sum(map(len, groups.values())) != 3933:
        raise ValueError("Check S19A version")
    print("exclude 114a one row, too few for a bout")
    del groups["114a"]
    by_day, primary = defaultdict(list), []
    for tag in sorted(groups):
        by_day[dates[tag]].append(tag)
    for _, tags in sorted(by_day.items()):
        fixed = [t for t in tags if t in PRIMARY]
        primary.append(fixed[0] if fixed else max(tags, key=lambda t: len(groups[t])))
    if len(groups) != 22 or len(by_day) != 14:
        raise ValueError("Unexpected tag/date count")
    return groups, dates, dict(sorted(by_day.items())), primary


def pressure(folder, known, tag, date, cut=None, inspect=False):
    prefix = f"S06/sw{date[2:4]}_{tag}prh"
    key, = [name for name in known if name in (prefix+"10.mat", prefix+"13.mat")]
    path = folder / Path(key).name
    check(path, known[key])
    fields = ["p", "fs"]
    if inspect and tag in POSSIBLE_END:
        fields.append("A")
    data = loadmat(path, variable_names=fields, squeeze_me=True)
    p, fs = data["p"].astype(float), float(data["fs"])
    if tag in RELEASE:
        p = p[:int((RELEASE[tag]-30)*fs)]
    if cut is not None:
        p = p[:math.ceil(cut*fs)]
    p[0] = p[1]
    if fs not in (10, 12.5) or p.ndim != 1 or not np.isfinite(p).all():
        raise ValueError(f"Check pressure coverage on {tag}")
    # First valid five-sample window ends at sample 4.
    z = median_filter(p, size=5, origin=2, mode="nearest")
    if inspect:
        print("peak", tag, f"{p.max():.4f}", f"{z[4:].max():.4f}", int(z[4:].max() >= 300))
        if tag in POSSIBLE_END:
            i, span = int(POSSIBLE_END[tag]*fs), int(60*fs)
            a = data["A"]
            if a.shape != (len(p), 3):
                raise ValueError(f"Check acceleration shape: {tag}")
            for name, part in (("before", a[i-span:i]), ("after", a[i:i+span]), ("rest", a[i:])):
                print("spread", tag, name, len(part), int(np.isnan(part).sum()),
                      *(f"{v:.6f}" for v in np.nanstd(part, axis=0)))
    deep = z[4:] >= 20
    edges = np.flatnonzero(deep[1:] != deep[:-1]) + 5
    dives, unknown = [], []
    for i, j in zip(edges, [*edges[1:], len(z)]):
        if z[i] < 20:
            continue
        if z[i:j].max() >= 300:
            dives.append(int(i))
        elif j == len(z):
            unknown.append(int(i))
    return z, fs, dives, unknown


def bouts(calls):
    ordered = sorted(calls)
    split = [j for j in range(1, len(ordered)) if ordered[j][0]-ordered[j-1][0] > 60]
    for i, j in zip([0]+split, split+[len(ordered)]):
        yield ordered[i:j]


@dataclass(frozen=True)
class Case:
    tag: str
    row: int
    time: float
    unanimous: bool
    shallow: bool
    outside_only: bool
    crossing: int
    early: bool


def score(tag, calls, trace, details, scenario=None):
    z, fs, dives, unknown = trace
    output = {m: [] for m in MODES}
    excluded = Counter()
    for b in bouts(calls):
        if len(b) < 3:
            excluded["short"] += 1
            continue
        end = max(c[1] for c in b)
        close = max(end, b[-1][0]+60)
        label = all(c[2] == "1+1+3" for c in b)
        nonfocal = all(c[3] for c in b)
        row = b[0][-1]
        for mode, t in (("end", end), ("close", close)):
            k = math.floor(t*fs+1e-9)
            hit = next((i for i in dives if t < i/fs <= t+900), 0)
            complete = t+900 <= len(z)/fs
            if not 4 <= k < len(z):
                reason = "outside"
            elif not hit and (not complete or any(t < i/fs <= t+900 for i in unknown)):
                reason = "censored"
            else:
                reason = "keep" if complete else "early-hit"
                item = Case(tag, row, t, label, bool(z[k] < 20), nonfocal, hit,
                            bool(hit and hit/fs <= close))
                output[mode].append(item)
                if complete:
                    output["full" if mode == "end" else "close-full"].append(item)
            excluded[mode, reason] += 1
            if details:
                print("case", mode, tag, row, len(b), f"{t:.9f}", int(label), int(nonfocal),
                      int(z[k] < 20) if 4 <= k < len(z) else "-", hit, reason)
    print("flow" if scenario is None else f"cut-flow {scenario}", tag, len(calls), excluded["short"],
          *(excluded[m, r] for m in ("end", "close")
            for r in ("outside", "censored", "early-hit", "keep")))
    return output


def counts(items):
    def rate(group):
        return sum(bool(c.crossing) for c in group), len(group)

    return (*rate([c for c in items if c.unanimous]), *rate([c for c in items if not c.unanimous]))


def contrast(tally):
    a, n, b, m = tally
    return a/n-b/m if n and m else math.nan


def metrics(items, dates):
    shallow = [c for c in items if c.shallow]
    both = {dates[c.tag] for c in shallow if c.unanimous} & {dates[c.tag] for c in shallow if not c.unanimous}
    return counts(items), counts(shallow), len(both)


def describe(mode, key, items, dates):
    a, b, n = metrics(items, dates)
    print("rates", mode, key, *a, *b, n, f"{contrast(a):+.8f}", f"{contrast(b):+.8f}")
    for kind, group in (("all", items), ("shallow", [c for c in items if c.shallow])):
        crossings = defaultdict(list)
        last, packed = {}, 0
        for c in sorted(group, key=lambda v: v.time):
            if c.crossing:
                crossings[c.tag, c.crossing].append(c)
            if c.unanimous and c.time >= last.get(c.tag, -math.inf):
                packed += 1
                last[c.tag] = c.time+900
        print("units", mode, key, kind, len({dates[t] for t, _ in crossings}), len(crossings),
              sum(len(v) > 1 for v in crossings.values()),
              sum(len({c.unanimous for c in v}) > 1 for v in crossings.values()),
              sum(any(c.unanimous for c in v) for v in crossings.values()), packed,
              sum(c.early for c in group), *counts([c for c in group if c.outside_only]))
        if kind == "all" and mode == "end":
            for (tag, idx), v in sorted(crossings.items()):
                if len(v) > 1:
                    print("repeat", key, tag, idx, *(f"{c.row}:{int(c.unanimous)}" for c in v))


def link_candidates(rows, left, right, tolerance):
    """All possible links by shape, before any restriction on start offset."""
    def profile(i):
        row = rows[i]
        n = int(row["nClicks"])
        if not 4 <= n <= 41:
            return ()
        gaps = [row[f"ICI{j}"] for j in range(1, n)]
        if not all(gaps):
            return ()
        gaps = tuple(map(Decimal, gaps))
        return gaps if min(gaps) > 0 else ()

    gaps = {c[-1]: profile(c[-1]) for c in left+right}
    for a, b in itertools.product(left, right):
        i, j = a[-1], b[-1]
        if gaps[i] and len(gaps[i]) == len(gaps[j]) and all(
                abs(x-y) < tolerance for x, y in zip(gaps[i], gaps[j])):
            yield i, j, Decimal(rows[j]["TsTo"])-Decimal(rows[i]["TsTo"])


def witnesses(path, folder, known, calls, dates, days, items, details, wear=None):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = dict(enumerate(csv.DictReader(stream), 2))
    for c in items:
        if not (c.unanimous and c.shallow and c.outside_only):
            continue
        tag = c.tag
        partner, = [v for v in days[dates[tag]] if v != tag]
        b, = [v for v in bouts(calls[tag]) if v[0][-1] == c.row]
        ids = {x[-1] for x in b}
        z, fs, _, _ = pressure(folder, known, tag, dates[tag])
        close = max(c.time, b[-1][0]+60)

        def depth(t):
            k = math.floor(t*fs+1e-9)
            if not 4 <= k < len(z):
                raise ValueError("Missing depth history")
            return z[k]

        print("motion", tag, c.row, len(ids), f"{depth(b[0][0]):.4f}", f"{depth(close):.4f}",
              f"{depth(close)-depth(close-60):+.4f}", f"{c.crossing/fs-close:.4f}")
        for ms in (1, 2):
            edges = list(link_candidates(rows, calls[tag], calls[partner], Decimal(ms)/1000))
            train = [(i, j, round(d)) for i, j, d in edges if i not in ids]
            bins = Counter(k for _, _, k in train).most_common()
            peak, count = bins[0] if bins else (None, 0)
            voters = [(i, j) for i, j, k in train if k == peak]
            ok = (count >= 5 and (len(bins) == 1 or bins[1][1] < count)
                  and all(len(set(col)) >= 5 for col in zip(*voters)))
            print("anchors", tag, partner, c.row, ms, sum(i in ids for i, _, _ in edges),
                  len({i for i, _, _ in edges if i in ids}), peak, count, int(ok))
            if not ok:
                continue
            for shift in (0, -30, 30):
                nearby = [(i, j) for i, j, d in edges if abs(d-peak-shift) <= Decimal("1.5")]
                left, right = Counter(i for i, _ in nearby), Counter(j for _, j in nearby)
                links = [(i, j) for i, j in nearby if i in ids and left[i] == right[j] == 1]
                focal = [(i, j) for i, j in links if rows[j]["Focal"] == "1.0"]
                same = [(i, j) for i, j in focal if rows[j]["guy_coda_type"].strip() == "1+1+3"]
                print("links", tag, c.row, ms, shift, len(links), len(focal), len(same))
                if wear and ms == 1 and shift == 0:
                    def inside(t, r):
                        start = Decimal(rows[r]["TsTo"])
                        return wear[t][0] <= start and start + Decimal(rows[r]["Duration"]) < wear[t][1]

                    for i, j in same:
                        print("wear-link", tag, i, partner, j, int(inside(tag, i)), int(inside(partner, j)))
                if details:
                    for i, j in links:
                        print("pair", tag, ms, shift, i, j, int((i, j) in focal), int((i, j) in same))


def review_grid(frame, days, dates, scenario, mode, empty, omit):
    choices = [tags + (["114a"] if empty and day == "2014-04-24" else [])
               for day, tags in days.items() if day != omit]
    samples, lengths = [], []
    for tags in itertools.product(*choices):
        cases = [c for tag in tags for c in frame.get(tag, ())]
        lengths.append(len({dates[c.tag] for c in cases}))
        samples.append(metrics(cases, dates))
    print("review", scenario, mode, int(empty), omit, len(samples),
          min(lengths), max(lengths), max(a[1] for a, b, n in samples), max(n for a, b, n in samples),
          *(f"{op([contrast(s[i]) for s in samples]):+.8f}" for i in (0, 1)
            for op in (min, median, max)))


def review(path, known, calls, dates, days, primary, data):
    for scenario in ("original", "cut", "cut-30"):
        changed = {}
        if scenario != "original":
            for tag, t in POSSIBLE_END.items():
                cut = t-30 if scenario == "cut-30" else t
                trace = pressure(path, known, tag, dates[tag], cut=cut)
                changed[tag] = score(tag, calls[tag], trace, False, scenario)
        for mode in ("end", "close"):
            frame = {t: changed.get(t, v)[mode] for t, v in data.items()}
            for tag in changed:
                before, after = set(data[tag][mode]), set(frame[tag])
                for sign, delta in (("lost", before-after), ("added", after-before)):
                    for c in sorted(delta, key=lambda x: x.row):
                        print("change", scenario, mode, sign, tag, c.row, int(c.unanimous),
                              int(c.shallow), c.crossing)
            a, b, n = metrics([c for tag in primary for c in frame[tag]], dates)
            print("recount", scenario, mode, *a, *b, n, f"{contrast(a):+.8f}", f"{contrast(b):+.8f}")
            for empty, omit in itertools.product((False, True), ("none", "2016-05-12")):
                review_grid(frame, days, dates, scenario, mode, empty, omit)


def transfer(path, folder, known, calls, dates, days, primary, data, wear):
    """Keep the original bouts and vary the label and usable pressure record."""
    starts, long = {}, {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        lengths = {i: Decimal(r["Duration"]) for i, r in enumerate(csv.DictReader(stream), 2)}
    for tag in calls:
        for b in bouts(calls[tag]):
            row = b[0][-1]
            starts[row] = b[0][0]
            long[row] = all(t == "1+1+3" and lengths[i] >= Decimal("1.075") for _, _, t, _, i in b)
    for screen in ("original", "wear", "cautious"):
        frame = {}
        for tag in sorted(calls):
            if screen == "original":
                frame[tag] = data[tag]
                continue
            start, stop = wear[tag]
            if screen == "cautious" and tag == "090b":
                frame[tag] = {"end": [], "close": []}
                continue
            if screen == "cautious":
                stop = min(stop, {"091a": 6432, "078c": 16346}.get(tag, stop))
            trace = pressure(folder, known, tag, dates[tag], cut=stop)
            screened = score(tag, calls[tag], trace, False, screen)
            frame[tag] = {m: [c for c in screened[f] if starts[c.row] >= start]
                          for m, f in (("end", "full"), ("close", "close-full"))}
        for mode, label in itertools.product(("end", "close"), ("any", "long")):
            by_tag = {}
            for tag in sorted(frame):
                group = [c if label == "any" else replace(c, unanimous=long[c.row])
                         for c in frame[tag][mode]]
                by_tag[tag] = group
                if label == "any" and screen != "original":
                    retained = {c.row for c in group}
                    print("loss", screen, mode, tag, *(c.row for c in data[tag][mode] if c.row not in retained))
                if label == "long" and screen == "original" and mode == "end":
                    for c in frame[tag][mode]:
                        if c.unanimous and not long[c.row]:
                            print("shorter", tag, c.row)
            for name, tags in (("primary", primary), ("pooled", sorted(by_tag))):
                cases = [c for t in tags for c in by_tag[t]]
                a, b, n = metrics(cases, dates)
                keys = defaultdict(set)
                for c in cases:
                    if c.crossing:
                        keys[c.tag, c.crossing].add(c.unanimous)
                both = sorted(f"{t}:{i}" for (t, i), v in keys.items() if len(v) == 2)
                print("screen", screen, mode, label, name, *a, *b, n, len(keys), len(both), *both)
            grid = []
            for tags in itertools.product(*days.values()):
                a, _, n = metrics([c for t in tags for c in by_tag[t]], dates)
                grid.append((sum(bool(by_tag[t]) for t in tags), a[1], n))
            used, totals, mixed = zip(*grid)
            print("bound", screen, mode, label, len(grid), min(used), max(used),
                  max(totals), max(mixed), sum(k >= 20 and n >= 5 for _, k, n in grid))


def run(path, folder, details, witness, check_review, deployments=None):
    known = sources()
    wear = {}
    if deployments:
        check(deployments, DEPLOYMENTS)
        with deployments.open(newline="") as stream:
            wear = {r["tag"][-4:]: (int(r["on_whale_s"]), int(r["off_whale_s"]))
                    for r in csv.DictReader(stream)}
    calls, dates, days, primary = read_calls(path, known)
    data = {}
    for tag in sorted(calls):
        trace = pressure(folder, known, tag, dates[tag], inspect=check_review)
        data[tag] = score(tag, calls[tag], trace, details)
    print("primary", *primary)
    if check_review:
        review(folder, known, calls, dates, days, primary, data)
    if wear:
        transfer(path, folder, known, calls, dates, days, primary, data, wear)
    if witness:
        witnesses(path, folder, known, calls, dates, days,
                  [c for t in primary for c in data[t]["end"]], details, wear)
    for mode in MODES:
        def pool(tags):
            return [c for tag in tags for c in data[tag][mode]]

        base = pool(primary)
        if mode == "end" and metrics(base, dates) != ((6, 15, 19, 70), (5, 7, 16, 35), 4):
            raise ValueError("Reconcile #474 primary counts")
        for tag in data:
            a, b, _ = metrics(pool([tag]), dates)
            print("tag", mode, dates[tag], tag, *a, *b)
        describe(mode, "primary", base, dates)
        describe(mode, "pooled", pool(data), dates)
        for day in days:
            a, b, n = metrics([c for c in base if dates[c.tag] != day], dates)
            print("omit", mode, day, *a, *b, n, f"{contrast(a):+.8f}", f"{contrast(b):+.8f}")
        for omit in ("none", "2016-05-12"):
            choices = [tags for day, tags in days.items() if day != omit]
            grid = Counter()
            gaps = [[], []]
            for tags in itertools.product(*choices):
                a, b, n = metrics(pool(tags), dates)
                grid[a[1], n] += 1
                for values, tally in zip(gaps, (a, b)):
                    values.append(contrast(tally))
                if details:
                    print("choice", mode, omit, ",".join(tags), *a, *b, n)
            for (num, mixed), freq in sorted(grid.items()):
                print("grid", mode, omit, num, mixed, freq)
            print("range", mode, omit, sum(grid.values()),
                  sum(v for (u, n), v in grid.items() if u >= 20 and n >= 5),
                  *(f"{op(g):+.8f}" for g in gaps for op in (min, max)))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("s19a", type=Path)
    cli.add_argument("s06", type=Path)
    cli.add_argument("--details", action="store_true")
    cli.add_argument("--witness", action="store_true", help="Check all-nonfocal shallow unanimous bouts")
    cli.add_argument("--review", action="store_true", help="Check empty selections and possible releases")
    cli.add_argument("--wear", type=Path, help="Check the long label and wear with #1632 deployments.csv")
    args = cli.parse_args()
    run(args.s19a, args.s06, args.details, args.witness, args.review, args.wear)
