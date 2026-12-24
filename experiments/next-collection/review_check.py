"""Reviewer's own recount of T-2551, written from plan.md (945c86a0e) before opening nextsea.py or check.py.
The switch `radial`, the moved limit and the turned pair order were added after reading them, to explain why the first run counted one season more.
python3 -I review_check.py INPUTS      Standard library only."""
import csv, math, os, sys, bisect, collections, datetime as dt
IN = sys.argv[1]
D = 86400.0
def T(s, *fs):
    for f in fs:
        try: return dt.datetime.strptime(s, f).replace(tzinfo=dt.timezone.utc).timestamp()
        except ValueError: pass
    raise ValueError(s)
ISO = ('%Y-%m-%d %H:%M:%S.%f', '%Y-%m-%d %H:%M:%S', '%Y-%m-%d')
def rows(p):
    with open(os.path.join(IN, p), encoding='utf-8-sig', newline='') as f: yield from csv.DictReader(f)
def movebank(p, argos=False):
    for r in rows(p):
        if r['visible'].lower() != 'true' or r.get('manually-marked-outlier', '').lower() == 'true': continue
        if not r['location-lat']: continue
        if argos and r['argos:lc'] not in ('0', '1', '2', '3'): continue
        yield r['individual-local-identifier'], T(r['timestamp'], *ISO), float(r['location-lat']), float(r['location-long'])
def load(limit=15, radial=True):
    """radial: root of the two squared axis errors (what nextsea.py does); else each axis on its own. The plan does not say."""
    P = collections.defaultdict(set)
    for r in rows('swss-obis/swss.csv'):
        P['Gulf of Mexico', r['whale']].add((T(r['time'], *ISO), float(r['lat']), float(r['lon'])))
    b = 'irvine-gom-2011-2013/Sperm_whales_Gulf_of_Mexico_2011-2013_-_'
    for p, a in ((b + 'FastLoc_GPS_data.csv', 0), (b + 'Argos_data.csv', 1)):
        for w, t, la, lo in movebank(p, a): P['Gulf of Mexico', w].add((t, la, lo))
    for w, t, la, lo in movebank('irvine-goc-gps/gps.csv'): P['Gulf of California', w].add((t, la, lo))
    for r in rows('joyce-bahamas-4989990/ARGOS.csv'):
        if r['Species'].strip().lower() == 'sperm whale' and r['Class'] in ('0', '1', '2', '3'):
            P['Bahamas', r['PTT']].add((T(r['Date'], '%m/%d/%y %H:%M'), float(r['LastOfLatitude']), float(r['LastOfLongitude'])))
    for r in rows('azores-satellite-tags-2026/SpermWhale_AllYrsTag_Predicted_6hrSSM_13Wh_v2.csv'):
        ex, ey = float(r['x.se']), float(r['y.se'])
        if (math.hypot(ex, ey) if radial else max(ex, ey)) <= limit:
            P['Azores', r['id']].add((T(r['date'], *ISO), float(r['lat']), float(r['lon'])))
    S = collections.defaultdict(dict)
    for (sea, w), s in P.items():
        s = sorted(s); S[sea, dt.datetime.fromtimestamp(s[0][0], dt.timezone.utc).year][w] = s
    return S
def km(a, b): 
    return ((b[2] - a[2]) * 111.32 * math.cos(math.radians((a[1] + b[1]) / 2)), (b[1] - a[1]) * 111.32)
def near(ts, t):
    i = bisect.bisect_left(ts, t); return min((j for j in (i - 1, i) if 0 <= j < len(ts)), key=lambda j: abs(ts[j] - t))
def move(a, b):
    d = (b[0] - a[0]) / D; x, y = km(a, b); x /= d; y /= d; v = math.hypot(x, y)
    if v > 150: return None
    return (x * 80 / v, y * 80 / v) if v > 80 else (x, y)
def steps(A, B, lo=.4, hi=1.6, win=3):
    tb = [p[0] for p in B]; m = []
    for a in A:
        b = B[near(tb, a[0])]
        if abs(b[0] - a[0]) <= win * 3600: m.append((a, b))
    i, out = 0, []
    while i < len(m):
        a, b = m[i]; hit = None
        for j in range(i + 1, len(m)):
            da, db = (m[j][0][0] - a[0]) / D, (m[j][1][0] - b[0]) / D
            if da > hi: break
            if da >= lo and lo <= db <= hi: hit = j; break
        if hit is None: i += 1; continue
        u, v = move(a, m[hit][0]), move(b, m[hit][1])
        out.append((a[0], math.hypot(*km(a, b)), u, v)); i = hit
    return out
def agree(L):   # L of (weight,u,v)
    n = sum(w * (u[0] * v[0] + u[1] * v[1]) for w, u, v in L)
    return n / math.sqrt(sum(w * (u[0]**2 + u[1]**2) for w, u, v in L) * sum(w * (v[0]**2 + v[1]**2) for w, u, v in L))
def z(r): return math.atanh(max(-.999, min(.999, r)))
def meetings(N):  # N of (t,a,b,u,v)
    par = list(range(len(N)))
    def f(i):
        while par[i] != i: i = par[i]
        return i
    for i in range(len(N)):
        for j in range(i):
            if abs(N[i][0] - N[j][0]) <= 3 * D and {N[i][1], N[i][2]} & {N[j][1], N[j][2]}: par[f(i)] = f(j)
    return [f(i) for i in range(len(N))]
def day(t): return int(t // D)
def weigh(N, M):
    c = collections.Counter((m, day(n[0])) for n, m in zip(N, M))
    return [(1 / c[m, day(n[0])], n[3], n[4]) for n, m in zip(N, M)], c
TQ = {1: 12.7062, 2: 4.30265, 3: 3.18245, 4: 2.77645, 5: 2.57058, 6: 2.44691, 7: 2.36462, 8: 2.306, 9: 2.26216, 10: 2.22814}
def pool(ys, es):
    k = len(ys)
    def Q(t2): 
        w = [1 / (e * e + t2) for e in es]; m = sum(a * b for a, b in zip(w, ys)) / sum(w)
        return sum(a * (y - m)**2 for a, y in zip(w, ys)), m, w
    lo, hi = 0., 50.
    if Q(0)[0] > k - 1:
        for _ in range(100):
            mid = (lo + hi) / 2
            if Q(mid)[0] > k - 1: lo = mid
            else: hi = mid
    t2 = lo; q, m, w = Q(t2)
    se = math.sqrt(q / (k - 1) / sum(w)); se0 = 1 / math.sqrt(sum(w))
    h, p = TQ[k - 1] * se, TQ[k - 2] * math.sqrt(t2 + max(se, 0)**2)
    return dict(m=m, tau=math.sqrt(t2), lo=m - h, hi=m + h, plo=m - p, phi=m + p, se=se, se0=se0, Q0=Q(0)[0])
def season(sw, swap=False, radius=(0, 20), **k):
    N, all_ = [], 0
    ids = sorted(sw)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            x, y = (b, a) if swap else (a, b)
            for t, d, u, v in steps(sw[x], sw[y], **k):
                all_ += 1
                if u and v and radius[0] <= d <= radius[1]: N.append((t, x, y, u, v))
    return N, all_
def elsewhere(S, sea):
    L = []
    for (s, y), sw in S.items():
        if s != sea: continue
        one = []
        for w in sorted(sw):
            P = sw[w]; i = 0
            while i < len(P):
                j = next((j for j in range(i + 1, len(P)) if (P[j][0] - P[i][0]) / D >= .4), None)
                if j is None: break
                if (P[j][0] - P[i][0]) / D > 1.6: i += 1; continue
                u = move(P[i], P[j])
                if u: one.append((w, P[i], u))
                i = j
        for i in range(len(one)):
            for j in range(i):
                (a, p, u), (b, q, v) = one[i], one[j]
                if a != b and abs(p[0] - q[0]) >= 2 * D and math.hypot(*km(p, q)) <= 20: L.append(((y, day(p[0])), u, v))
    c = collections.Counter(x[0] for x in L)
    return (agree([(1 / c[d], u, v) for d, u, v in L]) if L else 0), len(L), len(c)
def run(S, verbose=True, **k):
    base = {s: elsewhere(S, s) for s in sorted({s for s, _ in S})}
    if verbose:
        for s, b in base.items(): print(f'same place another day {s:20s} {b[0]:+.3f}  pairs {b[1]}  days {b[2]}')
    res, tot, nn = {}, 0, 0
    for key in sorted(S):
        N, a = season(S[key], **k); tot += a; nn += len(N)
        if not N: continue
        M = meetings(N); W, c = weigh(N, M); days = len(c)
        pairs = len({x[1:3] for x in N}); line = f'{key[0]} {key[1]}: steps {len(N)} pairs {pairs} meetings {len(set(M))} days {days}'
        if days < 5:
            if verbose: print(line, 'too few')
            continue
        zc = z(base[key[0]][0]) if base[key[0]][2] >= 20 else 0
        r = agree(W); ks = [(m, day(n[0])) for n, m in zip(N, M)]; J = []
        for g in c:
            keep = [i for i in range(len(N)) if ks[i] != g]; J.append(z(agree([W[i] for i in keep])))
        mu = sum(J) / days; e = max(math.sqrt((days - 1) / days * sum((x - mu)**2 for x in J)), 1 / math.sqrt(2 * days))
        res[key] = (z(r) - zc, e, r)
        if verbose: print(f'{line}  raw {r:+.3f}  less comparison {math.tanh(z(r)-zc):+.3f}  ({math.tanh(z(r)-zc-1.96*e):+.2f} to {math.tanh(z(r)-zc+1.96*e):+.2f})')
    if verbose: print('joint steps', tot, 'near', nn)
    return res
def show(n, res, sel):
    ks = [k for k in res if sel(k)]
    p = pool([res[k][0] for k in ks], [res[k][1] for k in ks]); t = math.tanh
    print(f'{n:42s} k={len(ks)} average {t(p["m"]):+.3f} ({t(p["lo"]):+.3f} to {t(p["hi"]):+.3f}) spread {p["tau"]:.3f} new season {t(p["plo"]):+.3f} to {t(p["phi"]):+.3f}  Q {p["Q0"]:.1f}')
    return p
def verdict(R):
    gm = pool(*zip(*[R[k][:2] for k in R if k[0] == 'Gulf of Mexico'])); p = pool(*zip(*[R[k][:2] for k in R if k[0] != 'Gulf of Mexico'])); t = math.tanh
    return 'GENERAL' if p['plo'] > 0 and t(p['lo']) > .3 else 'ONLY HERE' if t(p['hi']) < t(gm['m']) / 2 else 'UNDECIDED'
if __name__ == '__main__':
    gm = lambda k: k[0] == 'Gulf of Mexico'; out = lambda k: not gm(k)
    for radial in (True, False):
        print('=== model error of the Azores positions:', 'both axes together at most 15 km (as nextsea.py)' if radial else 'each axis at most 15 km (the plan does not say which)')
        S = load(radial=radial); R = run(S)
        show('outside the Gulf of Mexico (decides)', R, out); show('Gulf of Mexico', R, gm); show('all', R, lambda k: True)
        print('verdict', verdict(R), '\n')
    print('=== the 15 km limit moved, both axes together: days and raw agreement')
    for lim in (8, 10, 12, 14, 15, 16, 18, 20, 25, 1e9):
        S = load(limit=lim); o = []
        for y in (2023, 2024):
            N, _ = season(S['Azores', y])
            if N: M = meetings(N); W, c = weigh(N, M); o.append(f'{y}: {len(c)} days {agree(W):+.2f}')
        R = run(S, False); p = pool(*zip(*[R[k][:2] for k in R if out(k)])); t = math.tanh
        print(f'  {lim:g} km  {"; ".join(o):44s} new seasons counted {sum(map(out, R))}  average {t(p["m"]):+.2f}  new season {t(p["plo"]):+.2f} to {t(p["phi"]):+.2f}  {verdict(R)}')
    print('=== Azores 2023, every near step, each axis at most 15 km')
    for lab, S in (('radial', load()), ('per axis', load(radial=False))):
        for t, a, b, u, v in season(S['Azores', 2023])[0]:
            print(f'  {lab:8s} {dt.datetime.fromtimestamp(t, dt.timezone.utc):%Y-%m-%d %H:%M} {a} {b}  {math.hypot(*u):.0f} and {math.hypot(*v):.0f} km a day  agreement {agree([(1, u, v)]):+.2f}')
    print('=== the other whale of each pair sets the clock (the plan does not say which is first)')
    S = load(); R = run(S, False, swap=True)
    print('  ' + ', '.join(f'{k[0]} {k[1]} {v[2]:+.2f}' for k, v in R.items())); show('  outside', R, out); print('  verdict', verdict(R))
