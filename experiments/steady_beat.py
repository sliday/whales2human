"""T02. Compare opening shapes at the first click of a recorded return."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import accumulate, combinations, pairwise, product
from math import log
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
    row: int | str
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
    records = defaultdict(list)
    with path.open(newline="") as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            tag = r["Tag"][2:]
            n = int(r["nClicks"])
            role = {("1.0", True): "B", ("0.0", False): "A"}.get(
                (r["Focal"], r["Whale"] == "1"), "?")
            gaps = tuple(round(float(r[f"ICI{k}"])*S) for k in range(1, min(n, 41)))
            c = Call(i, tag, r["REC"], role, round(float(r["TsTo"])*S), n, gaps, pulse(r, n))
            records[tag, c.rec].append(c)
    return records


def conflicts(records):
    wearers = defaultdict(list)
    for calls in records.values():
        for c in calls:
            if c.role == "B" and len(c.gaps) == c.length-1:
                wearers[c.tag[:3], c.length].append(c)
    disputed = set()
    for group in wearers.values():
        for i, a in enumerate(group):
            for b in group[:i]:
                if a.tag != b.tag and all(abs(x-y) <= TOL for x, y in zip(a.gaps, b.gaps)):
                    disputed.update((a.row, b.row))
    return disputed


def may_inputs(root):
    import xlrd

    hashes = {}
    for name in ("inputs.sha256", "third-click-audio.sha256", "steady-beat.sha256"):
        for line in Path(__file__).with_name(name).read_text().splitlines():
            digest, file = line.split()
            if file.startswith("S04/"):
                hashes[file] = digest
    for file, digest in hashes.items():
        if hashlib.sha256((root/file).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Check S04 input: {file}")
    records, skipped = defaultdict(list), Counter()
    for file in sorted(hashes):
        if not file.endswith(".xls"):
            continue
        rec = Path(file).stem
        tag, _, number = rec[2:].split("_")
        sheet = xlrd.open_workbook(str(root/file)).sheet_by_index(0)
        if rec in ("sw140b_Coda_27", "sw143a_Coda_8"):
            skipped["disputed_roles"] += sheet.nrows-1
            continue
        if not set(sheet.col_values(1)[1:]) <= {0, 1}:
            skipped["unlabelled"] += sheet.nrows-1
            continue
        for i in range(1, sheet.nrows):
            n = int(sheet.cell_value(i, 0))
            times = [round(x*S) for x in sheet.row_values(i, 4, 4+n)]
            gaps = tuple(b-a for a, b in pairwise(times))
            role = "B" if sheet.cell_value(i, 1) == 1 else "A"
            ipi = sheet.cell_value(i, 3)
            call = Call(f"{tag}/{number}/{i+1}", tag, rec, role, times[0], n, gaps, ipi if ipi > 0 else None)
            records[tag, rec].append(call)
    print("May omissions", dict(skipped))
    return records


def correlation(x, y):
    import numpy as np

    if x is None or y is None:
        return 0.
    return max(abs(np.correlate(x, y, "full")[509:570]))


def audio_check(root, rows, details):
    import numpy as np
    import soundfile as sf

    def window(ns):
        k = round(ns*60_000/S)
        if k < 60 or k+480 > len(signal):
            return None
        x = signal[k-60:k+480]
        x = x - x.mean()
        norm = np.linalg.norm(x)
        return x/norm if norm else None

    def between(c, d):
        return median(correlation(x, y) for x in clips[c] for y in clips[d])

    clips = {}
    by_rec = defaultdict(set)
    for t in rows:
        by_rec[t.r.rec].update((t.p, t.q, t.r))
        if t.a:
            by_rec[t.r.rec].add(t.a)
    for rec, calls in by_rec.items():
        signal, rate = sf.read(root/"S04"/f"{rec}.flac")
        if rate != 60_000 or signal.ndim != 1:
            raise ValueError(f"Expected 60 kHz mono for {rec}")
        for c in calls:
            clips[c] = (window(c.start), window(c.start+c.gaps[0]))
    supported = set()
    for tag in sorted({c.r.tag for c in rows}):
        counts = Counter()
        for t in rows:
            if t.r.tag != tag or not t.steady:
                continue
            within = min(correlation(*clips[c]) for c in (t.p, t.q, t.r))
            similar = min(between(t.p, t.q), between(t.q, t.r), between(t.p, t.r))
            wearer = bool(min(within, similar) >= .5)
            partner = bool(wearer and t.a and correlation(*clips[t.a]) >= .5 and
                           similar - max(between(t.a, c) for c in (t.p, t.q, t.r)) >= .1)
            if partner:
                supported.add(t.r.row)
            counts.update(steady=1, wearer=int(wearer), forecasts=int(bool(t.a)), partner=int(partner),
                          changes=int(t.change >= .1-1e-12 and wearer),
                          kept=int(wearer and t.stable and t.clear and t.same_length
                                   and t.same_span and t.bound >= .1-1e-12))
            if details:
                print("audio", t.r.row, int(wearer), int(partner), f"{within:.7f}", f"{similar:.7f}")
        print("audio-support", tag, dict(counts))
    return supported


def audit_may(root, records):
    import numpy as np
    import soundfile as sf

    rec = "sw143a_Coda_5"
    calls = {int(c.row.split("/")[-1]): c for c in records["143a", rec] if c.usable()}
    pcm, rate = sf.read(root/"S04"/f"{rec}.flac", dtype="int16")
    signal = pcm.astype(float)
    if rate != 60_000 or pcm.ndim != 1:
        raise ValueError(f"Expected 60 kHz mono for {rec}")
    for i, c in sorted(calls.items()):
        print("neighbor", i, c.role, (c.start-calls[7].start)/S, c.span/S,
              distance(c.shape, calls[7].shape))

    clips, peaks = {}, {}
    for i in (2, 4, 6, 7):
        windows, marks = [], []
        clipped = 0
        for ns in accumulate(calls[i].gaps[:4], initial=calls[i].start):
            k = round(ns*rate/S)
            samples = signal[k-60:k+480]
            clipped += int(samples.min() <= -32768 or samples.max() >= 32767)
            centered = samples-samples.mean()
            windows.append(centered/np.linalg.norm(centered))
            marks.append(k-120 + int(np.argmax(abs(signal[k-120:k+121]))))
        peaks[i] = tuple((b-a)/(marks[-1]-marks[0]) for a, b in pairwise(marks))
        clips[i] = windows
        print("full-wave", i, "clipped", clipped, "within",
              median(correlation(x, y) for x, y in combinations(windows, 2)))
    for i, j in combinations(clips, 2):
        print("between", i, j, median(correlation(x, y) for x in clips[i] for y in clips[j]))

    def limits(c):
        return [((g-TOL)/(c.span+2*TOL), (g+TOL)/(c.span-2*TOL)) for g in c.gaps[:4]]

    for i in (2, 4, 6):
        bounds = list(zip(limits(calls[i]), limits(calls[7])))
        low = sum(max(0., a-d, c-b) for (a, b), (c, d) in bounds)/2
        high = sum(max(abs(a-d), abs(b-c)) for (a, b), (c, d) in bounds)/2
        subset = difference(calls[i], calls[7])[1]
        print("vs-return", i, "peak", distance(peaks[i], peaks[7]), "range", low, high,
              "subset lower", subset)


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
                    counts["steady_unusable" if abs(new-old) <= S//2 else "off_unusable"] += 1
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
        for field in ("change", "bound"):
            top = max(checked, key=lambda c: getattr(c, field))
            print("strongest", label, field, top.r.tag, top.p.row, top.q.row, top.r.row, top.change, top.bound)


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


def distance(shape, target):
    return sum(abs(x-y) for x, y in zip(shape, target)) / 2


def persistence(label, rows, details):
    pool, results = defaultdict(dict), defaultdict(lambda: defaultdict(list))
    for c in rows:
        pool[c.r.rec][c.q.row] = c.q
    for c in rows:
        target = c.r.shape
        q = c.change
        p = distance(c.p.shape, target)
        flat = distance((.25,)*4, target)
        cue = distance(c.a.shape, target) if c.a else None
        donors = [distance(d.shape, target) for d in pool[c.r.rec].values() if d.row not in (c.r.row, c.q.row)]
        if details:
            print("distance", label, c.r.row, q, p, flat, cue, len(donors), mean(donors) if donors else None)
        for comparison, other in [("P", [p]), ("equal", [flat]),
                                  ("A" if c.a else "no-cue-P", [cue] if c.a else [p]),
                                  ("local", donors)]:
            if other:
                results[comparison][c.r.tag].append((
                    q, mean(other), int(q < .1-1e-12), mean(v < .1-1e-12 for v in other),
                    int(q < mean(other)-1e-12), int(abs(q-mean(other)) <= 1e-12)))
    for comparison, dates in results.items():
        days = [[mean(col) for col in zip(*v)] for v in dates.values()]
        total = [sum(col) for col in zip(*(x for group in dates.values() for x in group))]
        print("repeat", label, comparison, sum(map(len, dates.values())), len(days),
              "distances/hits", *(f"{mean(col):.7f}" for col in list(zip(*days))[:4]),
              "wins/ties", *total[4:], "worst", min(d[2] for d in days))


def compare_roles(label, rows, details, audio=None):
    steady = [c for c in rows if c.steady]
    samples = defaultdict(lambda: defaultdict(list))
    overlap = collision = 0
    for c in steady:
        if not c.a:
            continue
        q, a, r = c.q, c.a, c.r
        overlap += a.start < q.start + q.span
        collision += any(abs(x-y) <= TOL for x in accumulate(q.gaps[:4], initial=q.start)
                         for y in accumulate(a.gaps[:4], initial=a.start))
        dq = c.change
        da = distance(a.shape, r.shape)
        samples["shape"][r.tag].append((dq, da))
        samples["span"][r.tag].append((abs(log(q.span/r.span)), abs(log(a.span/r.span))))
        samples["older"][r.tag].append((distance(c.p.shape, r.shape), da))
        matched = q.length == a.length == 5 and 10*abs(a.span-q.span) <= q.span
        if matched:
            samples["matched"][r.tag].append((dq, da))
        if audio is None:
            supported = c.stable and a.pulse is not None and abs(a.pulse-q.pulse) > .2+1e-10
        else:
            supported = r.row in audio
        if supported:
            samples["source"][r.tag].append((dq, da))
        group = [d for d in steady if d.r.rec == r.rec]
        q_alt = {d.q for d in group if d.q not in (q, r)}
        a_alt = {d.a for d in group if d.a and d.a != a}
        other_q = mean(distance(d.shape, r.shape) for d in q_alt) if q_alt else None
        other_a = mean(distance(d.shape, r.shape) for d in a_alt) if a_alt else None
        if q_alt:
            samples["other-Q"][r.tag].append((other_q, da))
            samples["recency"][r.tag].append((dq, other_q))
        if a_alt:
            samples["cue-order"][r.tag].append((da, other_a))
        if details:
            print("contrast", label, r.row, dq, da, int(matched), int(supported), other_q, other_a)
    print("openings", label, "A before Q5", overlap, "click collisions", collision)
    for key, days in samples.items():
        pairs = [p for day in days.values() for p in day]
        wins = sum(x < y-1e-12 for x, y in pairs)
        ties = sum(abs(x-y) <= 1e-12 for x, y in pairs)
        daily = [mean(y-x for x, y in day) for day in days.values()]
        rates = [mean(.5 if abs(x-y) <= 1e-12 else int(x < y) for x, y in day) for day in days.values()]
        omitted = [(sum(daily)-x)/(len(daily)-1) for x in daily] if len(daily) > 1 else [None]
        tail = mean(sum(x*s for x, s in zip(daily, signs)) >= sum(daily)-1e-12
                    for signs in product((-1, 1), repeat=len(days)))
        print("comparison", label, key, len(pairs), len(days), "wins/ties", wins, ties,
              "rate", mean(rates), "advantage", mean(daily), "omit", min(omitted), max(omitted),
              "tail", tail)


def report(name, records, tags, details):
    disputed = conflicts(records)
    rows = select(records, disputed, tags, True, details)
    for tag in tags:
        changes(tag, [c for c in rows if c.steady and c.r.tag == tag])
    for on, label in [(True, name), (False, name+"-off")]:
        sample = [c for c in rows if c.steady == on]
        changes(label, sample)
        evaluate(label, sample, tags, details)
        persistence(label, sample, details)
        if on:
            evaluate(label+"-pulse", [c for c in sample if c.stable], tags, False)
    raw = select(records, disputed, tags, False, False)
    changes(name+"-allow-disputes", [c for c in raw if c.steady])
    if tags in (DEV, LATER):
        compare_roles(name, rows, details)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--later", action="store_true")
    parser.add_argument("--may", action="store_true")
    args = parser.parse_args()
    records = read(args.root)
    print("Forecast errors: repeat, quarter, average, average-quarter, rotation")
    report("development", records, DEV, args.details)
    if args.later:
        report("later", records, LATER, args.details)
    if args.may:
        may = may_inputs(args.root)
        primary = report("May", may, ["140b", "143a"], args.details)
        alternate = report("alternate", may, ["140a"], args.details)
        supported = audio_check(args.root, primary+alternate, args.details)
        compare_roles("May", primary, args.details, supported)
        audit_may(args.root, may)


if __name__ == "__main__":
    main()
