"""T-1405 leads on pair 133a/133b. Usage: calc.py DATA_DIR. Common clock = 133a; b + 109.28 s."""
import sys, json, numpy as np, pandas as pd, scipy.io as sio
from scipy.ndimage import median_filter
D = sys.argv[1]
OFF = {'a': 0.0, 'b': 109.28}
FILES = {'a': 'sw16_133aprh10.mat', 'b': 'sw16_133bprh13.mat'}
tab = pd.read_csv(D + '/S19A/dswp-2014-2016-retagged-maor-2025.csv', low_memory=False)
codas = np.sort(np.concatenate([tab.TsTo[tab.Tag == 'sw133' + k].values + OFF[k] for k in 'ab']))
LO, HI = codas[0], codas[-1]
RAW = {}
for k in 'ab':
    m = sio.loadmat(D + '/S06/' + FILES[k], variable_names=['p', 'fs'])
    p, fs = m['p'].ravel(), float(m['fs'].item())
    RAW[k] = (p, median_filter(p, size=int(11 * fs) | 1, mode='reflect'), fs)

def periods(p, fs, off, surf):
    """(start, last moment up, start known, ends in deep dive)"""
    t = np.arange(len(p)) / fs + off
    deep = p > 200
    edges = np.flatnonzero(np.diff(np.r_[0, (~deep).astype(int), 0]))
    out = []
    for i, j in zip(edges[::2], edges[1::2]):          # stretch between deep dives [i, j)
        up = np.flatnonzero(p[i:j] < surf)
        if len(up):
            out.append((t[i + up[0]], t[i + up[-1]], (i + up[0]) > 0, j < len(p)))
    return out

def run(clean=True, surf=10, total=False, begin='later', aside='stay', tog=60):
    P = {k: RAW[k][1 if clean else 0] for k in 'ab'}
    per = {k: periods(P[k], RAW[k][2], OFF[k], surf) for k in 'ab'}
    # both up, sampled at 10 Hz on the common clock
    g = np.arange(OFF['b'], min(len(P[k]) / RAW[k][2] + OFF[k] for k in 'ab') - .2, .1)
    both = np.ones(len(g), bool)
    for k in 'ab':
        both &= P[k][np.round((g - OFF[k]) * RAW[k][2]).astype(int)] < surf
    n = dict(overlaps=0, under_60s=0, no_dive=0, unknown_beginning=0, set_aside=0); rows = []
    for a in per['a']:
        for b in per['b']:
            s, e = max(a[0], b[0]), min(a[1], b[1])
            if e <= s: continue
            n['overlaps'] += 1
            x = both[(g >= s) & (g <= e)].astype(int)
            ed = np.flatnonzero(np.diff(np.r_[0, x, 0]))
            up = x.sum() / 10 if total else (max(ed[1::2] - ed[::2]) / 10 if len(ed) else 0)
            if up < 60: n['under_60s'] += 1; continue
            if not (a[3] and b[3]): n['no_dive'] += 1; continue
            later = a if a[0] >= b[0] else b
            known = {'later': later[2], 'either': a[2] and b[2], 'keep': True}[begin]
            r = dict(start=s, dep_a=a[1], dep_b=b[1], first=e, gap=abs(a[1] - b[1]), longest_both_up=up)
            r['joint'] = bool(r['gap'] <= tog)
            r['before'] = int(((codas >= e - 120) & (codas < e)).sum())
            r['after'] = int(((codas > e) & (codas <= e + 120)).sum())
            q = codas - e
            r['last_coda_before_s'] = float(-q[q < 0].max()) if (q < 0).any() else None
            r['next_coda_after_s'] = float(q[q > 0].min()) if (q > 0).any() else None
            if not known: r['status'] = 'unknown beginning'; n['unknown_beginning'] += 1
            elif e < LO - 600 or (s if aside == 'stay' else e) > HI + 600:
                r['status'] = 'set aside'; n['set_aside'] += 1
            else: r['status'] = 'scored'
            rows.append({k: (round(v, 1) if isinstance(v, float) else v) for k, v in r.items()})
    S = [r for r in rows if r['status'] == 'scored']
    J, A = [r for r in S if r['joint']], [r for r in S if not r['joint']]
    n.update(stays_both_up=len(rows), scored=len(S), joint=len(J), apart=len(A),
             joint_coda_before=sum(r['before'] > 0 for r in J), joint_coda_after=sum(r['after'] > 0 for r in J),
             apart_coda_before=sum(r['before'] > 0 for r in A), apart_coda_after=sum(r['after'] > 0 for r in A))
    if len(J) < 2: v1 = v2 = 'no verdict'
    else:
        v1 = 'fails' if n['joint_coda_before'] else 'stands'
        sj = n['joint_coda_after'] / len(J)
        if sj < .5: v2 = 'fails'
        elif not A: v2 = 'undecided (no apart departures)'
        else: v2 = 'stands' if sj > n['apart_coda_after'] / len(A) else 'fails'
    return n, v1, v2, rows, per

if __name__ == '__main__':
    n, v1, v2, rows, per = run()
    print('codas a, b:', *(int((tab.Tag == 'sw133' + k).sum()) for k in 'ab'), 'span %.1f to %.1f s' % (LO, HI))
    for k in 'ab': print('periods up', k, [(round(float(x[0])), round(float(x[1])), bool(x[2]), bool(x[3])) for x in per[k]])
    print(json.dumps(n, indent=1)); print('P1', v1, '| P2', v2)
    for r in rows: print(r)
    print('\nsensitivity')
    for name, kw in {'raw pressure': dict(clean=False), 'total minute': dict(total=True), 'either start unknown': dict(begin='either'),
                     'keep unknown': dict(begin='keep'), 'aside by departure': dict(aside='dep'), 'surface 5 m': dict(surf=5),
                     'surface 25 m': dict(surf=25), 'together 30 s': dict(tog=30), 'together 120 s': dict(tog=120)}.items():
        m, a, b, _, _ = run(**kw); print(name, m, a, '|', b)
