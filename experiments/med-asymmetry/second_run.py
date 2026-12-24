# usage: second_run.py INPUT.csv OUTPUT_FOLDER STEP [FROM TO]
import sys, json, os, time, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from second_lib import *
step = sys.argv[3]
CACHE = OUT + 'second-steps/'
os.makedirs(CACHE, exist_ok=True)

def save(name, res):
    D, ex, tol, tot = res
    json.dump(dict(D=[str(D.numerator), str(D.denominator)], count=ex, count_tol=tol, total=tot),
              open(CACHE + name + '.json', 'w'))
def do(name, e, w):
    if os.path.exists(CACHE + name + '.json'):
        print(name, 'already done'); return
    t = time.time(); res = list_all(e, w); save(name, res)
    print(f'{name}: {len(e)}+{len(w)} D={dec(res[0])} count={res[1]} (tolerance {res[2]}) of {res[3]} p={dec(F(res[1], res[3]))} {time.time()-t:.1f}s', flush=True)

if step == 'sanity':
    # A: east 1, 1/2; west 0, 0, 0. By hand: 10 choices, D = 3/4, only the observed one is that far out -> 1/10
    # B: east 1, 1; west 0, 0. By hand: D = 1, the mirror choice ties at -1 -> 2/6
    # C: east 1/3, 1; west 1/2, 0. T = 11/6. Sums of the six pairs 4/3, 5/6, 1/3, 3/2, 1, 1/2; D* = S - T/2 = S - 11/12:
    #    5/12, -1/12, -7/12, 7/12, 1/12, -5/12 -> |D*| >= 5/12 four times -> 4/6
    for e, w, want in [([F(1), F(1, 2)], [F(0)] * 3, (F(3, 4), 1, 10)), ([F(1)] * 2, [F(0)] * 2, (F(1), 2, 6)),
                       ([F(1, 3), F(1)], [F(1, 2), F(0)], (F(5, 12), 4, 6))]:
        r = list_all(e, w)
        ok = (r[0], r[1], r[3]) == want and r[2] == r[1]
        print('sanity', want, r, 'OK' if ok else 'WRONG')
        if not ok: stop('sanity test')
    # the same three through the big-number branch (scaling every share by 1/(10^6+3) forces it)
    c = F(1, 10**6 + 3)
    r = list_all([F(1, 3) * c, c], [F(1, 2) * c, F(0)])
    print('big-number branch', r); assert (r[1], r[3]) == (4, 6)
    sys.exit()

sha, nrows, reps = load()
nb = sum(r['loc'] == 'BAL' for r in reps.values()); nh = sum(r['loc'] == 'HEL' for r in reps.values())
if (nb, nh) != (26, 42): stop(f'repertoires {nb} BAL, {nh} HEL')
E11, E14, Wd = east_clusters(reps, True), east_clusters(reps, False), west_clusters(reps)
sz = lambda C: sorted(map(len, C), reverse=True)
if sz(E11) != [14, 6, 6, 3, 3, 3, 2, 2, 1, 1, 1]: stop(f'east {sz(E11)}')
if sz(E14) != [6, 6, 6, 3, 3, 3, 3, 3, 2, 2, 2, 1, 1, 1]: stop(f'east rule (a) {sz(E14)}')
if list(map(len, Wd)) != [3, 3, 1, 1, 1, 2, 2, 2, 2, 2, 3, 1, 2, 1]: stop(f'west {list(map(len, Wd))}')
W14 = sorted(sorted(c) for c in Wd)
y = presence(reps)
gate = {l: sum(y[g] for g in reps if reps[g]['loc'] == l) for l in ('HEL', 'BAL')}
if step == 'gate':
    print('structure matches every expected count')
    for k, c in enumerate(E11, 1): print('east', k, '+'.join(sorted({reps[g]['unit'] for g in c})), c)
    for k, c in enumerate(W14, 1): print('west', k, min(reps[g]['first'] for g in c), max(reps[g]['last'] for g in c), c)
    print('gate HEL', gate['HEL'], 'of 42 (published 15); BAL', gate['BAL'], 'of 26 (published 2)')
if abs(gate['HEL'] - 15) > 2 or abs(gate['BAL'] - 2) > 2: stop('entry gate')

drop = lambda C, bad: [c for c in ([g for g in c if g not in bad] for c in C) if c]
if step == 'primary':
    do('primary', shares(E11, y), shares(W14, y))
if step == 'c1':
    lo, hi = int(sys.argv[4]), int(sys.argv[5])
    for i in range(lo, hi + 1):
        if i <= 11: do(f'c1.drop.east.{i}', shares(E11[:i-1] + E11[i:], y), shares(W14, y))
        elif i <= 25: j = i - 11; do(f'c1.drop.west.{j}', shares(E11, y), shares(W14[:j-1] + W14[j:], y))
bad = {g for g, r in reps.items() if (r['loc'], r['dialect']) in (('HEL', 'slow'), ('BAL', 'fast'))}
if step == 'checks':
    print('dialect names among the 68:', sorted(Counter((r['loc'], r['dialect']) for r in reps.values()).items()), 'dropped in 2(a):', sorted(bad))
    do('c2a', shares(drop(E11, bad), y), shares(drop(W14, bad), y))
    y4 = presence(reps, {41}, {82})
    print('4(b) positives', {l: sum(y4[g] for g in reps if reps[g]['loc'] == l) for l in gate})
    do('c4b', shares(E11, y4), shares(W14, y4))
if step == 'c5a':
    q = {}
    for g, r in reps.items():
        fs = WEST_TYPES if r['loc'] == 'HEL' else EAST_TYPES
        m = sum(t in fs for t in r['types'])
        q[g] = 1 - F(math.comb(r['n'] - m, 25), math.comb(r['n'], 25))
    do('c5a', shares(E11, q), shares(W14, q))
if step == 'rule_a':
    do('c7.rule_a', shares(E14, y), shares(W14, y))
if step == 'collect':
    rows = [('sha256', sha), ('n_rows', nrows)]
    for g in sorted(reps): rows += [(f'rep.{g}.n', reps[g]['n']), (f'rep.{g}.y', y[g])]
    for side, C in (('east', E11), ('west', W14)):
        rows += [(f'cluster.{side}.{k}', ' '.join(map(str, c))) for k, c in enumerate(C, 1)]
    rows += [('gate.HEL.pos', gate['HEL']), ('gate.BAL.pos', gate['BAL'])]
    def put(name):
        d = json.load(open(CACHE + name + '.json'))
        if d['count'] != d['count_tol']: print('exact ties and tolerance differ in', name, d['count'], d['count_tol'])
        rows.extend([(name + '.D', dec(F(int(d['D'][0]), int(d['D'][1])))), (name + '.count', d['count']),
                     (name + '.total', d['total']), (name + '.p', dec(F(d['count'], d['total'])))])
    put('primary')
    for s, n in (('east', 11), ('west', 14)):
        for k in range(1, n + 1): put(f'c1.drop.{s}.{k}')
    put('c2a')
    kept = lambda C: drop(C, bad)
    rows += [('c2a.east_reps', sum(map(len, kept(E11)))), ('c2a.west_reps', sum(map(len, kept(W14)))),
             ('c2a.east_clusters', len(kept(E11))), ('c2a.west_clusters', len(kept(W14)))]
    put('c4b'); put('c5a'); put('c7.rule_a')
    # every repertoire alone: hypergeometric over the 68, K positives, 42 called east
    K, x0 = sum(gate.values()), gate['HEL']
    dd = lambda x: F(x, 42) - F(K - x, 26)
    p = F(sum(math.comb(K, x) * math.comb(68 - K, 42 - x) for x in range(max(0, 42 - 68 + K), min(K, 42) + 1)
              if abs(dd(x)) >= abs(dd(x0))), math.comb(68, 42))
    rows += [('c7.alone.D', dec(dd(x0))), ('c7.alone.p', dec(p))]
    with open(OUT + 'second-compare.tsv', 'w', encoding='utf-8', newline='\n') as f:
        for k, v in rows: f.write(f'{k}\t{v}\n')
    print(len(rows), 'keys;', 'alone D', dec(dd(x0)), 'p', dec(p))
    for side, C in (('east', E11), ('west', W14), ('east-rule-a', E14)):
        for k, c in enumerate(C, 1):
            print(side, k, '+'.join(sorted({reps[g]['unit'] or str(reps[g]['first']) for g in c})), f'{sum(y[g] for g in c)}/{len(c)}')
    P = {k: v for k, v in rows}
    pv, D = F(P['primary.p']), F(P['primary.D'])
    print('LABEL:', 'Not established' if pv >= F(1, 10) else 'Borderline' if pv > F(2, 100) else 'Holds' if D > 0 else 'Reversed')
