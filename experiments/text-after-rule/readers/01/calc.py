"""Packet 01: slow opening and overlap of acceleration and magnetic changes. Usage: calc.py DATA"""
import sys, csv, json, math, hashlib, itertools
from collections import Counter, defaultdict
from decimal import Decimal
import numpy as np
import scipy.io as sio

D = sys.argv[1]
PAIRS = [('2015-03-19', 'sw078a', 'sw078c', '-2466.838'), ('2015-03-31', 'sw090a', 'sw090b', '-1449.715'),
         ('2015-04-01', 'sw091a', 'sw091b', '-2000.202')]
STOP = {'sw078a': 355700, 'sw090b': 324550}
TOL = Decimal('.002000000001')
ADD, CAP = .02, .8

raw = open(f'{D}/S19A/retag.csv', 'rb').read()
HASH = {'S19A': '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
        'sw091a': 'f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e',
        'sw091b': 'b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853'}
hash_ok = {'S19A': hashlib.sha256(raw).hexdigest() == HASH['S19A']}

rows = defaultdict(list)          # valid series per tag
credit = Counter(); invalid = Counter()
for line, r in enumerate(csv.DictReader(raw.decode('utf-8').splitlines()), start=2):
    tag = r['Tag']
    if not any(tag in p for p in PAIRS):
        continue
    foc = float(r['Focal']) if r['Focal'].strip() else None
    wh = r['Whale'].strip()
    wh = float(wh) if wh else None
    if foc == 1 and wh == 1:
        credit[tag] += 1
    n = int(float(r['nClicks']))
    if not 3 <= n <= 41:
        invalid[tag] += 1; continue
    gaps = [Decimal(r[f'ICI{i}'] or '0') for i in range(1, n)]
    if not all(g > 0 for g in gaps):
        invalid[tag] += 1; continue
    t0 = Decimal(r['TsTo'])
    rows[tag].append(dict(line=line, tag=tag, n=n, gaps=gaps, start=t0, end=t0 + sum(gaps), foc=foc, wh=wh))

S = {}
for _, a, b, _ in PAIRS:
    for tag in (a, b):
        path = f'{D}/S06/sw15_{tag[2:]}prh10.mat'
        if tag in HASH:
            hash_ok[tag] = hashlib.sha256(open(path, 'rb').read()).hexdigest() == HASH[tag]
        m = sio.loadmat(path, variable_names=['A', 'M', 'p', 'fs'])
        assert float(m['fs'].ravel()[0]) == 10
        n = min(STOP.get(tag, 10**9), len(m['p']))
        S[tag] = (m['A'][:n].astype(float), m['M'][:n].astype(float), m['p'].ravel()[:n].astype(float))


def shares(tag, k, limit=None):
    """five acceleration and five magnetic shares, or None"""
    A, M, _ = S[tag]
    if limit is not None:
        A, M = A[:limit + 1], M[:limit + 1]
    if k - 50 < 0 or k >= len(A):
        return None
    a, m = A[k - 50:k + 1], M[k - 50:k + 1]
    if not (np.isfinite(a).all() and np.isfinite(m).all()):
        return None
    nm = np.linalg.norm(m, axis=1)
    if (nm == 0).any():
        return None
    x = np.linalg.norm(np.diff(a, axis=0), axis=1)
    y = np.linalg.norm(np.diff(m / nm[:, None], axis=0), axis=1)
    if x.sum() <= 0 or y.sum() <= 0:
        return None
    return x.reshape(5, 10).sum(1) / x.sum(), y.reshape(5, 10).sum(1) / y.sum()


def C(tag, k, limit=None):
    """(O(0)-mean, O(1)-mean) or None"""
    s = shares(tag, k, limit)
    if s is None:
        return None
    x, y = s
    O = [sum(min(x[i], y[(i - j) % 5]) for i in range(5)) for j in range(5)]
    return O[0] - np.mean(O), O[1] - np.mean(O)


def same(u, v):
    return u['n'] == v['n'] and all(abs(p - q) <= TOL for p, q in zip(u['gaps'], v['gaps']))


def links(clock):
    out, info = [], Counter()
    for date, t1, t2, off in PAIRS:
        off = Decimal(off)
        assert credit[t1] and credit[t2]
        edges = [(u, v) for u in rows[t1] for v in rows[t2] if same(u, v)
                 and abs(v['start'] - u['start'] - off) <= clock and abs(v['end'] - u['end'] - off) <= clock]
        d1, d2 = Counter(u['line'] for u, _ in edges), Counter(v['line'] for _, v in edges)
        info['edges'] += len(edges)
        for u, v in edges:
            if d1[u['line']] != 1 or d2[v['line']] != 1:
                info['ambiguous_edges'] += 1; continue
            info['one_to_one'] += 1
            for A, B in ((u, v), (v, u)):
                if not (A['foc'] == 1 and A['wh'] == 1):
                    continue
                if not (B['foc'] == 0 and B['wh'] is not None and B['wh'] != 1):
                    info['A_credit_but_B_not_other'] += 1; continue
                info['role_ok'] += 1
                if any(w['foc'] == 1 and same(A, w) for w in rows[B['tag']]):
                    info['double_wearer'] += 1; continue
                info['linked_all_counts'] += 1
                if A['n'] != 5:
                    info['not_five'] += 1; continue
                info['linked_five'] += 1
                info[f"linked_five {A['tag']}>{B['tag']}"] += 1
                out.append(dict(date=date, A=A, B=B, slow=A['gaps'][1] > A['gaps'][0]))
    return out, info


def run_of(tag, t):
    p = S[tag][2]
    ok = lambda k: np.isfinite(p[k]) and p[k] >= 20
    if not ok(t):
        return None
    k = t
    while k > 0 and ok(k - 1):
        k -= 1
    if t - k + 1 < 100 or k == 0 or not np.isfinite(p[k - 1]):
        return None
    return (tag, k)


def cases(clock=Decimal('.5'), shift=0):
    linked, info = links(clock)
    info['floor_differs_in_binary'] = 0
    for c in linked:
        A, B = c['A'], c['B']
        c['s'] = math.floor(10 * A['end']) + shift
        c['t'] = math.floor(10 * (B['end'] + 1)) + shift
        c['pre'] = math.ceil(10 * B['start']) - 1 + shift
        fa = float(A['start']) + sum(map(float, A['gaps'])); fb = float(B['start']) + sum(map(float, B['gaps'])) + 1
        info['floor_differs_in_binary'] += (math.floor(10 * fa) + shift != c['s']) + (math.floor(10 * fb) + shift != c['t'])
    linked.sort(key=lambda c: (c['date'], c['B']['tag'], c['t'], c['B']['line']))
    last, kept = {}, []
    for c in linked:
        A, B, s, t = c['A']['tag'], c['B']['tag'], c['s'], c['t']
        w = [C(A, s - 50), C(A, s), C(B, t - 50), C(B, t)]
        if any(x is None for x in w):
            info['excluded_window'] += 1; continue
        if B in last and t - last[B] < 50:
            info['excluded_spacing'] += 1; continue
        last[B] = t
        c['a0'], c['a'], c['b0'], c['b'] = w
        kept.append(c)
    info['kept'] = len(kept)
    by = defaultdict(list)
    for c in kept:
        by[c['B']['tag']].append(c)
    for g in by.values():
        for i, c in enumerate(g):
            c['rot'] = g[i - 1]['slow']
    for c in kept:
        B, t = c['B']['tag'], c['t']
        c['y'], c['prec'], c['run'] = C(B, t + 50), C(B, c['pre']), run_of(B, t)
        # hiding the future must not change the forecast inputs
        assert C(c['A']['tag'], c['s'], c['s']) == c['a'] and C(B, t, t) == c['b']
    scored = [c for c in kept if c['y'] is not None]
    info['missing_outcome'] = len(kept) - len(scored)
    info['scored'] = len(scored)
    return scored, info


def errors(c, ch=0):
    a, b, y = c['a'][ch], c['b'][ch], c['y'][ch]
    a0, b0 = c['a0'][ch], c['b0'][ch]
    m, m0 = (a + 3 * b) / 4, (a0 + 3 * b0) / 4
    up = lambda v, f: min(v + ADD, CAP) if f else v
    return dict(base=abs(y - m), cue=abs(y - up(m, c['slow'])), b=abs(y - b), always=abs(y - up(m, True)),
                rot=abs(y - up(m, c['rot'])), e_base=abs(b - m0), e_cue=abs(b - up(m0, c['slow'])))


def dmean(cs, f):
    d = defaultdict(list)
    for c in cs:
        d[c['date']].append(f(c))
    return float(np.mean([np.mean(v) for v in d.values()])) if d else float('nan')


def score(cs, ch=0):
    r = {k: dmean(cs, lambda c: errors(c, ch)[k]) for k in ('base', 'cue', 'b', 'always', 'rot', 'e_base', 'e_cue')}
    r['gain'] = dmean(cs, lambda c: errors(c, ch)['base'] - errors(c, ch)['cue'])
    r['earlier_gain'] = dmean(cs, lambda c: errors(c, ch)['e_base'] - errors(c, ch)['e_cue'])
    return r


def gain(cs, ch=0):
    return score(cs, ch)['gain']


main, info = cases()
sc, sc1 = score(main), score(main, 1)
dates = sorted({c['date'] for c in main})
table = {d: dict(slow=sum(c['slow'] for c in main if c['date'] == d), regular=sum(not c['slow'] for c in main if c['date'] == d),
                 gain=gain([c for c in main if c['date'] == d]), cue_error=score([c for c in main if c['date'] == d])['cue'],
                 baseline_error=score([c for c in main if c['date'] == d])['base']) for d in dates}
wtl = Counter()
for c in main:
    g = errors(c)['base'] - errors(c)['cue']
    wtl['win' if g > 0 else 'loss' if g < 0 else 'tie'] += 1
runs = Counter((c['date'],) + c['run'] for c in main if c['run'])
slow_runs = {c['run'] for c in main if c['run'] and c['slow']}
assigned = [c for c in main if c['run']]
omit = {f'without {d}': gain([c for c in main if c['date'] != d]) for d in dates}
big = min(runs, key=lambda r: (-runs[r], r)) if runs else None
if big:
    omit['without largest run'] = gain([c for c in main if not c['run'] or (c['date'],) + c['run'] != big])
key = lambda c: (c['A']['line'], c['B']['line'])
stress, base_keys = {}, {key(c): c for c in main}
for name, kw in (('minus5', dict(shift=-5)), ('plus5', dict(shift=5)), ('tight', dict(clock=Decimal('.1')))):
    cs, inf = cases(**kw)
    ks = {key(c): c for c in cs}
    g = lambda c: np.sign(round(errors(c)['base'] - errors(c)['cue'], 12))
    stress[name] = dict(scored=len(cs), missing=inf['missing_outcome'], gain=gain(cs), added=len(set(ks) - set(base_keys)),
                        dropped=len(set(base_keys) - set(ks)),
                        gain_sign_flips=int(sum(g(ks[k]) != g(base_keys[k]) for k in ks if k in base_keys)))
dg = [table[d]['gain'] for d in dates]
flips = [sum(s * g for s, g in zip(sg, dg)) for sg in itertools.product((1, -1), repeat=len(dg))]
tail = float(np.mean([f >= sum(dg) - 1e-15 for f in flips]))

support = dict(scored_20=len(main) >= 20, class5_two_dates=sum(v['slow'] >= 5 and v['regular'] >= 5 for v in table.values()) >= 2,
               slow_runs_2=len(slow_runs) >= 2)
cand = dict(gain_002=sc['gain'] >= .002, below_b=sc['cue'] < sc['b'], below_rotation=sc['cue'] < sc['rot'],
            above_earlier=sc['gain'] > sc['earlier_gain'], above_O1=sc['gain'] > sc1['gain'],
            omissions=all(g > 0 for g in omit.values()), assigned=gain(assigned) > 0 if assigned else False,
            stress=all(v['gain'] > 0 for v in stress.values()))
if not all(support.values()):
    verdict = 'insufficient'
elif sc['gain'] <= 0 or not sc['cue'] < sc['always']:
    verdict = 'retire'
elif all(cand.values()):
    verdict = 'candidate'
else:
    verdict = 'inconclusive'

print('hash checks', hash_ok, 'invalid series', dict(invalid), 'valid', {k: len(v) for k, v in rows.items()})
print('counts', dict(info))
print('classes', Counter('slow' if c['slow'] else 'regular' for c in main))
print('directions', Counter(c['A']['tag'] + '>' + c['B']['tag'] for c in main))
print('dates', json.dumps(table, indent=1))
print('wins/ties/losses', dict(wtl))
print('scores', sc); print('O(1) control', sc1)
print('assigned', len(assigned), 'gain', gain(assigned) if assigned else None, 'runs', dict(runs), 'slow runs', len(slow_runs), 'largest', big)
print('omissions', omit); print('stress', json.dumps(stress)); print('sign-flip tail', tail)
pre = [c['prec'][0] for c in main if c['prec']]
print('pre-call C: n', len(pre), 'date mean', dmean([c for c in main if c['prec']], lambda c: c['prec'][0]))
print('support', support); print('candidate', cand); print('VERDICT', verdict)
print('lineA lineB date dir class s t a b y m cue gain run')
for c in main:
    e = errors(c); m = (c['a'][0] + 3 * c['b'][0]) / 4
    print(c['A']['line'], c['B']['line'], c['date'], c['A']['tag'][2:] + '>' + c['B']['tag'][2:], 'slow' if c['slow'] else 'reg', c['s'], c['t'],
          *('%.6f' % v for v in (c['a'][0], c['b'][0], c['y'][0], m, m + ADD * c['slow'], e['base'] - e['cue'])), c['run'])
