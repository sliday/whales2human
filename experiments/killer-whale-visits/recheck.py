#!/usr/bin/env python3
"""Checks added on 24 December 2026 after the review of this study. Run read_plots.py first.

  python3 -I recheck.py HOURLY_CSV WORK GULF_REPORTS [TRIALS]

1. do the day axes of the Gulf drawings fit the hourly sperm whale table?
2. bars that run into midnight   3. exact times, by drawing
4. the planned trials again, moved visits kept apart, and with some 2017-2019 visits on a wrong day
"""
import csv, datetime as dt, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import read_plots as rp
import visits as v

D = v.Data(sys.argv[1], sys.argv[2]); GOA = [k for k in v.SITES if k != 'QC']; DAY = dt.timedelta(1)
LATE = v.hour(dt.datetime(2017, 9, 14))          # first day of the 1.4-pixel drawing
# sperm whale drawings: report, page, picture, axes, place, own x0, x24, row of day 0, rows per day (page 41 has its own frame)
OWN = (53., 1.3804)
SPERM = [('MPLTM538-2012', 39, 1, 'g538', 'CB', None), ('MPLTM546-2013', 62, 1, 'g546c', 'CB', None), ('MPLTM546-2013', 62, 2, 'g546p', 'PT', None),
         ('MPLTM551-2014', 79, 1, 'g551c', 'CB', None), ('MPLTM551-2014', 79, 3, 'g551p', 'PT', None), ('MPLTM551-2014', 79, 4, 'g551q', 'QN', None),
         ('MPLTM646-2020', 41, 0, 'g646c', 'CB', (138., 725.2, OWN[0] - OWN[1] * 1.4, OWN[1])), ('MPLTM646-2020', 41, 0, 'g646k', 'KOA', (876., 1463.2, OWN[0] - OWN[1] * 1.9, OWN[1]))]


def axes_fit():
    print('1. Drawn sperm whale clicks against the hourly table: correlation over all hours, with the drawing read')
    print('   2 days too early, 1 day too early, on the day given, 1 day too late, 2 days too late')
    for rep, page, n, key, site, own in SPERM:
        a = rp.load(sys.argv[2], (sys.argv[3],), rep, page, n); x0, x24, y0, st, d0, da, db = rp.AXES[key]
        if own: x0, x24, y0, st = own
        R = a[..., 0]; m = (a[..., 2] - np.maximum(R, a[..., 1]) >= 14) & (R < 130); pp = (x24 - x0) / 24; o = []
        t0 = int(v.hour(dt.datetime.combine(d0, dt.time())))
        for off in (-2, -1, 0, 1, 2):
            X = []; Y = []
            for i in range((da - d0).days, (db - d0).days + 1):
                y = int(round(y0 + st * (i + off)))
                if not 0 <= y < len(m): continue
                for h in range(24):
                    z = D.s[site][t0 + 24 * i + h]
                    if not np.isnan(z): X.append(m[y, int(round(x0 + h * pp)) + 1:int(round(x0 + (h + 1) * pp))].mean()); Y.append(z)
            o.append(np.corrcoef(X, Y)[0, 1])
        print(f'   {rep} p{page} {site:3s} {st:.2f} pixels a day:', ' '.join(f'{x:+.2f}' for x in o))


def midnight():
    R = [(s, *(dt.datetime.fromisoformat(x) for x in (a, b))) for s, k, a, b in csv.reader(open(os.path.join(sys.argv[2], 'bars.csv'))) if k == 'call']
    c = {}
    for s, a, b in R:
        n = b + dt.timedelta(minutes=10)
        if n.date() == a.date(): continue
        near = [(x.date() - n.date()).days for q, x, _ in R if q == s and x.time() <= dt.time(0, 12) and abs((x.date() - n.date()).days) <= 2]
        k = 'late' if s in ('CB', 'KOA') and a >= dt.datetime(2017, 9, 14) else 'Quinault' if s == 'QC' else 'early Gulf'
        r = 'goes on at 0 h of the next day' if 0 in near else 'only a bar at 0 h of another day within 2 days' if near else 'no bar at 0 h near'
        c.setdefault(k, {}).setdefault(r, 0); c[k][r] += 1
    print('2. Bars that end within 10 minutes of midnight:')
    for k in c: print('  ', k, c[k])


def exact():
    B = [(s, *(dt.datetime.fromisoformat(x) for x in (a, b))) for s, k, a, b in csv.reader(open(os.path.join(sys.argv[2], 'bars.csv'))) if k == 'call']
    print('3. Exact times inside a drawn period: how many fall on a bar of the same day and hour')
    seen = {}
    for rep, page, n, key, site, kind in rp.KW:
        if kind != 'call' or (key, site) in seen: continue
        da, db = rp.AXES[key][5:]; T = [t for s, t in rp.pictures(sys.argv[2]) if s == site and da <= t.date() <= db]
        h = sum(any(s == site and a - .6 * rp.H <= t <= b + .6 * rp.H for s, a, b in B) for t in T); seen[key, site] = (h, len(T))
        print(f'   {rep} {site:3s} {h} of {len(T)}')
    for nm, f in (('Gulf', lambda s: s != 'QC'), ('of these CB', lambda s: s == 'CB'), ('Quinault', lambda s: s == 'QC')):
        print(f'   {nm}: {sum(x[0] for k, x in seen.items() if f(k[1]))} of {sum(x[1] for k, x in seen.items() if f(k[1]))}')


def fake(rng, share, hold, wrong):
    """as visits.fake, but a moved visit also closes its own place to later ones, with the real minimum gap of
    12 h; `wrong` of the visits after September 2017 are told to the test one day too early or too late"""
    S = {}; K = {}; V = {}; close = 0
    for k in GOA:
        S[k] = D.s[k].copy(); taken = v.near(D.kw[k], -18, 18); cov = ~np.isnan(D.s[k]); V[k] = []; put = []; weeks = {}
        for x in v.visits(D.bars[k]): weeks.setdefault(int(x[0] // 168), []).append(x)
        for w in weeks.values():
            for t in range(300):
                m = 24 * int(rng.integers(3, 61)) * (1 if rng.random() < .5 else -1); g = w if t < 150 else [w[t % len(w)]]
                if any(not 24 < x[0] + m < D.n - 48 or taken[int(x[0] + m) - 13:int(x[1] + m) + 13].any() or not cov[int(x[0] + m)] for x in g): continue
                for x in g: put.append((x, m))
                for x in g: taken[int(x[0] + m):int(x[1] + m) + 1] = True
                break
        for x, m in put:
            if rng.random() < share: S[k][int(x[0] + m):int(x[1] + m) + 1 + hold] *= 0
            e = m + (24 if rng.random() < .5 else -24) * (x[0] > LATE and rng.random() < wrong)
            V[k].append([x[0] + e, x[1] + e, [(a + e, b + e, q) for a, b, q in x[2]]])
        V[k].sort(key=lambda x: x[0]); K[k] = D.mask([b for x in V[k] for b in x[2]]) | D.kw[k]
        close += sum(b[0] - a[1] < 12 for a, b in zip(V[k], V[k][1:]))
    return S, K, V, close


def trials(n):
    print(f'4. Trials with moved visits kept apart, {n} per row, same rule and program as the score')
    rng = np.random.default_rng(4)
    old = [v.fake(D, rng, only=GOA)[2] for _ in range(20)]
    print(f'   in the first trials {np.mean([sum(b[0] - a[1] < 12 for k in GOA for q in [sorted(o[k], key=lambda x: x[0])] for a, b in zip(q, q[1:])) for o in old]):.0f} pairs of neighbouring visits per set were less than 12 h apart')
    for share, hold, wrong in ((0, 6, 0), (.25, 6, 0), (.25, 6, .3), (.35, 6, 0), (.35, 6, .3), (.5, 6, 0), (.5, 6, .3), (.5, 1, 0), (.5, 1, .3)):
        L = []; C = []
        for _ in range(n):
            S, K, V, c = fake(rng, share, hold, wrong); rows, _w = v.measure(S, K, V, only=GOA); q = v.verdict(rows, rng)
            L.append((q[0], q[1], sum(1 for r in rows if r[3]))); C.append(c)
        f = lambda a: np.mean([x[0] == a for x in L])
        print(f'   silence in {share:.0%} of visits until {hold} h after the last call, wrong day for {wrong:.0%} of the visits after September 2017: '
              f'yes {f("yes"):.2f} no {f("no"):.2f} undecided {f("undecided"):.2f} | missing {np.mean([x[1] for x in L]):+.2f}, visits {np.mean([x[2] for x in L]):.0f}', flush=True)


if __name__ == '__main__':
    axes_fit(); midnight(); exact(); trials(int(sys.argv[4]) if len(sys.argv) > 4 else 200)
