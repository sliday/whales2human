"""Reviewer's further attacks on T-2551. These use the author's own nextsea.py on purpose, to change one choice at a time.
python3 -I review_attack.py INPUTS"""
import collections, csv, math, os, random, statistics, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nextsea as N
F = sys.argv[1]; data = N.load(F); rows, _, _ = N.steps(data); N.meetings(rows)
base, _ = N.comparison(data); col = N.collect(rows, base); new = lambda c: [y for y in c if y[0] != 'M']
def Q(c, ys):
    w = [1 / c[y][2]**2 for y in ys]; m = sum(a * c[y][1] for a, y in zip(w, ys)) / sum(w)
    return sum(a * (c[y][1] - m)**2 for a, y in zip(w, ys)), len(ys) - 1
print('1. Same program, only the pair order turned round (the second whale of each pair sets the clock)')
names = {y: {a: '%04d' % (9999 - i) for i, a in enumerate(sorted(W))} for y, W in data.items()}
turned = {y: {names[y][a]: A for a, A in W.items()} for y, W in data.items()}
c = N.full(turned); print('   Azores 2023:', 'counted, %+.2f, %d days' % (c['A2023'][0], c['A2023'][3]) if 'A2023' in c else 'not counted'); N.summary('  ', c)
print('2. Same program, only the 15 km limit read as "each axis"')
h = math.hypot
class M:                       # math with hypot replaced while the Azores file is read
    def __getattr__(s, k): return getattr(math, k)
    def hypot(s, a, b): return max(a, b)
N.math = M(); d2 = N.load(F); N.math = math
c = N.full(d2); print('   Azores 2023:', 'counted, %+.2f, %d days' % (c['A2023'][0], c['A2023'][3]) if 'A2023' in c else 'not counted'); N.summary('  ', c)
print('3. Scatter between the six new seasons against its expectation')
print('   as published %.1f against %d' % Q(col, new(col)))
c3 = {}
for y in new(col):
    r, zz, se, k = N.estimate([dict(x, unit=(*x['unit'][:2], x['unit'][2] // 3)) for x in rows if x['y'] == y]); c3[y] = (r, zz - base[y[0]][0], se, k)
print('   three-day blocks %.1f against %d' % Q(c3, new(c3)))
rng = random.Random(7); err = [(x['e'], x['dt']) for x in rows if x['y'] == 'A2024']; qs = []
for _ in range(200):
    R = []
    for x in rows:
        if x['y'][0] in 'BC':
            e, dt = rng.choice(err); x = dict(x, u=N.cap(x['u'] + (N.g(rng, e[1]) - N.g(rng, e[0])) / dt), v=N.cap(x['v'] + (N.g(rng, e[3]) - N.g(rng, e[2])) / dt))
        if x['y'][0] != 'M': R.append(x)
    cc = N.collect(R, base); qs.append(Q(cc, new(cc))[0])
qs.sort(); print('   the other five seasons given position errors as large as the Azores: %.1f (%.1f to %.1f) against 5; above the 5%% limit 11.07 in %.0f%% of 200 tries' % (qs[100], qs[5], qs[194], sum(q > 11.07 for q in qs) / 2))
print('4. Without the first two days of a tag, which new seasons are left?')
late = {y: {a: [p for p in A if p[0] >= A[0][0] + 2] for a, A in W.items()} for y, W in data.items()}
late = {y: {a: A for a, A in W.items() if len(A) > 1} for y, W in late.items()}
cl = N.full(late); r2, _, _ = N.steps(late); N.meetings(r2)
for y in new(col): print('   %s %s' % (N.SEA[y[0]] + ' ' + y[1:], '%+.2f, %d days, surely above 0: %s' % (cl[y][0], cl[y][3], cl[y][1] > 1.96 * cl[y][2]) if y in cl else 'NOT COUNTED, %d days' % len({x['unit'] for x in r2 if x['y'] == y})))
print('5. Median speed of single whales, km a day')
sp = collections.defaultdict(list)
for y, a, p, v in N.singles(data): sp[y].append(abs(v))
print('   ' + ', '.join('%s %.0f' % (y, statistics.median(v)) for y, v in sorted(sp.items()) if y in new(col)))
print('6. Age and sex classes of the sperm whales in TAGS.csv')
print('  ', dict(collections.Counter((r['Sex'], r['Age']) for r in csv.DictReader(open(os.path.join(F, 'joyce-bahamas-4989990/TAGS.csv'), encoding='latin-1')) if r['Species'] == 'Sperm whale')))
