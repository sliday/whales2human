"""Post-review checks. See plan.md for the fixed-design interpretation."""
import itertools
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import fmean

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run import issue, parent  # noqa: E402


# Each multiset of six dates has the multiplicity of its distinct orders.
ORDERS = []
for indices in itertools.combinations_with_replacement(range(6), 6):
    n = math.prod(math.factorial(v) for v in Counter(indices).values())
    ORDERS.append((indices, 720 // n))
assert sum(m for _, m in ORDERS) == 46656


def interval(pairs):
    n = sum(m for _, m in pairs)
    out = []
    total = 0
    for v, m in sorted(pairs):
        total += m
        while len(out) < 2 and total > int((.025, .975)[len(out)] * n):
            out.append(v)
    return tuple(out)


def limits(g):
    return interval([(sum(g[i] for i in ix) / 6, w) for ix, w in ORDERS])


def exact_d(recs):
    rows, _ = parent.opportunities(recs)
    assert len(rows) == 546
    for consistent, k in [(False, .25), (True, .25), (True, .30), (True, .35)]:
        calls = {r['line']: math.log(r['dur']) for group in recs.values() for r in group if r['dur'] > 0}
        for r in rows:
            t, _, h, _ = r['lines']
            calls[t] = (1-k)*r['y'] + k*(calls[h] if consistent else r['h'])
        groups = defaultdict(list)
        for r in rows:
            t, p, h, f = r['lines']
            row = dict(r, y=calls[t])
            if consistent:
                row.update(p=calls[p], h=calls[h], f=calls[f])
            groups[r['date']].append(row)
        dates = [groups[d] for d in sorted(groups)]
        samples = []
        for ix, w in ORDERS:
            fit = parent.fit([r for i in ix for r in dates[i]])
            if fit:
                samples.append((fit[2], w))
        print('D', 'one value' if consistent else 'target only', k,
              'interval %.7f %.7f' % interval(samples),
              'nonpositive', sum(m for v, m in samples if v <= 0),
              'singular', 46656-sum(m for v, m in samples))


def older(seq, t, n, p):
    return [c for c in seq if c['role'] == t['role'] and c['n'] == n
            and t['t0']-300 <= c['t0'] < p['t0'] and c['dur'] > 0
            and c['t0']+c['dur'] < t['t0']][-3:]


def panel(recs, lead):
    first = {}
    for rec in sorted(recs):
        first.setdefault(rec[:5], rec[:6])
    groups, cases = defaultdict(list), []
    for rec, seq in sorted(recs.items()):
        if rec[:6] != first[rec[:5]]:
            continue
        lookup = {c['line']: c for c in seq}
        for j, t in enumerate(seq):
            def on_start(stream):
                d = issue(stream, t['role'], t['t0'], lead)
                if isinstance(d, str):
                    return d, []
                return d, older(stream, t, d[3][4], lookup[d[0]])
            d, past = on_start(seq[:j])
            assert (d, past) == on_start(seq[:j+1]) == on_start(seq)
            assert (d, past) == on_start(seq[:j]+[dict(c, n=99, dur=999.) for c in seq[j:]])
            if isinstance(d, str) or t['dur'] <= 0:
                continue
            p, h, role, x, z = d
            avg = fmean(math.log(c['dur']) for c in past) if past else x[1]
            r = dict(day=t['date'], x=x, z=z, avg=avg, y=math.log(t['dur']),
                     lines=(t['line'], p, h), old=tuple(c['line'] for c in past))
            cases.append(r)
            groups[rec, t['role'], role, x[4]].append(r)
    for rows in groups.values():
        for a, b in zip(rows, rows[1:]+rows[:1]):
            a['rot'] = b['z']
    return cases


def dot(x, y):
    return sum(a*b for a, b in zip(x, y))


def folds(cases):
    return [[i for i, r in enumerate(cases) if r['day'] == day]
            for day in sorted({r['day'] for r in cases})]


def model(cases, history, key=None):
    return [r['x'] + ((r['avg'],) if history else ()) + ((r[key],) if key else ()) for r in cases]


def project(x, splits):
    # Orthogonalize using training rows only. Reuse the basis for new outcomes.
    matrices = []
    for test in splits:
        held = set(test)
        train = [i for i in range(len(x)) if i not in held]
        basis = []
        for col in zip(*x):
            for q in basis:
                coef = sum(q[i]*col[i] for i in train)
                col = [u-coef*v for u, v in zip(col, q)]
            scale = math.sqrt(sum(col[i]**2 for i in train))
            assert scale > 1e-10
            basis.append([v/scale for v in col])
        matrices.append((train, [[q[i] for i in train] for q in basis],
                         [tuple(q[i] for q in basis) for i in test]))

    def predict(y):
        out = [None]*len(y)
        for test, (train, cols, rows) in zip(splits, matrices):
            y_train = [y[i] for i in train]
            b = [dot(col, y_train) for col in cols]
            for i, row in zip(test, rows):
                out[i] = dot(row, b)
        return out
    return predict


def observed(cases, lead):
    y = [r['y'] for r in cases]
    splits = folds(cases)
    assert len(splits) == 6
    errors = []
    for longer in [False, True]:
        for cue in [None, 'z', 'rot']:
            x = model(cases, longer, cue)
            fitted = project(x, splits)(y)
            for test in splits:
                train = sorted(set(range(len(y)))-set(test))
                b = parent.ols([x[i] for i in train], [y[i] for i in train])
                assert max(abs(fitted[i]-dot(x[i], b)) for i in test) < 1e-8
            errors.append([(u-v)**2 for u, v in zip(fitted, y)])
    print('lead', lead, 'scored', len(y), 'older available', sum(bool(r['old']) for r in cases))
    for test in splits:
        print(cases[test[0]]['day'], len(test),
              *(f'{fmean(e[i] for i in test):.7f}' for e in errors))
    for label, a, b in [('original H',0,1),('older alone',0,3),('increment H',3,4),('rotation',3,5)]:
        saving = [u-v for u,v in zip(errors[a],errors[b])]
        g = [fmean(saving[i] for i in ix) for ix in splits]
        without = [fmean(g[:j]+g[j+1:]) for j in range(6)]
        print(label,'date %.7f [%.7f,%.7f]' % (fmean(g),*limits(g)),
              'wins',sum(v>0 for v in g),'start %.7f' % fmean(saving),
              'worse',sum(v<0 for v in saving),'omissions %.7f %.7f' % (min(without),max(without)))
    if '--details' in sys.argv:
        for i,r in enumerate(cases):
            print('T P H', *r['lines'], 'older', r['old'], 'errors', *(e[i] for e in errors))


def sensitivity(cases, longer, circular):
    rng = random.Random(20261224)
    splits = folds(cases)
    base, full = (project(model(cases, longer, key), splits) for key in (None, 'z'))
    y = [r['y'] for r in cases]
    m = base(y)
    sims = defaultdict(list)
    for _ in range(200):
        v = m[:]
        for ix in splits:
            e = [y[i]-m[i] for i in ix]
            if circular:
                j = rng.randrange(len(ix))
                e = e[j:]+e[:j]
            else:
                rng.shuffle(e)
            for i,r in zip(ix,e):
                v[i] += r
        for k in (0.,.1,.2,.3):
            outcome = [(1-k)*u+k*r['z'] for u,r in zip(v,cases)]
            before,after = base(outcome),full(outcome)
            g = [fmean((outcome[i]-before[i])**2-(outcome[i]-after[i])**2 for i in ix) for ix in splits]
            passed = sum(z>0 for z in g)>=5 and limits(g)[0]>0
            sims[k].append((fmean(g),int(passed)))
    for k, scores in sims.items():
        gains, hits = zip(*scores)
        rate = fmean(hits)
        print('older' if longer else 'last','circular' if circular else 'shuffle',k,
              sum(hits),'/ 200','SE %.5f gain %.7f' % (math.sqrt(rate*(1-rate)/200),fmean(gains)))


if __name__ == '__main__':
    data = parent.load(Path(sys.argv[1]))
    exact_d(data)
    for margin in (.3,0.,1.):
        observed(panel(data,margin),margin)
    cases = panel(data,.3)
    assert len(cases) == 630
    for older_history in (False, True):
        for rotate in (False, True):
            sensitivity(cases,older_history,rotate)
