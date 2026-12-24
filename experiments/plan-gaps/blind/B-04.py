"""Blind recalculation, packet 04. Usage: python -I calc.py DATA_DIR"""
import sys, json, numpy as np, pandas as pd, scipy.io as sio
from scipy.ndimage import median_filter
D = sys.argv[1]; OFF = 109.28            # time_a = time_b + OFF
FILES = {'a': ('sw16_133aprh10.mat', 0.0), 'b': ('sw16_133bprh13.mat', OFF)}

def depth(w, clean=True):
    f, off = FILES[w]
    m = sio.loadmat(f'{D}/S06/{f}', variable_names=['p', 'fs'])
    p = m['p'].ravel().astype(float); fs = m['fs'].item(); i = np.arange(len(p))
    if clean:
        bad = p < -5
        j = np.abs(np.diff(p)) * fs > 10
        bad[1:] |= j; bad[:-1] |= j
        p = median_filter(np.interp(i, i[~bad], p[~bad]), int(5 * fs) | 1)
    return i / fs + off, p

def runs(mask):
    e = np.flatnonzero(np.diff(np.r_[0, mask.astype(int), 0]))
    return list(zip(e[::2], e[1::2]))     # half-open

def stays(t, p, surf=10., deep=200., anydip=False):
    """list of (start, leave, start_known, dive_known)"""
    dr = [(i, j, p[i:j].max() > deep) for i, j in runs(p >= surf)]
    cuts = [r for r in dr if r[2] or anydip]
    out = []; s = 0; known = False
    for i, j, isdeep in cuts:
        if i > s: out.append((t[s], t[i-1], known, isdeep))
        s = j; known = True
    if s < len(p): out.append((t[s], t[-1], known, False))
    return out

def coda_times():
    d = pd.read_csv(f'{D}/S19A/dswp-2014-2016-retagged-maor-2025.csv', low_memory=False)
    return {w: np.sort(d.TsTo[d.Tag == 'sw133'+w].to_numpy(float)) + FILES[w][1] for w in 'ab'}

def analyse(clean=True, total=False, anydip=False, by_departure=False, keep_unknown=False, pertag=False, surf=10., tog=60.):
    dep = {w: depth(w, clean) for w in 'ab'}
    S = {w: stays(*dep[w], surf=surf, anydip=anydip) for w in 'ab'}
    c = coda_times(); allc = np.sort(np.r_[c['a'], c['b']])
    spans = [(c[w][0], c[w][-1]) for w in 'ab'] if pertag else [(allc[0], allc[-1])]
    g = np.arange(0, max(dep[w][0][-1] for w in 'ab'), .1)
    up = np.ones(len(g), bool)
    for w in 'ab':
        t, p = dep[w]; up &= np.interp(g, t, p, left=999, right=999) < surf
    rows = []; cnt = dict(overlaps=0, under_60s=0, no_final_dive=0, unknown_start=0, outside_hours=0, scored=0)
    for a in S['a']:
        for b in S['b']:
            s, e = max(a[0], b[0]), min(a[1], b[1])
            if e <= s: continue
            cnt['overlaps'] += 1
            u = up[(g >= s) & (g <= e)]
            L = u.sum()*.1 if total else max([(j-i)*.1 for i, j in runs(u)], default=0)
            later = max((a, b), key=lambda x: x[0])
            n = lambda lo, hi: int(((allc >= lo) & (allc <= hi)).sum())
            x0 = e if by_departure else s
            out = all(x0 > hi+600 or e < lo-600 for lo, hi in spans)
            why = ('under_60s' if L < 60 else 'no_final_dive' if not (a[3] and b[3]) else
                   'unknown_start' if not later[2] and not keep_unknown else 'outside_hours' if out else 'scored')
            cnt[why] += 1
            rows.append(dict(status=why, start=round(s,1), leave_a=round(a[1],1), leave_b=round(b[1],1),
                 gap_s=round(abs(a[1]-b[1]),1), first='a' if a[1] < b[1] else 'b', joint=bool(abs(a[1]-b[1]) <= tog),
                 both_up_s=round(float(L),1), codas_before=int(((allc >= e-120) & (allc < e)).sum()),
                 codas_after=int(((allc > e) & (allc <= e+120)).sum()), codas_in_stay=n(s, e)))
    sc = [r for r in rows if r['status'] == 'scored']; J = [r for r in sc if r['joint']]; A = [r for r in sc if not r['joint']]
    share = lambda R, k: [sum(r[k] > 0 for r in R), len(R)]
    res = dict(counts=cnt, joint=len(J), apart=len(A), joint_before=share(J,'codas_before'), apart_before=share(A,'codas_before'),
               joint_after=share(J,'codas_after'), apart_after=share(A,'codas_after'))
    if len(J) < 2: res['verdict'] = 'no verdict (<2 joint)'
    else:
        ja, aa = res['joint_after'], res['apart_after']; q = ja[0]/ja[1]
        p2 = 'fails' if q < .5 else 'comparison impossible' if not A else 'holds' if q > aa[0]/aa[1] else 'fails'
        res['verdict'] = f"P1 {'fails' if res['joint_before'][0] else 'holds'}; P2 {p2}"
    return res, rows, S, spans

if __name__ == '__main__':
    res, rows, S, spans = analyse()
    print('coda span', spans)
    for w in 'ab': print('stays', w, [(round(float(x[0])), round(float(x[1])), x[2], bool(x[3])) for x in S[w]])
    for r in rows: print(r)
    print('MAIN', json.dumps(res))
    for k in [dict(clean=False), dict(total=True), dict(anydip=True), dict(by_departure=True), dict(keep_unknown=True),
              dict(pertag=True), dict(surf=5.), dict(surf=25.), dict(tog=30.), dict(tog=120.)]:
        print(k, json.dumps(analyse(**k)[0]))
