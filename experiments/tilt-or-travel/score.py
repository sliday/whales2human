"""Does a contracting opening predict travel in the direction of prior tilt?"""
import csv
import hashlib
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from itertools import accumulate, product
from math import log, radians
from pathlib import Path
from typing import NamedTuple

import numpy as np
from scipy.io import loadmat

ROOT = Path(__file__).resolve().parents[1]
PINS = {key: h for file in ("inputs.sha256", "recipient-pace.sha256")
        for h, key in (line.split() for line in (ROOT / file).read_text().splitlines())}
# One view per date, in order. Seconds before possible tag release already removed.
DAYS = {"14_106a": 30625, "14_114b": 23360, "14_119a": 33440,
        "15_061b": 26800, "15_078a": 35570, "15_085a": 34230, "15_090a": None,
        "15_091a": None, "15_097a": None, "15_100b": None, "16_115b": None,
        "16_134a": None}
TRAIN = list(DAYS)[:7]
TEST = list(DAYS)[7:]
S = 10_000_000  # 0.1 microsecond ticks, including all S01 decimal places
WAIT = 8*S//10


class Event(NamedTuple):
    day: str
    rec: str
    line: int
    start: int
    n: int
    q: float
    base: tuple
    y: float


def verify(file, key):
    with file.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != PINS[key]:
            raise ValueError(f"Unexpected digest for {key}")


def annotations(table, extra=False):
    verify(table, "S19A/dswp-2014-2016-retagged-maor-2025.csv" if extra
           else "S01/sperm-whale-dialogues.csv")
    tags = defaultdict(list)
    with table.open(newline="", encoding="utf-8-sig") as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            tag = row["REC"][2:6]
            if extra:
                if tag not in ("103a", "133a", "133b"):
                    continue
                assert row["Tag"] == "sw"+tag
                assert row["Focal"] == ("" if tag == "133b" else
                                        "1.0" if row["Whale"] == "1" else "0.0")
            cols = ["TsTo"] + [f"ICI{j}" for j in range(1, int(row["nClicks"]))]
            t = tuple(accumulate(round(float(row[k])*S) for k in cols))
            assert all(a < b for a, b in zip(t, t[1:]))
            tags[tag].append((t, i, row["REC"], int(row["Whale"])))
    return tags


def inputs(tags, sensors, days=DAYS):
    for day, bound in days.items():
        step = 800_000 if day.endswith(("133b", "134a")) else S//10
        name = f"sw{day}prh{13 if step == 800_000 else 10}.mat"
        verify(sensors/name, "S06/"+name)
        mat = loadmat(sensors/name, variable_names=["fs", "p", "pitch"], squeeze_me=True)
        assert mat["fs"] == S/step
        signals = np.column_stack((mat["p"], mat["pitch"])).astype(float)
        stop = min(len(signals)*step, bound*S if bound else len(signals)*step)
        rows = sorted(tags[day[-4:]], key=lambda a: (a[0][0], a[1]))
        print("input", day, len(set(r[2] for r in rows)), len(rows),
              sum(len(r[0]) for r in rows), Counter(r[3] for r in rows),
              rows[0][0][0]/S, max(r[0][-1] for r in rows)/S, "stop", stop/S)
        yield day, rows, signals, stop, step


def prefix(t, line, marks, owners, third=False):
    if third and len(t) < 3:
        return "short"
    issue = t[2] if third else t[0]+WAIT
    visible = t[:bisect_right(t, issue)]
    if len(visible) < 3:
        return "short"
    a, b = visible[1]-visible[0], visible[2]-visible[1]
    if min(a, b) < S//100:
        return "tiny"
    lo = bisect_left(marks, t[0]-S//500)
    hi = bisect_right(marks, issue)
    if any(other != line for other in owners[lo:hi]):
        return "clash"
    return log((a+b)/S), (a-b)/(a+b)


def cases(view, offset, flow, third=False, allow_clash=False):
    day, rows, signals, stop, step = view
    marks, owners = zip(*sorted((x, i) for t, i, _, _ in rows for x in t))
    if allow_clash:  # Remove only the competing-mark veto for the coverage audit.
        marks, owners = (), ()

    def read(end, depth_only=False):
        if end < S//2 or end > stop:
            return None
        ticks = signals[(end-S//2+step-1)//step:(end+step-1)//step]
        window = ticks[:, 0] if depth_only else ticks
        if np.isfinite(window).all():
            return np.median(window, axis=0)
        return None

    for t, i, rec, role in rows:
        if role <= 1:
            continue
        cue = prefix(t, i, marks, owners, third)
        wait = t[2]-t[0] if third and len(t) >= 3 else WAIT
        if offset == 0:
            limit = bisect_right(marks, t[0]+wait)
            assert cue == prefix(t[:bisect_right(t, t[0]+wait)], i,
                                 marks[:limit], owners[:limit], third)
        if isinstance(cue, str):
            flow[cue] += 1
            continue
        span, q = cue
        onset = t[0]+round(offset*S)
        issue = onset+wait
        hist = [read(onset+dt) for dt in (0, -2*S, -5*S, wait)]
        if issue >= stop or any(x is None for x in hist):
            flow["history"] += 1
            continue
        (d, p), (d2, p2), (d5, p5), (di, pi) = hist
        if (d-d2)*p <= 0:
            flow["no_conflict"] += 1
            continue
        n = 1 if p < 0 else -1
        counts = Counter(k == 1 for times, _, group, k in rows
                         if rec == group and t[0]-10*S <= times[0] < t[0])
        base = (n, d, d-d2, d-d5, p, p2, p5, di-d, pi-p, counts[True],
                counts[False], span, abs(q))
        future = read(issue+5*S, depth_only=True)
        if future is None:
            flow["missing_"+("faster" if q > 0 else "other")] += 1
            continue
        flow["scored"] += 1
        yield Event(day, rec, i, t[0], n, q, base, future-di)


def matrix(events, q=None):
    if q is None:
        q = np.array([e.q for e in events])
    x = np.array([e.base for e in events])
    x[:, -1] = abs(q)
    return np.column_stack((x, q, q*x[:, 0]))


def fit(events):
    x = matrix(events)
    y = np.array([e.y for e in events])
    center, sd = x.mean(axis=0), x.std(axis=0)
    scale = np.divide(1., sd, out=np.zeros_like(sd), where=np.ptp(x, axis=0) > 0)
    z = (x-center)*scale
    models = []
    for features in (z[:, :-1], z):
        coef = np.linalg.solve(features.T@features+10*np.eye(features.shape[1]),
                               features.T@(y-y.mean()))
        models.append(coef)

    def predict(test, q=None):
        v = (matrix(test, q)-center)*scale
        return np.column_stack((np.zeros(len(test)), [e.base[3] for e in test],
                                y.mean()+v[:, :-1]@models[0], y.mean()+v@models[1]))
    return predict, models[1][-1]


def errors(events, predictions):
    return (predictions - np.array([e.y for e in events])[:, None])**2


def report(label, events, losses):
    if not events:
        print(label, "empty")
        return
    by_day = defaultdict(list)
    for e, loss in zip(events, losses):
        by_day[e.day].append(loss)
    avg = np.mean([np.mean(group, axis=0) for group in by_day.values()], axis=0)
    print(label, len(events), len(by_day), "down", sum(e.n == 1 for e in events),
          "wins", sum(losses[:, 3] < losses[:, 2]), "MSE", *(f"{v:.9f}" for v in avg),
          "saving%", round(100*(1-avg[3]/avg[2]), 5))
    return avg


def rotations(events, predict, gains):
    rng = np.random.default_rng(20261223)
    groups = defaultdict(list)
    for i, e in enumerate(events):
        groups[e.rec].append(i)
    movable = [ix for ix in groups.values() if len(ix) > 1]
    weights = Counter(e.day for e in events)
    w = np.array([1/(len(weights)*weights[e.day]) for e in events])
    null = []
    q = np.array([e.q for e in events])
    for _ in range(999):
        shuffled = q.copy()
        for ix in movable:
            shuffled[ix] = np.roll(q[ix], rng.integers(len(ix)))
        losses = errors(events, predict(events, shuffled))
        null.append(w@(losses[:, 2]-losses[:, 3]))
    print("rotation", sum(map(len, movable)), "movable of", len(events),
          "observed", gains.mean(), "p95", np.percentile(null, 95),
          "at least observed", sum(v >= gains.mean()-1e-12 for v in null))


def evaluate(name, rows, primary=False):
    train = [e for e in rows if e.day in TRAIN]
    test = [e for e in rows if e.day in TEST]
    if not train or not test:
        print(name, "insufficient", len(train), len(test))
        return
    predict, slope = fit(train)
    pred = predict(test)
    loss = errors(test, pred)
    print(name, "train", len(train), "added slope", slope)
    report(name, test, loss)
    if not primary:
        return
    print("cases day line REC n q already_toward_nose actual base interaction")
    for e, p in zip(test, pred):
        print("case", e.day, e.line, e.rec, e.n, f"{e.q:.5f}", e.n*e.base[7] > 0,
              *(f"{v:.10f}" for v in (e.y, *p[2:])))

    def subset(label, cond):
        sel = np.array([cond(e) for e in test])
        return report(label, [e for e in test if cond(e)], loss[sel])

    for side in (-1, 1):
        subset("nose "+str(side), lambda e: e.n == side)
    by_day = []
    for day in dict.fromkeys(e.day for e in test):
        values = subset(day, lambda e: e.day == day)
        by_day.append(values[2]-values[3])
        subset("omit "+day, lambda e: e.day != day)
    gains = np.array(by_day)
    boot = np.mean(list(product(gains, repeat=len(gains))), axis=1)
    print("gain", gains.mean(), "date interval", np.percentile(boot, [2.5, 97.5]))
    rotations(test, predict, gains)
    # Additional diagnostics after the primary count was known.
    subset("still opposed", lambda e: e.n*e.base[7] < 0 and e.n*(e.base[4]+e.base[8]) < 0)
    largest = Counter(e.day for e in train).most_common(1)[0][0]
    reduced, s = fit([e for e in train if e.day != largest])
    print("omit largest training day", largest, "slope", s)
    report("reduced", test, errors(test, reduced(test)))
    return test


def audit(tags, views, events):
    """Retrospective checks only. Full-train matches use later clicks."""
    for group in (TRAIN, TEST):
        print("support", Counter((e.n, int(np.sign(e.q))) for e in events if e.day in group))
    adjusted = []
    for day, rows, signals, stop, step in views:
        if day in TEST:
            counts = Counter()
            marks, owners = zip(*sorted((x, i) for t, i, _, _ in rows for x in t))
            for t, i, rec, role in rows:
                if role <= 1:
                    continue
                onset = t[0]
                bins = []
                for end in (onset, onset-2*S):
                    if end < S//2 or end > stop:
                        break
                    a, b = ((x+step-1)//step for x in (end-S//2, end))
                    bins.append(np.median(signals[a:b], axis=0))
                if len(bins) != 2 or not np.isfinite(bins).all():
                    counts["missing"] += 1
                    continue
                d, p = bins[0]
                if (d-bins[1][0])*p <= 0:
                    counts["other"] += 1
                elif p < 0:
                    counts["down"] += 1
                else:
                    counts["up"] += 1
                    print("up", day, i, rec, prefix(t, i, marks, owners),
                          len(t), (t[2]-onset)/S if len(t) >= 3 else None)
            print("all starts", day, dict(counts))

        siblings = [r for key, group in tags.items()
                    if key[:3] == day[3:6] and key != day[3:] for r in group]

        def matches(t):
            return [(line, k) for u, line, _, k in siblings
                    if 1 < len(t) == len(u) and max(abs(np.diff(t)-np.diff(u))) <= S//500]

        disputed = {i for t, i, _, k in rows if k == 1 and any(v == 1 for _, v in matches(t))}
        for e in events:
            if e.day != day:
                continue
            if day in TEST:
                t = next(t for t, i, _, _ in rows if i == e.line)
                print("audit", e.line, "siblings", len(siblings), "matches", matches(t),
                      "pitch deg, m/2s, m/0.8s",
                      *np.round([np.degrees(e.base[4]), e.base[2], e.base[7]], 5))
            drop = [i for t, i, rec, _ in rows if i in disputed and rec == e.rec
                    and e.start-10*S <= t[0] < e.start]
            if drop:
                print("prior disputed", e.line, drop)
            base = list(e.base)
            base[9] -= len(drop)
            adjusted.append(e._replace(base=tuple(base)))
    evaluate("exclude disputed history", adjusted)


def main(table, folder):
    tags = annotations(table)
    views = list(inputs(tags, folder))
    print("MSE order: zero, previous, base, interaction")
    primary = []
    for view in views:
        flow = Counter()
        events = list(cases(view, 0, flow))
        print("flow", view[0], dict(flow), "down", sum(e.n == 1 for e in events),
              "faster", sum(e.q > 0 for e in events),
              "already", sum(e.n*e.base[7] > 0 for e in events))
        primary.extend(events)
    test = evaluate("main", primary, True)
    for offset in (-10, -.5, .5):
        rows = [e for v in views for e in cases(v, offset, Counter())]
        evaluate(f"time {offset}", rows)
        old = {e.line: e for e in test}
        new = {e.line: e for e in rows if e.day in TEST}
        print("lost", sorted(old.keys()-new.keys()), "new", sorted(new.keys()-old.keys()),
              "flip nose", sorted(k for k in old.keys() & new.keys() if old[k].n != new[k].n))
    evaluate("strong", [e for e in primary if abs(e.base[4]) >= radians(5)
                        and abs(e.base[2]) >= .05])
    last = defaultdict(lambda: -6*S)
    spaced = []
    for e in primary:
        if e.start-last[e.day] >= 6*S:
            spaced.append(e)
            last[e.day] = e.start
    evaluate("spaced", spaced)
    audit(tags, views, primary)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
