"""Reviewer's recount for T-2617, written from plan.md before day_style.py was opened.
Standard library only. Prints counts and test values, no source rows.

  python3 -I check.py pacific_coda_data.csv rsos211737_si_002.xlsx hvj6k.csv [deals [attacks]]

The attacks were added after the reviewer had read the result.
"""
import csv, datetime as D, io, itertools, math, random, re, sys, zipfile
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict

NS = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def sheet_full(path):
    z = zipfile.ZipFile(path)
    strings = [''.join(t.text or '' for t in s.iter(NS + 't'))
               for s in ET.fromstring(z.read('xl/sharedStrings.xml')).iter(NS + 'si')]
    head = None
    for _, r in ET.iterparse(z.open('xl/worksheets/sheet2.xml')):   # sheet named FULL
        if r.tag != NS + 'row':
            continue
        row = {}
        for c in r.iter(NS + 'c'):
            v = c.find(NS + 'v')
            if v is not None:
                col = re.match('[A-Z]+', c.get('r')).group()
                row[col] = strings[int(v.text)] if c.get('t') == 's' else v.text
        r.clear()
        if head is None:
            head = row
        else:
            yield {head[k]: v for k, v in row.items() if k in head}


def day(y, m, d):
    try:
        return D.date(int(float(y)), int(float(m)), int(float(d)))
    except (TypeError, ValueError):
        return None


def rows(paths):
    for r in csv.DictReader(io.open(paths[0], encoding='utf-8-sig')):
        try:
            d = D.date.fromisoformat(r['date'])
        except ValueError:
            d = None
        clan = r['clan_name']
        yield 'PACIFIC', (clan, r['loc']) if clan not in ('#N/A', '') else None, d, r['nclicks'], \
            [num(r.get('ICI%d' % i)) for i in range(1, 31)]
    for r in sheet_full(paths[1]):
        u = r.get('FVUnit')
        d = day(r.get('Year'), r.get('Month'), r.get('Day'))
        yield 'CARIBBEAN', (u, d.year) if u and u != 'UNK' and d else None, d, r.get('NumClicks'), \
            [num(r.get('ICI%d' % i)) for i in range(1, 41)]
    for r in csv.DictReader(io.open(paths[2], encoding='utf-8-sig')):
        s, dia = r['socunit'].strip(), r['dialectname'].strip()
        d = day(r['year'], r['month'], r['day'])
        ok = r['loc'] == 'HEL' and s and 'UNK' not in s.upper() and dia and dia not in ('NA', '#N/A') and d
        yield 'GREECE', (s, dia, d.year) if ok else None, d, r['nclicks'], \
            [num(r.get('ICI%d' % i)) for i in range(1, 10)]


def load(paths):
    out, calls, seen = Counter(), [], defaultdict(list)
    for sea, grp, d, n, gaps in rows(paths):
        if grp is None or d is None:
            out[sea, 'no group or date'] += 1
            continue
        n = int(float(n))
        if not 3 <= n <= 10:
            out[sea, 'other length'] += 1
            continue
        g = [x for x in gaps if x and x > 0]
        if len(g) != n - 1:
            out[sea, 'gaps do not fit'] += 1
            continue
        if any(all(abs(a - b) <= .002 + 1e-9 for a, b in zip(g, h)) for h in seen[sea, d, n]):
            out[sea, 'second copy'] += 1
            continue
        seen[sea, d, n].append(g)
        calls.append((sea, grp, d, n, g))
    # Pacific runs: dates of one clan and place, each at most 2 days after the one before
    dates = defaultdict(set)
    for sea, grp, d, n, g in calls:
        if sea == 'PACIFIC':
            dates[grp].add(d)
    run = {}
    for grp, ds in dates.items():
        k, last = 0, None
        for d in sorted(ds):
            if last and (d - last).days > 2:
                k += 1
            run[grp, d], last = k, d
    return out, [(sea, (sea,) + grp + ((run[grp, d],) if sea == 'PACIFIC' else ()), d, n, g)
                 for sea, grp, d, n, g in calls]


def lean(g):
    return math.log(g[-1] / (sum(g[:-1]) / (len(g) - 1)))


def table(calls, f=lean, least=3):
    """{(block, day): {length: (mean, n)}} with lengths seen on two days or more of the block"""
    v = defaultdict(list)
    for sea, b, d, n, g in calls:
        v[b, d, n].append(f(g))
    v = {k: x for k, x in v.items() if len(x) >= least}
    reps = Counter((b, n) for b, d, n in v)
    t = defaultdict(dict)
    for (b, d, n), x in v.items():
        if reps[b, n] >= 2:
            t[b, d][n] = (sum(x) / len(x), len(x))
    return t


def values(t, unit=lambda b: b[0]):
    by = defaultdict(list)
    for (b, d), c in t.items():
        for n, (m, k) in c.items():
            by[b, n].append((d, m, k))
    raw = {}
    for (b, n), l in by.items():
        mu = sum(m for _, m, _ in l) / len(l)
        for d, m, k in l:
            raw[b, d, n] = (m - mu) * k / (k + 4)
    sq = defaultdict(list)
    for (b, d, n), x in raw.items():
        sq[unit(b), n].append(x * x)
    rms = {k: math.sqrt(sum(x) / len(x)) for k, x in sq.items()}
    z = defaultdict(dict)
    for (b, d, n), x in raw.items():
        z[b, d][n] = x / rms[unit(b), n] if rms[unit(b), n] else 0.
    return z


FAR = lambda a, b: abs(a - b) >= 2


def usable(z, ok=FAR):
    """days with an allowed pair, in a block holding two such days"""
    days = [k for k, c in z.items() if any(ok(a, b) for a, b in itertools.combinations(c, 2))]
    many = Counter(b for b, d in days)
    return [k for k in days if many[k[0]] >= 2]


def parts(z, keys, ok=FAR):
    p = {}
    for k in keys:
        c = z[k]
        xy = sq = 0.
        for a, b in itertools.combinations(c, 2):
            if ok(a, b):
                xy += c[a] * c[b]
                sq += c[a] ** 2 + c[b] ** 2
        p[k] = xy, sq / 2
    return p


def link(p):
    s = sum(q for _, q in p.values())
    return sum(x for x, _ in p.values()) / s if s else 0.


def deals(z, keys, ok, runs, rng):
    """deal each length again among the days of its block that hold it (all such days)"""
    slots = defaultdict(list)
    for (b, d), c in z.items():
        for n in c:
            slots[b, n].append((b, d))
    slots = [(n, l, [z[k][n] for k in l]) for (b, n), l in slots.items()]
    w = {k: dict(c) for k, c in z.items()}
    keys = list(keys)
    pairs = [(w[k], a, b) for k in keys for a, b in itertools.combinations(sorted(z[k]), 2) if ok(a, b)]
    for _ in range(runs):
        for n, l, x in slots:
            rng.shuffle(x)
            for k, v in zip(l, x):
                w[k][n] = v
        xy = sq = 0.
        for c, a, b in pairs:
            p, q = c[a], c[b]
            xy += p * q
            sq += p * p + q * q
        yield 2 * xy / sq if sq else 0.


def test(z, ok=FAR, sea=None, runs=2000, seed=1, drop=()):
    keys = [k for k in usable(z, ok) if (sea is None or k[0][0] in sea) and k not in drop and k[0] not in drop]
    p = parts(z, keys, ok)
    obs = link(p)
    sub = {k: z[k] for k in z if k[0] in {q[0] for q in keys} and k not in drop}
    null = list(deals(sub, keys, ok, runs, random.Random(seed)))
    return obs, (1 + sum(abs(x) >= abs(obs) - 1e-12 for x in null)) / (runs + 1), p, null


def show(name, r):
    print('  %-46s link %+.4f  p %.4f  (blocks %d, days %d)' % (name, r[0], r[1], len({k[0] for k in r[2]}), len(r[2])))


def main():
    runs = int(sys.argv[4]) if len(sys.argv) > 4 else 2000
    out, calls = load(sys.argv[1:4])
    print('LEFT OUT'); [print('  ', *k, v) for k, v in sorted(out.items())]
    t = table(calls)
    z = values(t)
    use = usable(z)
    print('MAIN COUNTS')
    for sea in ('PACIFIC', 'CARIBBEAN', 'GREECE'):
        ks = [k for k in use if k[0][0] == sea]
        pairs = [(k, a, b) for k in ks for a, b in itertools.combinations(z[k], 2) if FAR(a, b)]
        nc = sum(t[k][n][1] for k in ks for n in z[k] if any(FAR(n, m) for m in z[k]))
        na = sum(t[k][n][1] for k in ks for n in z[k])
        cells = sum(1 for k in ks for n in z[k])
        print('  ', sea, 'blocks', len({k[0] for k in ks}), 'days', len(ks), 'pairs of lengths', len(pairs),
              'calls in such pairs', nc, 'all calls of kept lengths', na, 'day-by-length values', cells)
    print('MAIN TEST, %d deals' % runs)
    r = test(z, runs=runs); show('all seas', r)
    null = sorted(r[3])
    print('   chance: mean %+.4f, middle 95%% %+.3f to %+.3f' % (sum(null) / runs, null[int(.025 * runs)], null[int(.975 * runs)]))
    show('Pacific', test(z, sea=('PACIFIC',), runs=runs))
    show('Caribbean and Greece', test(z, sea=('CARIBBEAN', 'GREECE'), runs=runs))
    show('one click apart', test(z, lambda a, b: abs(a - b) == 1, runs=runs))
    p = r[2]
    top = max(p, key=lambda k: p[k][0])
    show('without the day that adds most', test(z, runs=runs, drop=(top,)))
    bl = defaultdict(float)
    for k, (x, _) in p.items():
        bl[k[0]] += x
    show('without the block that adds most', test(z, runs=runs, drop=(max(bl, key=bl.get),)))
    tot = sum(q for _, q in p.values())
    w = sorted((q / tot for _, q in p.values()), reverse=True)
    print('   weight: top 5 days %.0f%%, top 13 days %.0f%%; as good as %.0f equal days' % (100 * sum(w[:5]), 100 * sum(w[:13]), 1 / sum(x * x for x in w)))
    # range over blocks (resampled whole blocks, values kept)
    rng, ks = random.Random(5), sorted(bl, key=str)
    per = {b: (sum(p[k][0] for k in p if k[0] == b), sum(p[k][1] for k in p if k[0] == b)) for b in ks}
    bs = []
    for _ in range(5000):
        s = [per[rng.choice(ks)] for _ in ks]
        bs.append(sum(a for a, _ in s) / sum(b for _, b in s))
    bs.sort()
    print('   95%% range over blocks %+.3f to %+.3f' % (bs[125], bs[4874]))


def ranges(z, ok, ok2=None, keep=lambda b: True, draws=5000, seed=3):
    """link, or difference of two links, with a 95% range when whole blocks are drawn again"""
    def per(o):
        q = defaultdict(lambda: [0., 0.])
        for k, (x, s) in parts(z, [k for k in usable(z, o) if keep(k[0])], o).items():
            q[k[0]][0] += x
            q[k[0]][1] += s
        return q
    P, Q = per(ok), per(ok2) if ok2 else {}
    ks, rng = sorted(set(P) | set(Q), key=str), random.Random(seed)
    one = lambda W, s: sum(W[b][0] for b in s if b in W) / max(1e-9, sum(W[b][1] for b in s if b in W))
    f = lambda s: one(P, s) - (one(Q, s) if ok2 else 0.)
    v = sorted(f([rng.choice(ks) for _ in ks]) for _ in range(draws))
    return '%+.3f (%+.3f to %+.3f)' % (f(ks), v[int(.025 * draws)], v[int(.975 * draws)])


def attacks(calls, runs):
    z = values(table(calls))
    clan = lambda b: b[:2] if b[0] == 'PACIFIC' else b[:1]
    zc = values(table(calls), clan)
    near, two = (lambda a, b: abs(a - b) == 1), (lambda a, b: abs(a - b) == 2)
    print('ATTACKS, thought of by the reviewer after the score')
    print('1. Link and 95% range over blocks')
    print('   all seas', ranges(z, FAR))
    print('   Pacific', ranges(z, FAR, keep=lambda b: b[0] == 'PACIFIC'))
    print('   Caribbean and Greece', ranges(z, FAR, keep=lambda b: b[0] != 'PACIFIC'))
    print('2. The NO needs a link below +.09. Leave out one day at a time (the plan leaves out only the day that adds most)')
    p = parts(z, usable(z))
    v = sorted((link({k: x for k, x in p.items() if k != d}), str(d[0][1:]), str(d[1])) for d in p)
    for r, b, d in v[:2] + v[-3:]:
        print('   without %s %s: %+.3f' % (b, d, r))
    print('   one clan or sea at a time:', ', '.join('%s %+.3f' % (c[-1], link({k: x for k, x in p.items() if clan(k[0]) != c}))
                                                  for c in sorted({clan(k[0]) for k in p})))
    ng = {k: c for k, c in z.items() if k[0][2] != 'GAL'}
    show('Pacific without Galapagos', test(ng, sea=('PACIFIC',), runs=runs))
    show('all seas without Galapagos', test(ng, runs=runs))
    print('3. Is it ONLY calls one click apart?')
    show('two apart, as planned', test(z, two, runs=runs))
    show("two apart, each clan's own spread", test(zc, two, runs=runs))
    print('   one apart minus two apart, as planned', ranges(z, near, two))
    print("   one apart minus two apart, clan's own spread", ranges(zc, near, two))
    print('4. How firm is the neighbour link?')
    r = test(z, near, runs=runs)
    print('   range', ranges(z, near))
    q = r[2]
    k = max(q, key=lambda k: q[k][0])
    show('without the day that adds most', test(z, near, runs=runs, drop=(k,)))
    w = defaultdict(float)
    for a, (x, _) in q.items():
        w[a[0]] += x
    show('without the block that adds most', test(z, near, runs=runs, drop=(max(w, key=w.get),)))
    three = sorted(q, key=lambda k: -q[k][0])[:3]
    show('without the three days that add most', test(z, near, runs=runs, drop=tuple(three)))
    print('5. Speed under the five parts of the frozen rule')
    s = values(table(calls, lambda g: math.log(sum(g) / len(g))))
    r = test(s, runs=9999)
    show('all seas (asked p <= .01)', r)
    q = r[2]
    k = max(q, key=lambda k: q[k][0])
    show('without the top day (.05)', test(s, runs=runs, drop=(k,)))
    w = defaultdict(float)
    for a, (x, _) in q.items():
        w[a[0]] += x
    show('without the top block (.05)', test(s, runs=runs, drop=(max(w, key=w.get),)))
    show('Pacific (.20)', test(s, runs=runs, sea=('PACIFIC',)))
    show('Caribbean and Greece (.20)', test(s, runs=runs, sea=('CARIBBEAN', 'GREECE')))
    print('   range', ranges(s, FAR))


if __name__ == '__main__':
    main()
    if len(sys.argv) > 5:
        attacks(load(sys.argv[1:4])[1], int(sys.argv[4]))
