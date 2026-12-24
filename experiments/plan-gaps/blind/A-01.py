"""Packet 01: gap reordering. usage: python -I calc.py DATA_FOLDER"""
import sys, os, json
import numpy as np, pandas as pd
from collections import Counter, defaultdict
from scipy.stats import spearmanr

TAGS = ['sw106a','sw114b','sw119a','sw061b','sw078a','sw085a','sw090a']
REL = dict(sw061b=26830, sw078a=35600, sw085a=34260, sw090b=32485, sw106a=30655, sw106b=32175,
           sw114b=23390, sw119a=33470, sw119b=31620)
d = pd.read_csv(os.path.join(sys.argv[1], 'S01', 'sperm-whale-dialogues.csv'))
d['tag'] = d.REC.str[:6]
ICI = d[[f'ICI{k}' for k in range(1, 29)]].to_numpy()

class Row: pass
rows = []
for i, (rec, n, w, t, tag) in enumerate(zip(d.REC, d.nClicks, d.Whale, d.TsTo, d.tag)):
    r = Row(); r.i, r.rec, r.n, r.w, r.t, r.tag = i, rec, int(n), int(w), float(t), tag
    r.g = ICI[i, :n-1]; r.clicks = r.t + np.r_[0, np.cumsum(r.g)]
    r.c5 = r.clicks[4] if n >= 5 else None
    rows.append(r)

def shape(r): x = np.log(r.g[:4]); return x - x.mean()
rms = lambda a, b: float(np.sqrt(np.mean((a-b)**2)))

def flags(any_role):
    f = set()
    for tag in TAGS:
        others = [r for r in rows if r.tag != tag and r.tag[2:5] == tag[2:5] and (any_role or r.w == 1)]
        by = defaultdict(list)
        for r in others: by[r.n].append(r.g)
        for r in rows:
            if r.tag == tag and r.w == 1 and r.n >= 2 and by[r.n]:
                if (np.abs(np.array(by[r.n]) - r.g).max(1) < 0.002).any(): f.add(r.i)
    return f

def build(min_gap=0.0, tie_all=True, any_role=False, compete_excl=False):
    ok5 = lambda r: r.n >= 5 and (r.g[:4] > 0).all() and (r.g[:4] >= min_gap).all()
    F = flags(any_role); C = Counter(); T = Counter(); issues = []
    for tag in TAGS:
        bound = REL.get(tag, np.inf) - 30
        recs = defaultdict(list)
        for r in rows:
            if r.tag == tag: recs[r.rec].append(r)
        for rec, R in recs.items():
            st = np.array([r.t for r in R]); ntie = Counter(st); used = set()
            for a in R:
                if a.w != 2: continue
                C['role-2 marks'] += 1
                def why():
                    if not ok5(a): return 'A shorter than five clicks', None
                    if a.c5 >= bound: return 'at or after release buffer', None
                    pa = [r for r in R if r.w == 2 and r.t < a.t]; pb = [r for r in R if r.w == 1 and r.t < a.t]
                    if ntie[a.t] > 1: return 'tied start', None
                    if not pa or pa[-1].t < a.t-30: return 'no prior A within 30 s', None
                    if len(pb) < 2 or pb[-2].t < a.t-30: return 'fewer than two prior B within 30 s', None
                    a0, b1, b0 = pa[-1], pb[-2], pb[-1]
                    if not all(ok5(x) for x in (a0, b0, b1)): return 'short history coda', None
                    if any(x.c5 > a.t for x in (a0, b0, b1)): return 'history not complete by A start', None
                    if tie_all and any(ntie[x.t] > 1 for x in (a0, b0, b1)): return 'tied start', None
                    if any(r is not a and a.t <= r.t <= a.c5 for r in R): return 'other start during A prefix', None
                    for r in R:
                        if r is not a and np.abs(r.clicks[:, None] - a.clicks[None, :5]).min() <= 0.002:
                            return 'click within 2 ms of A prefix', None
                    if b0.i in F or b1.i in F: return 'B history flagged by cross-tag screen', None
                    if b0.i in used: return 'later A for the same B0', None
                    return None, (a0, b0, b1)
                reason, h = why()
                if reason: C[reason] += 1; continue
                a0, b0, b1 = h; used.add(b0.i)
                s = Row(); s.tag, s.rec, s.t = tag, rec, a.t
                sA, sA0, sB0, sB1 = map(shape, (a, a0, b0, b1))
                sortd = rms(np.sort(sA), np.sort(sA0)); s.cue = max(0.0, rms(sA, sA0) - sortd); s.past = rms(sB0, sB1)
                win = [r for r in R if r is not a and a.t-30 <= r.t < a.t]
                s.x = np.r_[[np.log(z.g[:4].sum()) for z in (a, a0, b0, b1)], sA, sB0, sB1, np.sort(sA), np.sort(sA0),
                            a.t-a0.t, a.t-b0.t, b0.t-b1.t, s.past, sortd, len(win), sum(r.w == 1 for r in win)]
                s.y = None; issues.append(s)
                nb = next((r for r in R if r.w == 1 and r.t > a.c5), None)
                if nb is None: T['no later B in excerpt'] += 1; continue
                s.delay = nb.t - a.c5
                if s.delay > 10: T['next B later than 10 s'] += 1; continue
                if s.delay < 0.25: T['early start under 0.25 s'] += 1; continue
                if not ok5(nb): T['short target'] += 1; continue
                if ntie[nb.t] > 1: T['tied target'] += 1; continue
                if nb.c5 >= bound: T['incomplete within release bound'] += 1; continue
                if nb.i in F: T['target flagged by cross-tag screen'] += 1; continue
                s.interv = any(a.c5 < r.t < nb.t for r in R)
                s.comp = any(r is not nb and (nb.t <= r.t <= nb.c5 or np.abs(r.clicks[:, None]-nb.clicks[None, :5]).min() <= .002) for r in R)
                if compete_excl and s.comp: T['competing mark in target'] += 1; continue
                s.y = rms(shape(nb), sB0)
    return issues, C, T

def weights(g, total):
    c = Counter(g); w = np.array([1/(len(c)*c[k]) for k in g]); return w*len(g) if total == 'n' else w
def ridge(X, y, w, Xt, lam=0.2):
    W = w/w.sum(); m = W@X; sd = np.sqrt(W@(X-m)**2); k = sd > 1e-12; inv = np.where(k, 1/np.where(k, sd, 1), 0)
    Z = (X-m)*inv; ym = W@y
    b = np.linalg.solve(Z.T@(Z*w[:, None]) + lam*np.eye(Z.shape[1]), Z.T@(w*(y-ym)))
    return np.maximum(0, ym + (Xt-m)*inv@b), b
def wmed(y, w):
    o = np.argsort(y); y = y[o]; c = np.cumsum(w[o])/w.sum(); i = np.searchsorted(c, 0.5-1e-12)
    return (y[i]+y[i+1])/2 if abs(c[i]-.5) < 1e-12 and i+1 < len(y) else y[i]

def cv(S, cues, total='1'):
    """leave-one-date-out absolute errors; cues: name -> vector"""
    g = np.array([s.tag for s in S]); y = np.array([s.y for s in S]); X = np.array([s.x for s in S])
    E = {k: np.full(len(S), np.nan) for k in ['context', 'zero', 'median', *cues]}; coef = defaultdict(dict)
    for h in dict.fromkeys(g):
        te = g == h; tr = ~te; w = weights(list(g[tr]), total)
        E['zero'][te] = y[te]; E['median'][te] = np.abs(y[te]-wmed(y[tr], w))
        E['context'][te] = np.abs(y[te]-ridge(X[tr], y[tr], w, X[te])[0])
        for k, c in cues.items():
            p, b = ridge(np.c_[X, c][tr], y[tr], w, np.c_[X, c][te]); E[k][te] = np.abs(y[te]-p); coef[k][h] = float(b[-1])
    D = {k: {h: float(v[g == h].mean()) for h in dict.fromkeys(g)} for k, v in E.items()}
    return {k: float(np.mean(list(v.values()))) for k, v in D.items()}, D, coef

def analyse(issues, total='1', strict_sort=False, full=True):
    S = [s for s in issues if s.y is not None]; g = [s.tag for s in S]; out = dict(issues=len(issues), scored=len(S), dates=len(set(g)))
    if len(set(g)) < 3: return out
    M, Dd, coef = cv(S, {'cue': np.array([s.cue for s in S])}, total); out.update(errors=M, gain_pct=100*(1-M['cue']/M['context']))
    if not full: return out
    gain = {h: Dd['context'][h]-Dd['cue'][h] for h in Dd['cue']}
    out.update(per_date_n=dict(Counter(g)), per_date_errors=Dd, per_date_gain=gain, coef=dict(coef['cue']))
    big = Counter(g).most_common(1)[0][0]; S2 = [s for s in S if s.tag != big]
    M2, _, _ = cv(S2, {'cue': np.array([s.cue for s in S2])}, total); out['without_largest'] = dict(date=big, gain=M2['context']-M2['cue'], errors=M2)
    # shifts
    by = defaultdict(list)
    for s in issues: by[s.rec].append(s)
    tied = set(d[d.duplicated(['REC', 'TsTo'], keep=False)].REC); mv = []
    for rec, L in by.items():
        L.sort(key=lambda s: s.t)
        if len(L) < 2 or (strict_sort and rec in tied): continue
        for i, s in enumerate(L):
            s.f, s.b = L[i-1].cue, L[(i+1) % len(L)].cue
            if s.y is not None: mv.append(s)
    out['movable'] = dict(n=len(mv), dates=len({s.tag for s in mv}))
    if out['movable']['dates'] >= 3:
        out['movable']['errors'] = cv(mv, {'cue': np.array([s.cue for s in mv]), 'shift_from_previous': np.array([s.f for s in mv]),
                                           'shift_from_next': np.array([s.b for s in mv])}, total)[0]
    rho = {}
    for h in dict.fromkeys(g):
        q = [s for s in S if s.tag == h]
        if len(q) >= 4: rho[h] = [round(float(spearmanr([s.cue for s in q], [getattr(s, v) for s in q])[0]), 3) for v in ('y', 'past')]
    out['spearman_cue_vs_next_and_past_B_distance'] = rho
    out['tighter'] = dict(delay_ge_0_5=sum(s.delay >= .5 for s in S), no_intervening=sum(not s.interv for s in S),
                          both=sum(s.delay >= .5 and not s.interv for s in S), competing_in_target=sum(s.comp for s in S))
    rng = np.random.default_rng(0); H = list(gain); c = np.array([Dd['context'][h] for h in H]); q = np.array([Dd['cue'][h] for h in H])
    ix = rng.integers(0, len(H), (10000, len(H))); rel = 100*(1-q[ix].mean(1)/c[ix].mean(1))
    out['bootstrap95_gain_pct'] = [float(v) for v in np.percentile(rel, [2.5, 97.5])]
    n = len(H); m = M
    mo = out['movable']
    crit = dict(turns30=len(S) >= 30, dates5=n >= 5, five_pct=out['gain_pct'] >= 5, beats_zero=m['cue'] < m['zero'], beats_median=m['cue'] < m['median'],
                coef_majority=sum(v > 0 for v in coef['cue'].values()) > n/2, gain_majority=sum(v > 0 for v in gain.values()) > n/2,
                without_largest=out['without_largest']['gain'] > 0, movable_support=mo['n'] >= 15 and mo['dates'] >= 3,
                beats_shifts='errors' in mo and mo['errors']['cue'] < min(mo['errors']['shift_from_previous'], mo['errors']['shift_from_next']))
    out['criteria'] = {k: bool(v) for k, v in crit.items()}
    gap = not (crit['turns30'] and crit['dates5'] and crit['movable_support'])
    out['verdict'] = 'inconclusive' if gap else 'exploratory candidate' if all(crit.values()) else 'retired'
    return out

if __name__ == '__main__':
    iss, C, T = build(); base = analyse(iss)
    print(json.dumps(dict(cue_exclusions=C, target_exclusions=T, **base), indent=1, default=float))
    S = [s for s in iss if s.y is not None]
    print('--- sensitivity (declared in choices.md)')
    def show(name, o): print(name, {k: o.get(k) for k in ('issues', 'scored', 'dates', 'errors', 'gain_pct', 'movable', 'verdict')})
    show('gaps>=2ms', analyse(build(min_gap=.002)[0])); show('only A tie', analyse(build(tie_all=False)[0]))
    show('cross-tag any role', analyse(build(any_role=True)[0])); show('competing excluded', analyse(build(compete_excl=True)[0]))
    show('weights sum n', analyse(iss, total='n')); show('strict sortable', analyse(iss, strict_sort=True))
    show('delay>=0.5', analyse([s for s in S if s.delay >= .5], full=False)); show('no intervening', analyse([s for s in S if not s.interv], full=False))
