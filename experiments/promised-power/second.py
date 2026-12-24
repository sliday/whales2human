"""Second program for the score, written from the words of plan.md and sharing no code with score.py.

second.py               counts, exact chances, the cut and its range for both samples

The chances come from the characteristic function, one of them again from random draws.
The cut comes from bisection instead of a grid.
"""
import cmath, csv, math, os, random
from statistics import NormalDist

here = os.path.dirname(os.path.abspath(__file__))
G = NormalDist()


def table(name):
    with open(os.path.join(here, name), newline='') as f:
        return {r['id']: r for r in csv.DictReader(f)}


def bound(p):
    return .995 if p > .995 else .005 if p < .005 else p


def halfway(text):
    v = sorted(float(x) for x in text.split('/'))
    return (v[0] + v[-1]) / 2


class Test:
    def __init__(self, r):
        size = (lambda s: abs(math.log(float(s)))) if r['scale'] == 'ratio' else (lambda s: float(s))
        v = sorted(size(s) for s in r['seen'].split('/'))
        n = len(v)
        full = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        given = []
        for item in r['points'].split(';'):
            s, p = item.split('=')
            given.append((size(s) / full, bound(halfway(p))))
        self.alarm = bound(float(r['none']))
        close = sorted((abs(g - 1), g, p) for g, p in given if .9 - 1e-9 <= g <= 1.1 + 1e-9)
        if close:
            self.promise = close[0][2]
            given = [(g, p) for g, p in given if abs(g - 1) > .1 + 1e-9]
        elif all(g < 1 for g, _ in given):
            self.promise = max(given)[1]
        else:
            lo = max([(0., self.alarm)] + [x for x in given if x[0] < 1])
            hi = min(x for x in given if x[0] > 1)
            t = (1 - lo[0]) / (hi[0] - lo[0])
            self.promise = G.cdf((1 - t) * G.inv_cdf(lo[1]) + t * G.inv_cdf(hi[1]))
        self.curve = sorted([(0., self.alarm), (1., self.promise)] + [x for x in given if x[0] < 1])

    def chance(self, f):
        """chance of a pass if the true size is the part f of the one seen, f from 0 to 1"""
        for (a, p), (b, q) in zip(self.curve, self.curve[1:]):
            if f <= b:
                t = (f - a) / (b - a)
                return G.cdf((1 - t) * G.inv_cdf(p) + t * G.inv_cdf(q))


def law(ps):
    """distribution of the number of passes, from its characteristic function"""
    n = len(ps)
    root = [cmath.exp(2j * math.pi * m / (n + 1)) for m in range(n + 1)]
    phi = [math.prod((1 - p + p * w for p in ps), start=1 + 0j) for w in root]
    return [abs(sum(phi[m] * root[(-m * k) % (n + 1)] for m in range(n + 1)).real) / (n + 1) for k in range(n + 1)]


def bisect(f, lo=0., hi=1.):
    """f grows from below zero to above zero"""
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) < 0 else (lo, mid)
    return (lo + hi) / 2


def report(name, tests, k):
    ps = [t.promise for t in tests]
    few = sum(law(ps)[:k + 1])
    mean = lambda f: sum(t.chance(f) for t in tests)
    at = lambda f: law([t.chance(f) for t in tests])
    cut = bisect(lambda f: mean(f) - k)
    low = bisect(lambda f: sum(at(f)[k:]) - .025)           # below it k or more is too many
    high = bisect(lambda f: .025 - sum(at(f)[:k + 1]))      # above it k or fewer is too few
    print(f'{name}: {len(ps)} tests, {sum(ps):.1f} promised, {k} passed; chance of so few if independent',
          f'{few:.1e};' if few > 1e-13 else 'below 1e-13;', f'cut {cut:.3f} ({low:.3f} to {high:.3f})')
    return cut


promises, outcomes = table('promises.csv'), table('outcomes.csv')
sample = {}
for name in 'main', 'open', 'late':
    ids = [i for i, r in promises.items() if outcomes[i]['passed'] and not r['seed']
           and (r['late'] if name == 'late' else r['sample'] == name and not r['late'])]
    sample[name] = [Test(promises[i]) for i in ids], sum(outcomes[i]['passed'] == 'yes' for i in ids)
cut = report('merged plans', *sample['main'])
tests, k = sample['open']
report('open pull requests', tests, k)
d = law([t.chance(cut) for t in tests])
inside = [j for j in range(len(d)) if sum(d[:j + 1]) > .025 and sum(d[j:]) > .025]
print(f'foretold for them by the cut of the merged plans: {sum(t.chance(cut) for t in tests):.1f}, middle 95% {inside[0]} to {inside[-1]}')
rng, ps, draws = random.Random(1), [t.chance(cut) for t in tests], 200000
seen = sum(sum(rng.random() < p for p in ps) <= k for _ in range(draws)) / draws
print(f'{k} or fewer at that cut: {sum(d[:k + 1]):.3f}, in {draws} random draws {seen:.3f}')
report('both', sample['main'][0] + tests, sample['main'][1] + k)
everyone = sample.values()
report('both with the plans found late', sum((t for t, _ in everyone), []), sum(k for _, k in everyone))
