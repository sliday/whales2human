"""How often do planned tests pass, against what their plans promised?

score.py table          the promise read from every row of promises.csv
score.py power          what this comparison can see; uses the promises only
score.py check REPO     every quote stands in its plan, on its page and in the printed output
                        at the commits of heads.txt
score.py order REPO     which promises stood in the plan before its outcome was there
score.py main [FILE]    merged plans: passes, the cut, the size that came back
score.py open [FILE]    open pull requests, with the frozen cut of the merged plans

FILE is outcomes.csv if not named.

Only the standard library. The rules are written out in plan.md.
"""
import csv, math, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from statistics import NormalDist, median

HERE = os.path.dirname(os.path.abspath(__file__))
N = NormalDist()
clip = lambda p: min(max(p, .005), .995)
z = lambda p: N.inv_cdf(clip(p))


def rows(name):
    with open(os.path.join(HERE, name), newline='') as f:
        return list(csv.DictReader(f))


def middle(text):
    """'a/b' is the middle of the lowest and the highest"""
    v = [float(x) for x in text.split('/')]
    return (min(v) + max(v)) / 2


def read(r):
    """promise at the size seen, how it was read, and the power curve in parts of that size"""
    log = r['scale'] == 'ratio'
    size = (lambda s: abs(math.log(float(s)))) if log else float
    seen = median(size(s) for s in r['seen'].split('/'))
    pts = sorted((size(s) / seen, clip(middle(p))) for s, p in (x.split('=') for x in r['points'].split(';')))
    near = [p for p in pts if abs(p[0] - 1) <= .1 + 1e-9]
    none = [(0, clip(float(r['none'])))] if r['scale'] else []
    if near:
        best = min(near, key=lambda p: abs(p[0] - 1))
        w, how = best[1], 'stated'
        pts = [p for p in pts if p not in near]
    elif pts[-1][0] < 1:
        w, how = pts[-1][1], 'at least'
    else:
        w, how = line(none + pts, 1), 'read'
    return w, how, sorted(none + pts + [(1, w)])


def line(pts, g):
    """straight on the probit scale between neighbouring points, level beyond the last"""
    if g >= pts[-1][0]:
        return pts[-1][1]
    for (a, p), (b, q) in zip(pts, pts[1:]):
        if a <= g <= b:
            return N.cdf(z(p) + (z(q) - z(p)) * (g - a) / (b - a)) if b > a else q


def dist(ps):
    """chance of 0, 1, 2 ... passes when test i passes with chance ps[i]"""
    d = [1.]
    for p in ps:
        d = [(d[k] if k < len(d) else 0) * (1 - p) + (d[k - 1] * p if k else 0) for k in range(len(d) + 1)]
    return d


def tails(ps, k):
    d = dist(ps)
    return sum(d[:k + 1]), sum(d[k:])


def invert(chance, k):
    """value of x in 0..1 whose expected passes equal k, and all x that k does not reject at 2.5% a side"""
    grid = [i / 500 for i in range(501)]
    exp = [sum(chance(x)) for x in grid]
    best = min(range(501), key=lambda i: abs(exp[i] - k))
    ok = [x for x in grid if min(tails(chance(x), k)) > .025]
    return grid[best], (ok[0], ok[-1]) if ok else (None, None)


def cut(rs):
    c = [read(r)[2] for r in rs]
    return lambda f: [line(p, f) for p in c]


def mix(rs):
    c = [(read(r)[0], clip(float(r['none']))) for r in rs]
    return lambda s: [s * w + (1 - s) * a for w, a in c]


def middle95(ps):
    d, lo, hi = dist(ps), 0, len(ps)
    while sum(d[:lo + 1]) <= .025:
        lo += 1
    while sum(d[hi:]) <= .025:
        hi -= 1
    return lo, hi


def decides(r):
    """not one of the tests that raised the question, and not found after the score"""
    return not r['seed'] and not r['late']


def late(t):
    return [x for x in t if x[0]['late']]


def table():
    for r in rows('promises.csv'):
        w, how, c = read(r)
        print(f"{r['id']} #{r['pr']:<5}{w:.2f} {how:9}", ' '.join(f'{g:.2f}:{p:.2f}' for g, p in c), '|', r['test'])


def power():
    for name in 'main', 'open':
        rs = [r for r in rows('promises.csv') if r['sample'] == name and decides(r) and r['id'] not in UNSCORED]
        w = [read(r)[0] for r in rs]
        rc = [r for r in rs if r['scale']]
        crit = max((k for k in range(len(w)) if tails(w, k)[0] <= .05), default=None)
        print(f'{name}: {len(rs)} tests of {len({r["plan"] for r in rs})} plans and {len({r["owner"] for r in rs})}',
              f'owners, {sum(w):.1f} passes promised; "too high" at {crit} or fewer')
        for f in 1, .8, .7, .6, .5, .4, .3:
            p = cut(rc)(f) + [read(r)[0] for r in rs if not r['scale']]
            print(f'  size cut to {f:.1f}: {sum(p):4.1f} expected, middle 95% {middle95(p)}, "too high" in',
                  f'{tails(p, crit)[0]:.0%}' + (f', half shut out in {shut(rc, f):.0%}' if name == 'main' else ''))


def shut(rs, f):
    """chance that the interval for the cut leaves out one half, when the true cut is f"""
    half = cut(rs)(.5)
    return sum(p for k, p in enumerate(dist(cut(rs)(f))) if min(tails(half, k)) <= .025)


def flat(t):
    return re.sub(r'\s+', ' ', t)


def git(repo, *a):
    return subprocess.run(['git', '-C', repo, *a], capture_output=True, text=True, errors='replace').stdout


def heads():
    with open(os.path.join(HERE, 'heads.txt')) as f:
        return dict(x.split() for x in f if x.strip())


def check(repo):
    """every promise stands in its plan, every outcome on its page and in the printed output"""
    h, bad, todo = heads(), 0, []
    for r in rows('promises.csv'):
        todo.append((r['id'], h['main' if r['sample'] == 'main' else r['pr']], f"experiments/{r['plan']}", r['quote']))
    commit = {i: c for i, c, _, _ in todo}
    out = rows('outcomes.csv') if os.path.exists(os.path.join(HERE, 'outcomes.csv')) else []
    for o in out:
        if o['passed']:
            todo += [(o['id'], commit[o['id']], o['where'], o['quote']), (o['id'], commit[o['id']], o['second'], o['printed'])]
    with ThreadPoolExecutor(8) as ex:
        text = list(ex.map(lambda x: flat(git(repo, 'show', f'{x[1]}:{x[2]}')), todo))
    for (i, _, path, quote), t in zip(todo, text):
        if not quote or flat(quote) not in t:
            bad += 1
            print('not found:', i, path)
    print(f'{len(todo) - bad} quotes found, {bad} not')


UNSCORED = {'M30', 'M40', 'P11', 'P21'}     # known when the plan was written; used by "power" only


def scored(sample, name='outcomes.csv'):
    """promises with their outcomes: [(promise, passed, outcome)]"""
    out = {o['id']: o for o in rows(name)}
    both = [(r, out[r['id']]) for r in rows('promises.csv') if r['sample'] == sample and r['id'] in out]
    return [(r, o['passed'] == 'yes', o) for r, o in both if o['passed'] in ('yes', 'no')]


def few(t):
    """tests, passes promised, passes, chance of so few if every promise were right"""
    w, k = [read(r)[0] for r, _, _ in t], sum(y for _, y, _ in t)
    return len(t), sum(w), k, tails(w, k)[0]


def fit(t):
    t = [x for x in t if x[0]['scale']]
    return invert(cut([r for r, _, _ in t]), sum(y for _, y, _ in t))


def say(name, t):
    if not t:
        return print(f'{name:34} none')
    n, s, k, p = few(t)
    f, (lo, hi) = fit(t)
    print(f'{name:34}{n:3} tests, {s:4.1f} promised, {k:2} passed, chance of so few if independent {p:.3g};',
          f'cut {f:.2f} ({lo:.2f} to {hi:.2f})' if lo is not None else 'no cut fits')


def loglik(ps, ys):
    return sum(math.log(p if y else 1 - p) for p, y in zip(ps, ys))


def came_back(r, o):
    """the new size as a part of the size seen"""
    if not o['back'] or not r['scale']:
        return None
    log = r['scale'] == 'ratio'
    sign = -1 if log and float(r['seen'].split('/')[0]) < 1 else 1
    size = (lambda s: sign * math.log(float(s))) if log else float
    return size(o['back']) / median(size(s) for s in r['seen'].split('/'))


def median_range(v):
    """order statistics that hold the median with at least 95%"""
    v, n = sorted(v), len(v)
    d = dist([.5] * n)
    j = max((j for j in range(n // 2) if 2 * sum(d[:j + 1]) <= .05), default=None)
    return median(v), (v[j + 1], v[n - 2 - j]) if j is not None else (None, None)


def show(t):
    for r, y, o in t:
        b = came_back(r, o)
        w, how, _ = read(r)
        print(f"{r['id']} #{r['pr']:<5}{w:.2f} {how:9}{'passed' if y else 'no pass':8}",
              f'{b:5.2f}' if b is not None else '    –', '|', r['test'])


def by_kind(t):
    for lo, hi in (0, .5), (.5, .8), (.8, 1):
        say(f'promise {lo} to {hi}', [x for x in t if lo <= read(x[0])[0] < hi])
    first = {}
    for x in t:
        first.setdefault(x[0]['plan'], x)
    say('first row of each plan', list(first.values()))
    say('stated promises', [x for x in t if read(x[0])[1] == 'stated'])
    say('outcome not known beforehand', [x for x in t if x[0]['known'] == 'no'])
    for who in sorted({x[0]['owner'] for x in t}):
        say(f'without {who}', [x for x in t if x[0]['owner'] != who])


def sizes(t):
    v = [b for r, _, o in t if (b := came_back(r, o)) is not None]
    if len(v) > 5:
        m, (lo, hi) = median_range(v)
        print(f'size that came back, {len(v)} tests: median {m:.2f} of the size seen ({lo:.2f} to {hi:.2f}),',
              f'{sum(b < 0 for b in v)} turned round, {sum(b >= 1 for b in v)} as large or larger')


def main(name='outcomes.csv'):
    everything = scored('main', name)
    t = [x for x in everything if decides(x[0])]
    show(t)
    print()
    say('merged plans', t)
    n, s, k, p = few(t)
    f, (lo, hi) = fit(t)
    print('1. too high here' if p <= .05 else '1. not shown, no cut is called for')
    print('2. half fits' if lo <= .5 <= hi and hi < 1 else '2. half does not fit' if hi < 1 or lo > .5 else '2. open')
    print()
    by_kind(t)
    print()
    sizes(t)
    u = [x for x in t if x[0]['scale']]
    rs, ys = [r for r, _, _ in u], [y for _, y, _ in u]
    share, (a, b) = invert(mix(rs), sum(ys))
    print(f'whole or nothing: {share:.2f} of the effects are whole ({a:.2f} to {b:.2f})')
    print('log likelihood: as promised {:.1f}, cut {:.1f}, whole or nothing {:.1f}'.format(
        loglik(cut(rs)(1), ys), loglik(cut(rs)(f), ys), loglik(mix(rs)(share), ys)))
    print('\nplans found after the score, shown only')
    show(late(everything))
    say('with these', t + late(everything))
    print()
    say('the tests of #2005', [x for x in everything if x[0]['seed']])


FROZEN = .368       # cut of the merged plans, committed before the outcomes of the open pull requests


def open_(name='outcomes.csv'):
    f = FROZEN
    everything = scored('open', name)
    t = [x for x in everything if decides(x[0])]
    show(t)
    n, s, k, p = few(t)
    ps = [q for r, _, _ in t for q in (cut([r])(f) if r['scale'] else [read(r)[0]])]
    lo, hi = middle95(ps)
    print(f'\nfrozen cut {f:.2f}: {sum(ps):.1f} passes foretold, middle 95% {lo} to {hi}; promised {s:.1f}; passed {k} of {n}')
    print('3.', 'the cut does not carry over' if not lo <= k <= hi else 'repeats' if p <= .05 else 'cannot be told apart')
    print()
    say('open pull requests', t)
    by_kind(t)
    sizes(t)
    print()
    merged = scored('main', name)
    both = [x for x in merged if decides(x[0])] + t
    say('with the merged plans', both)
    print('\nplan found after the score, shown only')
    show(late(everything))
    say('with it', t + late(everything))
    say('both samples with all late', both + late(merged) + late(everything))
    print()
    say('the test of #2005', [x for x in everything if x[0]['seed']])


def versions(repo, head, path):
    """commits that touched a file, oldest first"""
    return git(repo, 'log', '--reverse', '--format=%H', head, '--', path).split()


def place(repo, head, r, o):
    """version of the plan in which the promise first stands, of how many, and if the outcome was there"""
    v = versions(repo, head, f"experiments/{r['plan']}")
    for n, c in enumerate(v, 1):
        if flat(r['quote']) in flat(git(repo, 'show', f"{c}:experiments/{r['plan']}")):
            there = any(flat(o[q]) in flat(git(repo, 'show', f'{c}:{o[f]}')) for f, q in (('where', 'quote'), ('second', 'printed')))
            return n, len(v), c[:9], there


def order(repo, name='outcomes.csv'):
    """the promise must stand in a version of the plan at which neither page nor printed output held the outcome"""
    h, out = heads(), {o['id']: o for o in rows(name) if o['passed'] in ('yes', 'no')}
    todo = [r for r in rows('promises.csv') if r['id'] in out]
    with ThreadPoolExecutor(8) as ex:
        got = list(ex.map(lambda r: place(repo, h['main' if r['sample'] == 'main' else r['pr']], r, out[r['id']]), todo))
    for r, (n, of, c, there) in zip(todo, got):
        if there or n > 1:
            print('outcome already there:' if there else f'added in version {n} of {of}:', r['id'], r['plan'], c)
    print(sum(n == 1 and not x for n, _, _, x in got), 'promises stand in the first version of the plan,',
          sum(n > 1 and not x for n, _, _, x in got), 'were added later,', sum(x for *_, x in got), 'came with the outcome')


if __name__ == '__main__':
    a = sys.argv[1:]
    todo = dict(table=table, power=power, check=check, order=order, main=main, open=open_)
    if not a or a[0] not in todo:
        sys.exit(__doc__)
    todo[a[0]](*a[1:])
