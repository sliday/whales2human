"""More checks chosen AFTER the score.  python3 -I after2.py TABLE CLIPS  (numpy, scipy, soundfile)

a. How the 20 ms rule treats a planted cut coda, and ranges for the share of cut codas.
b. The pulse interval read again from the open sound, for codas of the other whale in the tested pairs.
"""
import collections, os, random, statistics as st, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import after as A
import numpy as np, soundfile as sf
from scipy.signal import butter, hilbert, sosfiltfilt
S = A.S
WEARER = 3.09   # ms, median of the wearer's lone codas on sw061b


def moved(a, b, rng, n=100):
    k = m = 0
    while m < n:
        s = rng.uniform(.03, .3) * rng.choice((-1, 1)); y = [t + s for t in b['at']]
        if y[0] <= a['at'][-1] and a['at'][0] <= y[-1]:
            m += 1; k += A.close(a['at'], y, 0)
    return k / n


def ratio(items, rng):
    by = collections.defaultdict(list)
    for r, o, e in items: by[r].append((o, e))
    g = list(by.values())
    v = sorted(sum(o for x in q for o, _ in x) / max(1e-9, sum(e for x in q for _, e in x)) for q in (rng.choices(g, k=len(g)) for _ in range(4000)))
    return sum(o for _, o, _ in items) / sum(e for _, _, e in items), v[100], v[3899]


def main():
    recs = S.load(sys.argv[1], True); ps, _, _ = S.pairs(recs); rng = random.Random(5)
    lone = [c for r in recs.values() for c in r if not c['over'] and len(c['at']) >= 5]
    n = k = 0
    for c in lone:
        side = [rng.random() < .5 for _ in c['at']]
        x = [t for t, s in zip(c['at'], side) if s]; y = [t for t, s in zip(c['at'], side) if not s]
        if len(x) > 1 and len(y) > 1: n += 1; k += A.close(x, y, 0)
    print(f'a. one lone coda cut in two at random: marks within 20 ms in {k} of {n}')
    allp = [(a, b) for r in recs.values() for a in r for b in a['over'] if a['i'] < b['i']]
    one = [(p['a'], p['b']) for p in ps if S.pair_terms(p, p['a'], p['b'])[0]]
    for name, l in (('all overlapping', allp), ('sound like one whale', one), ('starts within 0.15 s', [q for q in allp if abs(q[0]['at'][0] - q[1]['at'][0]) < .15]),
                    ('all, without 2 March', [q for q in allp if q[0]['date'] != S.BIG])):
        r = ratio([(a['rec'], A.close(a['at'], b['at'], 0), moved(a, b, rng)) for a, b in l], rng)
        print(f'   {name}: {len(l)} pairs, seen over expected {r[0]:.2f} ({r[1]:.2f} to {r[2]:.2f})')

    T = A.module(os.path.join(A.HERE, '..', 'stereo_caller_label.py'))
    cod = T.load_rows(sys.argv[1]); clip = {c['line'] - 2: (n, c) for n, c in T.join_clips(cod)}
    sos = butter(4, [2000, 45000], fs=T.FS, btype='bandpass', output='sos')
    def heard(i):
        """Highest peak at 2 to 4.5 ms of the mean autocorrelation of the click envelopes, louder channel."""
        x, _ = sf.read(os.path.join(sys.argv[2], f'{clip[i][0]}.wav'), always_2d=True)
        y = sosfiltfilt(sos, x[:, int(np.argmax(np.abs(x).max(0)))]); acc = 0
        for t in clip[i][1]['t']:
            k = int((t - clip[i][1]['start'] + .5) * T.FS); w = y[max(0, k - 240):k + 1200]
            if len(w) < 1440: continue
            e = np.abs(hilbert(w)); e = e - np.convolve(e, np.ones(301) / 301, 'same')
            r = np.correlate(e, e, 'full')[len(e) - 1:]; acc = acc + r / r[0]
        lo = int(.002 * T.FS); return (lo + int(np.argmax(acc[lo:int(.0045 * T.FS)]))) / T.FS * 1000
    row = {c['i']: c for r in recs.values() for c in r}
    lonely = [i for i in clip if not row[i]['over']]
    for name, l in (('wearer alone', [i for i in lonely if row[i]['focal']]), ('others alone', [i for i in lonely if not row[i]['focal']])):
        d = [abs(heard(i) - row[i]['mid']) for i in l]
        print(f'b. {name}: sound agrees with the table within 0.10 ms in {sum(q <= .1 for q in d)} of {len(d)}')
    groups = collections.defaultdict(list)
    for p in ps:
        for me, v, o in ((p['a'], p['va'], p['vb']), (p['b'], p['vb'], p['va'])):
            if me['i'] in clip and not me['focal']:
                groups[S.like(me['mid'], v.sig, o.sig)].append((me['i'], v.sig, o.sig))
    for g, l in sorted(groups.items()):
        c = collections.Counter(S.like(heard(i), s, o) for i, s, o in l)
        print(f"   other whale, table reads {({1: 'like herself', -1: 'like the wearer', 0: 'neither'})[g]}: {len(l)} codas; the sound reads like herself {c[1]}, like the wearer {c[-1]}, neither {c[0]}")
    l = [(heard(i), row[i]['mid']) for i in lonely if not row[i]['focal']]
    near = [q for q in l if abs(q[0] - WEARER) <= .1]
    print(f"   others alone: the sound reads like the wearer ({WEARER} ms) in {len(near)} of {len(l)}, the table in {sum(abs(q[1] - WEARER) <= .1 for q in l)}; where they differ the table is lower in {sum(q[1] < q[0] - .1 for q in l)}, higher in {sum(q[1] > q[0] + .1 for q in l)}")
    print('c. misfiled clicks: how many of them have a mark of the partner')
    near1 = near20 = tot = 0
    for p in ps:
        if not S.click_terms(p, p['a'], p['b'])[2]: continue
        for me, v, o, him in ((p['a'], p['va'], p['vb'], p['b']), (p['b'], p['vb'], p['va'], p['a'])):
            for t, q in zip(me['at'], me['ipi']):
                if S.like(q, v.sig, o.sig) == -1:
                    d = min(abs(t - u) for u in him['at']); tot += 1; near1 += d < .001; near20 += d < .02
    print(f'   {tot} clicks read like the partner; the partner has a mark within 1 ms in {near1}, within 20 ms in {near20}')


if __name__ == '__main__':
    main()
