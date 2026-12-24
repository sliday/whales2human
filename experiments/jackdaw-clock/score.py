#!/usr/bin/env python3
"""Does the rise in a jackdaw roost's calling forecast that it leaves first?

  python3 -I score.py seen DIR     what was looked at before the plan (no link of sound to leaving)
  python3 -I score.py synth DIR    made-up sound on the real mornings: false alarms and power
  python3 -I score.py score DIR    the planned test
DIR holds the unchanged files of figshare 19076825 v2. Standard library only.
"""
import csv, hashlib, math, os, random, sys

W, LEAD, NPERM, SEED = 30, 5, 20000, 20261224
UNIT = 10.0      # dB an hour: every effect is given for a rise steeper by this much
RIDGE = 0.05     # keeps the weather fit finite when one roost has only two or three mornings
MD5 = {'allpsde.txt': 'f74aaeb56f92ad3dfeb323b64d46f749', 'deptime2.txt': '39ef91393d1a3ea087a2ca8f6afec294',
       'deptime2first.txt': '2719fbca8a91f170359e63e98d656e97'}


def table(d, f):
    p = os.path.join(d, f)
    if hashlib.md5(open(p, 'rb').read()).hexdigest() != MD5[f]:
        sys.exit('unexpected version of ' + f)
    return list(csv.DictReader(open(p), delimiter='\t'))


def load(d):
    """One entry a morning: first and largest departure (minutes from sunrise), minute means of dB."""
    first = {r['date']: r for r in table(d, 'deptime2first.txt')}
    M = {}
    for r in table(d, 'deptime2.txt'):
        k = r['date'][:6] + r['date'][-2:]
        M[k.replace('/', '.')] = dict(day=r['date'], roost=r['roost'], fd=float(first[r['date']]['fdtime']), d=float(r['dtime']),
                    cloud=float(r['cloud']), rain=float(r['rain'] == 'Yes'), pub=float(r['slope']),
                    noise=float(r['slope.noise']), sec={})
    for r in table(d, 'allpsde.txt'):
        if r['psd'] in ('', 'NA', 'NaN'):
            continue
        m = M[r['date'].split('_')[0]]
        # minutes counted back from the end of the hour, so that every window falls on whole minutes
        m['sec'].setdefault(int(math.floor(float(r['time.sun']) + 1e-6)), []).append(float(r['psd']))
    for m in M.values():
        m['min'] = {t: sum(v) / len(v) for t, v in m.pop('sec').items() if len(v) >= 30}
    return M


def rise(mn, end, w=W):
    """Least-squares slope in dB an hour over the w whole minutes before `end`; None if over a fifth is missing."""
    p = [(t, mn[t]) for t in range(int(end) - w, int(end)) if t in mn]
    if len(p) < .8 * w:
        return None
    mt = sum(a for a, _ in p) / len(p); my = sum(b for _, b in p) / len(p)
    return 60 * sum((a - mt) * (b - my) for a, b in p) / sum((a - mt) ** 2 for a, _ in p)


def risk_sets(M, w=W, lead=LEAD, key='fd', field='min'):
    """[(leaver, [stayers])]: same roost, other date, not yet left when the leaver's birds first left,
    with sound over the leaver's clock window (minutes end-w to end, end = first departure - lead)."""
    out = []; lost = 0
    for i, a in M.items():
        end = a[key] - lead
        if rise(a[field], end, w) is None:
            continue
        o = [j for j, b in M.items() if j != i and b['roost'] == a['roost'] and b[key] > a[key]]
        ok = [j for j in o if rise(M[j][field], end, w) is not None]
        lost += len(o) - len(ok)
        if ok:
            out.append((i, ok))
    return out, lost


def events(M, S, w=W, lead=LEAD, key='fd', field='min', own=False):
    """[(rises, weather)] with the leaver first; rises over the leaver's clock window, or each over its own."""
    out = []
    for i, js in S:
        ids = [i] + js
        out.append(([rise(M[k][field], (M[k][key] if own else M[i][key]) - lead, w) / UNIT for k in ids],
                    [(M[k]['cloud'] / 30, M[k]['rain']) for k in ids]))
    return out


def solve(A, b):
    n = len(b); A = [r[:] + [v] for r, v in zip(A, b)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(A[r][c])); A[c], A[p] = A[p], A[c]
        A[c] = [v / A[c][c] for v in A[c]]
        for r in range(n):
            if r != c:
                A[r] = [u - A[r][c] * v for u, v in zip(A[r], A[c])]
    return [r[n] for r in A]


def odds(X, b):
    e = [math.exp(max(-30, min(30, sum(u * v for u, v in zip(x, b))))) for x in X]
    t = sum(e)
    return [v / t for v in e]


def cox(E, k):
    """Who leaves next, given k numbers for each morning still there (conditional logit, roost by roost)."""
    b = [0.0] * k
    for _ in range(50):
        g = [-RIDGE * v for v in b]; H = [[RIDGE * (r == c) for c in range(k)] for r in range(k)]
        for X in E:
            p = odds(X, b); m = [sum(q * x[a] for q, x in zip(p, X)) for a in range(k)]
            for a in range(k):
                g[a] += X[0][a] - m[a]
                for c in range(k):
                    H[a][c] += sum(q * (x[a] - m[a]) * (x[c] - m[c]) for q, x in zip(p, X))
        d = solve(H, g); m = max(map(abs, d)); b = [u + v * min(1, 1.5 / (m + 1e-12)) for u, v in zip(b, d)]
        if m < 1e-6:
            break
    return b, H


def effect(E, weather=True):
    """Effect of a 10 dB/h steeper rise on the log odds of leaving next, with its standard error."""
    k = 3 if weather else 1
    b, H = cox([[(x,) + (tuple(q) if weather else ()) for x, q in zip(r, w)] for r, w in E], k)
    return b[0], math.sqrt(solve(H, [1.0] + [0.0] * (k - 1))[0])


def chance(E, rng, n=NPERM, weather=True):
    """One-sided p. Chance model: at each departure a morning still there leaves with the odds that its cloud
    and rain give (fitted without the sound); the sound adds nothing. Score: sum of leaver's rise less expected."""
    if weather:
        b = cox([w for _, w in E], 2)[0]; P = [odds(w, b) for _, w in E]
    else:
        P = [[1 / len(r)] * len(r) for r, _ in E]
    obs = sum(r[0] for r, _ in E); C = []
    for p in P:
        c = []; t = 0
        for v in p:
            t += v; c.append(t)
        c[-1] = 1.0; C.append(c)
    up = 0
    for _ in range(n):
        t = 0
        for (r, _w), c in zip(E, C):
            u = rng.random(); j = 0
            while c[j] < u:
                j += 1
            t += r[j]
        up += t >= obs - 1e-9
    return (1 + up) / (n + 1)


def pairs(E):
    """Plain count: share of leaver-stayer pairs in which the leaver's calling rose more."""
    return sum((r[0] > x) + .5 * (r[0] == x) for r, _ in E for x in r[1:]) / sum(len(r) - 1 for r, _ in E)


def partial(M, y, x):
    """Correlation of y and x over the mornings, less roost, cloud and rain (the authors' design)."""
    ro = sorted({m['roost'] for m in M.values()}); ms = list(M.values())
    X = [[m['cloud'] / 30, m['rain']] + [1.0 * (m['roost'] == r) for r in ro] for m in ms]
    def res(v):
        A = [[sum(r[a] * r[b] for r in X) for b in range(len(X[0]))] for a in range(len(X[0]))]
        b = solve(A, [sum(r[a] * u for r, u in zip(X, v)) for a in range(len(X[0]))])
        return [u - sum(p * q for p, q in zip(r, b)) for r, u in zip(X, v)]
    a, b = res([y(m) for m in ms]), res([x(m) for m in ms])
    return sum(u * v for u, v in zip(a, b)) / math.sqrt(sum(u * u for u in a) * sum(v * v for v in b)), a


def window_only(M, field='min'):
    """Hour slope each morning would show if its calling were just that of the OTHER mornings at the same minutes
    from sunrise: the curve is the running sum of their mean minute-to-minute changes, read up to its own departure."""
    out = {}
    for i, m in M.items():
        y = 0.0; f = {}
        for t in range(int(m['d']) - 60, int(m['d'])):
            z = [o[field][t] - o[field][t - 1] for j, o in M.items() if j != i and t in o[field] and t - 1 in o[field]]
            y += sum(z) / len(z) if z else 0.0
            f[t] = y
        out[id(m)] = rise(f, m['d'], 60)
    return out


def verdict_of(M, S, E, p, limit):
    b, se = effect(E)
    if p <= .05:
        rs = sorted({M[i]['roost'] for i, _ in S})
        if all(effect([e for e, s in zip(E, S) if M[s[0]]['roost'] != r])[0] > 0 for r in rs):
            return 'YES'
    return 'NO' if b + 1.96 * se < limit else 'UNDECIDED'


# ---------- made-up sound on the real mornings ----------
def fake(M, world, size, rng, slope, sd, ar):
    """Keeps every morning's roost, departures, weather and recorded minutes; only the sound is invented."""
    _, resid = partial(M, lambda m: m['fd'], lambda m: m['cloud'] * m['cloud'])
    s = math.sqrt(sum(r * r for r in resid) / len(resid))
    for m, r in zip(M.values(), resid):
        e = 0.0; f = {}; early = -r / s
        extra = rng.gauss(0, slope) + (size * early if world == 'calls' else 0)
        T0 = (-70 if world == 'early' else -48) + rng.gauss(0, 4) + (size * (m['cloud'] - 65) / 30 if world == 'light' else 0)
        for t in sorted(m['min']):
            e = ar * e + rng.gauss(0, sd); y = e + extra * (t - m['fd']) / 60
            if world in ('window', 'early', 'light'):        # calling follows the sky, alike each day, then levels off
                y += (30 if world == 'early' else 15) / (1 + math.exp(-(t - T0) / 6))
            if world == 'ramp':                     # calling builds up towards each morning's own departure
                y += size * math.exp((t - m['fd']) / 15)
            f[t] = y
        m['fake'] = f


def main():
    mode, d = sys.argv[1], sys.argv[2]
    M = load(d); rng = random.Random(SEED); S, lost = risk_sets(M)
    print('mornings', len(M), 'departures with a comparison', len(S), 'pairs', sum(len(j) for _, j in S), 'pairs without sound', lost)
    if mode == 'seen':
        print('by roost', {r: sum(M[i]['roost'] == r for i, _ in S) for r in sorted({m['roost'] for m in M.values()})})
        for k in 'fd', 'd':
            print('authors\' hour slope and', k, 'less roost, cloud, rain: r = %.2f' % partial(M, lambda m: m[k], lambda m: m['pub'])[0])
        med = lambda v: sorted(v)[len(v) // 2]
        sdv = lambda v: math.sqrt(sum((x - sum(v) / len(v)) ** 2 for x in v) / len(v))
        print('spread of rises inside a clock window: median SD %.1f dB/h' % (UNIT * med([sdv(r) for r, _ in events(M, S) if len(r) > 2])))
        a = []; q = []
        for m in M.values():
            z = [m['min'][t + 1] - m['min'][t] for t in sorted(m['min']) if t + 1 in m['min']]
            q.append(sdv(z)); a.append(sum(x * y for x, y in zip(z, z[1:])) / sum(x * x for x in z))
        print('minute-to-minute change: median SD %.2f dB, lag-one correlation %.2f' % (med(q), med(a)))
    elif mode == 'synth':
        slope, sd, ar, n, limit = float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), int(sys.argv[6]), float(sys.argv[7])
        print('world size | published-style r, window-only r | effect same clock, own window | yes no undecided | range holds true 0')
        for world, size in (('none', 0), ('window', 0), ('early', 0), ('light', 4), ('light', 8), ('calls', 2), ('calls', 3.3), ('calls', 6), ('ramp', 6), ('ramp', 12)):
            R = []
            for _ in range(n):
                fake(M, world, size, rng, slope, sd, ar)
                E = events(M, S, field='fake'); b, se = effect(E); p = chance(E, rng, 400)
                r = partial(M, lambda m: m['fd'], lambda m: rise(m['fake'], m['d'], 60))[0]
                R.append((r, b, effect(events(M, S, field='fake', own=True))[0], verdict_of(M, S, E, p, limit), abs(b) < 1.96 * se, partial(M, lambda m: m['fd'], lambda m, q=window_only(M, 'fake'): q[id(m)])[0]))
            md = lambda k: sorted(x[k] for x in R)[n // 2]
            sh = lambda v: 100 * sum(x[3] == v for x in R) / n
            print('%-7s %4.1f | %5.2f %5.2f | %5.2f %5.2f | %3.0f %3.0f %3.0f | %3.0f' % (world, size, md(0), md(5), md(1), md(2), sh('YES'), sh('NO'), sh('UNDECIDED'), 100 * sum(x[4] for x in R) / n), flush=True)
    elif mode == 'score':
        limit = float(sys.argv[3]); E = events(M, S); b, se = effect(E); p = chance(E, rng)
        print('PRIMARY same clock: log odds of leaving next per 10 dB/h %.2f (%.2f to %.2f) p=%.4f' % (b, b - 1.96 * se, b + 1.96 * se, p))
        for r in sorted({m['roost'] for m in M.values()}):
            print('  without %-10s %.2f' % (r, effect([e for e, s in zip(E, S) if M[s[0]]['roost'] != r])[0]))
        print('VERDICT', verdict_of(M, S, E, p, limit))
        O = events(M, S, own=True); b, se = effect(O)
        print('S1 own window, same pairs: %.2f (%.2f to %.2f) p=%.4f' % (b, b - 1.96 * se, b + 1.96 * se, chance(O, rng)))
        print('S2 rise and first departure less roost, cloud, rain: authors\' slope r=%.2f, my hour slope r=%.2f, low-pitch noise r=%.2f' % tuple(
            partial(M, lambda m: m['fd'], f)[0] for f in (lambda m: m['pub'], lambda m: rise(m['min'], m['d'], 60), lambda m: m['noise'])))
        q = window_only(M)
        print('S6 what the window alone gives (calling of the other mornings at the same minutes): r=%.2f; my hour slope less that: r=%.2f' % (
            partial(M, lambda m: m['fd'], lambda m: q[id(m)])[0], partial(M, lambda m: m['fd'], lambda m: rise(m['min'], m['d'], 60) - q[id(m)])[0]))
        b, se = effect(E, False)
        print('S3 same clock without weather: %.2f (%.2f to %.2f) p=%.4f' % (b, b - 1.96 * se, b + 1.96 * se, chance(E, rng, weather=False)))
        print('S4 leaver rose more: same clock %.3f, own window %.3f of pairs' % (pairs(E), pairs(O)))
        for w, l, key in ((20, 5, 'fd'), (20, 10, 'fd'), (30, 0, 'fd'), (30, 10, 'fd'), (40, 0, 'fd'), (30, 5, 'd'), (30, 0, 'd')):
            s, x = risk_sets(M, w, l, key); e = events(M, s, w, l, key); b, se = effect(e)
            print('S5 window %d lead %d event %-2s: departures %d pairs %d lost %d effect %.2f (%.2f to %.2f) p=%.4f own window %.2f' % (
                w, l, key, len(s), sum(len(j) for _, j in s), x, b, b - 1.96 * se, b + 1.96 * se, chance(e, rng), effect(events(M, s, w, l, key, own=True))[0]))
        print('every departure: roost, date, rise of the leaver | rises of those still there, dB/h')
        for (i, js), (r, _) in zip(S, E):
            print(' ', M[i]['roost'], i, '%.0f' % (UNIT * r[0]), '|', ' '.join('%s:%.0f' % (j, UNIT * x) for j, x in zip(js, r[1:])))
        print('mornings that start no comparison:', [i for i in M if i not in {s[0] for s in S}])


main()
