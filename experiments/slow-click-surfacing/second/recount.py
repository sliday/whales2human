"""Independent recount of steps 2 to 8 of plan-v2.md, written from its words and its
section "Wording added on 23 December 2026".

python3 -I recount.py TABLES_FOLDER [DATES_FILE|-] [STOPS.csv]
Prints the counts, the cases and the tests; STOPS.csv has one row per eligible stop.
Needs baseline.json one folder up.
"""
import sys, os, math, json, csv, datetime as dt
from bisect import bisect_left, bisect_right
from multiprocessing import Pool
from itertools import product
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SEED, DRAWS, SIGNS = 1, 20000, 200000
NCOL = dict(w=4, l=5)

def read(folder, name, kind):
    """table of one hour, or None if missing or faulty (step 2)"""
    f = os.path.join(folder, f'{name}.{kind}.npy')
    if not os.path.exists(f): return None
    a = np.load(f, mmap_mode='r', allow_pickle=False)
    return None if len(a) > 60000 else np.array(a, float).reshape(-1, NCOL[kind])

def chains(T, L, S):
    """step 3: lists of pulse numbers. T, L, S: time, level, tilt of the wide pulses in time order"""
    n = len(T); used = bytearray(n); out = []
    near = lambda a, b, d: abs(L[a]-L[b]) <= d and abs(S[a]-S[b]) <= d
    def grow(idx, gaps):
        while True:
            last = idx[-1]; five = sorted(gaps[-5:]); k = len(five)
            g = five[k//2] if k % 2 else .5*(five[k//2-1]+five[k//2]); found = -1
            for m in range(4):
                due = T[last]+(m+1)*g; tol = .14*(1+.35*m)*g; best = math.inf
                a = bisect_left(T, due-tol, last+1)
                while a < n and T[a] <= due+tol:
                    e = abs(T[a]-due)
                    if e < best and not used[a] and near(a, last, 7): best = e; found = a
                    a += 1
                if found >= 0: break
            if found < 0: return idx
            gaps.append((T[found]-T[last])/(m+1)); idx.append(found)
    def first(i):
        for j in range(bisect_left(T, T[i]+.35, i+1), n):
            g = T[j]-T[i]
            if g > 1.7: return None
            if used[j] or not near(j, i, 5): continue
            for k in range(bisect_left(T, T[j]+.9*g, j+1), n):
                if T[k]-T[j] > 1.1*g: break
                if used[k] or not near(k, j, 5): continue
                idx = grow([i, j, k], [g, T[k]-T[j]])
                if len(idx) >= 8: return idx
    for i in range(n):
        if used[i]: continue
        idx = first(i)
        if idx:
            for q in idx: used[q] = 1
            out.append(idx)
    return out

def train_level(T, L, idx):
    """median level if the chain is a hunting train, else None"""
    lev = float(np.median([L[q] for q in idx])); d = np.diff([T[q] for q in idx]); g = float(np.median(d))
    if lev < 9 or not .4 <= g <= 1.7: return None
    return lev if np.std(d/np.maximum(1, np.rint(d/g)))/g <= .12 else None

def slow_run(t, lv, stop, nxt):
    """step 5: the run used after a stop (four times) or None. t, lv: slow clicks in time order"""
    a, b = bisect_right(t, stop), min(bisect_right(t, stop+300), bisect_left(t, nxt)); best = None
    for i in range(a, b):
        if best and t[i]+12 > best[3]: break
        thr = lv[i]-6
        if sum(lv[q] > thr for q in range(bisect_left(t, t[i]-30), bisect_right(t, t[i]-1))) > 1: continue
        for j in range(bisect_left(t, t[i]+4, i+1), b):
            g1 = t[j]-t[i]
            if g1 > 10: break
            if abs(lv[j]-lv[i]) > 8: continue
            for k in range(bisect_left(t, t[j]+max(4, .87*g1), j+1), b):
                g2 = t[k]-t[j]
                if g2 > min(10, 1.13*g1): break
                if abs(lv[k]-lv[i]) > 8 or abs(lv[k]-lv[j]) > 8: continue
                for l in range(bisect_left(t, t[k]+max(4, .87*g2), k+1), b):
                    g3 = t[l]-t[k]
                    if g3 > min(10, 1.13*g2) or (best and t[l] >= best[3]): break   # a tie keeps the earliest first click
                    s4 = sorted((lv[i], lv[j], lv[k], lv[l]))
                    if s4[3]-s4[0] > 8 or .5*(s4[1]+s4[2]) < 10: continue
                    m = sorted((g1, g2, g3))[1]
                    if max(abs(g1-m), abs(g2-m), abs(g3-m)) > .06*m: continue
                    cl = (i, j, k, l)
                    if sum(q not in cl and lv[q] > thr and not any(0 <= t[q]-t[c] <= .6 for c in cl) for q in range(i+1, l)) > 1: continue
                    best = (t[i], t[j], t[k], t[l])
    return best

def block(args):
    """all eligible stops of one block of consecutive dates"""
    folder, days = args; hours, W, Q = [], [], []
    for d, o in days:
        for h in range(24):
            w, l = read(folder, f'{d}_{h:02d}', 'w'), read(folder, f'{d}_{h:02d}', 'l')
            if w is None or l is None: continue
            w[:, 0] += o*86400; l[:, 0] += o*86400
            hours.append(o*24+h); W.append(w); Q.append(l)
    if not hours: return [], 0, 0
    W, Q = np.concatenate(W), np.concatenate(Q)
    W, Q = W[np.argsort(W[:, 0], kind='stable')], Q[np.argsort(Q[:, 0], kind='stable')]
    T, L, S = (W[:, c].tolist() for c in (0, 1, 3)); trains = []
    for idx in chains(T, L, S):
        lev = train_level(T, L, idx)
        if lev is not None: trains.append((T[idx[0]], T[idx[-1]], lev))
    trains.sort()
    ok = (Q[:, 1] >= 8.5) & (Q[:, 2] <= 25) & (Q[:, 3] >= 9) & (Q[:, 4] <= np.maximum(6, Q[:, 3]-7))
    t, lv = Q[ok, 0].tolist(), Q[ok, 1].tolist()
    recs, stops = [], []
    for h in hours:
        if recs and recs[-1][1] == h*3600: recs[-1][1] += 3600
        else: recs.append([h*3600, h*3600+3600])
    for r0, r1 in recs:
        tr = np.array([x for x in trains if r0 <= x[0] < r1])
        if not len(tr): continue
        st, en, le = tr.T; far = np.maximum.accumulate(en); back = None
        for k in range(len(tr)):
            if k and st[k]-far[k-1] >= 600: back = st[k]
            stop, nxt = far[k], st[k+1] if k+1 < len(tr) else np.inf
            if nxt <= stop+60 or stop-r0 < 3600 or r1-stop < 60: continue
            pt = stop-3600+5*np.arange(720)
            c = sum(((pt >= a) & (pt < b)).astype(int) for a, b in zip(st[:k+1], en[:k+1]))
            hunt, over = float((c >= 1).mean()), float((c >= 2).mean())
            if hunt < .10 or over > .15: continue
            stops.append(dict(stop=float(stop), next=float(nxt), end=float(r1), hunting=hunt, overlap=over,
                level=float(np.median(le[:k+1][en[:k+1] >= stop-600])), clock=None if back is None else float(stop-back)/60,
                run=slow_run(t, lv, stop, nxt), date=dt.date.fromordinal(int(stop//86400)).strftime('%Y%m%d')))
    return stops, len(trains), len(hours)

def quiet(s, F):
    """1: no train starts in the 10 min after F; None: the record ends too early to tell"""
    return 0 if s['next'] <= F+600 else 1 if s['end'] >= F+600 else None
def back35(s, F):
    """1: hunting starts again 10 to 35 min after F"""
    return int(s['next'] >= F+600) if s['next'] <= F+2100 else 0 if s['end'] >= F+2100 else None
def cls(c): return 'unknown' if c is None else 'under15' if c < 15 else '15to60' if c <= 60 else 'over60'

def compare(c, stops, B):
    d = c['F']-c['stop']; k = cls(c['clock'])
    peers = [s for s in stops if s is not c and s['next'] > s['stop']+d and s['end'] >= s['stop']+d
             and not (s['run'] and s['run'][3] <= s['stop']+d)]
    for name, f in (('', quiet), ('2', back35)):
        c['out'+name] = f(c, c['F'])
        P = [(s, o) for s in peers for o in [f(s, s['stop']+d)] if o is not None]
        near = [(s, o) for s, o in P if s['date'] != c['date'] and abs(s['level']-c['level']) <= 3]
        m = [o for s, o in near if cls(s['clock']) == k]
        if len(m) < 10: m = [o for s, o in near]
        sd = [o for s, o in P if s['date'] == c['date']]
        c['matched'+name] = float(np.mean(m)) if m else None; c['same'+name] = float(np.mean(sd)) if sd else None
    x = 30 if c['clock'] is None else c['clock']
    z = np.dot(B, [1, math.log(d/60), min(x, 60)/30, x > 60, (c['level']-11)/3, c['hunting'], c['overlap']])
    c['model'] = 1/(1+math.exp(-z))

def run(folder, datesfile, pool):
    have = {f[:8] for f in os.listdir(folder) if f.endswith('.npy')}
    if datesfile not in (None, '-'): have &= set(open(datesfile).read().split())
    dates = sorted(d for d in have if all(os.path.exists(f'{folder}/{d}_{h:02d}.{k}.npy') for h in range(24) for k in 'wl'))
    if have-set(dates): print('LEFT OUT, not all 48 tables there:', ' '.join(sorted(have-set(dates))))
    blocks = []
    for d in dates:
        o = dt.datetime.strptime(d, '%Y%m%d').toordinal()
        if blocks and blocks[-1][-1][1] == o-1: blocks[-1].append((d, o))
        else: blocks.append([(d, o)])
    res = pool.map(block, [(folder, b) for b in blocks], chunksize=1)
    stops = [s for r in res for s in r[0]]; cases = [s for s in stops if s['run']]
    for c in cases: c['F'] = max(c['run'][3], c['stop']+60)
    B = json.load(open(os.path.join(HERE, '..', 'baseline.json')))
    for c in cases: compare(c, stops, B)
    return dates, res, stops, cases

def test(cases, o, ref):
    use = [(c['date'], c[o], c[ref]) for c in cases if c[o] is not None and c[ref] is not None]
    if not use: return 'no cases'
    days = sorted({u[0] for u in use}); D = len(days); rng = np.random.default_rng(SEED)
    y, q = np.array([u[1] for u in use], float), np.array([u[2] for u in use]); ix = np.array([days.index(u[0]) for u in use])
    A = np.array([(ix == k)/(ix == k).sum() for k in range(D)]); dm = A@(y-q); obs = dm.mean()
    sg = np.array(list(product((1, -1), repeat=D))) if D <= 16 else rng.choice((1, -1), (SIGNS, D))
    h1 = int((sg@dm/D >= obs-1e-12).sum()); p1 = (h1+1)/(len(sg)+1)
    p2 = (int(((((rng.random((DRAWS, D))[:, ix] < q)-q)@A.T).mean(1) >= obs-1e-12).sum())+1)/(DRAWS+1)
    return (f'{len(use)} cases, {D} dates, {int(y.sum())} yes ({y.mean():.3f}), reference {q.mean():.3f}; by date {(A@y).mean():.3f} against '
            f'{(A@q).mean():.3f}, difference {obs:+.4f}; p signs {p1:.5f} ({h1} of {len(sg)}), p draws {p2:.5f}, p {max(p1, p2):.5f}')

def utc(t):
    o, s = divmod(int(round(t)), 86400)
    return f'{dt.date.fromordinal(o).isoformat()} {s//3600:02d}:{s//60%60:02d}:{s%60:02d}'

HEAD = 'stop_utc hunting overlap level clock_min first_s decision_s next_hunt_min quiet_10 matched same_day model'.split()
def row(s):
    f = lambda v, n: '' if v is None else f'{v:.{n}f}'; c = s if s['run'] else {}
    return [utc(s['stop']), f(s['hunting'], 4), f(s['overlap'], 4), f(s['level'], 3), f(s['clock'], 2),
            f(c['run'][0]-c['stop'] if c else None, 1), f(c['F']-c['stop'] if c else None, 1),
            f(None if s['next'] == math.inf else (s['next']-s['stop'])/60, 2),
            f(c.get('out'), 0), f(c.get('matched'), 3), f(c.get('same'), 3), f(c.get('model'), 3)]

def main():
    pos = sys.argv[1:]+[None, None]
    with Pool(max(1, min(8, (os.cpu_count() or 4)-2))) as pool: dates, res, stops, cases = run(pos[0], pos[1], pool)
    known = [c for c in cases if c['out'] is not None]
    print(f"{len(dates)} dates, {sum(r[2] for r in res)} recorded hours, {sum(r[1] for r in res)} trains, "
          f"{len(stops)} eligible stops on {len({s['date'] for s in stops})} dates")
    print(f"{len(cases)} cases on {len({c['date'] for c in cases})} dates; outcome known {len(known)} on {len({c['date'] for c in known})} dates; "
          f"no hunting for 10 min {sum(c['out'] for c in known)}")
    for ref in ('matched', 'same', 'model'): print(f'{ref:8s}', test(cases, 'out', ref))
    for ref in ('matched', 'same'): print(f'second outcome, {ref:8s}', test(cases, 'out2', ref+'2'))
    if known:
        n = {}
        for c in known: n[c['date']] = n.get(c['date'], 0)+1
        top = max(n, key=n.get)
        for ref in ('matched', 'same', 'model'): print(f'without {top}, {ref:8s}', test([c for c in cases if c['date'] != top], 'out', ref))
    print(' | '.join(HEAD))
    for c in cases: print(' | '.join(x or '?' for x in row(c)))
    if pos[2]:
        with open(pos[2], 'w', newline='') as f: csv.writer(f).writerows([HEAD]+[row(s) for s in stops])

if __name__ == '__main__': main()
