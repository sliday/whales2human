"""Packet 01. Usage: python -I calc.py DATA_DIR. Rule numbers refer to choices.md."""
import sys, os, json
import numpy as np, pandas as pd
D = sys.argv[1]; W = os.path.dirname(os.path.abspath(__file__))
TAGS = {'sw106a': '2014-04-16', 'sw114b': '2014-04-24', 'sw119a': '2014-04-29', 'sw061b': '2015-03-02', 'sw078a': '2015-03-19', 'sw085a': '2015-03-26', 'sw090a': '2015-03-31'}
REL = {'sw061b': 26830, 'sw078a': 35600, 'sw085a': 34260, 'sw090b': 32485, 'sw106a': 30655, 'sw106b': 32175, 'sw114b': 23390, 'sw119a': 33470, 'sw119b': 31620}
d = pd.read_csv(D + '/S01/sperm-whale-dialogues.csv'); ICI = d[['ICI%d' % i for i in range(1, 29)]].values
rows = [dict(i=i, rec=r.REC, tag=r.REC[:6], n=r.nClicks, w=r.Whale, t=r.TsTo, g=ICI[i, :max(r.nClicks - 1, 0)]) for i, r in enumerate(d.itertuples())]
for r in rows:
    r['c'] = r['t'] + np.r_[0, np.cumsum(r['g'])]; r['five'] = r['n'] >= 5 and (r['g'][:4] > 0).all(); r['t5'] = r['c'][4] if r['n'] >= 5 else np.nan
def flagged(b):                                                            # rule 9
    return any(o['w'] == 1 and o['tag'] != b['tag'] and o['tag'][:5] == b['tag'][:5] and o['n'] == b['n'] and (np.abs(o['g'] - b['g']) < .002).all() for o in rows)
def shp(r): x = np.log(r['g'][:4]); return x - x.mean()
def dist(a, b): return float(np.sqrt(np.mean((a - b)**2)))

issues, exc, tgt = [], {}, {}
def no(k, dct=exc): dct[k] = dct.get(k, 0) + 1
for tag, date in TAGS.items():
    lim = REL.get(tag, np.inf) - 30
    for rec in sorted({r['rec'] for r in rows if r['tag'] == tag}):
        R = sorted([r for r in rows if r['rec'] == rec], key=lambda r: r['t']); used = set()
        tied = lambda x: any(o is not x and abs(o['t'] - x['t']) < 1e-6 for o in R)
        for A in R:
            if A['w'] != 2: continue
            no('role-2 marks')
            if not A['five']: no('A under five clicks'); continue
            pa = [r for r in R if r['w'] == 2 and r['t'] < A['t']]; pb = [r for r in R if r['w'] == 1 and r['t'] < A['t']]
            if not pa or A['t'] - pa[-1]['t'] > 30: no('no A0 in 30 s'); continue
            if len(pb) < 2 or A['t'] - pb[-2]['t'] > 30: no('no B0 and B1 in 30 s'); continue
            A0, B0, B1 = pa[-1], pb[-1], pb[-2]; H = (A0, B0, B1)
            if not all(h['five'] and h['t5'] <= A['t'] for h in H): no('history without five clicks by A'); continue
            if tied(A) or any(tied(h) for h in H): no('tied start'); continue
            if any(o is not A and A['t'] <= o['t'] <= A['t5'] for o in R): no('other start in the prefix'); continue
            if any(o is not A and np.abs(o['c'][:, None] - A['c'][:5]).min() <= .002 for o in R): no('click within 2 ms'); continue
            if A['t5'] >= lim: no('release'); continue
            if flagged(B0) or flagged(B1): no('B history flagged across tags'); continue
            if B0['i'] in used: no('not the first cue for B0'); continue
            used.add(B0['i'])
            sA, s0, b0, b1 = shp(A), shp(A0), shp(B0), shp(B1); so = dist(np.sort(sA), np.sort(s0))
            pre = [o for o in R if o is not A and A['t'] - 30 <= o['t'] < A['t']]
            x = np.r_[[np.log(q['g'][:4].sum()) for q in (A, A0, B0, B1)], sA, b0, b1, np.sort(sA), np.sort(s0), A['t'] - A0['t'], A['t'] - B0['t'], B0['t'] - B1['t'], dist(b0, b1), so, len(pre), sum(o['w'] == 1 for o in pre)]
            q = dict(date=date, rec=rec, t=A['t'], x=x, cue=max(0., dist(sA, s0) - so), past=dist(b0, b1), y=np.nan, lat=np.nan, comp=0); issues.append(q)
            N = [r for r in R if r['w'] == 1 and r['t'] > A['t5']]
            if not N: no('no follow-up: none in REC', tgt); continue
            N = N[0]; lat = N['t'] - A['t5']
            if lat > 10 + 1e-9: no('no follow-up: after 10 s', tgt); continue
            if lat < .25 - 1e-9: no('early start', tgt); continue
            if not N['five']: no('short target', tgt); continue
            if tied(N): no('tied target', tgt); continue
            if N['t5'] >= lim: no('target past release bound', tgt); continue
            if flagged(N): no('target flagged across tags', tgt); continue
            no('scored', tgt); q.update(y=dist(shp(N), b0), lat=lat, comp=sum(o['w'] != 1 and A['t5'] < o['t'] < N['t'] for o in R))

S = [q for q in issues if not np.isnan(q['y'])]
def wts(dates): return np.array([1 / (len(set(dates)) * dates.count(x)) for x in dates])
def ridge(X, y, w, Xt, lam=.2):                                            # rules 14, 15
    m = w @ X; s = np.sqrt(w @ (X - m)**2); k = s > 1e-12; s = np.where(k, s, 1)
    Z, Zt = (X - m) / s * k, (Xt - m) / s * k; my = w @ y
    b = np.linalg.solve(Z.T @ (Z * w[:, None]) + lam * np.eye(Z.shape[1]), Z.T @ (w * (y - my)))
    return np.maximum(0, my + Zt @ b), b
def wmed(y, w): o = np.argsort(y); return y[o][np.searchsorted(np.cumsum(w[o]), .5 - 1e-12)]
def lodo(Q, cue):                                                          # rule 16
    X = np.array([q['x'] for q in Q]); y = np.array([q['y'] for q in Q]); dt = [q['date'] for q in Q]; out = {}
    for h in sorted(set(dt)):
        te = np.array([x == h for x in dt]); tr = ~te; w = wts([x for x in dt if x != h]); c = np.asarray(cue)[:, None]
        p0, _ = ridge(X[tr], y[tr], w, X[te]); p1, b = ridge(np.c_[X, c][tr], y[tr], w, np.c_[X, c][te])
        e = lambda p: float(np.mean(np.abs(p - y[te])))
        out[h] = dict(n=int(te.sum()), context=e(p0), cue=e(p1), zero=e(0), median=e(wmed(y[tr], w)), coef=float(b[-1]))
    mean = {k: float(np.mean([v[k] for v in out.values()])) for k in ('context', 'cue', 'zero', 'median')}
    return out, mean

if __name__ == '__main__':
    print('exclusions', exc); print('targets', tgt)
    by = {}
    for q in issues: by.setdefault(q['date'], [0, 0]); by[q['date']][0] += 1; by[q['date']][1] += not np.isnan(q['y'])
    print('issues', len(issues), 'scored', len(S), 'by date [issues, scored]', by, 'with a competing mark', sum(q['comp'] > 0 for q in S))
    f, m = lodo(S, [q['cue'] for q in S]); print(pd.DataFrame(f).T.to_string()); print('EQUAL-DATE', m, 'gain %', 100 * (1 - m['cue'] / m['context']))
    big = max(f, key=lambda k: f[k]['n']); q = [s for s in S if s['date'] != big]; _, mb = lodo(q, [s['cue'] for s in q]); print('without', big, mb)
    recs = {}
    for q in sorted(issues, key=lambda q: q['t']): recs.setdefault(q['rec'], []).append(q)
    for L in recs.values():
        for k, q in enumerate(L): q['mv'] = len(L) > 1; q['f'] = L[k - 1]['cue']; q['b'] = L[(k + 1) % len(L)]['cue']
    M = [q for q in S if q['mv']]; md = len({q['date'] for q in M}); print('movable', len(M), 'dates', md)
    sh = {k: lodo(M, [q[k] for q in M])[1] for k in ('cue', 'f', 'b')} if md > 1 else {}; print('shift controls', sh)
    sub = {}
    for nm, Q in {'0.5 s guard': [q for q in S if q['lat'] >= .5], 'no intervening start': [q for q in S if not q['comp']]}.items():
        sub[nm] = dict(n=len(Q), **(lodo(Q, [q['cue'] for q in Q])[1] if len({q['date'] for q in Q}) > 1 else {})); print(nm, sub[nm])
    n, nd = len(S), len(f)
    chk = {'30 turns on 5 dates': n >= 30 and nd >= 5, '5% lower error': m['cue'] <= .95 * m['context'], 'beats simple': m['cue'] < min(m['zero'], m['median']), 'positive coefficient on most dates': sum(v['coef'] > 0 for v in f.values()) > nd / 2,
           'gain on most dates': sum(v['cue'] < v['context'] for v in f.values()) > nd / 2, 'gain without largest date': mb['cue'] < mb['context'], '15 movable on 3 dates': len(M) >= 15 and md >= 3, 'beats both shifts': bool(sh) and sh['cue']['cue'] < min(sh['f']['cue'], sh['b']['cue'])}
    v = 'exploratory candidate' if all(chk.values()) else 'inconclusive' if not (chk['30 turns on 5 dates'] and chk['15 movable on 3 dates']) else 'retired (not supported)'
    print(chk, '\nVERDICT', v)
    json.dump(dict(counts=dict(issues=len(issues), scored_turns=n, by_date_issues_scored=by, cue_exclusions=exc, target_outcomes=tgt, scored_with_competing_mark=sum(q['comp'] > 0 for q in S), movable_scored=len(M), movable_dates=md),
        scores=dict(equal_date_error_context=m['context'], equal_date_error_with_cue=m['cue'], error_repeat_B0=m['zero'], error_training_median=m['median'], gain_percent=100 * (1 - m['cue'] / m['context']), by_date=f, without_largest_date={big: mb}, shift_controls=sh, subsets=sub),
        checks={k: bool(x) for k, x in chk.items()}, verdict=v, verdict_reason='Failed: ' + ', '.join(k for k, x in chk.items() if not x), blocked=None, saw_published_result=False), open(W + '/result.json', 'w'), indent=1, default=float)
