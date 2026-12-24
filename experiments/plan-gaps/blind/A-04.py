"""Usage: calc.py DATA_DIR. Joint departures of sw16_133a/b and codas around them."""
import sys, json, numpy as np, pandas as pd, scipy.io as sio
D = sys.argv[1]; OFF = 109.28            # time on a = time on b + OFF

def load(name, clean=True):
    m = sio.loadmat(f'{D}/S06/{name}.mat'); p = m['p'].ravel().copy(); fs = float(m['fs'].ravel()[0])
    if clean:
        bad = p < -2; j = np.abs(np.diff(p)) > 2.5; bad[1:] |= j; bad[:-1] |= j
        k = int(round(fs)); bad = np.convolve(bad, np.ones(2*k+1), 'same') > 0.5
        i = np.arange(len(p)); p[bad] = np.interp(i[bad], i[~bad], p[~bad])
    return p, fs

def runs(mask):
    e = np.diff(np.r_[0, mask.astype(int), 0]); return list(zip(np.where(e == 1)[0], np.where(e == -1)[0]-1))

def periods(p, fs, off, surf):
    """surface periods between dives below 200 m: start, end, start known, dive follows"""
    up = np.where(p < surf)[0]; cuts = [0]
    for a, b in runs(p >= surf):
        if p[a:b+1].max() > 200: cuts.append((a+b)//2)
    ends = cuts[1:] + [len(p)]; out = []
    for i, (a, b) in enumerate(zip(cuts, ends)):
        u = up[(up >= a) & (up < b)]
        if len(u): out.append(dict(s=u[0]/fs+off, e=u[-1]/fs+off, known=i > 0 or u[0] > 0, dive=b < len(p)))
    return out

def analyse(clean=True, surf=10, total=False, either=False, by_dep=False, tog=60):
    pa, fa = load('sw16_133aprh10', clean); pb, fb = load('sw16_133bprh13', clean)
    t = pd.read_csv(D+'/S19A/dswp-2014-2016-retagged-maor-2025.csv', low_memory=False)
    ca = t.TsTo[t.Tag == 'sw133a'].values; cb = t.TsTo[t.Tag == 'sw133b'].values + OFF
    codas = np.sort(np.r_[ca, cb]); lo, hi = codas[0], codas[-1]
    A = periods(pa, fa, 0, surf); B = periods(pb, fb, OFF, surf)
    g = np.arange(OFF, min((len(pa)-1)/fa, (len(pb)-1)/fb+OFF), .1)      # common 10 Hz grid
    both = (np.interp(g, np.arange(len(pa))/fa, pa) < surf) & (np.interp(g, np.arange(len(pb))/fb+OFF, pb) < surf)
    R = [(g[a], g[b]) for a, b in runs(both)]
    n = dict(codas_a=len(ca), codas_b=len(cb), first_coda=lo, last_coda=hi, periods_a=len(A), periods_b=len(B),
             overlap_under_60s=0, meetings=0, no_dive_after=0, unknown_beginning=0, outside_coda_hours=0, kept=0)
    rows = []
    for a in A:
        for b in B:
            s, e = max(a['s'], b['s']), min(a['e'], b['e'])
            if e <= s: continue
            L = [min(y, e)-max(x, s) for x, y in R if min(y, e) > max(x, s)]
            if not L or (sum(L) if total else max(L)) < 60-1e-6: n['overlap_under_60s'] += 1; continue
            n['meetings'] += 1; last = max(a['e'], b['e'])
            r = dict(start=s, dep_a=a['e'], dep_b=b['e'], first='a' if a['e'] < b['e'] else 'b', gap=abs(a['e']-b['e']))
            known = (a['known'] and b['known']) if either else (s > OFF+1e-6)
            out = (e < lo-600 or e > hi+600) if by_dep else (last < lo-600 or s > hi+600)
            r['joint'] = bool(r['gap'] <= tog)
            r['before120'] = int(((codas >= e-120) & (codas < e)).sum())
            r['after120'] = int(((codas >= e) & (codas <= e+120)).sum())
            q = codas[codas < e]; w = codas[codas >= e]
            r['last_coda_before'] = e-q[-1] if len(q) else None; r['next_coda_after'] = w[0]-e if len(w) else None
            r['status'] = ('no_dive_after' if not (a['dive'] and b['dive']) else 'unknown_beginning' if not known
                           else 'outside_coda_hours' if out else 'kept')
            n[r['status']] += 1; rows.append(r)
    K = [r for r in rows if r['status'] == 'kept']; J = [r for r in K if r['joint']]; P = [r for r in K if not r['joint']]
    n.update(joint=len(J), apart=len(P), joint_with_coda_before=sum(r['before120'] > 0 for r in J),
             joint_with_coda_after=sum(r['after120'] > 0 for r in J), apart_with_coda_after=sum(r['after120'] > 0 for r in P),
             apart_with_coda_before=sum(r['before120'] > 0 for r in P))
    if len(J) < 2: v = 'no verdict (fewer than two joint departures)'
    else:
        sj = n['joint_with_coda_after']/len(J); sp = n['apart_with_coda_after']/len(P) if P else None
        v = ('P1 ' + ('fails' if n['joint_with_coda_before'] else 'holds') + '; P2 ' +
             ('fails' if sj < .5 else 'undefined, no apart stays' if sp is None else 'holds' if sj > sp else 'fails'))
    return n, rows, v

if __name__ == '__main__':
    f = lambda o: json.dumps(o, default=float)
    rnd = lambda d: {k: round(float(x), 2) if isinstance(x, float) else x for k, x in d.items()}
    n, rows, v = analyse(); print(f(rnd(n))); [print(f(rnd(r))) for r in rows]; print('VERDICT:', v)
    for name, kw in dict(raw_pressure=dict(clean=False), total_minute=dict(total=True), either_unknown=dict(either=True),
                         hours_by_departure=dict(by_dep=True), surf5=dict(surf=5), surf25=dict(surf=25), tog30=dict(tog=30), tog120=dict(tog=120)).items():
        m, _, w = analyse(**kw)
        print(name, {k: m[k] for k in ('meetings', 'no_dive_after', 'unknown_beginning', 'outside_coda_hours', 'kept', 'joint', 'apart', 'joint_with_coda_before', 'joint_with_coda_after', 'apart_with_coda_after')}, w)
