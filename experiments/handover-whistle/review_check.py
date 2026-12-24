"""Independent check by the reviewing agent, written from plan.md, sharing no code with handover.py, after.py or check.py.
python3 -I review_check.py whistles.csv     (needs numpy, about two minutes)
Part 1 recounts the planned tests. Parts 2 to 5 are the reviewer's own looks, all chosen after the score.
"""
import csv, sys
from collections import defaultdict
import numpy as np
rng = np.random.default_rng(7)
WIN, NEAR, ADD = 5.94, .25, 20
MON = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
W = []
for r in csv.DictReader(open(sys.argv[1])):
    q = r['name'].split('_')
    day = '_'.join(q[1:4]) if q[0] == 'Exp' else '13_Nov_2019'
    assert day.split('_')[1] in MON
    W.append((r['name'], float(r['onset']), float(r['offset']), float(r['recording_duration']), r['category'], int(r['whistle_type']), day))
W.sort(key=lambda w: (w[0], w[1]))
n = len(W)
name = np.array([w[4] for w in W]); form = np.array([w[5] for w in W]); on = np.array([w[1] for w in W]); off = np.array([w[2] for w in W])
code = lambda k: np.unique([w[k] for w in W], return_inverse=True)[1]
rec, day = code(0), code(6)
cell = np.unique([w[0] + '|' + w[4] for w in W], return_inverse=True)[1]
ND, NC, NF = day.max() + 1, cell.max() + 1, form.max() + 1
nan = np.nan
A, P, gap = np.full(n, nan), np.full(n, nan), np.full(n, nan)        # next has another name, previous has another name, gap to next
B, R, own, own_half = (np.full(n, nan) for _ in range(4))           # reply, reply before, own name again, own name again after 0.5 s
Bt, Rt = np.full(n, nan), np.full(n, nan)                           # the same with touching sounds kept
for k in range(rec.max() + 1):
    I = np.flatnonzero(rec == k)
    for a, i in enumerate(I):
        if a + 1 < len(I):
            j = I[a + 1]; g = on[j] - off[i]
            if g < WIN:
                A[i] = P[j] = float(name[i] != name[j]); gap[i] = g
        if on[i] < WIN or off[i] + WIN > W[i][3]:
            continue
        o = I[name[I] != name[i]]; s = I[name[I] == name[i]]
        after = np.any((on[o] > off[i]) & (on[o] <= off[i] + WIN)); before = np.any((off[o] < on[i]) & (off[o] >= on[i] - WIN))
        Bt[i], Rt[i] = after, before
        if np.any((on[o] < off[i] + NEAR) & (off[o] > on[i] - NEAR)):
            continue
        B[i], R[i] = after, before
        own[i] = np.any((on[s] > off[i]) & (on[s] <= off[i] + WIN)); own_half[i] = np.any((on[s] > off[i] + .5) & (on[s] <= off[i] + WIN))


def inside(x, c):
    m = np.bincount(c, x, NC); k = np.bincount(c, minlength=NC)
    return x - (m / np.maximum(k, 1))[c]


def run(train, test, f=form, sub=None, flips=0):
    u = np.flatnonzero(~np.isnan(train) & ~np.isnan(test) & (True if sub is None else sub))
    c, d, v = cell[u], day[u], f[u]
    x, y = inside(train[u], c), inside(test[u], c)
    T = np.zeros((ND, NF)); K = np.zeros((ND, NF)); np.add.at(T, (d, v), x); np.add.at(K, (d, v), 1)
    score = ((T.sum(0) - T) / (K.sum(0) - K + ADD))[d, v]
    hi = inside((score > 0).astype(float), c); w = inside(score, c)
    e = (hi * y).sum() / (hi * hi).sum()
    if not flips:
        return e
    names = np.unique(name[u]); part = np.array([np.bincount(d[name[u] == z], (w * y)[name[u] == z], ND) for z in names])
    sg = rng.integers(0, 2, (flips, ND)) * 2. - 1
    p = lambda t: (1 + np.sum(sg @ t >= t.sum() - 1e-12)) / (flips + 1)
    day_sum = part.sum(0); nd = day_sum.copy(); nd[nd.argmax()] = 0; z = part.sum(1).argmax()
    return e, p(day_sum), p(nd), names[z], p(np.delete(part, z, 0).sum(0)), len(u)


def moved():
    """forms borrowed from another moment, at least 50 whistles away"""
    f = form.copy()
    for z in np.unique(name):
        i = np.flatnonzero(name == z); lo = min(50, len(i) // 4); f[i] = np.roll(form[i], rng.integers(lo, len(i) - lo + 1))
    return f


def line(t, tr, te, sub=None, null=0):
    e, p, pd, z, pn, k = run(tr, te, sub=sub, flips=20000)
    s = ''
    if null:
        q = np.array([run(tr, te, moved(), sub) for _ in range(null)]); s = ' | spread with borrowed forms %.1f, so %+.1f to %+.1f' % (100 * q.std(), 100 * (e - 1.96 * q.std()), 100 * (e + 1.96 * q.std()))
    print('%-58s n %4d effect %+5.1f p %.4f | no top day %.4f | no %s %.4f%s' % (t, k, 100 * e, p, pd, z, pn, s), flush=True)


print('1. THE PLAN RECOUNTED (effects in points)')
print('whistles %d recordings %d days %d forms %d names %d | followed %d | usable for B %d | left out: touched %d, edge %d' % (
    n, rec.max() + 1, ND, len(set(form)), len(set(name)), np.sum(~np.isnan(A)), np.sum(~np.isnan(B)), np.sum(~np.isnan(Bt) & np.isnan(B)), np.sum(np.isnan(Bt))))
line('A next whistle has another name', A, A, None, 500)
line('B another name starts', B, B, None, 500)
line('M after minus before', B, B - R, None, 500)

print('\n2. NEXT WHISTLES THAT START BEFORE THE FIRST ONE ENDS')
f = ~np.isnan(gap)
print('of %d next whistles %d (%.0f%%) start before the end, %d of them with the same name; %d within 0.25 s' % (f.sum(), (gap < 0).sum(), 100 * np.mean(gap[f] < 0), np.sum((gap < 0) & (A == 0)), (gap < .25).sum()))
line('A, next whistle starts after the end', np.where(gap >= 0, A, nan), np.where(gap >= 0, A, nan), None, 300)
line('A, next whistle starts 0.5 s or more after the end', np.where(gap >= .5, A, nan), np.where(gap >= .5, A, nan), None, 300)
line('own name again', own, own, None, 300)
line('own name again, counting only starts after 0.5 s', own_half, own_half, None, 300)

print('\n3. FORWARD AGAINST BACKWARD, whistles with a neighbour on both sides')
both = ~np.isnan(A) & ~np.isnan(P)
line('A in these whistles', A, A, both, 300)
line('the whistle before, forms scored on A', A, P, both, 300)
line('A minus the whistle before', A, A - P, both, 300)

print('\n4. THE THREE NAMES WHOSE FORMS THE PREPRINT PUTS ABOVE ONE HALF')
three = np.isin(name, ['SW_Yosefa', 'SW_Nikita', 'SW_Nana']); u = ~np.isnan(B)
print('share of the whistles in B that carry these names %.0f%%, Neo and Luna %.0f%%' % (100 * three[u].mean(), 100 * np.isin(name, ['SW_Neo', 'SW_Luna'])[u].mean()))
line('A, these three', A, A, three, 500)
line('B, these three', B, B, three, 500)


def build(f, q, who):
    """in a random third of each name's forms swap labels, inside name and recording, so that they sit before another name"""
    f = f.copy(); H = np.zeros(NF, bool)
    for z in who:
        k = np.unique(form[name == z]); H[rng.permutation(k)[:max(1, round(len(k) / 3))]] = True
    for c in range(NC):
        i = np.flatnonzero((cell == c) & u)
        if len(i) < 2 or name[i[0]] not in who:
            continue
        a = rng.permutation(i[H[f[i]] & (B[i] == 0)]); b = rng.permutation(i[~H[f[i]] & (B[i] == 1)])
        k = rng.binomial(min(len(a), len(b)), q)
        f[a[:k]], f[b[:k]] = f[b[:k]], f[a[:k]].copy()
    return f, H


def truth(f, H, y, sub):
    j = np.flatnonzero(~np.isnan(y) & sub); h = inside(H[f[j]].astype(float), cell[j]); return (h * y[j]).sum() / (h * h).sum()


print('\n5. A HANDOVER BUILT INTO THESE THREE NAMES ONLY, 200 sets each (points)')
trio = ['SW_Yosefa', 'SW_Nikita', 'SW_Nana']; all_ = np.ones(n, bool)
eB, eB3 = run(B, B), run(B, B, sub=three)
for q in (0, .15, .3, .5, .8):
    L = []
    for _ in range(200):
        g, H = build(moved(), q, trio)
        r = run(B, B, g, flips=1000); r3 = run(B, B, g, three, 1000)
        L.append((truth(g, H, B, three), truth(g, H, A, three), r[0], r[0] <= eB, r[1] <= .025, r3[0], r3[0] <= eB3, r3[1] <= .025))
    m = np.mean(np.array(L, float), 0)
    print('true B %+5.1f, true A %+5.1f | all names: B reported %+5.1f, as low as the real one in %.2f, p<=.025 in %.2f | three names: B reported %+5.1f, as low as real in %.3f, p<=.025 in %.2f' % (
        100 * m[0], 100 * m[1], 100 * m[2], m[3], m[4], 100 * m[5], m[6], m[7]), flush=True)
