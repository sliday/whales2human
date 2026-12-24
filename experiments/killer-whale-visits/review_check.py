#!/usr/bin/env python3
"""Reviewer's recount from the rules in plan.md. Shares no code with visits.py; needs numpy.
The pixel constants are not in the plan, so the bars are taken from WORK/bars.csv of read_plots.py.
read_plots.py itself is only imported for part 4 (how close to midnight each bar was read).

  python3 -I review_check.py HOURLY_CSV WORK GULF_REPORTS
"""
import csv, os, sys
from datetime import datetime as T, timedelta as TD
import numpy as np

T0 = T(2010, 1, 1); N = 24 * 3652; HOUR = TD(hours=1)
PLACES = ('CB', 'KOA', 'PT', 'QN', 'AB')
# periods with a drawing of killer whale calls (dates as in the report pages)
DRAWN = {'CB': [('2011-07-13', '2012-02-18'), ('2012-05-03', '2013-02-20'), ('2013-06-06', '2014-04-28'), ('2017-09-14', '2018-06-16'), ('2019-04-25', '2019-09-26')]}
at = lambda t: (t - T0) / HOUR
iso = lambda x: T.strptime(x, '%Y-%m-%d %H:%M')


def table(path):
    s = {p: np.full(N, np.nan) for p in PLACES}
    for r in csv.DictReader(open(path)):
        e = float(r['Effort_Bin']); t = T.strptime(r['tbin'], '%m/%d/%Y %H:%M')
        if r['Site'] in s and e > 0 and not (r['Site'] == 'CB' and T(2015, 7, 20) <= t < T(2015, 8, 12)):
            s[r['Site']][int(at(t))] = min(1, float(r['Count_Bin']) / e)
    return s


def busy(bars):
    m = np.zeros(N, bool)
    for a, b, _ in bars:
        i = int(a); m[i] = True; i += 1
        while i < b: m[i] = True; i += 1
    return m


def group(bars):
    out = []
    for a, b, k in sorted(bars):
        if k == 'click': continue
        if out and a - out[-1][1] < 12: out[-1][1] = max(b, out[-1][1])
        else: out.append([a, b])
    return out


def level(x): return 0 if x <= 0 else 1 if x <= .5 else 2


def states(s, d):
    """class of the three hours before every hour, in time direction d"""
    o = [None] * N
    for t in range(4, N - 4):
        x = [s[t - d * k] for k in (1, 2, 3)]
        if not np.isnan(sum(x)): o[t] = (level(x[0]), level((x[1] + x[2]) / 2), sum(x) > 0)
    return o


def score(s, bars, places=PLACES, first=2, cache={}):
    """per place, visit start and direction: (share seen, share expected). first: 2 = the plan's '2 to 30 days';
    1 = also hours 25 and 26 h away, as visits.py and check.py take them"""
    out = []; why = {}
    for p in places:
        m = busy(bars[p]); V = group(bars[p]); c = np.r_[0, np.cumsum(m)]
        for d in (1, -1):
            key = (id(s[p]), d)
            if key not in cache: cache[key] = states(s[p], d)
            st = cache[key]
            for a, b in V:
                r = int(a) if d > 0 else int(max(a, b - 1e-6)); q = st[r]
                if q is None or not q[2]: why[d, 'no cover before' if q is None else 'none before'] = why.get((d, 'no cover before' if q is None else 'none before'), 0) + 1; continue
                L = [k for k in range(1, 7) if not m[r + d * k]][:3]; L = [k for k in L if not np.isnan(s[p][r + d * k])]
                if not L: why[d, 'no hour without calls'] = why.get((d, 'no hour without calls'), 0) + 1; continue
                y = np.mean([s[p][r + d * k] for k in L]); v = []
                for span in (30, 60):
                    v = []
                    for day in range(-span, span + 1):
                        if abs(day) < first: continue
                        for h in range(-2, 3):
                            u = r + 24 * day + h
                            if abs(u - r) <= 24 or not 13 <= u < N - 13 or st[u] != q: continue
                            lo, hi = (u - 12, u + 6) if d > 0 else (u - 6, u + 12)
                            if c[hi + 1] > c[lo]: continue
                            x = np.mean([s[p][u + d * k] for k in L])
                            if not np.isnan(x): v.append(x)
                    if len(v) >= 5: break
                if len(v) < 5: why[d, 'too few comparisons'] = why.get((d, 'too few comparisons'), 0) + 1; continue
                out.append((p, a, d, y, float(np.mean(v))))
    return out, why


def miss(rows, d=1):
    r = [x for x in rows if x[2] == d]; return 1 - sum(x[3] for x in r) / sum(x[4] for x in r)


def draws(rows, n, seed=7):
    """forward and mirrored missing share with whole weeks of one place drawn again"""
    g = {}
    for p, a, d, y, c in rows:
        z = g.setdefault((p, int(a // 168)), [0, 0, 0, 0]); z[0 if d > 0 else 2] += y; z[1 if d > 0 else 3] += c
    S = np.array(list(g.values())); rng = np.random.default_rng(seed); o = []
    for _ in range(max(1, n // 1000)):
        w = rng.multinomial(len(S), np.full(len(S), 1 / len(S)), min(n, 1000)) @ S
        o.append((1 - w[:, 0] / w[:, 1], 1 - w[:, 2] / w[:, 3]))
    return np.concatenate([x[0] for x in o]), np.concatenate([x[1] for x in o])


def year(a):
    t = T0 + a * HOUR; return t.year if t.month > 4 else t.year - 1


def answer(rows, n=1000, seed=7):
    f, b = draws(rows, n, seed); lo, hi = np.percentile(f, [2.5, 97.5]); m = miss(rows)
    F = [r for r in rows if r[2] == 1]; ys = {(r[0], year(r[1])) for r in F}
    wo = min(miss([r for r in F if (r[0], year(r[1])) != y]) for y in ys) if len(ys) > 1 else 0
    v = 'yes' if lo > 0 and m >= .15 and np.percentile(f - b, 5) > 0 and wo >= .10 else 'no' if hi < .25 else 'undecided'
    return v, m, lo, hi, miss(rows, -1), wo, len(F)


def say(name, rows, n=200000):
    v, m, lo, hi, b, wo, k = answer(rows, n)
    print(f'{name:62s} visits {k:3d} missing {m:+.3f} ({lo:+.3f} to {hi:+.3f}) mirror {b:+.3f}  {v}')


def main(tab, work, reports):
    s = table(tab); bars = {p: [] for p in PLACES}
    for p, k, a, b in csv.reader(open(os.path.join(work, 'bars.csv'))):
        if p in bars: bars[p].append((at(iso(a)), at(iso(b)), k))
    V = {p: group(bars[p]) for p in PLACES}
    print('1. Counts:', {p: len(V[p]) for p in PLACES}, 'together', sum(len(v) for v in V.values()))
    as_run, why = score(s, bars, first=1); plan, _ = score(s, bars, first=2)
    print('   left out before (1) and mirrored (-1):', why)
    F = [r for r in as_run if r[2] == 1]
    print(f'   seen {np.mean([r[3] for r in F]):.3f}, expected {np.mean([r[4] for r in F]):.3f}')
    print('2. Main number, 200,000 draws of weeks')
    say('   as the program ran it (hours 25 and 26 h away allowed)', as_run)
    say('   as the plan says (2 to 30 days away)', plan)
    print('3. Which visits carry the "no"?')
    late = lambda r: r[1] > at(T(2016, 1, 1))
    say('   recorder CB only', [r for r in plan if r[0] == 'CB'])
    say('   drawings of 2.9, 1.6 and 1.5 pixels a day (before 2016)', [r for r in plan if not late(r)])
    say('   drawing of 1.4 pixels a day (2017 to 2019)', [r for r in plan if late(r)])
    noex = {p: [b for b in bars[p] if b[2] != 'exact'] for p in PLACES}
    say('   without visits known only from an example picture', score(s, noex)[0])

    # 4. day of a bar
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import read_plots as rp
    rp.AXES['sperm'] = (138., 725.2, 53 - 1.3804 * 1.4, 1.3804, *rp.AXES['g646c'][4:])      # axes of after.py, part 5
    def read(rep, page, n, key):
        o, (x0, x24, y0, k, d0, *_ ) = rp.bars(rp.load(work, (reports,), rep, page, n), key)
        base = at(T(d0.year, d0.month, d0.day)); q = []
        for y, a, b in o:
            z = (y - y0) / k; q.append((base + 24 * round(z), z - round(z), (a - x0) / (x24 - x0) * 24, (b - x0) / (x24 - x0) * 24))
        return q
    print('4. Is the day right? Sperm whale bars of 2.5 h or more, away from midnight, read by the same program, against the hourly table:')
    print('   share of bins with clicks inside the bar minus just outside it, on the day before / the day given / the day after')
    for lab, spec in (('2012-13', ('MPLTM546-2013', 62, 1, 'g546c')), ('2017-19', ('MPLTM646-2020', 41, 0, 'sperm'))):
        R = []
        for base, fr, a, b in read(*spec):
            if b - a < 2.5 or a < 2 or b > 22: continue
            c = []
            for j in (-24, 0, 24):
                i0, i1 = int(np.ceil(base + j + a)), int(np.floor(base + j + b)); x = s['CB']
                out = np.r_[x[i0 - 3:i0 - 1], x[i1 + 1:i1 + 3]]
                c.append(x[i0:i1].mean() - out.mean() if i1 > i0 else np.nan)
            if not np.isnan(sum(c)): R.append((fr, *c))
        R = np.array(R)
        for nm, w in (('within .3 day of the middle of a day', abs(R[:, 0]) <= .3), ('nearer to the edge', abs(R[:, 0]) > .3)):
            z = R[w]; print(f'   {lab} {nm:38s} n {len(z):2d}  {z[:, 1].mean():+.2f} / {z[:, 2].mean():+.2f} / {z[:, 3].mean():+.2f}   best on the day given {np.mean(z[:, 1:].argmax(1) == 1):.2f}')
    kw = read('MPLTM646-2020', 39, 0, 'g646c'); edge = np.mean([abs(x[1]) > .3 for x in kw])
    print(f'   killer whale bars at CB 2017 to 2019: {len(kw)}, nearer to the edge than .3 day: {edge:.2f} (.40 expected if the place within the day were pure chance)')
    print('   the two exact times at CB in that drawing: 7 September 2019 23:27 has a bar .45 day off; 12 July 2019 08:50 has none, the nearest is 2.0 to 8.8 h one day later (+1.05)')
    look = {}
    for base, fr, a, b in kw:
        if abs(fr) > .3: look[round(base + a, 1)] = 24 if fr > 0 else -24
    def redate(pick):
        o = dict(bars); q = []
        for a, b, k in bars['CB']:
            h = [j for x, j in look.items() if abs(x - a) < .1] if k == 'call' and a > at(T(2017, 9, 1)) else []
            j = h[0] if h and pick(a) else 0; q.append((a + j, b + j, k))
        o['CB'] = q; return o
    say('   all edge bars moved to the neighbouring day', score(s, redate(lambda a: True))[0])
    rng = np.random.default_rng(5); U = []
    for i in range(40):
        U.append(answer(score(s, redate(lambda a: rng.random() < .5))[0], 20000, i))
    print(f'   each edge bar moved with chance 1/2, 40 times: missing {min(u[1] for u in U):+.3f} to {max(u[1] for u in U):+.3f}, upper end {min(u[3] for u in U):.3f} to {max(u[3] for u in U):.3f}, answers', {k: sum(u[0] == k for u in U) for k in ('yes', 'no', 'undecided')})

    print('5. What does a wrong day do to the test? CB only, visits moved by whole days to call-free times,')
    print('   silence planted in a share of visits until 6 h after the last call; then the visits after 2016 are given to the test on the wrong day')
    weeks = {}
    for a, b in V['CB']: weeks.setdefault(int(a // 168), []).append((a, b))
    real = busy(bars['CB'])
    for share in (.2, .35):
        for wrong in (0, .3):
            res = []
            for i in range(150):
                x = s['CB'].copy(); told = []; taken = real.copy()
                for w in weeks.values():
                    for _ in range(200):
                        j = 24 * int(rng.integers(3, 61)) * int(rng.choice((-1, 1)))
                        if all(100 < a + j < N - 200 and not taken[int(a + j) - 18:int(b + j) + 18].any() and not np.isnan(s['CB'][int(a + j)]) for a, b in w): break
                    else: continue
                    for a, b in w: taken[int(a + j):int(b + j) + 1] = True
                    for a, b in w:
                        if rng.random() < share: x[int(a + j):int(b + j) + 7] *= 0
                        e = 24 * int(rng.choice((-1, 1))) if a > at(T(2016, 1, 1)) and rng.random() < wrong else 0
                        told.append((a + j + e, b + j + e, 'call'))
                r, _ = score({'CB': x}, {'CB': told + [(a, b, 'click') for a, b, _ in bars['CB']]}, ('CB',), 2, {})
                res.append(answer(r, 1000, i))
            print(f'   silence in {share:.0%} of visits, wrong day for {wrong:.0%} of the late visits: {np.mean([q[6] for q in res]):.0f} visits, missing {np.mean([q[1] for q in res]):+.2f}, ' + ', '.join(f'{k} {np.mean([q[0] == k for q in res]):.2f}' for k in ('yes', 'no', 'undecided')), flush=True)


if __name__ == '__main__': main(*sys.argv[1:4])
