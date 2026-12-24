"""Do some forms of a dolphin's name whistle hand the turn to another dolphin?

python3 -I handover.py whistles.csv calibrate   (made-up animals only; prints no real link)
python3 -I handover.py whistles.csv score       (the frozen score, once)
"""
import csv, re, sys
import numpy as np

WINDOW = 5.94          # s, the paper's limit for "same sequence"
TOUCH = 0.25           # s, two names closer than this may be one sound cut in two, so test B leaves the whistle out
SHRINK = 20.0          # whistles added to every variant's count when it gets its score
NODE_MIN = 10          # the paper drops variants with fewer whistles
FLIPS = 4000
NAMES = ['SW_Neo', 'SW_Luna', 'SW_Yosefa', 'SW_Nikita', 'SW_Nana', 'SW_Dana', 'SW_Shy',
         'NSW_1', 'NSW_2', 'NSW_3']


def day_of(name):
    m = re.match(r'Exp_(\d\d_\w{3}_\d{4})_', name)
    if m:
        return m.group(1)
    if name == '13-11-19-1221':
        return '13_Nov_2019'
    raise ValueError(name)


def load(path):
    rows = list(csv.DictReader(open(path)))
    recs = sorted({r['name'] for r in rows})
    days = sorted({day_of(r['name']) for r in rows})
    d = dict(rec=np.array([recs.index(r['name']) for r in rows]),
             day=np.array([days.index(day_of(r['name'])) for r in rows]),
             cat=np.array([NAMES.index(r['category']) for r in rows]),
             var=np.array([int(r['whistle_type']) for r in rows]),
             on=np.array([float(r['onset']) for r in rows]),
             off=np.array([float(r['offset']) for r in rows]),
             dur=np.array([float(r['recording_duration']) for r in rows]))
    o = np.lexsort((d['on'], d['rec']))
    return {k: v[o] for k, v in d.items()}, days


def outcomes(d):
    """Y1 the paper's measure; Y2 another name starts after; Y3 its mirror in time; own = own name goes on."""
    n = len(d['on'])
    y1 = np.full(n, np.nan)
    y2 = np.zeros(n); y3 = np.zeros(n); own = np.zeros(n); touch = np.zeros(n, bool)
    for r in np.unique(d['rec']):
        i = np.where(d['rec'] == r)[0]
        on, off, c = d['on'][i], d['off'][i], d['cat'][i]
        o = np.argsort(on, kind='stable'); i, on, off, c = i[o], on[o], off[o], c[o]
        gap = on[1:] - off[:-1]
        k = np.where(gap < WINDOW)[0]
        y1[i[k]] = (c[k + 1] != c[k]).astype(float)
        other = c[None, :] != c[:, None]
        after = (on[None, :] > off[:, None]) & (on[None, :] <= off[:, None] + WINDOW)
        before = (off[None, :] < on[:, None]) & (off[None, :] >= on[:, None] - WINDOW)
        near = (on[None, :] < off[:, None] + TOUCH) & (off[None, :] > on[:, None] - TOUCH)
        touch[i] = (other & near).any(1)
        y2[i] = (other & after).any(1); y3[i] = (other & before).any(1)
        own[i] = (~other & after).any(1)
    full = (d['on'] >= WINDOW) & (d['off'] + WINDOW <= d['dur'])
    return y1, y2, y3, own, full & ~touch, touch


def centre(y, s, ns):
    m = np.bincount(s, y, ns) / np.maximum(np.bincount(s, minlength=ns), 1)
    return y - m[s]


def link(d, var, ytrain, ytest, use, rng, flips=FLIPS):
    """Score of each variant from all OTHER days, tried on this day, inside one name in one recording."""
    s = (d['rec'] * len(NAMES) + d['cat'])[use]
    _, s = np.unique(s, return_inverse=True); ns = s.max() + 1
    dd, v, c = d['day'][use], var[use], d['cat'][use]
    nd, nv = d['day'].max() + 1, var.max() + 1
    a = centre(ytrain[use], s, ns); b = centre(ytest[use], s, ns)
    key = dd * nv + v
    S = np.bincount(key, a, nd * nv).reshape(nd, nv); N = np.bincount(key, minlength=nd * nv).reshape(nd, nv)
    sc = ((S.sum(0) - S) / (N.sum(0) - N + SHRINK))[dd, v]
    f = centre(sc, s, ns); g = centre((sc > 0).astype(float), s, ns)
    part = np.zeros((nd, len(NAMES))); np.add.at(part, (dd, c), f * b)
    num = np.bincount(dd, g * b, nd); den = np.bincount(dd, g * g, nd)
    eff = num.sum() / den.sum()
    jack = (num.sum() - num) / (den.sum() - den); m = den > 0
    se = np.sqrt((m.sum() - 1) / m.sum() * ((jack[m] - jack[m].mean()) ** 2).sum())
    sg = rng.choice([-1.0, 1.0], (flips, nd))

    def p(t):
        return (1 + (sg @ t >= t.sum() - 1e-12).sum()) / (flips + 1)
    t = part.sum(1)
    top = int(np.argmax(t)); t1 = t.copy(); t1[top] = 0
    ctop = int(np.argmax(part.sum(0))); t2 = np.delete(part, ctop, 1).sum(1)
    return dict(p=p(t), p_noday=p(t1), p_noname=p(t2), eff=eff, se=se, day=top, name=NAMES[ctop],
                days_pos=int((t > 0).sum()), days_neg=int((t < 0).sum()), n=int(use.sum()))


def holds(x):
    return x['p'] <= .025 and x['p_noday'] <= .05 and x['p_noname'] <= .05


def rule(d, var, y, rng, flips=FLIPS):
    y1, y2, y3, own, full, touch = y
    A = link(d, var, np.nan_to_num(y1), np.nan_to_num(y1), ~np.isnan(y1), rng, flips)
    B = link(d, var, y2, y2, full, rng, flips)
    M = link(d, var, y2, y2 - y3, full, rng, flips)
    if holds(A) and holds(B) and M['p'] <= .025:
        v = 'HANDS OVER'
    elif holds(A) or holds(B):
        v = 'FORM MATTERS, HANDOVER NOT SHOWN'
    elif A['eff'] + 1.645 * A['se'] < .10 and B['eff'] + 1.645 * B['se'] < .10:
        v = 'NOT BEYOND THE NAME'
    else:
        v = 'UNDECIDED'
    return v, A, B, M


def nodes(d, var, y1):
    """The paper's figure 6b: share of 'next whistle has another name', per variant."""
    u = ~np.isnan(y1); nv = var.max() + 1
    tot = np.bincount(var, minlength=nv); n = np.bincount(var[u], minlength=nv)
    p = np.bincount(var[u], y1[u], nv) / np.maximum(n, 1)
    cat = np.zeros(nv, int); cat[var] = d['cat']
    out = {}
    for c, nm in enumerate(NAMES):
        k = np.where((cat == c) & (tot >= NODE_MIN) & (n > 0))[0]
        out[nm] = (p[k], n[k], k)
    return out


def pattern(o):
    """Published picture: Neo and Luna no variant clearly above one half, the three others each at least one."""
    return all((o[x][0] <= .55).all() for x in ('SW_Neo', 'SW_Luna')) and \
        all((o[x][0] > .5).any() for x in ('SW_Yosefa', 'SW_Nikita', 'SW_Nana'))


def spread(o):
    """Mean over the five living dolphins of the range between their highest and lowest variant."""
    return np.mean([np.ptp(o[x][0]) for x in NAMES[:5]])


def borrowed(d, rng):
    """Each name keeps its times; its row of variants is taken from another moment (at least 50 whistles away)."""
    v = d['var'].copy()
    for c in range(len(NAMES)):
        i = np.where(d['cat'] == c)[0]           # already in order of recording and time
        lo = min(50, len(i) // 4)
        v[i] = np.roll(v[i], rng.integers(lo, len(i) - lo + 1))
    return v


def deaf(d, rng):
    """Each name's whole row of whistles in a recording is moved round the recording by a random time."""
    e = {k: x.copy() for k, x in d.items()}
    s = d['rec'] * len(NAMES) + d['cat']
    for k in np.unique(s):
        i = np.where(s == k)[0]; T = d['dur'][i[0]]; sh = rng.uniform(60, T - 60)
        L = d['off'][i] - d['on'][i]; e['on'][i] = (d['on'][i] + sh) % T; e['off'][i] = e['on'][i] + L
    return e


def plant(d, var, z, beta, rng):
    """A random third of each name's variants is moved, inside name and recording, towards whistles with z = 1."""
    v = var.copy(); H = np.zeros(var.max() + 1, bool)
    for c in range(len(NAMES)):
        k = np.unique(var[d['cat'] == c]); H[rng.permutation(k)[:max(1, round(len(k) / 3))]] = len(k) > 1
    s = d['rec'] * len(NAMES) + d['cat']
    o = np.argsort(s, kind='stable'); cut = np.where(np.diff(s[o]))[0] + 1
    for i in np.split(o, cut):
        t = v[i]; h = H[t]
        if h.all() or not h.any():
            continue
        key = beta * z[i] + rng.gumbel(size=len(i))
        q = np.argsort(-key); hi, lo = q[:h.sum()], q[h.sum():]
        w = t.copy(); w[hi] = rng.permutation(t[h]); w[np.sort(lo)] = t[~h]; v[i] = w
    return v, H


def truth(d, v, H, y, use):
    s = (d['rec'] * len(NAMES) + d['cat'])[use]; _, s = np.unique(s, return_inverse=True)
    g = centre(H[v[use]].astype(float), s, s.max() + 1); return (g * y[use]).sum() / (g * g).sum()


def calibrate(d, reps):
    rng = np.random.default_rng(20261224); y = outcomes(d); y1, y2, y3, own, full, touch = y
    print('MADE-UP ANIMALS', reps, 'per row. Real times and names; the forms never come from their own whistle.')
    base = [nodes(d, borrowed(d, rng), y1) for _ in range(reps)]
    print('forms borrowed from another moment: published picture in %.3f; mean range within a name %.2f'
          % (np.mean([pattern(o) for o in base]), np.mean([spread(o) for o in base])))
    dd = []
    for _ in range(min(reps, 100)):
        e = deaf(d, rng); dd.append(nodes(e, e['var'], outcomes(e)[0]))
    print('no dolphin hears another:            published picture in %.3f; mean range within a name %.2f'
          % (np.mean([pattern(o) for o in dd]), np.mean([spread(o) for o in dd])))
    ends = 1.0 - own; busy = y2 + y3
    print('%-34s %6s %6s | %5s %5s %5s | hands-over  form  not-beyond  undecided' %
          ('planted', 'dY1', 'dY2', 'A', 'B', 'mirr'))
    for lab, z, betas in (('nothing', None, (0,)), ('handing over', y2, (.5, .8, 1.2)),
                          ('handing over, not before', y2 - y3, (.5, .8, 1.2)),
                          ('end of own row (artefact)', ends, (.8, 1.5)),
                          ('busy moment (artefact)', busy, (.5, .8)),
                          ('damaged by a touching sound (art.)', touch.astype(float), (1.0, 2.0))):
        for b in betas:
            res, e1, e2 = [], [], []
            for _ in range(reps):
                v = borrowed(d, rng)
                if z is not None:
                    v, H = plant(d, v, z, b, rng)
                    e1.append(truth(d, v, H, np.nan_to_num(y1), ~np.isnan(y1))); e2.append(truth(d, v, H, y2, full))
                r = rule(d, v, y, rng, 1000); res.append((r[0], holds(r[1]), holds(r[2]), r[3]['p'] <= .025))
            f = lambda k: np.mean([k == x[0] for x in res])
            print('%-34s %6.3f %6.3f | %5.2f %5.2f %5.2f | %9.3f %9.3f %9.3f %9.3f' % (
                lab + ' %.1f' % b, np.mean(e1) if e1 else 0, np.mean(e2) if e2 else 0,
                *[np.mean([x[j] for x in res]) for j in (1, 2, 3)],
                f('HANDS OVER'), f('FORM MATTERS, HANDOVER NOT SHOWN'), f('NOT BEYOND THE NAME'), f('UNDECIDED')), flush=True)


def score(d, days):
    rng = np.random.default_rng(1); y = outcomes(d); y1, y2, y3, own, full, touch = y
    print('whistles %d, recordings %d, days %d; with a next whistle inside %.2f s %d; with both windows recorded and no other name within 0.25 s %d'
          % (len(y1), d['rec'].max() + 1, len(days), WINDOW, (~np.isnan(y1)).sum(), full.sum()))
    o = nodes(d, d['var'], y1)
    print('\nPUBLISHED PICTURE: share of next whistles with another name, per form (whistles followed)')
    for nm in NAMES:
        p, n, k = o[nm]; u = (d['cat'] == NAMES.index(nm)) & ~np.isnan(y1); q = np.argsort(-p)
        print('%-10s all %.2f | above .5: %d of %d | %s' % (nm, y1[u].mean(), (p > .5).sum(), len(p),
              ' '.join('%d:%.2f(%d)' % (k[j], p[j], n[j]) for j in q)))
    print('picture present:', pattern(o), ' mean range within a name %.3f' % spread(o))
    b = [nodes(d, borrowed(d, rng), y1) for _ in range(1000)]; sp = np.array([spread(x) for x in b])
    print('same with borrowed forms, 1000 times: picture in %.3f; range %.3f (95%% %.3f to %.3f); as wide as real in %.3f'
          % (np.mean([pattern(x) for x in b]), sp.mean(), *np.percentile(sp, [2.5, 97.5]), np.mean(sp >= spread(o))))
    v, A, B, M = rule(d, d['var'], y, rng, 20000)
    print('\nFROZEN RULE')
    for t, x in (('A next whistle has another name', A), ('B another name starts within 5.94 s', B), ('M B minus its mirror in time', M)):
        print('%-38s n %d effect %+.3f (95%% %+.3f to %+.3f) p %.4f | without day %s p %.4f | without %s p %.4f | days + %d - %d'
              % (t, x['n'], x['eff'], x['eff'] - 1.96 * x['se'], x['eff'] + 1.96 * x['se'], x['p'], days[x['day']], x['p_noday'],
                 x['name'], x['p_noname'], x['days_pos'], x['days_neg']))
    print('VERDICT', v)


if __name__ == '__main__':
    D, DAYS = load(sys.argv[1])
    if sys.argv[2] == 'calibrate':
        calibrate(D, int(sys.argv[3]) if len(sys.argv) > 3 else 200)
    else:
        score(D, DAYS)
