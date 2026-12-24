"""Additional checks requested after scoring T-1923. No change to the plan."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate, combinations, product
from pathlib import Path
from random import Random
from statistics import mean, median
import sys


def read(path):
    data = path.read_bytes()
    if sha256(data).hexdigest() != "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856":
        raise ValueError("Unexpected S19A file")
    tags = set("sw106a sw114b sw119a sw061b sw078a sw085a sw090a sw091b sw097a sw100b sw103a sw115b sw134a".split())
    calls = defaultdict(lambda: {True: [], False: []})
    seen = set()
    for i, r in enumerate(csv.DictReader(data.decode("utf-8-sig").splitlines()), 2):
        t = r["Tag"]
        n = int(r["nClicks"])
        if t not in tags or not 3 <= n <= 10 or not (r["Unit"] and r["REC"] and r["guy_coda_type"]):
            continue
        gaps = tuple(round(Decimal(r["ICI%d" % j] or 0)*10**7) for j in range(1, n))
        if min(gaps) <= 0:
            continue
        assert (t, gaps) not in seen
        seen.add((t, gaps))
        w = int(r["Whale"])
        focal = r["Focal"] == "1.0" and w == 1
        assert focal or (r["Focal"] == "0.0" and w > 1)
        start = round(Decimal(r["TsTo"])*10**7)
        times = list(accumulate(gaps, initial=start))
        calls[t, r["Unit"], r["REC"]][focal].append((i, (r["guy_coda_type"], n), times))
    assert len(seen) == 2912 and len(calls) == 141
    return calls


def matches(a, b):
    i = j = total = 0
    while i < len(a) and j < len(b):
        if abs(a[i]-b[j]) <= 100000:
            total += 1
            i += 1
            j += 1
        elif a[i] < b[j]:
            i += 1
        else:
            j += 1
    return total


def screen(calls):
    counts = Counter()
    any_hit = {2: set(), 3: set()}
    excluded = {2: set(), 3: set()}
    for (tag, _, rec), sides in calls.items():
        for (i, _, a), (j, _, b) in product(sides[True], sides[False]):
            diff = abs(a[0]-b[0])
            counts["within 50 ms"] += diff <= 500000
            counts["within 500 ms"] += diff <= 5000000
            if a[-1]+100000 < b[0] or b[-1]+100000 < a[0]:
                continue
            m = matches(a, b)
            hits = sum(any(abs(x-y) <= 100000 for y in b) for x in a)
            for k in excluded:
                if hits >= k:
                    counts['focal hits >= '+str(k)] += 1
                    any_hit[k].update((i, j))
                if m >= k:
                    counts[k] += 1
                    excluded[k].update((i, j))
            if m >= 3:
                print("inspect", tag, rec, i, j, m)
    print("cross-role pairs", counts)
    assert any_hit[3] == excluded[3]
    return excluded, any_hit


def build(calls, drop, guard=False):
    cells = defaultdict(list)
    by_file = defaultdict(lambda: defaultdict(lambda: defaultdict(set)))
    outside = defaultdict(list)
    for (t, unit, f), sides in calls.items():
        for role, rows in sides.items():
            for i, form, times in rows:
                if i in drop:
                    continue
                key = t, unit, role, form
                cells[key, f].append(times[-1]-times[0])
                by_file[t, unit][f][role].add(key)
    values = {}
    for (key, f), spans in sorted(cells.items()):
        values[key, f] = median(spans)
        if not key[2]:
            outside[key].append(f)
    trials = defaultdict(list)
    for (tag, unit), files in sorted(by_file.items()):
        for a, b in combinations(sorted(files), 2):
            x, y = files[a], files[b]
            for u, v in product(sorted(x[True] & y[True]), sorted(x[False] & y[False])):
                if u[3] == v[3] or (guard and u[3][1] == v[3][1]):
                    continue
                trials[tag, a, b].append((values[u, a]-values[u, b], v))
    freq = Counter(tag for tag, a, b in trials)
    weights, samples, groups = [], [], {}
    for (tag, a, b), batch in trials.items():
        for diff, v in batch:
            if v not in groups:
                groups[v] = {f: len(samples)+j for j, f in enumerate(outside[v])}
                samples.extend(values[v, f] for f in outside[v])
            weights.append((diff, groups[v][a], groups[v][b], 1/(len(batch)*freq[tag]*len(freq))))

    def score(delta):
        return 0.5 if delta == 0 else int(delta > 0)

    def metric(vec):
        daily = raw = 0
        for diff, i, j, weight in weights:
            delta = diff*(vec[i]-vec[j])
            daily += score(delta)*weight
            raw += score(delta)
        return daily, raw/len(weights)

    observed = metric(samples)
    print("dropped", len(drop), "guard", guard, "days pairs choices files", len(freq), len(trials),
          len(weights), len({(t, f) for t, a, b in trials for f in (a, b)}), "scores", *observed)
    if drop or guard:
        return
    print("choices sw061b", sum(len(row) for (t, a, b), row in trials.items() if t == "sw061b"))
    by_tag = defaultdict(list)
    for (tag, a, b), batch in trials.items():
        by_tag[tag].append(mean(score(d*(values[v, a]-values[v, b])) for d, v in batch))
    print("multiple pairs", mean(mean(vals) for vals in by_tag.values() if len(vals) > 1))
    rng = Random(1923)
    runs = 20000
    blocks = [list(g.values()) for g in groups.values()]
    results = []
    for _ in range(runs):
        z = samples.copy()
        for ix in blocks:
            block = [samples[j] for j in ix]
            rng.shuffle(block)
            for j, value in zip(ix, block):
                z[j] = value
        results.append(metric(z))
    for target, dist in zip(observed, zip(*results)):
        ordered = sorted(dist)
        tail = sum(v >= target-1e-12 for v in dist)
        print("shuffle", target, mean(dist), ordered[499], ordered[19499], tail, (tail+1)/(runs+1))


calls = read(Path(sys.argv[1]))
exclude, any_hit = screen(calls)
for subset in (set(), exclude[3], exclude[2], any_hit[2]):
    for guard in (False, True):
        build(calls, subset, guard)
