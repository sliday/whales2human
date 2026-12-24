"""Second program for the plan "after a fast start the caller is deeper a little later".
Written from the words of plan.md only.  Usage: python -I second.py <s04 dir> <out.csv>
Places where the words leave a choice are marked CHOICE."""
import csv, os, sys, warnings
from math import comb
import numpy as np, soundfile as sf, xlrd
from scipy.ndimage import maximum_filter1d
from scipy.signal import butter, sosfiltfilt
from scipy.stats import fisher_exact

warnings.filterwarnings('ignore', 'All-NaN slice')
SRC, OUT = sys.argv[1], sys.argv[2]
CLIPS = {'sw140a': [2, 3, 15, 16], 'sw140b': [11, 12, 13, 14, 19, 21, 25, 26, 27], 'sw143a': list(range(1, 10))}
DATE = {'sw140a': '20 May', 'sw140b': '20 May', 'sw143a': '23 May'}
DOUBT = {('sw140b', 27), ('sw143a', 8)}
SAME = [(('sw140a', 15), ('sw140b', 19)), (('sw140a', 16), ('sw140b', 21))]
BIN = 0.0005                      # s
M_PER_BIN = 0.77 * 0.5            # 0.77 m for each ms
LO, HI = 40, 780                  # delays 20 to 390 ms, both ends in, as bins
ND = HI - LO + 1
READ = ('deeper', 'not deeper')


def sheet(path):
    s = xlrd.open_workbook(path, logfile=open(os.devnull, 'w')).sheet_by_index(0)
    rows = []
    for r in range(1, s.nrows):
        v = s.row_values(r)
        t = [float(x) for x in v[4:] if isinstance(x, (int, float)) and not isinstance(x, bool)]
        if t:
            if any(b <= a for a, b in zip(t, t[1:])) or t[0] <= 0:
                print('  note: marks not increasing', os.path.basename(path), 'row', r + 1, t)
            rows.append((v[1], sorted(t)))
    return rows


def strength(path):
    x, fs = sf.read(path, dtype='float64')
    assert fs == 60000 and x.ndim == 1
    # CHOICE: "order 4" is N=4 of the band-pass design, applied forwards and backwards
    y = sosfiltfilt(butter(4, [5000, 14000], 'bandpass', fs=fs, output='sos'), x)
    n = int(round(fs * BIN))
    m = len(y) // n
    return np.log10(np.sqrt((y[:m * n].reshape(m, n) ** 2).mean(1)) + 1e-7), len(x) / fs


def move(L, t):
    b = int(t / BIN)
    a, z = max(0, b - 24), min(len(L), b + 25)
    return a + int(np.argmax(L[a:z]))


def echo_row(L, clicks, every):
    """clicks: moved bins of this call; every: moved bins of all marked clicks in the clip"""
    out = []
    for c in clicks:
        seg = np.full(800, np.nan)
        part = L[c:c + 800]
        seg[:len(part)] = part
        for o in every:
            d = o - c             # CHOICE: distance between the moved positions
            if 60 <= d <= 800:
                seg[max(0, d - 14):d + 61] = np.nan
        out.append(seg)
    row = np.nanmedian(np.array(out), axis=0)
    base = np.nanmedian(row[400:800])
    row = np.clip(row - (0.0 if np.isnan(base) else base), -1, 2)
    return np.where(np.isnan(row), 0.0, row)


def contrast(row):
    return np.array([row[b:b + 3].mean() - np.median(row[b - 20:b - 5]) for b in range(LO, HI + 1)])


def reach(starts):
    # CHOICE: allowed change in whole bins = floor(2.5 m/s x time / 0.385 m) + 1; time is start to start
    return [min(ND - 1, int(np.floor(2.5 * max(0.5, b - a) / M_PER_BIN)) + 1) for a, b in zip(starts, starts[1:])]


def best(C, ks, want_path=False):
    S = [C[0]]
    for i, k in enumerate(ks):
        S.append(C[i + 1] + maximum_filter1d(S[-1], 2 * k + 1, mode='constant', cval=-np.inf))
    j = int(np.argmax(S[-1]))
    score = S[-1][j] / len(C)
    if not want_path:
        return score
    p = [j]
    for i in range(len(ks) - 1, -1, -1):
        a = max(0, p[-1] - ks[i])
        p.append(a + int(np.argmax(S[i][a:p[-1] + ks[i] + 1])))
    return score, np.array(p[::-1]) + LO


def judge(i, calls):
    t0 = calls[i]['start']
    w = [j for j, c in enumerate(calls) if t0 - 30 <= c['start'] <= t0 + 60]
    r = dict(state='', depth=None, rate=None, mean=None, null=None, n=len(w), before=None, last=None)
    later = [j for j in w if 10 <= calls[j]['start'] - t0 <= 60]
    if len(w) < 4:
        r['state'] = 'few calls'; return r
    if not later:
        r['state'] = 'no later call'; return r
    st = [calls[j]['start'] for j in w]
    C = np.array([calls[j]['con'] for j in w])
    ks = reach(st)
    r['mean'], path = best(C, ks, True)
    # CHOICE: a fresh default_rng(1) for each judged call; the contrast values between 20 and
    # 390 ms are rotated within that range, each call by its own whole number of bins
    rng = np.random.default_rng(1)
    nul = []
    for _ in range(100):
        nul.append(best(np.array([np.roll(x, int(rng.integers(ND))) for x in C]), ks))
    r['null'] = max(nul)
    if r['mean'] < 0.7 or r['mean'] <= r['null']:
        r['state'] = 'no echo'; return r
    d = path * M_PER_BIN
    me = w.index(i)
    r['depth'], r['last'] = d[me], d[-1]
    if d[me] < 15:
        r['state'] = 'shallow'; return r
    r['rate'] = (d[-1] - d[me]) / (st[-1] - t0)
    r['state'] = 'deeper' if r['rate'] >= 0.5 else 'not deeper'
    if t0 - st[0] >= 10:
        r['before'] = (d[me] - d[0]) / (t0 - st[0])
    return r


def table(items):
    f = [x for x in items if x[0] == 'fast']; s = [x for x in items if x[0] == 'slower']
    a = sum(x[1] == 'deeper' for x in f); c = sum(x[1] == 'deeper' for x in s)
    return a, len(f) - a, c, len(s) - c


def show(name, items):
    a, b, c, d = table(items)
    p = fisher_exact([[a, b], [c, d]], alternative='greater')[1]
    print(f'{name}: fast {a}/{a+b} deeper, slower {c}/{c+d} deeper, one-sided p={p:.4g}')
    return p


def trips(cases):
    """cases: {(tag, number): case}; returns list of lists of keys"""
    group = {k: k for k in cases}
    def root(k):
        while group[k] != k:
            k = group[k]
        return k
    for tag in CLIPS:
        prev = None
        for k in sorted(x for x in cases if x[0] == tag):
            if prev:
                A, B = cases[prev], cases[k]
                if A['start_kind'] == B['start_kind'] and A['state'] == B['state']:
                    # CHOICE: first depth = depth at the call that speaks for the clip;
                    # last depth read = end of the path of the last readable call of the earlier clip
                    if (B['depth'] >= A['last_read'] - 20) if B['state'] == 'deeper' else (k[1] - prev[1] == 1):
                        group[root(k)] = root(prev)
            prev = k
    for a, b in SAME:
        if a in cases and b in cases and (cases[a]['start_kind'], cases[a]['state']) == (cases[b]['start_kind'], cases[b]['state']):
            group[root(b)] = root(a)
    out = {}
    for k in cases:
        out.setdefault(root(k), []).append(k)
    return list(out.values())


def decide(name, cases):
    T = trips(cases)
    print(f'\n== {name}: trips')
    items = []
    for g in T:
        c = cases[g[0]]
        items.append((c['start_kind'], c['state'], DATE[g[0][0]], tuple(sorted({k[0] for k in g}))))
        print('  ', ' + '.join(f'{k[0]}_{k[1]}' for k in g), '|', c['start_kind'], '|', c['state'], '| depth',
              ', '.join(f"{cases[k]['depth']:.1f}" for k in g), '| rate', ', '.join(f"{cases[k]['rate']:+.2f}" for k in g),
              '| call at', ', '.join(f"{cases[k]['t']:.2f}" for k in g))
    p = show('by trip', items)
    a, b, c, d = table(items)
    ok = True
    for day in ('20 May', '23 May'):
        sub = [x for x in items if x[2] == day]
        show(f'  {day}', sub)
        A, B, Cc, D = table(sub)
        if A + B and Cc + D and not A / (A + B) > Cc / (Cc + D):
            ok = False
    for tag in CLIPS:
        show(f'  tag {tag}', [x for x in items if tag in x[3]])
    perfect = 1 / comb(a + b + c + d, a + b)
    print(f'perfect split would give p={perfect:.4g}')
    v = 'NOT TESTABLE' if perfect > .05 else 'HELD' if a / (a + b) >= .8 and p <= .05 and ok else 'FAILED'
    print('decision:', v)
    show('by clip', [(c['start_kind'], c['state']) for c in cases.values()])


rows, cases = [], {}
for tag, nums in CLIPS.items():
    for num in nums:
        base = os.path.join(SRC, f'{tag}_Coda_{num}')
        L, dur = strength(base + '.flac')
        sh = sheet(base + '.xls')
        every = sorted(move(L, t) for _, ts in sh for t in ts)
        calls = []
        for foc, ts in sh:
            if foc == 1 and len(ts) >= 3:
                if ts[-1] > dur - 0.4:
                    print('  note: call too near the end, dropped', tag, num, ts[0]); continue
                calls.append(dict(start=ts[0], marks=ts, con=contrast(echo_row(L, [move(L, t) for t in ts], every))))
        calls.sort(key=lambda c: c['start'])
        got = []
        for i, c in enumerate(calls):
            if len(c['marks']) < 5:
                continue
            r = judge(i, calls)
            r.update(clip=f'{tag}_Coda_{num}', key=(tag, num), t=c['start'],
                     start_kind='fast' if c['marks'][4] - c['marks'][0] < 0.5 else 'slower')
            rows.append(r)
            if r['state'] in READ:
                got.append(r)
        if got:
            cases[(tag, num)] = dict(got[0], last_read=got[-1]['last'])

with open(OUT, 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['clip', 'start_s', 'start', 'state', 'depth_m', 'rate_m_per_s', 'mean_contrast'])
    fm = lambda x, n: '' if x is None else f'{x:.{n}f}'
    for r in rows:
        w.writerow([r['clip'], f"{r['t']:.4f}", r['start_kind'], r['state'], fm(r['depth'], 2), fm(r['rate'], 3), fm(r['mean'], 3)])

print('\nclip                calls>=5  states / first readable')
for tag, nums in CLIPS.items():
    for num in nums:
        rr = [r for r in rows if r['key'] == (tag, num)]
        cnt = {}
        for r in rr:
            cnt[(r['start_kind'], r['state'])] = cnt.get((r['start_kind'], r['state']), 0) + 1
        ms = [r['mean'] for r in rr if r['mean'] is not None]; ns = [r['null'] for r in rr if r['null'] is not None]
        print(f'{tag}_{num}', len(rr), '; '.join(f'{a} {b}: {n}' for (a, b), n in cnt.items()),
              f'| contrast {min(ms):.2f}-{max(ms):.2f}, copies {min(ns):.2f}-{max(ns):.2f}' if ms else '')
main = {k: v for k, v in cases.items() if k not in DOUBT}
decide('MAIN', main)
show('by call', [(r['start_kind'], r['state']) for r in rows if r['state'] in READ and r['key'] not in DOUBT])
decide('WITH THE TWO UNCERTAIN CLIPS', cases)
show('by call', [(r['start_kind'], r['state']) for r in rows if r['state'] in READ])
print('\nfast calls not read:')
for r in rows:
    if r['start_kind'] == 'fast' and r['state'] not in READ:
        print('  ', r['clip'], f"{r['t']:.2f}", r['state'], 'calls', r['n'], 'contrast', r['mean'], 'copies', r['null'])
print('\nmovement before the call (cases):')
for k, c in cases.items():
    print('  ', k, c['start_kind'], c['state'], 'before', None if c['before'] is None else round(c['before'], 2))
for nm, R in (('cases', list(main.values())), ('calls', [r for r in rows if r['state'] in READ and r['key'] not in DOUBT])):
    q = [r for r in R if r['before'] is not None]
    print(nm, 'movement forecast right', sum((r['before'] >= .5) == (r['state'] == 'deeper') for r in q), 'of', len(q),
          '; start right on the same', sum((r['start_kind'] == 'fast') == (r['state'] == 'deeper') for r in q))
