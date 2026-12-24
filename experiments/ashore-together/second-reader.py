"""Second reader's count, written from the text of plan.md alone. Standard library only; shares no code with strand.py.

usage: python3 -I second-reader.py DIR     (DIR holds {uk,fr,nl,be,nmnh}-species.csv)
Prints the planned counts first, then checks that the plan does not contain (marked "after the score").
"""
import csv, math, random, sys
from bisect import bisect_right
from collections import Counter, defaultdict
from datetime import date, timedelta

KIND = {'physeter': 'sperm', 'minke': 'baleen', 'fin': 'baleen', 'sei': 'baleen', 'humpback': 'baleen',
        'ziphius': 'beaked', 'mbidens': 'beaked', 'mmirus': 'beaked', 'meur': 'beaked', 'mdens': 'beaked', 'hyper': 'beaked', 'pilot': 'pilot'}
KINDS = ('sperm', 'baleen', 'beaked', 'pilot')


def dist(a, b):
    p, q = math.radians(a['la']), math.radians(b['la']); dl = math.radians(a['lo'] - b['lo'])
    c = math.sin(p) * math.sin(q) + math.cos(p) * math.cos(q) * math.cos(dl)
    return 6371.0 * math.acos(max(-1.0, min(1.0, c)))


def winter(d): return d.year if d.month >= 7 else d.year - 1


def read(folder):
    rows, bad = [], Counter()
    for src in ('uk', 'fr', 'nl', 'be', 'nmnh'):
        with open(f'{folder}/{src}-species.csv', newline='') as fh:
            for r in csv.DictReader(fh):
                k = KIND.get(r['q'])
                if k is None: continue
                if src == 'nmnh' and r['countryCode'] != 'US': continue
                raw = r['eventDate'].split('T')[0]
                try: d = date.fromisoformat(raw) if len(raw) == 10 and '/' not in r['eventDate'] else None
                except ValueError: d = None
                if d is None: bad[k, 'no full date'] += 1; continue
                if r['decimalLatitude'] == '' or r['decimalLongitude'] == '': bad[k, 'no position'] += 1; continue
                la, lo = float(r['decimalLatitude']), float(r['decimalLongitude'])
                if src == 'nmnh': reg, first = 'US', 1973
                elif src == 'fr' and 41 <= la <= 44.2 and 2.5 <= lo <= 10: reg, first = 'MED', 1970
                elif 42 <= la <= 62 and -12 <= lo <= 10: reg, first = 'EU', 1970
                else: bad[k, 'outside the box'] += 1; continue
                if not first <= d.year <= 2020: bad[k, 'outside the years'] += 1; continue
                rows.append(dict(kind=k, sp=r['q'], reg=reg, src=src, d=d, o=d.toordinal(), la=la, lo=lo, raw=r))
    return rows, bad


def strandings(rows):
    out = []
    byk = defaultdict(list)
    for r in rows: byk[r['reg'], r['sp']].append(r)
    for key, L in byk.items():
        L.sort(key=lambda r: (r['o'], r['la'], r['lo'])); left = set(range(len(L)))
        while left:                                    # flood fill
            s = min(left); left.remove(s); todo, got = [s], [s]
            while todo:
                a = todo.pop()
                hit = [b for b in left if abs(L[a]['o'] - L[b]['o']) <= 7 and dist(L[a], L[b]) <= 30]
                for b in hit: left.remove(b); todo.append(b); got.append(b)
            f = dict(L[min(got)]); f['records'] = [L[g] for g in sorted(got)]; out.append(f)
    return out


def pairs(S, lo=50, hi=300):
    """index pairs of one species, lo..hi km apart"""
    P = []
    for i in range(len(S)):
        for j in range(i + 1, len(S)):
            if S[i]['sp'] == S[j]['sp'] and abs(S[i]['la'] - S[j]['la']) * 111.1 <= hi and lo <= dist(S[i], S[j]) <= hi: P.append((i, j))
    return P


def tally(S, P, near=(0, 10), ref=(11, 60)):
    """near, reference, season factor c"""
    a = b = ca = cb = 0; yr = [round(365.25 * y) for y in range(1, 9)]
    for i, j in P:
        g = abs(S[i]['o'] - S[j]['o']); a += near[0] <= g <= near[1]; b += ref[0] <= g <= ref[1]
        for y in yr:
            z = abs(g - y); ca += near[0] <= z <= near[1]; cb += ref[0] <= z <= ref[1]
    c = (ca + .5) / (cb + .5)
    return a, b, c, (a + .5) / (b + .5) / c, (a - c * b) / max(len(S), 1)


# chance of |g + u - v| <= 10 with u, v drawn evenly from -30..30
TRI = {k: (61 - abs(k)) / 61 ** 2 for k in range(-60, 61)}
def moved(g): return sum(TRI.get(x - g, 0) for x in range(-10, 11))


def shuffle_test(S, P, n, rng):
    """every date moved by its own -30..30 days: exact mean, p from n draws"""
    Q = [(i, j, S[i]['o'] - S[j]['o']) for i, j in P if abs(S[i]['o'] - S[j]['o']) <= 70]
    a = sum(abs(g) <= 10 for *_, g in Q); mean = sum(moved(abs(g)) for *_, g in Q); hit = 0
    who = sorted({i for i, _, _ in Q} | {j for _, j, _ in Q})
    for _ in range(n):
        u = {k: rng.randint(-30, 30) for k in who}
        hit += sum(abs(g + u[i] - u[j]) <= 10 for i, j, g in Q) >= a
    return a, mean, (hit + 1) / (n + 1)


def pct(v, q):
    v = sorted(v); x = (len(v) - 1) * q; k = int(x); return v[k] + (x - k) * (v[min(k + 1, len(v) - 1)] - v[k])


def winters_again(S, PS, B, PB, n, rng):
    def tab(S, P):
        t = defaultdict(lambda: [0, 0, 0])
        for s in S: t[winter(s['d'])][2] += 1
        for i, j in P:
            g = abs(S[i]['o'] - S[j]['o'])
            if g <= 60: t[winter(S[i]['d'])][g > 10] += 1
        return t
    ts, tb = tab(S, PS), tab(B, PB); W = sorted(set(ts) | set(tb)); cs, cb = tally(S, PS)[2], tally(B, PB)[2]
    out = defaultdict(list)
    for _ in range(n):
        w = rng.choices(W, k=len(W)); v = []
        for t, c in ((ts, cs), (tb, cb)):
            a, b, m = (sum(t[x][q] if x in t else 0 for x in w) for q in range(3))
            v.append(((a + .5) / (b + .5) / c, (a - c * b) / max(m, 1)))
        out['R sperm'].append(v[0][0]); out['R ratio'].append(v[0][0] / v[1][0])
        out['extra sperm'].append(v[0][1]); out['extra baleen'].append(v[1][1]); out['extra difference'].append(v[0][1] - v[1][1])
    return {k: (pct(v, .05), pct(v, .95)) for k, v in out.items()}


def groups(S, P, days=10):
    """near pairs joined into series; further strandings = members minus one"""
    p = list(range(len(S)))
    def f(i):
        while p[i] != i: i = p[i]
        return i
    for i, j in P:
        if abs(S[i]['o'] - S[j]['o']) <= days: p[f(i)] = f(j)
    c = Counter(f(i) for i in range(len(S))); return sorted((v for v in c.values() if v > 1), reverse=True)


def main(folder):
    rng = random.Random(20261224); rows, bad = read(folder); ALL = strandings(rows)
    print('== planned counts, 1994/95 and 2015/16 left out')
    T, P = {}, {}
    for k in KINDS:
        T[k] = [s for s in ALL if s['kind'] == k and winter(s['d']) not in (1994, 2015)]; P[k] = pairs(T[k])
        a, b, c, R, e = tally(T[k], P[k]); _, m, p = shuffle_test(T[k], P[k], 5000 if k == 'sperm' else 1000, rng)
        print(f'{k:7s} strandings {len(T[k]):5d} pairs of beaches {len(P[k]):6d} near {a:4d} chance {m:6.1f} p {p:.4f} reference {b:5d} c {c:.3f} R {R:.2f} extra {e:+.3f}')
    for k, (l, h) in winters_again(T['sperm'], P['sperm'], T['baleen'], P['baleen'], 5000, rng).items(): print(f'  90% interval {k:17s} {l:+.3f} to {h:+.3f}')
    S, PS = T['sperm'], P['sperm']
    for nm, ok in (('north-west Europe', lambda s: s['reg'] == 'EU'), ('Mediterranean and USA', lambda s: s['reg'] != 'EU')):
        X = [s for s in S if ok(s)]; a, b, c, R, e = tally(X, pairs(X)); print(f'  {nm}: strandings {len(X)} near {a} reference {b} R {R:.2f}')
    X = [s for s in ALL if s['kind'] == 'sperm']; PX = pairs(X); a, b, c, R, e = tally(X, PX); _, m, p = shuffle_test(X, PX, 5000, rng)
    print(f'  both known winters put back: strandings {len(X)} near {a} chance {m:.1f} p {p:.4f} extra {e:+.3f}')
    for w in (1994, 2015): print(f'  sperm whale strandings of winter {w}/{w+1}:', sum(winter(s["d"]) == w for s in X), 'near pairs', sum(winter(X[i]['d']) == w and abs(X[i]['o'] - X[j]['o']) <= 10 for i, j in PX))

    print('\n== after the score: the near pairs of sperm whales one by one (review point 4 of @DenisSergeevitch)')
    show = lambda s: f"{s['src']} {s['d']} {s['la']:.1f},{s['lo']:.1f} sex={s['raw']['sex'] or '-'} n={s['raw']['individualCount'] or '-'} records={len(s['records'])}"
    for i, j in sorted(PS, key=lambda q: S[q[0]]['o']):
        g = abs(S[i]['o'] - S[j]['o'])
        if g <= 10: print(f'  {g:2d} d {dist(S[i], S[j]):4.0f} km | {show(S[i])} | {show(S[j])}')
    near = {x for i, j in PS if abs(S[i]['o'] - S[j]['o']) <= 10 for x in (i, j)}
    print('  strandings in a near pair:', len(near))

    print('\n== after the score: series instead of pairs (review point 1)')
    for k in KINDS:
        g = groups(T[k], P[k]); print(f'  {k:7s} near pairs {sum(abs(T[k][i]["o"]-T[k][j]["o"])<=10 for i,j in P[k]):4d}, series {len(g)}, sizes {dict(Counter(g))}, further strandings (size minus one) {sum(g) - len(g)}')

    print('\n== after the score: dates that look like placeholders')
    for k in KINDS: n = len(T[k]); c = Counter(s['d'].day for s in T[k]); print(f'  {k:7s} on the 1st {c[1]} and the 15th {c[15]} of {n}; {n/30.44:.1f} expected on each; 1 January {sum(s["d"].month==1 and s["d"].day==1 for s in T[k])}')

    print('\n== after the score: other limits for distance and days, sperm and baleen (near, chance, p)')
    for lo, hi in ((50, 300), (30, 300), (50, 200), (50, 500), (100, 300)):
        for k in ('sperm', 'baleen'):
            q = pairs(T[k], lo, hi); a, m, p = shuffle_test(T[k], q, 1000, rng); print(f'  {lo}-{hi} km {k:7s} {a:4d} {m:6.1f} {p:.3f}')

    print('\n== after the score: ratio to the season level by lag (near = window, reference 61-120 days)')
    for w in ((0, 5), (0, 10), (11, 20), (21, 30), (0, 30), (31, 60)):
        print('  %2d-%2d days' % w, *(('%s near %d R %.2f' % (k, *(lambda t: (t[0], t[3]))(tally(T[k], P[k], w, (61, 120))))) for k in ('sperm', 'baleen')))


if __name__ == '__main__': main(sys.argv[1])
