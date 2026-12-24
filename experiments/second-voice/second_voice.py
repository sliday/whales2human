"""Is the second voice in an overlap really a second whale?

  python3 -I second_voice.py counts TABLE   structure only
  python3 -I second_voice.py synth  TABLE   made-up overlaps built from codas heard alone
  python3 -I second_voice.py score  TABLE   the one real score

Until `score` is asked for, the pulse intervals of overlapping codas are wiped on loading.
"""
import csv, collections, hashlib, itertools, random, statistics as st, sys

SHA = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
W = .10        # ms, a reading "like" a whale lies this near to her own interval
APART = .20    # ms, the two whales' own intervals must differ by this much
ALONE = 3      # codas heard alone needed to know a whale's interval
CUT = .25      # share of false second voices that would start to matter
CLOSE = .45    # false share among starts within 0.15 s that would undo T-2357
SWAP = .015    # measured share of misfiled clicks that would start to matter (about 2% true)
LAG = .002     # s, tolerance of a copied click
BIG = '2015-03-02'
MONTH = {'מרץ': '03', 'אפר': '04', 'מאי': '05'}


def load(path, score):
    raw = open(path, 'rb').read()
    assert hashlib.sha256(raw).hexdigest() == SHA, 'other version of the table'
    recs = collections.defaultdict(list)
    for i, x in enumerate(csv.DictReader(raw.decode('utf-8-sig').splitlines())):
        n = int(float(x['nClicks']))
        gaps = [float(x[f'ICI{k}'] or 0) for k in range(1, min(n, 41))]
        t = float(x['TsTo'])
        day, month, year = x['Date'].split('-')
        c = dict(i=i, tag=x['Tag'], rec=x['REC'], who=x['Whale'], focal=float(x['Focal'] or 0) == 1,
                 date=f'{year}-{MONTH.get(month, month)}-{day}',
                 at=[t] + [t + s for s in itertools.accumulate(gaps)],
                 ipi=[float(x[f'IPI{k}'] or 0) for k in range(1, min(n, 40) + 1)], over=[])
        recs[c['rec']].append(c)
    for r in recs.values():
        for a, b in itertools.combinations(r, 2):
            if a['at'][0] <= b['at'][-1] and b['at'][0] <= a['at'][-1]:
                a['over'].append(b); b['over'].append(a)
        for c in r:
            if c['over'] and not score:
                c['ipi'] = None
            c['mid'] = st.median(c['ipi']) if c['ipi'] else None
    return recs


def like(x, own, other):
    return 1 if abs(x - own) <= W else -1 if abs(x - other) <= W else 0


class Voice:
    """One caller label: her codas heard alone, and how they read."""
    def __init__(self, codas):
        self.codas = codas
        self.sig = st.median(c['mid'] for c in codas)
        self.memo = {}

    def rates(self, other):
        """Shares of her lone codas that read like herself and like the other whale, and of single clicks."""
        if other not in self.memo:
            own = part = k = n = 0
            mids = [c['mid'] for c in self.codas]
            for j, c in enumerate(self.codas):
                s = st.median(mids[:j] + mids[j + 1:])          # her interval without this coda
                v = like(c['mid'], s, other)
                own += v == 1; part += v == -1
                if v == 1:
                    n += len(c['ipi']); k += sum(like(q, s, other) == -1 for q in c['ipi'])
            m = len(self.codas)
            self.memo[other] = own / m, part / m, k / n if n else 0.
        return self.memo[other]


def pairs(recs):
    """Overlapping pairs whose two labels have clearly different intervals when heard alone."""
    wearer = collections.defaultdict(list)
    for r in recs.values():
        for c in r:
            if c['focal'] and not c['over']:
                wearer[c['tag']].append(c)
    wearer = {t: Voice(l) for t, l in wearer.items() if len(l) >= ALONE}
    out, why = [], collections.Counter()
    for name, r in sorted(recs.items()):
        lone = collections.defaultdict(list)
        for c in r:
            if not c['over'] and not c['focal']:
                lone[c['who']].append(c)
        voices = {w: Voice(l) for w, l in lone.items() if len(l) >= ALONE}
        for a in r:
            for b in a['over']:
                if b['i'] < a['i']:
                    continue
                va, vb = (wearer.get(c['tag']) if c['focal'] else voices.get(c['who']) for c in (a, b))
                if a['focal'] and b['focal']:
                    why['both credited to the wearer'] += 1
                elif not va or not vb:
                    why['a whale with fewer than 3 codas heard alone'] += 1
                elif abs(va.sig - vb.sig) < APART:
                    why['two whales with alike intervals'] += 1
                else:
                    why['usable'] += 1
                    out.append(dict(a=a, b=b, va=va, vb=vb, rec=name, tag=a['tag'], date=a['date'],
                                    lag=abs(a['at'][0] - b['at'][0])))
    best = collections.Counter(p['tag'] for p in out)
    keep = {}
    for p in out:                                       # one tag for each date, the one with most pairs
        t = keep.get(p['date'])
        if t is None or (best[p['tag']], p['tag']) > (best[t], t):
            keep[p['date']] = p['tag']
    kept = [p for p in out if keep[p['date']] == p['tag']]
    why['second tag of the same date'] = len(out) - len(kept)
    return kept, why, wearer


def pair_terms(p, ra, rb):
    """(sounds like one whale, that share for two whales, that share for one whale)."""
    va, vb = p['va'], p['vb']
    la = like(ra['mid'], va.sig, vb.sig); lb = -like(rb['mid'], vb.sig, va.sig)   # +1 means A's interval
    oa, pa, _ = va.rates(vb.sig); ob, pb, _ = vb.rates(va.sig)
    return (la * lb == 1), oa * pb + pa * ob, (oa * oa + pa * pa + ob * ob + pb * pb) / 2


def click_terms(p, ra, rb):
    """Clicks that read like the partner, those expected from lone codas, all clicks. Both codas must read as credited."""
    va, vb = p['va'], p['vb']
    if like(ra['mid'], va.sig, vb.sig) != 1 or like(rb['mid'], vb.sig, va.sig) != 1:
        return 0, 0., 0
    k = sum(like(q, va.sig, vb.sig) == -1 for q in ra['ipi']) + sum(like(q, vb.sig, va.sig) == -1 for q in rb['ipi'])
    e = len(ra['ipi']) * va.rates(vb.sig)[2] + len(rb['ipi']) * vb.rates(va.sig)[2]
    return k, e, len(ra['ipi']) + len(rb['ipi'])


def share(rows):
    d = sum(o - t for _, _, s, t, o in rows)
    return sum(s - t for _, _, s, t, _ in rows) / d if d else float('nan')


def swap(rows):
    n = sum(r[4] for r in rows)
    return sum(r[2] - r[3] for r in rows) / n if n else float('nan')


def interval(rows, stat, rng, n):
    """Redraw recordings. Two made-up pairs, one of each kind, keep the range from closing at zero."""
    by = collections.defaultdict(list)
    for r in rows:
        by[r[1]].append(r)
    groups = list(by.values())
    if len(groups) < 2:
        return float('nan'), float('nan')
    m = len(rows)
    if stat is share:
        t = sum(r[3] for r in rows) / m; o = sum(r[4] for r in rows) / m
        extra = [('', '', 0, t, o), ('', '', 1, t, o)]
    else:
        w = round(sum(r[4] for r in rows) / m); extra = [('', '', 0, 0., w), ('', '', 1, 0., w)]
    v = sorted(stat([r for g in rng.choices(groups, k=len(groups)) for r in g] + extra) for _ in range(n))
    return v[int(.025 * n)], v[int(.975 * n)]


def verdict(rows, stat, cut, rng, n=400):
    """Both with and without the largest day must agree."""
    r1 = interval(rows, stat, rng, n)
    r2 = interval([r for r in rows if r[0] != BIG], stat, rng, n)
    word = 'clean' if r1[1] < cut and r2[1] < cut else 'false' if r1[0] > cut and r2[0] > cut else 'undecided'
    return word, r1, r2


def longest_copy(x, y):
    """Most clicks of y that repeat clicks of x at one fixed lag, and that lag."""
    best = 0, 0.
    for a in x:
        for b in y:
            lag = b - a; k = j = 0
            for q in y:
                while j < len(x) and x[j] + lag < q - LAG:
                    j += 1
                if j < len(x) and abs(x[j] + lag - q) <= LAG:
                    k += 1; j += 1
            best = max(best, (k, lag))
    return best


def is_copy(x, y):
    """At least four clicks, and all but one of the shorter coda."""
    if min(len(x), len(y)) < 4:
        return None
    k, lag = longest_copy(x, y)
    return k >= max(4, min(len(x), len(y)) - 1)


# ---------- made-up overlaps from codas heard alone ----------

def world(ps, rng, f=0., cluster=None, swapped=0., noisy=0., near=0):
    """f: share of pairs that are one whale under two labels; cluster: it differs between recordings.
    near: draw from the lone codas nearest in time, so that slow drift in the readings is kept."""
    fr, rows, clicks = {}, [], []
    def draw(v, p):
        if not near: return rng.choice(v.codas)
        t = p['a']['at'][0]
        return rng.choice(sorted(v.codas, key=lambda c: (c['rec'] != p['rec'], abs(c['at'][0] - t)))[:near])
    for p in ps:
        va, vb = p['va'], p['vb']
        g = fr.setdefault(p['rec'], f if not cluster or f in (0, 1) else rng.betavariate(f * cluster, (1 - f) * cluster))
        ca, cb = draw(va, p), draw(vb, p)
        if rng.random() < g:
            if rng.random() < .5: cb = draw(va, p)
            else: ca = draw(vb, p)
        A, B = list(ca['ipi']), list(cb['ipi'])
        # in a real overlap the codas have the click counts of the real pair
        A = [A[k % len(A)] for k in range(min(len(p['a']['at']), 40))]
        B = [B[k % len(B)] for k in range(min(len(p['b']['at']), 40))]
        for x, y in ((A, vb), (B, va)):
            for k in range(len(x)):
                if rng.random() < swapped:
                    x[k] = rng.choice(rng.choice(y.codas)['ipi'])
            if rng.random() < noisy:
                x[:] = [rng.uniform(1.5, 7) for _ in x]
        ra, rb = (dict(ipi=x, mid=st.median(x)) for x in (A, B))
        rows.append((p['date'], p['rec'], *pair_terms(p, ra, rb)))
        clicks.append((p['date'], p['rec'], *click_terms(p, ra, rb)))
    return rows, clicks


def synth(recs, ps, trials=400):
    rng = random.Random(20261224)
    print(f'made-up worlds, {trials} each')
    print('A. one whale under two labels: share of worlds called clean / false / undecided')
    for f in (0, .05, .10, .25, .40, .50, .70):
        for cl in ((None,) if f == 0 else (None, 4)):
            c = collections.Counter(); est = []
            for _ in range(trials):
                rows, _ = world(ps, rng, f, cl); est.append(share(rows))
                c[verdict(rows, share, CUT, rng, 200)[0]] += 1
            est.sort()
            print(f"  true {f:.2f}{' uneven' if cl else '       '} estimate {st.mean(est):+.3f} ({est[int(.025*trials)]:+.3f} to {est[int(.975*trials)]:+.3f})  clean {c['clean']/trials:.3f}  false {c['false']/trials:.3f}  undecided {c['undecided']/trials:.3f}")
    print('B. no false voice, but 30% of overlapping codas give a nonsense reading')
    c = collections.Counter()
    for _ in range(trials):
        c[verdict(world(ps, rng, 0, None, 0, .3)[0], share, CUT, rng, 200)[0]] += 1
    print('  ', {k: v / trials for k, v in c.items()})
    print('B2. readings drawn from the 5 lone codas nearest in time')
    for f in (0, .25, .5):
        c = collections.Counter(); k = collections.Counter()
        for _ in range(trials):
            rows, clicks = world(ps, rng, f, None, 0, 0, 5)
            c[verdict(rows, share, CUT, rng, 200)[0]] += 1; k[verdict(clicks, swap, SWAP, rng, 200)[0]] += 1
        print(f'   true {f:.2f}', {a: b / trials for a, b in c.items()}, 'clicks', {a: b / trials for a, b in k.items()})
    print('B3. only starts within 0.15 s, cut at .45')
    close = [p for p in ps if p['lag'] < .15]
    for f in (0, .2, .45, .8):
        c = collections.Counter()
        for _ in range(trials):
            c[verdict(world(close, rng, f, 4 if f else None)[0], share, CLOSE, rng, 200)[0]] += 1
        print(f'   true {f:.2f}', {a: b / trials for a, b in c.items()})
    print('C. clicks filed under the wrong whale')
    for s in (0, .005, .02, .05, .10):
        c = collections.Counter(); est = []
        for _ in range(trials):
            _, clicks = world(ps, rng, 0, None, s); est.append(swap(clicks))
            c[verdict(clicks, swap, SWAP, rng, 200)[0]] += 1
        est.sort()
        print(f"  true {s:.3f} estimate {st.mean(est):+.4f} ({est[int(.025*trials)]:+.4f} to {est[int(.975*trials)]:+.4f})  clean {c['clean']/trials:.3f}  false {c['false']/trials:.3f}  undecided {c['undecided']/trials:.3f}")
    print('D. the copied-rhythm screen: share called a copy')
    lone = [c for r in recs.values() for c in r if not c['over'] and len(c['at']) >= 4]
    for what in ('echo, marks jitter 0.5 ms', 'echo with one click missing', 'echo, marks jitter 1 ms'):
        k = 0
        for _ in range(trials):
            x = rng.choice(lone)['at']; lag = rng.uniform(.003, .5); j = .001 if '1 ms' in what else .0005
            y = [t + lag + rng.gauss(0, j) for t in x]
            if 'missing' in what and len(y) > 4: y.pop(rng.randrange(len(y)))
            k += bool(is_copy(x, y))
        print(f'  {what}: {k/trials:.3f}')


def chance_copy(recs):
    """Two codas of two labels in one recording, both heard alone, compared as if they overlapped."""
    n = k = 0
    for r in recs.values():
        l = [c for c in r if not c['over']]
        for a, b in itertools.combinations(l, 2):
            if a['who'] != b['who']:
                v = is_copy(a['at'], b['at'])
                if v is not None: n += 1; k += v
    return k, n


def fmt(r):
    return f'{r[0]:+.3f} to {r[1]:+.3f}'


def score(recs, ps):
    rng = random.Random(7)
    rows = [(p['date'], p['rec'], *pair_terms(p, p['a'], p['b'])) for p in ps]
    clicks = [(p['date'], p['rec'], *click_terms(p, p['a'], p['b'])) for p in ps]
    def line(name, sel):
        r = [rows[i] for i in sel]
        if not r: return print(f'  {name}: no pairs')
        lo = interval(r, share, rng, 4000)
        print(f'  {name}: {len(r)} pairs, {len({q[0] for q in r})} dates, sound like one whale {sum(q[2] for q in r)}, expected if two {sum(q[3] for q in r):.1f}, if one {sum(q[4] for q in r):.1f}, false share {share(r):+.3f} ({fmt(lo)})')
    al = range(len(ps))
    print('1. False second voices'); line('all', al)
    line('without 2 March 2015', [i for i in al if ps[i]['date'] != BIG])
    line('starts within 0.15 s', [i for i in al if ps[i]['lag'] < .15])
    line('starts within 0.15 s, without 2 March', [i for i in al if ps[i]['lag'] < .15 and ps[i]['date'] != BIG])
    line('starts 0.15 s or more apart', [i for i in al if ps[i]['lag'] >= .15])
    line('wearer and another', [i for i in al if ps[i]['a']['focal'] or ps[i]['b']['focal']])
    line('two others', [i for i in al if not (ps[i]['a']['focal'] or ps[i]['b']['focal'])])
    for d in sorted({p['date'] for p in ps}): line(d, [i for i in al if ps[i]['date'] == d])
    v = verdict(rows, share, CUT, rng, 4000); print('  VERDICT', v[0], '| all', fmt(v[1]), '| without 2 March', fmt(v[2]))
    c = collections.Counter((like(p['a']['mid'], p['va'].sig, p['vb'].sig), like(p['b']['mid'], p['vb'].sig, p['va'].sig)) for p in ps)
    print('  readings (1 own, -1 partner, 0 neither):', dict(sorted(c.items())))
    v = verdict([r for r, p in zip(rows, ps) if p['lag'] < .15], share, CLOSE, rng, 4000)
    print('  STARTS WITHIN 0.15 s, cut .45:', v[0], '| all', fmt(v[1]), '| without 2 March', fmt(v[2]))
    m = 0
    for p in ps:                                        # readings as far off on the side away from the partner
        va, vb = p['va'], p['vb']
        m += like(p['a']['mid'], va.sig, 2 * va.sig - vb.sig) == -1
        m += like(p['b']['mid'], vb.sig, 2 * vb.sig - va.sig) == -1
    print(f'  codas that read like an imagined whale on the other side: {m}, like the partner: {sum((like(p["a"]["mid"], p["va"].sig, p["vb"].sig) == -1) + (like(p["b"]["mid"], p["vb"].sig, p["va"].sig) == -1) for p in ps)}')
    al2 = [(a['mid'], b['mid']) for r in recs.values() for a in r for b in a['over'] if a['i'] < b['i']]
    print(f'  every overlapping pair of the table: {sum(abs(a - b) > W for a, b in al2)} of {len(al2)} pairs have readings more than 0.10 ms apart, {sum(abs(a - b) >= APART for a, b in al2)} at least 0.20 ms')
    print('2. Misfiled clicks')
    for name, r in (('all', clicks), ('without 2 March 2015', [q for q in clicks if q[0] != BIG])):
        print(f'  {name}: {sum(q[2] for q in r)} of {sum(q[4] for q in r)} clicks read like the partner, {sum(q[3] for q in r):.1f} expected, excess {swap(r):+.4f}, {sum(q[2] > 0 for q in r)} of {sum(q[4] > 0 for q in r)} pairs')
    v = verdict(clicks, swap, SWAP, rng, 4000); print('  VERDICT', v[0], '| all', f'{v[1][0]:+.4f} to {v[1][1]:+.4f}', '| without 2 March', f'{v[2][0]:+.4f} to {v[2][1]:+.4f}')
    print('3. Copied rhythm, every overlapping pair of the table')
    k = n = short = 0
    for r in recs.values():
        for a in r:
            for b in a['over']:
                if a['i'] < b['i']:
                    q = is_copy(a['at'], b['at'])
                    if q is None: short += 1
                    else:
                        n += 1; k += q
                        if q: print('  copy:', a['rec'], a['i'], b['i'], longest_copy(a['at'], b['at']))
    ck, cn = chance_copy(recs)
    print(f'  {k} of {n} ({k/n:.4f}); codas heard apart {ck} of {cn} ({ck/cn:.4f}); {short} pairs with fewer than 4 clicks not testable')


def main():
    mode, path = sys.argv[1:3]
    recs = load(path, mode == 'score')
    ps, why, wearer = pairs(recs)
    print('overlapping pairs', sum(1 for r in recs.values() for a in r for b in a['over'] if a['i'] < b['i']), dict(why))
    print('scored', len(ps), 'pairs,', len({p['rec'] for p in ps}), 'recordings,', len({p['date'] for p in ps}), 'dates, starts within 0.15 s', sum(p['lag'] < .15 for p in ps))
    for d in sorted({p['date'] for p in ps}):
        q = [p for p in ps if p['date'] == d]
        print(' ', d, q[0]['tag'], len(q), 'pairs', len({p['rec'] for p in q}), 'recordings', sum(p['lag'] < .15 for p in q), 'within 0.15 s')
    o = [x for p in ps for x in (p['va'].rates(p['vb'].sig)[:2], p['vb'].rates(p['va'].sig)[:2])]
    print(f'lone codas of these whales: like herself {st.mean(x[0] for x in o):.3f}, like the partner {st.mean(x[1] for x in o):.3f}')
    if mode == 'synth': synth(recs, ps)
    if mode == 'score': score(recs, ps)


if __name__ == '__main__':
    main()
