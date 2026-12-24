"""Checks chosen AFTER the score. Do the pairs that sound like one whale come from one whale?

  python3 -I after.py TABLE            timing only
  python3 -I after.py TABLE CLIPS      also the direction of the sound; needs numpy, scipy, soundfile

CLIPS holds 1204.wav to 1422.wav of the DSWP release. The direction is measured by
experiments/stereo_caller_label.py (T-914), unchanged, with its own limits of 2 and 4 microseconds.
"""
import collections, importlib.util, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))


def module(path):
    s = importlib.util.spec_from_file_location(os.path.basename(path)[:-3], path)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


S = module(os.path.join(HERE, 'second_voice.py'))


def nearest(x, y):
    return [min((b - a for a in x), key=abs) for b in y]


def close(x, y, lo, hi=.02):
    return any(lo <= abs(q) < hi for q in nearest(x, y))


def timing(pairs, name, rng):
    """One whale does not click twice within 20 ms. Compare with the same two codas moved 30 to 300 ms."""
    seen = sum(close(a['at'], b['at'], 0) for a, b in pairs)
    apart = sum(close(a['at'], b['at'], .001) for a, b in pairs)
    shared = sum(close(a['at'], b['at'], 0, .001) for a, b in pairs)
    ex = ex1 = es = 0
    for a, b in pairs:
        n = k = k1 = s1 = 0
        while n < 100:
            s = rng.uniform(.03, .3) * rng.choice((-1, 1)); y = [t + s for t in b['at']]
            if y[0] <= a['at'][-1] and a['at'][0] <= y[-1]:
                n += 1; k += close(a['at'], y, 0); k1 += close(a['at'], y, .001); s1 += close(a['at'], y, 0, .001)
        ex += k / n; ex1 += k1 / n; es += s1 / n
    print(f'  {name}: {len(pairs)} pairs | any two marks within 20 ms {seen}, moved {ex:.1f} | 1 to 20 ms {apart}, moved {ex1:.1f} | under 1 ms {shared}, moved {es:.1f}')


def main():
    recs = S.load(sys.argv[1], True); ps, _, _ = S.pairs(recs); rng = random.Random(3)
    one = lambda p: bool(S.pair_terms(p, p['a'], p['b'])[0])
    kind = lambda p: 'one' if one(p) else 'as credited' if S.click_terms(p, p['a'], p['b'])[2] else 'neither'
    allp = [(a, b) for r in recs.values() for a in r for b in a['over'] if a['i'] < b['i']]
    codas = [c for r in recs.values() for c in r]
    gaps = [y - x for c in codas for x, y in zip(c['at'], c['at'][1:]) if y > x]
    print('gaps inside one coda under 20 ms:', sum(g < .02 for g in gaps), 'of', len(gaps))
    print('1. Marks too close for one whale')
    timing(allp, 'all overlapping', rng)
    for k in ('one', 'as credited', 'neither'):
        timing([(p['a'], p['b']) for p in ps if kind(p) == k], f'tested, sound {k}', rng)
    timing([(a, b) for a, b in allp if abs(a['at'][0] - b['at'][0]) < .15], 'all, starts within 0.15 s', rng)
    print('2. Which voice is misread')
    c = collections.Counter()
    for p in ps:
        for me, v, o in ((p['a'], p['va'], p['vb']), (p['b'], p['vb'], p['va'])):
            c['2 March' if p['date'] == S.BIG else 'other dates', 'wearer' if me['focal'] else 'other whale', S.like(me['mid'], v.sig, o.sig)] += 1
    for k in sorted({q[:2] for q in c}):
        print(f'  {k[0]}, {k[1]}: like herself {c[(*k, 1)]}, like the partner {c[(*k, -1)]}, neither {c[(*k, 0)]}')
    if len(sys.argv) < 3: return
    T = module(os.path.join(HERE, '..', 'stereo_caller_label.py'))
    cod = T.load_rows(sys.argv[1]); stats = collections.Counter(); clicks = {}
    T.measure(cod, sys.argv[2], stats, clicks)
    by = {q['line'] - 2: q for q in cod if q['line'] in T.STEREO_LINES}
    print('3. Direction of the sound, 2 March 2015, first two hours')
    print('  clicks', dict(stats))
    tab = collections.defaultdict(collections.Counter); lags = collections.defaultdict(list)
    for p in ps:
        i, j = p['a']['i'], p['b']['i']
        if i in by and j in by:
            k = T.pair_class(by[i], by[j]); tab[kind(p)][k] += 1; tab['all tested'][k] += 1
            if k != 'unmeasured': lags[kind(p)].append(round(abs(by[i]['delay'] - by[j]['delay']), 1))
    n = collections.Counter(T.pair_class(by[a['i']], by[b['i']]) for a, b in allp if a['i'] in by and b['i'] in by)
    for k in tab: print(f'  tested, sound {k}: {dict(tab[k])}  differences in microseconds {sorted(lags[k])}')
    print('  every overlapping pair of the block:', dict(n))
    split = [abs(sorted(q[::2])[len(q[::2]) // 2] - sorted(q[1::2])[len(q[1::2]) // 2]) for q in clicks.values() if len(q) >= 4]
    print(f'  one coda against itself, odd and even clicks: {sum(s > T.TWO for s in split)} of {len(split)} over the limit')


if __name__ == '__main__':
    main()
