"""Independent recount of push-from-outside, written from plan.md in plain Python. It does not import push.py.

python3 -I check.py CSV_DIR
Sections A and B recompute the planned test. Sections C to G are attacks chosen by the reviewer after seeing the result.
"""
import csv
import math
import random
import sys

SONAR = ['2019_01', '2019_07', '2019_08', '2019_10', '2021_08', '2021_09', '2021_10', '2021_11', '2021_12', '2021_13']
QUIET = ['2019_02', '2019_04', '2019_06', '2019_09', '2021_01', '2021_02', '2021_03', '2021_04', '2021_05']
T = {6: 2.447, 7: 2.365}
PAST = [(-5, -1), (-18, -6), (-43, -26)]


def load(folder, name):
    rows = list(csv.DictReader(open(f'{folder}/CEE{name}_closestBuoyWhistles_1sec_20k.csv')))
    assert len(rows) == 1800 and all(r['period'] == ('pre', 'cee', 'post')[i // 600] for i, r in enumerate(rows))
    return ([None if r['numWhistles'] in ('', 'NaN') else float(r['numWhistles']) for r in rows],
            [r['dateTime'][11:] for r in rows], [r['buoy'] for r in rows])


def mean(v):
    return sum(v) / len(v)


def sd(v, ddof):
    m = mean(v)
    return math.sqrt(sum((a - m) ** 2 for a in v) / (len(v) - ddof))


def tval(v):
    return mean(v) / (sd(v, 1) / math.sqrt(len(v)))


def win(x, a, b):
    if a < 0 or b >= len(x):
        return None
    v = x[a:b + 1]
    return None if None in v else mean(v)


def row(x, t, burst, later):
    """[three pasts, burst, later], or None if any second is missing."""
    v = [win(x, t + a, t + b) for a, b in PAST + [burst, later]]
    return None if None in v else v


def solve(X, y):
    """Least squares through the normal equations."""
    n = len(X[0])
    A = [[sum(r[i] * r[j] for r in X) for j in range(n)] + [sum(r[i] * b for r, b in zip(X, y))] for i in range(n)]
    for i in range(n):
        p = max(range(i, n), key=lambda k: abs(A[k][i]))
        A[i], A[p] = A[p], A[i]
        for k in range(n):
            if k != i:
                f = A[k][i] / A[i][i]
                A[k] = [a - f * b for a, b in zip(A[k], A[i])]
    return [A[i][n] / A[i][i] for i in range(n)]


def train(series, burst=(3, 6), later=(7, 14)):
    pooled = []
    for x in series:
        rows = [r for r in (row(x, t, burst, later) for t in range(len(x))) if r]
        mu = [mean(c) for c in zip(*rows)]
        pooled += [[a - m for a, m in zip(r, mu)] for r in rows]
    past = [r[:3] for r in pooled]
    return (solve(past, [r[4] for r in pooled]), solve(past, [r[3] for r in pooled]),
            solve([r[:4] for r in pooled], [r[4] for r in pooled])[3], len(pooled))


def excess(x, times, m, burst=(3, 6), later=(7, 14)):
    """For each time with full windows: burst and later level above their forecasts."""
    base = [r for r in (row(x[:600], t, burst, later) for t in range(600)) if r]
    mu = [mean(c) for c in zip(*base)]
    out = []
    for t in times:
        r = row(x, t, burst, later)
        if r:
            p = [r[i] - mu[i] for i in range(3)]
            out.append((r[3] - mu[3] - sum(a * b for a, b in zip(p, m[1])), r[4] - mu[4] - sum(a * b for a, b in zip(p, m[0]))))
    return out


def verdict(prom, came):
    crit = T[len(prom) - 1]
    if tval(prom) <= crit:
        return f'no push (t {tval(prom):+.2f}, {crit} needed)'
    ok = [s / 100 for s in range(-500, 501) if abs(tval([c - s / 100 * p for c, p in zip(came, prom)])) < crit]
    lo, hi = min(ok), max(ok)
    v = 'part' if lo > 0 and hi < 1 else 'carries on' if lo > 0 else 'dies out' if hi < 1 else 'undecided'
    return f'share {mean(came) / mean(prom):+.3f} ({lo:+.2f} to {hi:+.2f}): {v}'


def test(label, xs, times, m, **kw):
    """times: a list for all groups, or a dict of lists."""
    e = {n: excess(x, times[n] if isinstance(times, dict) else times, m, **kw) for n, x in xs.items()}
    b = [mean([a for a, _ in v]) for v in e.values()]
    c = [mean([a for _, a in v]) for v in e.values()]
    print(f'{label}: pings {sum(map(len, e.values()))}, burst {mean(b):+.3f} (t {tval(b):+.2f}), promised {m[2] * mean(b):+.4f}, '
          f'came {mean(c):+.4f}, {verdict([m[2] * a for a in b], c)}')
    return b, c


def main():
    folder = sys.argv[1]
    raw, clock, buoy = {}, {}, {}
    for n in SONAR + QUIET:
        raw[n], clock[n], buoy[n] = load(folder, n)
    pre = {n: [a for a in raw[n][:600] if a is not None] for n in raw}
    keep = [n for n in raw if sum(pre[n]) >= 100]
    z = {n: [None if a is None else a / sd(pre[n], 0) for a in raw[n]] for n in keep}
    S = {n: z[n] for n in SONAR if n in z}
    C = {n: z[n] for n in QUIET if n in z}
    free = [x[:600] for x in S.values()] + list(C.values())
    m = train(free)
    grid = [600 + 25 * i for i in range(24)]

    print('A. PLANNED TEST')
    print('left out:', {n: int(sum(pre[n])) for n in raw if n not in keep})
    print(f'seconds learned from {m[3]}, natural slope {m[2]:.4f}')
    b, c = test('planned', S, grid, m)
    for n, i, j in zip(S, b, c):
        print(f'   {n}: burst {i:+.3f}, promised {m[2] * i:+.3f}, came {j:+.3f}')
    test('no sound, same schedule', C, grid, m)

    print('B. ONE GROUP LEFT OUT')
    for n in S:
        test(f'   without {n}', {k: v for k, v in S.items() if k != n}, grid, m)

    print('C. FIRST PING AGAINST THE REST')
    test('first ping', S, grid[:1], m)
    test('pings 2-24', S, grid[1:], m)
    test('first ping without 2019_01', {k: v for k, v in S.items() if k != '2019_01'}, grid[:1], m)
    for lo, hi in ((1, 6), (6, 12), (12, 18), (18, 24)):
        v = [mean([a for a, _ in excess(x, grid[lo:hi], m)]) for x in S.values()]
        print(f'   pings {lo + 1}-{hi}: burst {mean(v):+.3f} (t {tval(v):+.2f})')
    far = [n for n in S if n != '2019_01']
    pool = [p for x in free for p in excess2(x, m)]
    rng = random.Random(1)
    for names in (list(S), far):
        e = [excess(S[n], grid[:1], m)[0] for n in names]
        like = [[q for p, q in pool if abs(p - a) < 0.5] for a, _ in e]
        sims = sorted(mean([rng.choice(v) for v in like]) for _ in range(4000))
        came = mean([q for _, q in e])
        print(f'   {len(names)} groups: came {came:+.2f}, after natural bursts as large {mean(sims):+.2f} '
              f'(95% {sims[100]:+.2f} to {sims[3899]:+.2f}), sets as low {mean([s <= came for s in sims]):.3f}')

    print('D. CLOCK: start of each trial in Southall et al. 2024, Table 1, doi:10.1098/rsos.240650, against second 600 here')
    table = {'2019_01': '11:04:03', '2019_07': '11:13:46', '2019_08': '09:25:00', '2021_08': '08:33:27',
             '2021_09': '08:22:10', '2021_10': '09:26:22', '2021_12': '11:31:45', '2021_13': '10:14:34'}
    sec = lambda s: sum(int(a) * k for a, k in zip(s.split(':'), (3600, 60, 1)))
    slip = {n: sec(table[n]) - sec(clock[n][600]) for n in S}
    print('   table minus file, seconds:', slip)
    test('   schedule moved to the table', S, {n: [t + slip[n] for t in grid] for n in S}, m)
    x = raw['2021_10']
    print('   2021_10, whistles in seconds 595-612:', [int(a) for a in x[595:613]])

    print('E. RECORDER CHANGES inside the trial (second: from > to)')
    for n in S:
        print(f'   {n}:', ', '.join(f'{i + 1}: {buoy[n][i]}>{buoy[n][i + 1]}' for i in range(600, 1199) if buoy[n][i] != buoy[n][i + 1]) or 'none')

    print('F. FIRST SECONDS AFTER THE FIRST PING, mean over groups, SD units above the five seconds before')
    prof = [[S[n][600 + s] - mean(S[n][595:600]) for s in range(8)] for n in S]
    print('  ', ' '.join(f'{s}:{mean([p[s] for p in prof]):+.2f}({sum(p[s] > 0 for p in prof)}/8)' for s in range(8)))
    leak(raw, S, C, grid)


def leak(raw, S, C, grid):
    print('G. IS THE PING ITSELF COUNTED? Second 0 of each ping, whistles per second against the five seconds before')
    prof = {}
    for n, x in {**S, **C}.items():
        ok = [t for t in grid if None not in raw[n][t - 5:t + 5]]
        up = sum(raw[n][t] > mean(raw[n][t - 5:t]) for t in ok)
        print(f'   {n}{"" if n in S else " (no sound)"}: before {mean([mean(raw[n][t - 5:t]) for t in ok]):.2f},',
              ' '.join(f'{s}:{mean([raw[n][t + s] for t in ok]):.2f}' for s in range(5)), f'| second 0 louder in {up} of {len(ok)}')
        if n in S:
            prof[n] = [mean([x[t + s] - mean(x[t - 5:t]) for t in ok]) for s in range(3)]
    for label, names in (('all 8', list(prof)), ('without 2021_09', [n for n in prof if n != '2021_09'])):
        print(f'   {label}, seconds 0, 1, 2 above the five before, SD:', ' '.join(f'{mean([prof[n][s] for n in names]):+.2f}' for s in range(3)))
    print('   2021_09, second 0 of pings 1 to 24:', [int(raw['2021_09'][t]) for t in grid])


def excess2(x, m):
    return excess(x, range(len(x)), m)


if __name__ == '__main__':
    main()
