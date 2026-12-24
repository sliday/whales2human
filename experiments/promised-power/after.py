"""Looks after the score. None of this was planned. Uses score.py, prints after.txt.

after.py
"""
import math, os, random, sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score as S

# rows where another reading of our rule gives another count
FOR = {'M01': 'yes',    # passed as first scored (p .024), withdrawn after a correction
       'M20': 'yes',    # passes by the words of its plan, not by its frozen program
       'P04': 'yes'}    # stopped by its own gate, but its one pair gave p .0001
AGAINST = {'M04': 'no',     # the promised test was met, the plan as a whole failed
           'M09': 'no',     # two of its five dates had been used before, without them p .0625
           'M37': 'no', 'P11': 'no', 'P14': 'no',    # stopped by their own gates
           'P08': 'no'}     # its owner calls it a repeat on recordings known in outline


def pick(sample=None, flip={}, late=False, without=(), changed={}):
    """the tests that decide; with late=True also those found after the score"""
    out = {o['id']: o for o in S.rows('outcomes.csv')}
    t = []
    for r in S.rows('promises.csv'):
        v = flip.get(r['id'], out[r['id']]['passed'])
        if v and not r['seed'] and (late or not r['late']) and sample in (None, r['sample']) and r['id'] not in without:
            t.append((r | changed.get(r['id'], {}), v == 'yes', out[r['id']]))
    return t


print('BY OWNER, both samples: tests, promised, passed')
by = defaultdict(list)
for x in pick():
    by[x[0]['owner']].append(x)
for who, t in sorted(by.items(), key=lambda x: -len(x[1])):
    n, w, k, _ = S.few(t)
    print(f'  {who:20}{n:3} {w:5.1f} {k:3}')

print('\nBY PROMISE, both samples')
for lo, hi in (0, .5), (.5, .8), (.8, 1):
    S.say(f'  {lo} to {hi}', [x for x in pick() if lo <= S.read(x[0])[0] < hi])

print('\nOTHER READINGS OF DOUBTFUL ROWS')
for name, flip in ('as scored', {}), ('all of them towards a pass', FOR), ('all of them against', AGAINST):
    for sample in 'main', 'open', None:
        S.say(f'  {name}, {sample or "both"}', pick(sample, flip))

# from the reviews of #2563
M12 = {'M12': dict(points='0.1=.09;0.2=.28;0.3=.58;0.4=.87;0.5=.98;0.6=1')}     # the sizes in the output its plan links
M22 = {'M22': dict(points='0.8=.454', none='.0193')}    # 3.95 departures expected: only none at all could pass
print('\nROWS THAT THE REVIEWS QUESTIONED')
S.say('  main, M12 by its printed output', pick('main', changed=M12))
S.say('  main, M22 for the cases it got', pick('main', changed=M22))
S.say('  main, without M27', pick('main', without=['M27']))
S.say('  main, all three', pick('main', without=['M27'], changed=M12 | M22))
S.say('  open, without P10', pick('open', without=['P10']))
S.say('  both, without P10', pick(without=['P10']))
S.say('  both, without P10, all three', pick(without=['P10', 'M27'], changed=M12 | M22))

S.say('  open, without P08', pick('open', without=['P08']))
S.say('  both, without P08', pick(without=['P08']))

print('\nWHAT I KNEW BEFOREHAND, column known')
for name, f in ('outcome not known', lambda r: r['known'] == 'no'), ('known or hinted at', lambda r: r['known'] != 'no'):
    for sample in 'main', 'open', None:
        S.say(f'  {name}, {sample or "both"}', [x for x in pick(sample) if f(x[0])])


def group(r, places={r['id']: r for r in S.rows('places.csv')}):
    """was the test made where the size had been seen?"""
    seen, tested = (set(places[r['id']][k].split('; ')) for k in ('seen', 'tested'))
    return 'same place' if tested <= seen else 'some new places' if tested & seen else 'elsewhere'


print('\nWHERE THE SIZE WAS SEEN AND WHERE IT WAS TESTED, places.csv')
for name in 'elsewhere', 'some new places', 'same place':
    for sample in 'main', 'open', None:
        S.say(f'  {name}, {sample or "both"}', [x for x in pick(sample) if group(x[0]) == name])
for name in 'elsewhere', 'some new places', 'same place':
    S.say(f'  {name}, not known', [x for x in pick() if group(x[0]) == name and x[0]['known'] == 'no'])
PAIRS = 'M02 M27 M28 M33 M34 M35 M36 M38 P02 P03 P05 P07 P10'.split()       # tested elsewhere, about what another whale does
S.say('  elsewhere, about another whale', [x for x in pick() if x[0]['id'] in PAIRS])
S.say('  elsewhere, about the whale itself', [x for x in pick() if group(x[0]) == 'elsewhere' and x[0]['id'] not in PAIRS])
NINE = 'M14 M15 P19 P20 M36 M38 M11 M25 P10'.split()    # the transfer rows named in a review
S.say('  the nine of the review', [x for x in pick() if x[0]['id'] in NINE])
S.say('  all but these nine', [x for x in pick() if x[0]['id'] not in NINE])

print('\nWITH THE PLANS FOUND LATE')
S.say('  these alone', [x for x in pick(late=True) if x[0]['late']])
S.say('  main', pick('main', late=True))
S.say('  both', pick(late=True))
S.say('  both, M41 as its planned run', pick(flip={'M41': 'yes'}, late=True))
S.say('  both, without P10', pick(late=True, without=['P10']))
S.say('  without M22, M42 and P10', pick(late=True, without=['M22', 'M42', 'P10']))

print('\nWHAT THE PROMISE COVERS, both samples')
S.say('  the limit on p alone', [x for x in pick() if x[0]['covers'] == 'limit'])
S.say('  the whole rule', [x for x in pick() if x[0]['covers'] != 'limit'])


def redrawn(t, key, draws=10000):
    """middle 95% of the cut when whole owners, or whole plans, are drawn anew"""
    groups = defaultdict(lambda: [0, [0.] * 201])
    for r, y, _ in t:
        c, g = S.read(r)[2], groups[r[key]]
        g[0] += y
        g[1] = [a + S.line(c, i / 200) for i, a in enumerate(g[1])]
    groups, rng, cuts = list(groups.values()), random.Random(2563), []
    for _ in range(draws):
        d = rng.choices(groups, k=len(groups))
        k, lo, hi = sum(x[0] for x in d), 0, 200
        while lo < hi:
            m = (lo + hi) // 2
            lo, hi = (lo, m) if sum(x[1][m] for x in d) >= k else (m + 1, hi)
        cuts.append(lo / 200)
    cuts.sort()
    return f'{cuts[int(.025 * draws)]:.2f} to {cuts[int(.975 * draws)]:.2f}'


print('\nRANGE OF THE CUT WHEN TESTS ARE NOT TAKEN AS INDEPENDENT')
unknown = lambda sample=None: [x for x in pick(sample) if x[0]['known'] == 'no']
for name, t in (('main', pick('main')), ('open', pick('open')), ('both', pick()), ('both, without P10', pick(without=['P10'])),
                ('main, outcome not known', unknown('main')), ('both, outcome not known', unknown()),
                ('both, tested elsewhere', [x for x in pick() if group(x[0]) == 'elsewhere']),
                ('both, same place', [x for x in pick() if group(x[0]) == 'same place'])):
    print(f'  {name}: owners drawn anew {redrawn(t, "owner")}, plans drawn anew {redrawn(t, "plan")}')

print('\nWHICH FORECAST IS NEAREST ON THE OPEN PULL REQUESTS, mean squared error (Brier)')
for name, t in ('all 16', pick('open')), ('without P10', pick('open', without=['P10'])):
    rate = sum(y for _, y, _ in pick('main')) / len(pick('main'))
    guess = dict(promised=lambda r: S.read(r)[0], at_half=lambda r: S.line(S.read(r)[2], .5),
                 frozen_cut=lambda r: S.line(S.read(r)[2], S.FROZEN), same_for_all=lambda r: rate)
    print(f'  {name}:', ', '.join(f'{n.replace("_", " ")} {sum((g(r) - y) ** 2 for r, y, _ in t) / len(t):.3f}' for n, g in guess.items()))

print('\nNO PROMISE TAKEN ABOVE .9')
for sample in 'main', 'open':
    t = pick(sample)
    w = [min(S.read(r)[0], .9) for r, _, _ in t]
    k = sum(y for _, y, _ in t)
    print(f'  {sample}: {sum(w):.1f} promised, {k} passed, chance of so few if independent {S.tails(w, k)[0]:.1e}')

# sizes: part of the size seen that came back, with the error that the promise implies
D = []
for r, y, o in pick():
    b = S.came_back(r, o)
    if b is not None:
        w = S.read(r)[0]
        D.append((b, 1 / (S.z(1 - float(r['none'])) + S.z(w)), w, y, r['id']))


def like(mu, tau):
    return sum(-.5 * math.log(tau ** 2 + s * s) - .5 * (b - mu) ** 2 / (tau ** 2 + s * s) for b, s, *_ in D)


grid = {(m, t): like(m / 100, t / 100) for m in range(0, 81) for t in range(0, 81)}
(m, t), top = max(grid.items(), key=lambda x: x[1])
ms = [a for (a, b), v in grid.items() if v > top - 1.92]
ts = [b for (a, b), v in grid.items() if v > top - 1.92]
same = max(v for (a, b), v in grid.items() if b == 0)
MU, TAU = m / 100, t / 100
print(f'\nSIZES THAT CAME BACK, {len(D)} tests, as parts of the size seen')
print(f'  mean {MU:.2f} ({min(ms) / 100:.2f} to {max(ms) / 100:.2f}), true parts spread by {TAU:.2f}',
      f'({min(ts) / 100:.2f} to {max(ts) / 100:.2f}); one part for all is worse by {top - same:.1f} in log likelihood')
sharp = sorted(x for x in D if x[2] >= .95)
print(f'  the {len(sharp)} sharpest, promise .95 or more:', ' '.join(f'{b:.2f}{"*" if y else ""}' for b, _, _, y, _ in sharp), '(* passed)')
for name, v in ('passed', [b for b, _, _, y, _ in D if y]), ('no pass', [b for b, _, _, y, _ in D if not y]):
    print(f'  {name}: {len(v)}, median {S.median(v):.2f}')


def passes(p, part, limit=.025):
    """chance of a pass if the plan promises p for the size seen and the true size is a part of it"""
    d = S.N.inv_cdf(1 - limit)
    return S.N.cdf((d + S.N.inv_cdf(p)) * part - d)


print('\nWHAT A PROMISE FOR THE SIZE SEEN IS WORTH, limit .025 one-sided')
print('  promise   at half   at a third   at a quarter | half or more still there: before, after a miss, after a pass')
G = [(g / 100, math.exp(-.5 * ((g / 100 - MU) / TAU) ** 2)) for g in range(-150, 251)]
for p in .5, .8, .9, .95, .99:
    all_, miss, hit = ([(g, w * f(g)) for g, w in G] for f in (lambda g: 1, lambda g: 1 - passes(p, g), lambda g: passes(p, g)))
    big = [sum(w for g, w in x if g >= .5) / sum(w for g, w in x) for x in (all_, miss, hit)]
    print(f'  {p:6.0%} {passes(p, .5):9.0%} {passes(p, 1 / 3):11.0%} {passes(p, .25):13.0%}      |', ' '.join(f'{b:8.0%}' for b in big))
print('  more data for 80% at half the size: x4, at a third: x9')
