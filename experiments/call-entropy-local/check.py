"""Independent standard-library recount of call-entropy-local/run.py outputs."""
import csv, hashlib, json, math, re, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np

EXPECTED = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"

def norm(counts, names):
    total = math.fsum(counts.get(x, 0) + 1 for x in names)
    return {x: (counts.get(x, 0) + 1) / total for x in names}

def pooled(a, b, names):
    vals = {x: math.sqrt(a[x] * b[x]) for x in names}
    total = math.fsum(vals.values())
    return {x: vals[x] / total for x in names}

def main():
    if len(sys.argv) != 2: raise SystemExit("Usage: python -I experiments/call-entropy-local/check.py S02_v2.csv")
    source = Path(sys.argv[1])
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    if digest != EXPECTED: raise SystemExit("Wrong S02 v2 checksum")
    files = defaultdict(list); labels = defaultdict(set)
    with source.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            d, c, typ, num = r['date'], r['clan_name'], r['coda_type'], str(r['coda_number'])
            m = re.search(r'(\d+)$', num)
            if len(d) != 10 or c in ('', '#N/A') or typ in ('', '#N/A') or not m: continue
            prefix, number = num[:m.start()], int(m.group(1))
            files[(d, c, r['grpvar'], prefix)].append((number, typ))
            labels[(d, c)].add(typ)
    sequences = []
    for key, calls in files.items():
        calls.sort()
        if len({n for n, _ in calls}) != len(calls): continue
        run, last = [], None
        for n, typ in calls:
            if last is not None and n != last + 1:
                if run: sequences.append((key, run))
                run = []
            if not run or run[-1] != typ: run.append(typ)
            last = n
        if run: sequences.append((key, run))
    examples = defaultdict(list)
    for key, seq in sequences:
        for i in range(10, len(seq)):
            examples[key[0]].append((key, seq[i-10:i], seq[i-1], seq[i]))
    day_scores = defaultdict(lambda: defaultdict(list))
    misses = [0, 0]; total = 0
    for day in sorted(examples):
        train = defaultdict(list); train_vocab = defaultdict(set)
        for d, items in examples.items():
            if d != day:
                for item in items: train[item[0][1]].append(item)
        for (d, c), ts in labels.items():
            if d != day: train_vocab[c].update(ts)
        for key, prefix, prev, target in examples[day]:
            clan = key[1]
            vocab = train_vocab[clan] | set(prefix)
            names = sorted(vocab) + ['\0OTHER']
            actual = target if target in vocab else '\0OTHER'
            local = Counter(prefix)
            p0 = norm(local, names)
            transitions = Counter((x[2], x[3]) for x in train[clan])
            q = norm(Counter({x: transitions[(prev, x)] for x in names}), names)
            p1 = pooled(p0, q, names)
            support = [x for x in names if x != prev]
            def remove(p):
                z = math.fsum(p[x] for x in support)
                return {x: p[x] / z for x in support}
            p0s, qs = remove(p0), remove(q)
            marginal = Counter(x[3] for x in train[clan])
            gs = remove(norm(marginal, names))
            rt, rc = pooled(p0s, qs, support), pooled(p0s, gs, support)
            s1 = math.log2(p1[actual] / p0[actual])
            s2 = math.log2(rt[actual] / rc[actual])
            day_scores[day][key].append((s1, s2))
            misses[0] += s1 < 0
            misses[1] += s2 < 0
            total += 1
    days = {}
    for day, streams in day_scores.items():
        means = [(math.fsum(x[0] for x in vals)/len(vals), math.fsum(x[1] for x in vals)/len(vals)) for vals in streams.values()]
        days[day] = (math.fsum(x[0] for x in means)/len(means), math.fsum(x[1] for x in means)/len(means), len(streams), sum(len(v) for v in streams.values()))
    dates = sorted(days)
    largest = max(dates, key=lambda x: days[x][3])
    a = math.fsum(days[d][0] for d in dates)/len(dates)
    b = math.fsum(days[d][1] for d in dates)/len(dates)
    def ci(col):
        x = np.array([days[d][col] for d in dates])
        draws = np.random.default_rng(180514).choice(x, size=(10000, len(x)), replace=True).mean(axis=1)
        return np.quantile(draws, [.025, .975]).tolist()
    public = json.loads(Path('experiments/call-entropy-local/results/summary.json').read_text(encoding='utf-8'))
    expected_rows = public['date_scores']
    if len(expected_rows) != len(dates): raise SystemExit('MISMATCH date-score row count')
    csv_rows = list(csv.DictReader(Path('experiments/call-entropy-local/results/date_scores.csv').open(encoding='utf-8', newline='')))
    if len(csv_rows) != len(dates): raise SystemExit('MISMATCH date CSV row count')
    for i, day in enumerate(dates):
        primary, fair, streams, transitions = days[day]
        saved, csv_saved = expected_rows[i], csv_rows[i]
        if saved['date'] != day or csv_saved['date'] != day: raise SystemExit(f'MISMATCH date order at {day}')
        for key, value in (('primary_bits', primary), ('fair_bits', fair)):
            if not math.isclose(value, saved[key], rel_tol=1e-11, abs_tol=1e-11): raise SystemExit(f'MISMATCH {day} {key} in summary')
            if not math.isclose(value, float(csv_saved[key]), rel_tol=1e-11, abs_tol=1e-11): raise SystemExit(f'MISMATCH {day} {key} in CSV')
        for key, value in (('streams', streams), ('transitions', transitions)):
            if value != saved[key] or value != int(csv_saved[key]): raise SystemExit(f'MISMATCH {day} {key}')
    checks = {'scoreable_dates': len(dates), 'scoreable_transitions': total,
              'primary_gain_bits': a, 'primary_ci95_bits': ci(0),
              'fair_gain_bits': b, 'fair_ci95_bits': ci(1),
              'primary_negative_transition_gains': misses[0], 'fair_negative_transition_gains': misses[1],
              'primary_without_largest_date_bits': math.fsum(days[d][0] for d in dates if d != largest)/(len(dates)-1),
              'fair_without_largest_date_bits': math.fsum(days[d][1] for d in dates if d != largest)/(len(dates)-1)}
    for k, v in checks.items():
        observed = public[k]
        if isinstance(v, list):
            if any(not math.isclose(x,y,rel_tol=1e-11,abs_tol=1e-11) for x,y in zip(v, observed)): raise SystemExit(f'MISMATCH {k}: {v} != {observed}')
        elif isinstance(v, float):
            if not math.isclose(v, observed, rel_tol=1e-11, abs_tol=1e-11): raise SystemExit(f'MISMATCH {k}: {v} != {observed}')
        elif v != observed: raise SystemExit(f'MISMATCH {k}: {v} != {observed}')
    print(json.dumps(checks, sort_keys=True))

if __name__ == '__main__': main()
