"""What the test could have missed. Chosen AFTER the score. usage: python -I missed.py DIR   (about 10 minutes)"""
import sys, os, collections
from datetime import date
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import strand as s
d = sys.argv[1]
rows = s.load(d); rng = np.random.default_rng(21)
S, B = (s.Table(s.events(rows, s.ALL, g)[0]) for g in ('sperm', 'baleen'))


def shuffle_years(T, rng):
    """as in check.py: fixed order, so that the numbers repeat"""
    D = T.D.copy(); dt = [date.fromordinal(int(o)) for o in T.D]; y = np.array([t.year for t in dt])
    for co in sorted(set(T.co)):
        for dec in sorted(set(y // 10)):
            k = np.flatnonzero((T.co == co) & (y // 10 == dec)); yy = rng.permutation(y[k])
            for a, b in zip(k, yy): D[a] = date(int(b), 1, 1).toordinal() + min(dt[a].timetuple().tm_yday, 365) - 1
    return D


s.shuffle_years = shuffle_years
real = s.extra(S, S.D); near = int((np.abs(S.D[S.i] - S.D[S.j]) <= s.NEAR).sum())


def follow(T, D, f, last, winters):
    """strand.follow, but 1..last days later, and only in so many winters drawn at random (f is then the mean over all strandings)"""
    n = T.n; w = np.array([date.fromordinal(int(o)).year - (date.fromordinal(int(o)).month < 7) for o in D]); p = np.full(n, f)
    if winters:
        on = np.isin(w, rng.choice(np.unique(w), winters, replace=False)); p = np.where(on, min(.9, f * n / max(on.sum(), 1)), 0)
    lead = np.flatnonzero(rng.random(n) < p); free = np.setdiff1d(np.arange(n), lead); rng.shuffle(free); taken = np.zeros(n, bool); made = 0
    for a in lead:
        x = s.km(T.L[a][None], T.L[free]); c = free[(~taken[free]) & (x >= s.DMIN) & (x <= s.DMAX) & (T.q[free] == T.q[a])]
        if len(c): D[c[0]] = D[a] + rng.integers(1, last + 1); taken[c[0]] = True; made += 1
    return made / n


print('1. made-up sperm whale tables with a planted following, 600 a row, against the real extra %.4f and the real %d near pairs' % (real, near))
print('   planted, days, winters with it | made | verdict yes, no, undecided | extra as low as real | near pairs as few as real')
for last, winters in ((10, 0), (30, 0), (10, 8)):
    for f in (0, .01, .02, .03, .04, .05, .06, .08):
        if f == 0 and (last, winters) != (10, 0): continue
        R = []
        for _ in range(600):
            DS, DB = shuffle_years(S, rng), shuffle_years(B, rng); m = follow(S, DS, f, last, winters) if f else 0
            r = s.rule(S, DS, B, DB, rng, 200, 400); R.append((m, r['yes'], r['no'], not (r['yes'] or r['no']), r['fs'] <= real, r['near'] <= near))
        print('   %.2f, 1-%d days, %-10s | %.3f | %.2f %.2f %.2f | %.3f | %.3f' % (f, last, '8 winters' if winters else 'every one', *np.mean(R, 0)), flush=True)

print('2. does the 90% interval of the sperm whale extra hold the planted size? 600 tables a row')
for f in (.02, .04, .06):
    x = []
    for _ in range(600):
        DS, DB = shuffle_years(S, rng), shuffle_years(B, rng); m = follow(S, DS, f, 10, 0); q = s.boot(S, DS, B, DB, rng, 400)[3]; x.append((q[0] <= m, q[1] >= m))
    x = np.array(x); print('   planted %.2f: upper end at or above it in %.1f%%, whole interval holds it in %.1f%%' % (f, 100 * x[:, 1].mean(), 100 * x.all(1).mean()), flush=True)

print('3. the season factor drawn again too: whole winters left out of both sides of the season pairs')
lag = np.abs(S.D[S.i] - S.D[S.j]); wi, wj = S.wint[S.i], S.wint[S.j]; near1 = lag <= s.NEAR; ref1 = (lag > s.NEAR) & (lag <= s.FAR)
W = np.unique(S.wint); A = np.zeros((60, 60)); C = np.zeros((60, 60))
for y in s.SHIFTS:
    z = np.abs(lag - round(365.25 * y)); m = z <= s.NEAR; np.add.at(A, (wi[m] - 1965, wj[m] - 1965), 1); m = (z > s.NEAR) & (z <= s.FAR); np.add.at(C, (wi[m] - 1965, wj[m] - 1965), 1)
n0 = np.bincount(wi[near1] - 1965, minlength=60); f0 = np.bincount(wi[ref1] - 1965, minlength=60); w0 = np.bincount(S.wint - 1965, minlength=60); out = []
for _ in range(5000):
    k = np.bincount(rng.choice(W, len(W)) - 1965, minlength=60); c = (k @ A @ k + .5) / (k @ C @ k + .5); out.append((k @ n0 - c * (k @ f0)) / (k @ w0))
print('   extra %.3f, 90%% interval %.3f to %.3f' % (real, *np.percentile(out, [5, 95])))

print('4. the two winters with a series in print: what the tables hold')
T = s.Table(s.events(rows, s.ALL, 'sperm')[0], ())
for w in s.KNOWN:
    k = np.flatnonzero(T.wint == w); D, L = T.D[k], T.L[k]; i, j = np.triu_indices(len(k), 1); x, g = s.km(L[i], L[j]), np.abs(D[i] - D[j])
    print('   %d/%02d: %d strandings %s; pairs within 10 days at 50-300 km %d, 300-1000 km %d; 11-60 days at 50-300 km %d' % (w, (w + 1) % 100, len(k), dict(collections.Counter(map(str, T.co[k]))), ((g <= 10) & (x >= 50) & (x <= 300)).sum(), ((g <= 10) & (x > 300) & (x <= 1000)).sum(), ((g > 10) & (g <= 60) & (x >= 50) & (x <= 300)).sum()))

print('5. dates that look filled in')
for name, T in (('sperm', S), ('baleen', B)):
    dd = np.array([date.fromordinal(int(o)).day for o in T.D]); U = T.sub(~np.isin(dd, (1, 15))); r, a, b, c = s.ratio(U, U.D)
    print('   %-6s on the 1st %d, on the 15th %d of %d (one day of the month: %.0f expected); without both: n %d near %d ref %d R %.2f extra %.3f' % (name, (dd == 1).sum(), (dd == 15).sum(), T.n, T.n * 12 / 365.25, U.n, a, b, r, s.extra(U, U.D)))

print('6. the month window (0-30 against 31-120 days), seen after the score: what gives a ratio as high as the real one without following? 600 tables a row')
s.NEAR, s.FAR = 30, 120; real30, a, b, c = s.ratio(S, S.D); print('   real: near %d, reference %d, R %.2f' % (a, b, real30))
top = collections.Counter(S.wint[S.i][np.abs(S.D[S.i] - S.D[S.j]) <= 30]).most_common(3); print('   winters with most of these pairs', [(int(w), n) for w, n in top])
for w, _ in top[:1]:
    U = S.sub(S.wint != w); q = s.ratio(U, U.D); print('   without %d: near %d, reference %d, R %.2f' % (w, q[1], q[2], q[0]))
for name, k in (('years shuffled only', {}), ('shared storms take half', dict(storm_s=.5)), ('30% within weeks of a common trouble, no following', dict(pulse=.3)), ('50% within weeks of a common trouble, no following', dict(pulse=.5)), ('following 0.06 within 10 days', dict(f=.06))):
    s.NEAR, s.FAR = 10, 60; X = [s.make(S, B, rng, **k)[0] for _ in range(600)]; s.NEAR, s.FAR = 30, 120; R = np.array([s.ratio(S, x)[0] for x in X]); print('   %-52s median R %.2f, as high as real in %.1f%%' % (name, np.median(R), 100 * (R >= real30).mean()), flush=True)
for f in (.04, .08, .12):
    X = []
    for _ in range(600): D = shuffle_years(S, rng); follow(S, D, f, 30, 0); X.append(s.ratio(S, D)[0])
    X = np.array(X); print('   %-52s median R %.2f, as high as real in %.1f%%' % ('following %.2f spread over 30 days' % f, np.median(X), 100 * (X >= real30).mean()), flush=True)
