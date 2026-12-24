"""T-1799. Audit the warning time left in T-1328's original ten minutes."""
import hashlib
import sys
import warnings
from collections import defaultdict
from dataclasses import dataclass
from itertools import permutations
from pathlib import Path
from statistics import mean

import numpy as np
import rdata
from scipy.io import loadmat

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "silence-or-schedule"))
import silence_or_schedule as sos

cs = sos.cs
GROUPS = cs.DEPTH | cs.SHARED_CLICKS | {"sw19_241": sos.NORWAY["sw19_241"]}
WAIT = 480.2
FLAGS = {"061b": 26800, "078a": 35570, "090b": 32455, "119a": 33440, "119b": 31590}


def verify(path, digest):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != digest:
            raise ValueError(f"Different input {path.name}")


def inputs(folder):
    tags = {tag for groups in GROUPS.values() for g in groups for tag in g}
    pins = {}
    for name in ("inputs.sha256", "last-ascent.sha256"):
        for line in (ROOT / name).read_text().splitlines():
            if line and not line.startswith("#"):
                digest, path = line.split(maxsplit=1)
                pins[path] = digest
    pressure = {}
    for tag in sorted(tags):
        if tag.startswith(("sw14", "sw15")) and tag != "sw15_078d":
            path = f"S06/{tag}prh10.mat"
            verify(folder / path, pins[path])
            data = loadmat(folder / path, variable_names=["p", "fs"], squeeze_me=True)
            if data["fs"] != 10:
                raise ValueError(tag)
            pressure[tag] = data["p"]

    name = "Supplementary_data.Rdata"
    verify(folder / name, sos.FILES[name])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        data = rdata.read_rda(folder / name)
    tab = data["mtab"]
    minutes = {}
    for tag, origin in GROUPS["sw19_241"][0].items():
        mask = (tab["ind"].astype(str) == tag).to_numpy()
        minutes[tag] = (tab["datetime"].to_numpy(float)[mask] - origin,
                        np.asarray(data["fitBool_baseline"], bool)[mask])

    path = folder / "clall.txt"
    verify(path, cs.SHA256)
    raw = defaultdict(dict)
    with path.open() as stream:
        next(stream)
        for line in stream:
            _, t, quoted, z = line.split()
            tag = quoted.strip('"')
            if tag in tags:
                raw[tag].setdefault(float(t), float(z) if z != "NA" else np.nan)
    clicks = {tag: np.array(sorted(row.items())).T for tag, row in raw.items()}
    return clicks, minutes, pressure, tab


@dataclass(frozen=True)
class Run:
    tag: str
    number: int
    start: float
    length: float
    deep: bool
    flags: str

    def label(self):
        return f"{self.tag[-1]}{self.number}{self.flags}"


def retained(day, groups, clicks, minutes):
    replay = sos.Date(day, groups, clicks, minutes)
    whales = {tag: cs.Whale(*clicks[tag]) for tag in replay.start}
    runs = {}
    for tag, starts in replay.start.items():
        w = whales[tag]
        shared = np.concatenate([
            cs.shared(w.t + g[tag], whales[other].t + g[other]) - g[tag]
            for g in groups if tag in g for other in g if other != tag
        ])
        runs[tag] = []
        for n, s in enumerate(starts, 1):
            k = w.start.searchsorted(s)
            flags = ("s" if cs.beside(s, shared) else "") + ("e" if cs.beside(w.end[k], shared) else "")
            runs[tag].append(Run(tag, n, s, w.end[k] - s, bool(w.last_depth[k] >= 100), flags))
    print(day, "usual", sum(len(w.t) for w in whales.values()), "runs", sum(len(w.start) for w in whales.values()),
          "whole", sum(w.whole.sum() for w in whales.values()), "retained", sum(map(len, runs.values())))
    return runs


def links(day, groups, runs, low, high):
    for i, g in enumerate(groups):
        def in_span(tag, i=i):
            lo, hi = cs.SPAN.get((day, i, tag), (0, np.inf))
            return [r for r in runs[tag] if lo <= r.start <= hi - r.length]

        for a, b in permutations(g, 2):
            if len(runs[b]) < 2:
                continue
            for sender in in_span(a):
                for listener in in_span(b):
                    lag = listener.start + g[b] - sender.start - g[a]
                    if low <= lag < high:
                        yield sender, listener, lag


def period(d):
    if -600 <= d < 0:
        return "pre"
    if 0 <= d <= WAIT:
        return "early"
    return "late" if WAIT < d < 600 else "out"


def deep_hit(a, b, lag):
    return int(a.deep and b.deep and period(b.length + lag - a.length) == "late")


def score(pairs, runs):
    # Rows: pre, early, late, deep late. Columns: observed, comparison.
    table = np.zeros((4, 2))
    donors_used = 0
    for a, b, lag in pairs:
        age = a.length - lag
        pool = [r.length for r in runs[b.tag]]
        for k, label in enumerate(("pre", "early", "late")):
            table[k, 0] += period(b.length - age) == label
            for x in pool:
                if x <= b.length and period(x - age) == label:
                    table[k, 1] += 1 / sum(y >= x for y in pool)
        donors = [r for r in runs[a.tag] if r != a]
        if donors:
            donors_used += 1

            table[3] += deep_hit(a, b, lag), mean(deep_hit(r, b, lag) for r in donors)
    return table, donors_used


def motion(pressure, run, t, sender):
    """Classify only where pressure spans both the reference and the endpoint."""
    tag = run.tag
    end = run.start + run.length
    first, last = min(t, end) - 80, max(t, end) + WAIT
    if tag not in pressure or last >= FLAGS.get(tag[-4:], np.inf):
        return "NA"
    if tag == "sw15_078c" and first <= 16376 and last >= 16316:
        return "NA"
    if tag == "sw15_091a" and first <= 6432 < last:
        return "NA"
    shift = 11.23 if tag == "sw15_091a" and first > 6432 else 0
    p = pressure[tag]

    def index(s):
        return int(np.floor((s - shift) * 10))

    def window(start, stop):
        return p[index(start):index(stop) + 1]

    if index(first) < 0 or index(last) >= len(p) or not np.isfinite(window(first, last)).all():
        return "NA"
    if sender:
        return "surface" if np.min(window(t, t + WAIT)) <= 10 else "below"

    def state(s):
        now = np.median(window(s - 20, s))
        rise = np.median(window(s - 80, s - 60)) - now
        return ("R" if rise > 30 else "-") + ("S" if now < 200 else "-")

    return state(t) + "/" + state(t + WAIT)


def show(label, table):
    print(f"{label:20s}", *(f"{x:2.0f}/{y:6.3f}" for x, y in table))


def main(folder):
    clicks, minutes, pressure, tab = inputs(folder)
    by_day, strict, close = {}, {}, {}
    decisions = []
    survivors = []
    for day, groups in GROUPS.items():
        runs = retained(day, groups, clicks, minutes)
        clean = {t: [r for r in rs if not r.flags] for t, rs in runs.items()}
        for dest, pool, lo, hi in [(by_day, runs, 180, 900), (strict, clean, 180, 900), (close, runs, 0, 180)]:
            pairs = list(links(day, groups, pool, lo, hi))
            dest[day], donors = score(pairs, pool)
            print("  lag", lo, hi, "links", len(pairs), "with donors", donors, "strict", pool is clean)
            if dest is by_day:
                decisions.extend(pairs)
                for a, b, lag in pairs:
                    if b.length + lag - a.length > WAIT:
                        donors = [r for r in runs[a.tag] if r != a and b.length + lag - r.length > WAIT]
                        survivors.append((a, b, lag, donors))

    total = sum(by_day.values())
    if (len(decisions) != 24 or total[0, 0] != 3
            or total[1:3, 0].sum() != 13 or round(total[1:3, 1].sum(), 2) != 8.82):
        raise ValueError("Check replay against T-1328")
    print("links", len(decisions), "unique B", len({b for _, b, _ in decisions}))
    print("A B (s/e = doubtful start/end), period, both deep, A surface, B rise/shallow at stop/decision")
    for a, b, lag in decisions:
        t = a.start + a.length
        print(a.tag[:-1], a.label(), b.label(), period(b.length + lag - a.length),
              int(a.deep and b.deep), motion(pressure, a, t, True), motion(pressure, b, b.start + a.length - lag, False))

    print("observed/comparison: pre, early, late, deep late vs other A")
    for day, table in by_day.items():
        show(day, table)
        show("without " + day, total - table)
        show("strict " + day, strict[day])
    show("all", total)
    show("strict", sum(strict.values()))
    show("lag under 180", sum(close.values()))
    delta = [v[3, 0] - v[3, 1] for v in by_day.values()]
    k = sum(x != 0 for x in delta)
    print("positive", sum(x > 0 for x in delta), "nonzero", k, "best sign p", 0.5**int(k))
    print("late at 480", sum(480 < b.length + lag - a.length < 600 for a, b, lag in decisions))
    for sign in (-1, 1):
        for a, b, lag in decisions:
            d = b.length + lag - a.length
            shifted = d - sign * (60 if a.tag.startswith("sw02") else 3)
            if period(d) != period(shifted):
                print("shift", sign, a.tag, a.number, b.label(), period(d), "->", period(shifted))

    posthoc(survivors, tab)


def posthoc(survivors, tab):
    print("Post hoc: B still going at decision, true and donor clocks")
    actual, expected = [], []
    for a, b, lag, donors in survivors:
        if donors:
            actual.append(deep_hit(a, b, lag))
            expected.append(mean(deep_hit(r, b, lag) for r in donors))
        print(a.tag, a.number, b.label(), "eligible donors", len(donors))
        if a.tag.startswith("sw19") and period(b.length + lag - a.length) == "late":
            utc = a.start + a.length + GROUPS["sw19_241"][0][a.tag]
            print("A/B deep", a.deep, b.deep)
            for tag in [a.tag, b.tag]:
                rows = tab[tab.ind == tag].sort_values("datetime")
                for point in (utc, utc + WAIT):
                    prev = rows[rows.datetime <= point].tail(2)
                    t0, t1 = prev.datetime.to_numpy()
                    p0, p1 = prev.depth_first.to_numpy()
                    if t1 - t0 != 60 or point - t1 >= 60 or not np.isfinite([p0, p1]).all():
                        raise ValueError("Missing Norwegian minute")
                    print(tag, "decision" if point > utc else "stop",
                          "rise", bool(p0 - p1 > 30), "shallow", bool(p1 < 200))
    print("active", len(survivors), "matched", len(actual), "deep late", sum(actual), "vs", round(sum(expected), 3))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
