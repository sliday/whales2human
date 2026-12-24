#!/usr/bin/env python3
"""Are sperm whale clicks rarer after killer whale calls begin? Needs numpy.

  python3 -I visits.py HOURLY_CSV WORK count          counts only: visits with sperm whales in the three hours
                                                      before the first call, and also after the last call
  python3 -I visits.py HOURLY_CSV WORK trials N SEED  fake visits on days without killer whales
  python3 -I visits.py HOURLY_CSV WORK score          the planned score

Only this text was changed after the score. Known faults, left as they ran: comparison hours 25 and 26 h away
are taken although the plan says 2 days, and moved visits in the trials can land on each other. See plan.md, notes.
"""
import csv, datetime as dt, os, sys
import numpy as np

EPOCH = dt.datetime(2010, 1, 1)
SITES = ['CB', 'KOA', 'PT', 'QN', 'AB', 'QC']
QUIET, PRE, LAGS, KEEP = 12, 3, 6, 3      # hours
NEAR, FAR, HOURS, MINC = 30, 60, 2, 5
BOOT = 1000


def hour(t): return (t - EPOCH).total_seconds() / 3600


class Data:
    def __init__(self, table, work):
        n = int(hour(dt.datetime(2020, 1, 1))); self.n = n
        self.s = {k: np.full(n, np.nan) for k in SITES}; self.clicks = {k: np.full(n, np.nan) for k in SITES}
        for r in csv.DictReader(open(table)):
            if r['Site'] in self.s and float(r['Effort_Bin']) > 0:
                t = dt.datetime.strptime(r['tbin'], '%m/%d/%Y %H:%M')
                self.s[r['Site']][int(hour(t))] = min(1., float(r['Count_Bin']) / float(r['Effort_Bin']))
                self.clicks[r['Site']][int(hour(t))] = float(r['Count_Click']) * 3600 / float(r['Effort_Sec'])
        a, b = (int(hour(dt.datetime(2015, m, d))) for m, d in ((7, 20), (8, 12)))
        self.s['CB'][a:b] = self.clicks['CB'][a:b] = np.nan            # hard disk failure named in the report
        for k in SITES:                       # clicks per hour, cut at the 95% point of the hours with clicks
            v = self.clicks[k]
            if (v > 0).any(): self.clicks[k] = np.minimum(v / np.nanpercentile(v[v > 0], 95), 1)
        for t, v in csv.reader(open(os.path.join(work, 'quinault_sperm.csv'))):
            self.s['QC'][int(hour(dt.datetime.strptime(t, '%Y-%m-%d %H:%M')))] = float(v)
        self.bars = {k: [] for k in SITES}
        for k, kind, a, b in csv.reader(open(os.path.join(work, 'bars.csv'))):
            self.bars[k].append((hour(dt.datetime.strptime(a, '%Y-%m-%d %H:%M')), hour(dt.datetime.strptime(b, '%Y-%m-%d %H:%M')), kind))
        self.kw = {k: self.mask(v) for k, v in self.bars.items()}

    def mask(self, bars):
        m = np.zeros(self.n, bool)
        for a, b, *_ in bars: m[int(a):int(max(a, b - 1e-6)) + 1] = True
        return m


def visits(bars):
    """calls at one place less than QUIET hours apart are one visit: list of [start, end, bars]"""
    o = []
    for a, b, kind in sorted(bars):
        if kind == 'click': continue
        if o and a - o[-1][1] < QUIET: o[-1][1] = max(b, o[-1][1]); o[-1][2].append((a, b, kind))
        else: o.append([a, b, [(a, b, kind)]])
    return o


def near(mask, a, b):
    """for every hour t: is mask true anywhere in t+a .. t+b"""
    c = np.concatenate([[0], np.cumsum(mask)]); n = len(mask); t = np.arange(n)
    return c[np.clip(t + b + 1, 0, n)] > c[np.clip(t + a, 0, n)]


def cls(x): return np.where(x <= 0, 0, np.where(x <= .5, 1, 2))


class Side:
    """one place in one direction of time: before-class of every hour, and hours that may serve as controls"""
    def __init__(self, s, kw, d, after=None):
        self.s = s; self.d = d; n = len(s); t = np.arange(n); after = s if after is None else after
        g = lambda v, k: np.where((t + k >= 0) & (t + k < n), v[np.clip(t + k, 0, n - 1)], np.nan)
        self.lag = {k: g(s if k < 0 else after, d * k) for k in list(range(-PRE, 0)) + list(range(1, LAGS + 1))}
        b1 = self.lag[-1]; b2 = (self.lag[-2] + self.lag[-3]) / 2
        self.ok = ~np.isnan(b1 + b2); self.around = self.ok & (b1 + b2 > 0)
        self.c = np.where(self.ok, 3 * cls(np.nan_to_num(b1)) + cls(np.nan_to_num(b2)), -1)
        lo, hi = (-QUIET, LAGS) if d > 0 else (-LAGS, QUIET)
        self.free = self.ok & ~near(kw, lo, hi)


def one(sd, r, kw, part):
    """visit with reference hour r. part 'quiet': first KEEP hours without calls among LAGS; 'first': hours 1..3;
    'arrive': as 'quiet', for visits with no sperm whale in the PRE hours before"""
    if not (0 <= r < len(sd.s)) or not sd.ok[r]: return 'no cover before'
    if sd.around[r] == (part == 'arrive'): return 'no sperm whales before' if part != 'arrive' else 'sperm whales before'
    d = sd.d
    if part == 'first': L = list(range(1, KEEP + 1))
    else: L = [k for k in range(1, LAGS + 1) if not kw[r + d * k]][:KEEP]
    L = [k for k in L if not np.isnan(sd.lag[k][r])]
    if not L: return 'no hour without calls'
    y = np.mean([sd.lag[k][r] for k in L])
    for span in (NEAR, FAR):
        i = np.arange(max(0, r - 24 * span - HOURS), min(len(sd.s), r + 24 * span + HOURS + 1))
        h = (i - r) % 24; i = i[((h <= HOURS) | (h >= 24 - HOURS)) & (abs(i - r) > 24)]
        i = i[sd.free[i] & (sd.c[i] == sd.c[r])]
        if len(i): 
            v = np.mean([sd.lag[k][i] for k in L], 0); v = v[~np.isnan(v)]
            if len(v) >= MINC: return y, v.mean()
    return 'too few controls'


def measure(s, kw, vis, part='quiet', only=None, after=None):
    """rows (place, week, visit number, forward (y, c) or None, backward (y, c) or None) and reasons"""
    out = []; why = {1: {}, -1: {}}
    for k in SITES:
        if only and k not in only: continue
        sd = {d: Side(s[k], kw[k], d, after[k] if after else None) for d in (1, -1)}
        for j, (a, b, _) in enumerate(vis[k]):
            res = {}
            for d, r in ((1, int(a)), (-1, int(max(a, b - 1e-6)))):
                q = one(sd[d], r, kw[k], part)
                if isinstance(q, str): why[d][k, q] = why[d].get((k, q), 0) + 1; q = None
                res[d] = q
            if res[1] or res[-1]: out.append((k, int(a // 168), int(a), res[1], res[-1]))
    return out, why


def loss(rows, i):
    v = [r[i] for r in rows if r[i]]
    if not v: return np.nan
    y, c = np.array(v).sum(0); return 1 - y / c


def boot(rows, rng, n=BOOT):
    """loss forward, backward and their difference, whole weeks of one place drawn again"""
    g = {}
    for r in rows: g.setdefault((r[0], r[1]), []).append(r)
    S = np.array([[sum(r[i][j] for r in v if r[i]) for i in (3, 4) for j in (0, 1)] for v in g.values()])
    w = rng.multinomial(len(S), np.full(len(S), 1 / len(S)), n) @ S
    f = 1 - w[:, 0] / np.maximum(w[:, 1], 1e-9); b = 1 - w[:, 2] / np.maximum(w[:, 3], 1e-9)
    return f, b, f - b


def parts(rows):
    """recording periods: place and gap in cover; the part that carries most is left out in turn"""
    def p(r):
        y = (EPOCH + dt.timedelta(hours=r[2]))
        return r[0], y.year if y.month > 4 else y.year - 1
    return {p(r) for r in rows}, p


def verdict(rows, rng):
    f, b, x = boot(rows, rng); L, B = loss(rows, 3), loss(rows, 4)
    lo, hi = np.percentile(f, [2.5, 97.5]); dlo = np.percentile(x, 5)
    ps, p = parts(rows); wo = min(loss([r for r in rows if p(r) != q], 3) for q in ps) if len(ps) > 1 else np.nan
    if lo > 0 and dlo > 0 and L >= .15 and wo >= .10: v = 'yes'
    elif hi < .25: v = 'no'
    else: v = 'undecided'
    return v, L, lo, hi, B, L - B, dlo, wo


def fake(D, rng, share=0., hold=6, mode='', only=None):
    """real visits moved by whole days to times without killer whales; sperm whale data stay as they are.
    share: this share of the visits silences all sperm whales from the first call for `hold` hours after the last
    mode 'mask': clicks in hours with calls are lost in every visit, nothing else. 'few': visits are put
    where sperm whales are few (half as likely per hour with clicks in the day around)"""
    s = {}; kw = {}; vis = {}
    for k in SITES:
        if only and k not in only: continue
        s[k] = D.s[k].copy(); real = near(D.kw[k], -18, 18); cov = ~np.isnan(D.s[k]); taken = real.copy(); vis[k] = []; new = []
        day = np.convolve(np.nan_to_num(D.s[k]), np.ones(25) / 25, 'same')
        weeks = {}
        for v in visits(D.bars[k]): weeks.setdefault(int(v[0] // 168), []).append(v)
        for w in weeks.values():
            for tries in range(300):
                m = 24 * int(rng.integers(3, 61)) * (1 if rng.random() < .5 else -1)
                vv = w if tries < 150 else [w[tries % len(w)]]
                if any(not (24 < v[0] + m < D.n - 48) or taken[int(v[0] + m) - 13:int(v[1] + m) + 13].any() or not cov[int(v[0] + m)] for v in vv): continue
                if mode == 'few' and rng.random() < np.mean([day[int(v[0] + m)] for v in vv]) ** .5: continue
                for v in vv: vis[k].append([v[0] + m, v[1] + m, [(a + m, b + m, q) for a, b, q in v[2]]])
                break
        km = D.mask([b for v in vis[k] for b in v[2]])
        for a, b, _ in vis[k]:
            if share and rng.random() < share: s[k][int(a):int(b) + 1 + hold] *= 0
        if mode == 'mask': s[k][km] *= 0
        kw[k] = km | D.kw[k]
    return s, kw, vis


def show(rows, why, rng, name):
    v = verdict(rows, rng); nf = sum(1 for r in rows if r[3]); nb = sum(1 for r in rows if r[4])
    print(f'{name}: {v[0]}. visits {nf} (mirror {nb}), weeks {len({(r[0], r[1]) for r in rows if r[3]})}. '
          f'share of the expected clicking that is missing {v[1]:+.3f} ({v[2]:+.3f} to {v[3]:+.3f}), mirror {v[4]:+.3f}, '
          f'difference {v[5]:+.3f} (5% point {v[6]:+.3f}), smallest without one recording year {v[7]:+.3f}')
    return v


def main():
    D = Data(sys.argv[1], sys.argv[2]); cmd = sys.argv[3]; V = {k: visits(v) for k, v in D.bars.items()}
    GOA = [k for k in SITES if k != 'QC']
    if cmd == 'count':
        for k in SITES:
            c = {}
            for d in (1, -1):
                sd = Side(D.s[k], D.kw[k], d)
                for a, b, _ in V[k]:
                    r = int(a) if d > 0 else int(max(a, b - 1e-6)); c[d, 'all'] = c.get((d, 'all'), 0) + 1
                    q = 'uncovered' if not sd.ok[r] else ('sperm whales' if sd.around[r] else 'none around')
                    c[d, q] = c.get((d, q), 0) + 1
            du = np.array([v[1] - v[0] for v in V[k]])
            print(k, 'before the first call', {q: c[d, q] for d, q in c if d > 0}, '| after the last call', {q: c[d, q] for d, q in c if d < 0},
                  f'| length median {np.median(du):.1f} h, 6 h or more {(du >= 6).sum()}')
    elif cmd == 'trials':
        n, seed = int(sys.argv[4]), int(sys.argv[5]); rng = np.random.default_rng(seed)
        for name, kw in (('nothing planted', {}), ('masking only', dict(mode='mask')), ('visits where sperm whales are few', dict(mode='few')),
                         ('25% of visits silence', dict(share=.25)), ('35% of visits silence', dict(share=.35)), ('50% of visits silence', dict(share=.5)), ('75% of visits silence', dict(share=.75)),
                         ('50%, back 1 h after the last call', dict(share=.5, hold=1)), ('75%, back 1 h after the last call', dict(share=.75, hold=1))):
            for only, lab in ((GOA, ''),):
                c = {}; L = []; N = []
                for _ in range(n):
                    s, k, vis = fake(D, rng, only=only, **kw); rows, _w = measure(s, k, vis, only=only)
                    v = verdict(rows, rng); c[v[0]] = c.get(v[0], 0) + 1; L.append(v[1:]); N.append(sum(1 for r in rows if r[3]))
                L = np.array(L, float)
                print(f'{name:36s} yes {c.get("yes", 0) / n:.2f} no {c.get("no", 0) / n:.2f} undecided {c.get("undecided", 0) / n:.2f} '
                      f'| loss {np.nanmean(L[:, 0]):+.2f} sd {np.nanstd(L[:, 0]):.2f} mirror {np.nanmean(L[:, 3]):+.2f} low end above 0 {np.mean(L[:, 1] > 0):.2f} visits {np.mean(N):.0f}', flush=True)
    elif cmd == 'score':
        rng = np.random.default_rng(1)
        rows, why = measure(D.s, D.kw, V, only=GOA); show(rows, why, rng, 'PLANNED Gulf of Alaska, hours without calls'); print('  left out', why)
        for part, aft, lab in (('first', None, 'hours 1 to 3, calls or not'), ('quiet', D.clicks, 'number of clicks'), ('arrive', None, 'visits with no sperm whale before')):
            r1, _ = measure(D.s, D.kw, V, part, GOA, aft); show(r1, _, rng, 'PLANNED, reported only: ' + lab)
        for r in rows: print('   ', r[0], (EPOCH + dt.timedelta(hours=r[2])).strftime('%Y-%m-%d %H'), *('-' if not q else f'{q[0]:.2f}/{q[1]:.2f}' for q in r[3:]))


if __name__ == '__main__':
    main()
