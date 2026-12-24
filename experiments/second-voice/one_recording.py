"""Chosen after the score, to check a comment by @crimeacs on the pull request.

Are too few lone codas the reason why so many pairs sound like one whale? And what is label 2 in recording sw061b00,
which holds most of these pairs and was not covered by the direction check?

  python3 -I one_recording.py TABLE
"""
import collections, importlib.util, pathlib, statistics as st, sys

spec = importlib.util.spec_from_file_location('sv', pathlib.Path(__file__).with_name('second_voice.py'))
sv = importlib.util.module_from_spec(spec); spec.loader.exec_module(sv)
recs = sv.load(sys.argv[1], True)
got = sv.pairs(recs); P = got[0] if isinstance(got, tuple) else got


def alike(p):
    a, b = p['a']['mid'], p['b']['mid']
    return abs(a - b) <= sv.W


def expected(p):
    """Chance that two whales, each reading as she does alone, sound alike."""
    A, B = ([c['mid'] for c in v.codas] for v in (p['va'], p['vb']))
    return sum(abs(x - y) <= sv.W for x in A for y in B) / (len(A) * len(B))


for name, f in (('like() of the plan, the two codas read as the same whale', lambda p: sv.like(p['a']['mid'], p['va'].sig, p['vb'].sig) * sv.like(p['b']['mid'], p['vb'].sig, p['va'].sig) == -1),
                ('the two codas within 0.10 ms of each other', alike)):
    print('\n' + name)
    for least in (3, 5, 10, 20):
        q = [p for p in P if min(len(p['va'].codas), len(p['vb'].codas)) >= least]
        print('  lone codas of both voices >= %2d: pairs %3d alike %3d, two whales by plain chance %.1f' % (least, len(q), sum(map(f, q)), sum(map(expected, q))))
    c = collections.Counter((p['date'], p['rec']) for p in P if f(p))
    print('  by recording:', c.most_common(8))
    print('  labels in sw061b00:', collections.Counter(tuple(sorted(('wearer' if x['focal'] else 'label ' + x['who']) for x in (p['a'], p['b']))) for p in P if f(p) and p['rec'] == 'sw061b00'))

r = recs['sw061b00']; print('\nsw061b00: codas from %.0f to %.0f s' % (min(c['at'][0] for c in r), max(c['at'][0] for c in r)))
who = '2'
lone = [c for c in r if c['who'] == who and not c['focal'] and not c['over']]
own = st.median(c['mid'] for c in lone)
wear = st.median(c['mid'] for x in recs.values() for c in x if c['tag'] == r[0]['tag'] and c['focal'] and not c['over'])
print('label 2: %d lone codas, median %.2f ms, within 0.10 of it %.0f%%; the wearer %.2f' % (len(lone), own, 100 * sum(abs(c['mid'] - own) <= .1 for c in lone) / len(lone), wear))
h = collections.Counter(round(int(c['mid'] * 5 + 1e-9) / 5, 1) for c in lone); print('lone codas by interval, 0.2 ms bins:', sorted(h.items()))
lo, hi = 14400 + 1200, 14400 + 3600
win = [c for c in lone if lo <= c['at'][0] < hi]
print('20 to 60 min after 14,400 s: lone codas like the wearer %d of %d' % (sum(abs(c['mid'] - wear) <= .1 for c in win), len(win)))
ov = [(c, o) for c in r if c['who'] == who and not c['focal'] and lo <= c['at'][0] < hi for o in c['over'] if o['focal']]
print('  pairs with the wearer, both codas like her %d of %d; label 2 like her %d' % (sum(abs(c['mid'] - wear) <= .1 and abs(o['mid'] - wear) <= .1 for c, o in ov), len(ov), sum(abs(c['mid'] - wear) <= .1 for c, o in ov)))
hers = sorted(t for c in r if c['focal'] for t in c['at'])
far = [q for c in {id(c): c for c, o in ov}.values() for t, q in zip(c['at'], c['ipi']) if min(abs(t - x) for x in hers) > .1]
alone = [q for c in win for q in c['ipi']]
print('  clicks of label 2 over 100 ms from any click of the wearer, like her: overlapping codas %d of %d, lone codas %d of %d' % (
    sum(abs(q - wear) <= .1 for q in far), len(far), sum(abs(q - wear) <= .1 for q in alone), len(alone)))
