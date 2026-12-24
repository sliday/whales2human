"""T-776. Four-click sex templates and another voice's next gap. See rhythm-sex-plan.md."""

import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from datetime import datetime
from hashlib import sha256
from itertools import accumulate, combinations, islice
from pathlib import Path
from random import Random
from statistics import fmean, median

MS = 1_000_000  # integer nanoseconds
F = {5130, 5560, 5561, 5563, 5722, 5703, 5727}
U = {5151, 5562, 6058, 6035}
MALE = {5703, 5727, 6035, 6070}
YOUNG = MALE | {6058}


def rows(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Check version and line endings of {path.name}")
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def group(items, key):
    groups = defaultdict(list)
    for x in items:
        groups[key(x)].append(x)
    return groups


@dataclass(frozen=True)
class Call:
    key: int
    day: str
    who: int  # negative local role for nonwearers on tags, zero for unknown historical
    gaps: tuple
    rec: str | int = ""
    t: int = 0
    ok: bool = True
    pulse: float | None = None

    @property
    def times(self):
        return list(accumulate(self.gaps, initial=self.t))

    def usable(self, n=3):
        return self.ok and len(self.gaps) >= n and min(self.gaps[:n]) >= 15*MS


def ns(x):
    return round(float(x)*1e9)


def gaps(row, limit=None):
    stop = int(row["nClicks"])
    if limit is not None:
        stop = min(stop, limit+1)
    return tuple(ns(row[f"ICI{i}"]) for i in range(1, stop))


def disputes(calls):
    bad = set()
    for block in group(calls, lambda x: (x.day, len(x.gaps))).values():
        for a, b in combinations(block, 2):
            if a.who != b.who and len(a.gaps) >= 3 and all(
                    abs(x-y) <= 2*MS for x, y in zip(a.gaps, b.gaps)):
                bad.update((a.key, b.key))
    return bad


def catalogue(d, full):
    data = rows(d / "S01/DominicaCodas.csv",
                "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45")
    calls = {}
    for r in islice(data, 4930):
        day = datetime.strptime(r["Date"], "%d/%m/%Y").date().isoformat()
        if full or day.startswith("2005"):
            who = int(r["IDN"]) if r["IDN"].isdigit() else 0
            known = who in F | U
            if known and r["Unit"] != ("F" if who in F else "U"):
                raise ValueError("Check roster")
            k = int(r["codaNUM2018"])
            calls[k] = Call(k, day, who, gaps(r), ok=known)
    bad = disputes(c for c in calls.values() if c.ok)
    for k in bad:
        calls[k] = replace(calls[k], ok=False)
    print("catalogue", len(calls), "outside roster", sum(not a.ok for a in calls.values())-len(bad),
          "disputed", sorted(bad))
    return calls


def mean_vector(vectors):
    return tuple(map(fmean, zip(*vectors)))


def features(g, span):
    s = sum(g[:3])
    return (s/MS,) if span else tuple(x/s for x in g[:3])


def fit(train, male=MALE, span=False):
    whales = group(train, lambda c: c.who)
    profiles = {i: mean_vector(features(c.gaps, span) for c in w) for i, w in whales.items()}
    return tuple(mean_vector(v for i, v in profiles.items() if (i in male) == m)
                 for m in [False, True])


def vote(centres, g):
    x = features(g, len(centres[0]) == 1)
    female, male = [sum((a-b)**2 for a, b in zip(x, v)) for v in centres]
    return male < female


def accuracy(calls, centres, male=MALE):
    rates = {i: fmean(vote(centres, c.gaps) == (i in male) for c in block)
             for i, block in group(calls, lambda c: c.who).items()}
    if not (rates.keys() & male) or not (rates.keys() - male):
        return None
    return fmean(fmean(v for i, v in rates.items() if (i in male) == m) for m in [False, True])


def marker(label, source, train, details):
    calls = [c for c in source if c.usable()]
    rhythm, span = fit(train), fit(train, span=True)
    print(label, "assigned", len(source), "usable", len(calls), "clicks",
          sum(len(c.gaps)+1 for c in calls), "dates", len({c.day for c in calls}))
    for i, seq in sorted(group(calls, lambda c: c.who).items()):
        print("ID, n, male votes rhythm/span", i, len(seq),
              *(sum(vote(t, c.gaps) for c in seq) for t in [rhythm, span]))
    print("balanced rhythm/span, young rhythm", accuracy(calls, rhythm), accuracy(calls, span),
          accuracy([c for c in calls if c.who in YOUNG], rhythm))
    if details:
        for c in calls:
            print("mark", label, c.key, c.day, c.who, int(vote(rhythm, c.gaps)), int(vote(span, c.gaps)))
    for day, part in sorted(group(calls, lambda c: c.day).items()):
        print("date, n, accuracy, omit", day, len(part), accuracy(part, rhythm),
              accuracy([c for c in calls if c.day != day], rhythm))
    if label == "U":
        # Best cutoff on the held-out scores is an optimistic diagnostic only.
        def margin(c):
            x = features(c.gaps, False)
            return sum((a-b)**2 - (a-d)**2 for a, b, d in zip(x, *rhythm))

        scores = [(margin(c), c.who) for c in calls]
        rates = Counter(i for _, i in scores)
        print("best U balanced, cutoff", max(
            (sum(((s > cut) == (i in MALE)) / (2*rates[i]*(1 if i in MALE else 3))
                 for s, i in scores), cut) for cut in [-1] + [s for s, _ in scores]))
        for i in sorted(U):
            print("U daily male votes / calls", i, [(k, sum(vote(rhythm, c.gaps) for c in v), len(v))
                  for k, v in sorted(group([c for c in calls if c.who == i], lambda c: c.day).items())])
        for stage in (False, True):
            values = []
            for pool in combinations(sorted({c.who for c in train}), 2):
                if stage and set(pool) != F & MALE:
                    continue
                for i in sorted(U):
                    if not stage or i in YOUNG:
                        values.append(accuracy(calls, fit(train, set(pool)), {i}))
            print("stage fixed", stage, "tail",
                  sum(x >= accuracy(calls, rhythm)-1e-12 for x in values), len(values))
    return calls


def fragments(d, hist):
    index = rows(d / "borrow-links.csv",
                 "75e311fa035b751639f2c059e75b8bceae54cd90f30a138d79abc33cc378a466")
    sample = [r for r in index if r["key"] in ("2", "3", "9")]
    mapped = [replace(hist[int(r["uid"])], t=int(r["relative_ns"]), rec=int(r["group"]))
              for r in sample if r["clip"]]
    print("indexed, unmapped", len(sample), len(sample)-len(mapped))
    return mapped


@dataclass(frozen=True)
class Trial:
    a: Call
    b: Call
    prior: int
    h: float  # all forecast quantities in ms
    clash: bool

    @property
    def y(self):
        return self.b.gaps[2]/MS

    def copy(self, a):
        return (a.gaps[2]/MS) * (sum(self.b.gaps[:2])/sum(a.gaps[:2]))

    def same(self, a, centres):
        return vote(centres, a.gaps) == (self.b.who in MALE)

    def forecasts(self, rhythm, span):
        a, b = self.a, self.b
        match = self.same(a, rhythm)
        follow = .75*self.h + .25*self.copy(a)
        tests = [True, match, not match, self.same(a, span)]
        if a.who > 0:
            tests += [(a.who in male) == (b.who in male) for male in (MALE, YOUNG)]
        return [self.h, b.gaps[1]/MS] + [follow if ok else self.h for ok in tests]


def baseline(train, b, recent):
    def distance(x):
        return abs(x.gaps[0]-b.gaps[0]) + abs(x.gaps[1]-b.gaps[1]), x.key

    h = median(x.gaps[2] for x in sorted(train, key=distance)[:15])/MS
    return h if recent is None else .75*h + .25*recent.gaps[2]/MS


def trials(sample, train, tags):
    counts = Counter(unknown=0)
    out = []
    for rec, seq in group(sample, lambda c: c.rec).items():
        starts = Counter(c.t for c in seq)
        seq.sort(key=lambda c: (c.t, c.key))
        marks = [(t, c.key) for c in seq for t in c.times]

        def clash(c, positions, until):
            return any(j != c.key and t <= until and abs(t-x) <= 2*MS
                       for x in positions for t, j in marks)

        for j, b in enumerate(seq):
            if j == 0:
                counts["first"] += 1
                continue
            a = seq[j-1]
            if starts[a.t] > 1 or starts[b.t] > 1:
                counts["tied"] += 1
            elif not a.ok or not b.ok or a.who == b.who or (tags and not a.who < 0 < b.who):
                counts["source"] += 1
            elif b.t-a.t > 2000*MS:
                counts["far"] += 1
            elif not a.usable() or not b.usable(2):
                counts["prefix"] += 1
            elif b.times[2]-a.times[3] < 100*MS:
                counts["late"] += 1
            elif clash(a, a.times[:4], b.times[2]) or clash(b, b.times[:3], b.times[2]):
                counts["competition"] += 1
            elif len(b.gaps) < 3 or b.gaps[2] <= 0:
                counts["unknown"] += 1
            else:
                prev = next((c for c in reversed(seq[:j-1]) if c.who == b.who and c.usable()
                             and c.times[3] < a.t <= c.t + 30000*MS
                             and not clash(c, c.times[:4], a.t)), None)
                out.append(Trial(a, b, prev.key if prev else 0, baseline(train, b, prev),
                                 clash(b, [b.times[3]], b.times[3]+2*MS)))
    print("series, clicks, groups", len(sample), sum(len(c.gaps)+1 for c in sample),
          len({c.rec for c in sample}), "excluded", dict(counts), "scored", len(out))
    assert sum(counts.values()) + len(out) == len(sample)
    return out


def average(seq, fn):
    return fmean(fmean(fn(r) for r in day) for day in group(seq, lambda r: r.b.day).values())


def shifts(seq, rhythm, restriction=0):
    def key(r):
        rec = r.a.rec if restriction else r.a.day
        pace = tuple(x <= 180*MS for x in r.a.gaps[:2]) if restriction > 1 else ()
        return rec, r.a.who, pace

    blocks = group(seq, key)
    days = Counter(r.b.day for r in seq)
    offsets = []
    for block in blocks.values():
        block.sort(key=lambda r: (r.a.rec, r.a.t, r.a.key))
        scores = []
        for k in range(len(block)):
            loss = 0
            for r, donor in zip(block, block[k:]+block[:k]):
                p = .75*r.h + .25*r.copy(donor.a) if r.same(donor.a, rhythm) else r.h
                loss += abs(r.y-p)/days[r.b.day]
            scores.append(loss/len(days))
        offsets.append(scores)
    observed = sum(a[0] for a in offsets)
    rng = Random(682)
    hits = sum(sum(rng.choice(a) for a in offsets) <= observed+1e-10 for _ in range(9999))
    print("shift restriction, blocks, singletons, loss, tail/10000", restriction, len(blocks),
          sum(len(a) == 1 for a in offsets), observed, hits+1)


def report(seq, train, details):
    if not seq:
        return
    rhythm, span = fit(train), fit(train, span=True)
    predictions = {r: r.forecasts(rhythm, span) for r in seq}
    print("n matches history repeat all rhythm opposite span" + (" sex stage" if seq[0].a.who > 0 else ""))

    def summary(label, subset):
        if subset:
            errors = [average(subset, lambda r: abs(predictions[r][j]-r.y))
                      for j in range(len(predictions[subset[0]]))]
            print(label, len(subset), sum(r.same(r.a, rhythm) for r in subset),
                  *(f"{x:.6f}" for x in errors))

    summary("total", seq)
    print("scored fragments or REC, B IDs", len({r.b.rec for r in seq}), len({r.b.who for r in seq}))
    for day, part in sorted(group(seq, lambda r: r.b.day).items()):
        summary(day, part)
        summary("omit "+day, [r for r in seq if r.b.day != day])
    for i in sorted({r.b.who for r in seq}):
        summary("omit B "+str(i), [r for r in seq if r.b.who != i])
    summary("early", [r for r in seq if r.a.times[3]+100*MS <= r.b.t])
    summary("clear", [r for r in seq if not r.clash])
    summary("recent", [r for r in seq if r.prior])
    if seq[0].a.who > 0:
        print("correct A votes", sum(vote(rhythm, r.a.gaps) == (r.a.who in MALE) for r in seq))
    for i in (0, 2):
        delta = [abs(p[3]-r.y)-abs(p[i]-r.y) for r, p in predictions.items()]
        print("wins ties losses vs", i, sum(x < 0 for x in delta), delta.count(0), sum(x > 0 for x in delta))
    # Piecewise linear absolute loss has a minimum at a boundary or a zero residual.
    for gate in (True, False):
        slope = {r: r.copy(r.a)-r.h if not gate or r.same(r.a, rhythm) else 0 for r in seq}
        weights = {0, 1} | {(r.y-r.h)/s for r, s in slope.items() if s}
        print("best loss, weight, gated", min((average(seq, lambda r: abs(r.h+w*slope[r]-r.y)), w)
                                              for w in weights if 0 <= w <= 1), gate)
    print("oracle select at quarter", average(seq, lambda r: min(abs(predictions[r][i]-r.y)
                                                                 for i in (0, 2))))
    shifts(seq, rhythm)
    if seq[0].a.who < 0:
        shifts(seq, rhythm, 1)
        shifts(seq, rhythm, 2)
    if details:
        for r, p in predictions.items():
            print("case", r.b.day, r.b.rec, r.a.key, r.b.key, r.a.who, r.b.who,
                  r.prior, int(r.clash), (r.b.t-r.a.times[3])/MS, int(r.same(r.a, rhythm)),
                  *(f"{x:.8f}" for x in [r.y, *p, *(abs(x-r.y) for x in p)]))


# S196T, one selected tag per day. Other tags serve only to screen credits.
TAGS = {"114b": ("2014-04-24", 5987, "JOCASTA", 23360),
        "119b": ("2014-04-29", 5759, "TBB", 31590),
        "061b": ("2015-03-02", 5586, "ATWOOD", 26800),
        "078c": ("2015-03-19", 6070, "TWEAK", None),
        "085a": ("2015-03-26", 5151, "FORK", 34230),
        "090a": ("2015-03-31", 5560, "PINCHY", None)}


def tag_sample(d):
    s = rows(d / "S01/sperm-whale-dialogues.csv",
             "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")
    ref = rows(d / "retag.csv",
               "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    lookup = group((r for r in ref if r["Tag"][2:] in TAGS), lambda r: r["Tag"])
    # Different tags get different temporary IDs only for the duplicate screen.
    code = {t[:3]: day for t, (day, *_) in TAGS.items()}
    ids = {tag: j for j, tag in enumerate(sorted({r["REC"][:6] for r in s}), 1)}
    worn = [Call(k, code[r["REC"][2:5]], ids[r["REC"][:6]], gaps(r))
            for k, r in enumerate(s, 2) if r["REC"][2:5] in code and r["Whale"] == "1"]
    bad = disputes(worn)
    out, rejected = [], Counter()
    for k, r in enumerate(s, 2):
        rec = r["REC"]
        tag = rec[2:6]
        if tag not in TAGS:
            continue
        day, i, name, stop = TAGS[tag]
        role = int(r["Whale"])
        c = Call(k, day, i if role == 1 else -role, gaps(r), rec, ns(r["TsTo"]))
        n = 2 if role == 1 else 3  # through B3 or A4
        same = [a for a in lookup[rec[:6]] if abs(ns(a["TsTo"])-c.t) <= MS
                and int(a["nClicks"]) > n and all(abs(x-y) <= MS for x, y in zip(gaps(a, n), c.gaps))]
        why = None
        if k in bad:
            why = "double"
        elif not c.usable(n):
            why = "prefix"
        elif stop and c.times[n] + (1000*MS if role == 1 else 0) >= stop*1000*MS:
            why = "release"
        elif len(same) != 1:
            why = "link"
        else:
            a = same[0]
            pulse = [float(a[f"IPI{j}"] or 0) for j in (1, 2, 3)]
            valid = [x for x in pulse if 1 <= x <= 6]
            if len(valid) >= 2:
                c = replace(c, pulse=median(valid))
            if (float(a["Focal"]) != (role == 1) or int(a["IDN"]) != (i if role == 1 else 0)
                    or (role == 1 and a["Name"] != name) or (int(a["Whale"]) == 1) != (role == 1)
                    or datetime.strptime(a["Date"].replace("מרץ", "03"), "%d-%m-%Y").date().isoformat() != day):
                why = "credit"
        if why:
            rejected[why] += 1
        out.append(replace(c, ok=why is None))
    print("tag rows, blocked as inputs", len(out), dict(rejected))
    possible = set()
    for c in out:
        if c.ok and c.who > 0 and any(
                x.day == c.day and x.who != ids[c.rec[:6]] and len(x.gaps) >= 2
                and all(abs(u-v) <= 2*MS for u, v in zip(c.gaps[:2], x.gaps)) for x in worn):
            possible.add(c.key)
    return out, possible


def context(d, sample, seq):
    """Secondary forward comparison using only earlier dates and pre-A movement."""
    from math import degrees, isfinite
    from scipy.io import loadmat

    manifest = Path(__file__).with_name("inputs.sha256").read_text(encoding="utf-8")
    digests = {p: h for h, p in map(str.split, manifest.splitlines())}
    states = {}
    for day, block in sorted(group(seq, lambda r: r.a.day).items()):
        tag = block[0].a.rec[2:6]
        file = f"S06/sw{day[2:4]}_{tag}prh10.mat"
        if sha256((d / file).read_bytes()).hexdigest() != digests[file]:
            raise ValueError(f"Check version of {file}")
        data = loadmat(d / file, squeeze_me=True, variable_names=["fs", "p", "pitch"])
        if data["fs"] != 10:
            raise ValueError("Check sample rate")
        for r in block:
            a, b = r.a, r.b
            j = a.t//(100*MS) - 10
            if not 54 <= j < min(len(data["p"]), len(data["pitch"])):
                continue
            move = []
            for v, scale in [(data["p"], .2), (data["pitch"], degrees(1)/10)]:
                level, old = (float(median(v[t-4:t+1])) for t in (j, j-50))
                move.extend([level*scale, (level-old)*scale])
            recent = [c for c in sample if c.rec[:6] == a.rec[:6] and 0 < a.t-c.t <= 10000*MS]
            if all(map(isfinite, move)):
                states[r] = [b.gaps[0]/(50*MS), b.gaps[1]/(50*MS), r.h/50, (b.t-a.t)/(500*MS),
                             sum(c.who > 0 for c in recent)/3, sum(c.who < 0 for c in recent)/3, *move]
    out = []
    for r, x in states.items():
        past = [(sum(abs(s-t) for s, t in zip(x, v)), q.b.key, q.y)
                for q, v in states.items() if q.a.day < r.a.day]
        if len(past) >= 15:
            out.append(replace(r, h=median(y for _, _, y in sorted(past)[:15])))
    print("context missing, too little history, retained", len(seq)-len(states), len(states)-len(out), len(out))
    return out


def challenge(turns, train, sample, possible):
    rhythm = fit(train)

    def compare(label, seq, impute=False):
        def loss(r):
            a = r.a
            if impute:
                a = replace(a, gaps=(*a.gaps[:2], round(MS*baseline(train, a, None))))
            p = .75*r.h + .25*r.copy(a) if r.same(a, rhythm) else r.h
            return abs(p-r.y)

        if seq:
            print(label, len(seq), "H, rhythm", average(seq, lambda r: abs(r.h-r.y)), average(seq, loss))

    strict, reason = [], Counter()
    for r in turns:
        past = [c.pulse for c in sample if c.ok and c.who == r.b.who and c.day == r.b.day
                and c.pulse is not None and c.times[2] < r.a.t]
        if len(past) < 10:
            reason["history"] += 1
        elif r.b.pulse is None or r.a.pulse is None:
            reason["missing"] += 1
        elif abs(r.b.pulse-median(past)) > .10+1e-10:
            reason["B outside"] += 1
        elif abs(r.a.pulse-median(past)) <= .10+1e-10:
            reason["A inside"] += 1
        else:
            strict.append(r)
    print("pulse exclusions and retained", dict(reason), dict(Counter(r.b.day for r in strict)))
    compare("pulse", strict)
    compare("impute A3-to-A4", turns, True)
    compare("prefix clear", [r for r in turns if r.b.key not in possible])
    compare("no echo-like pair", [r for r in turns if any(
        abs(x-y) > 2*MS for x, y in zip(r.a.gaps[:2], r.b.gaps))])
    marks = group(sample, lambda c: c.day)
    compare("all REC clear", [r for r in turns if not any(
        c.key != r.b.key and abs(t-r.b.times[3]) <= 2*MS for c in marks[r.b.day] for t in c.times)])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--historical", action="store_true", help="score U, later F and indexed 2010 fragments")
    p.add_argument("--context", action="store_true", help="include tags and movement controls (SciPy)")
    p.add_argument("--tags", action="store_true", help="score six selected deployments")
    p.add_argument("--details", action="store_true", help="emit each vote, forecast and miss")
    args = p.parse_args()
    hist = catalogue(args.root, args.historical)
    early = [c for c in hist.values() if c.ok and c.day.startswith("2005") and c.who in F]
    train = [c for c in early if c.usable()]
    rhythm = fit(train)
    print("centroids female/male", rhythm, fit(train, span=True))
    marker("fit", early, train, args.details)
    if args.historical:
        late = [c for c in hist.values() if c.ok and not c.day.startswith("2005")]
        check = marker("U", [c for c in late if c.who in U], train, args.details)
        marker("later-F", [c for c in late if c.who in F], train, args.details)
        turns = trials(fragments(args.root, hist), train, False)
        report(turns, train, args.details)
        for i in sorted({c.who for c in train}):
            altered = fit([c for c in train if c.who != i])
            print("omit training whale", i, "U accuracy, decisions changed", accuracy(check, altered),
                  sum(r.same(r.a, altered) != r.same(r.a, rhythm) for r in turns))
    if args.tags or args.context:
        sample, possible = tag_sample(args.root)
        marker("wearer", [c for c in sample if c.ok and c.who > 0], train, args.details)
        turns = trials(sample, train, True)
        report(turns, train, args.details)
        if args.context:
            adjusted = context(args.root, sample, turns)
            report(adjusted, train, args.details)
            matched = {r.b.key for r in adjusted}
            print("matched original")
            report([r for r in turns if r.b.key in matched], train, False)
        challenge(turns, train, sample, possible)


if __name__ == "__main__":
    main()
