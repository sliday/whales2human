"""Packet 03: companion's buzzes and the listener's stay. usage: python -I calc.py DATA_FOLDER [EXTRACT_CSV]"""
import sys, os, json, warnings
import numpy as np, pandas as pd, rdata
from collections import Counter, defaultdict
warnings.filterwarnings('ignore')

DATES = {'2003-09-10': dict(sw03_253a=0, sw03_253b=582.55, sw03_253c=2363.91), '2018-05-20': dict(sw18_140a=0, sw18_140b=2093.46),
         '2019-08-29': dict(sw19_241a=0, sw19_241b=4230), '2021-08-03': dict(sw21_215a=0, sw21_215b=13570.05)}
SHARED = {'2018-05-20', '2021-08-03'}
TAGS = [t for v in DATES.values() for t in v]
ext = sys.argv[2] if len(sys.argv) > 2 else None
if ext and os.path.exists(ext): df = pd.read_csv(ext, names=['tag', 't', 'z'])
else:
    df = pd.concat([c[c.tag.isin(TAGS)] for c in pd.read_csv(os.path.join(sys.argv[1], 'S429C', 'clall.txt'), sep=' ', header=0,
                    names=['i', 't', 'tag', 'z'], usecols=['t', 'tag', 'z'], chunksize=1_000_000)])

class O: pass
W = {}
def prepare(join_first=False):
    for date, v in DATES.items():
        for tag, off in v.items():
            x = df[df.tag == tag]; t, i = np.unique(x.t.to_numpy(float), return_index=True); z = x.z.to_numpy(float)[i]
            w = O(); w.tag, w.date, w.off, w.t, w.z = tag, date, off, t+off, z
            g = np.diff(t); us = np.r_[True, g > .2] & np.r_[g > .2, True]; w.u, uz = w.t[us], z[us]
            br = np.flatnonzero(np.diff(w.u) >= 480); a = np.r_[0, br+1]; b = np.r_[br, len(w.u)-1]; w.h = []
            for n, (i, j) in enumerate(zip(a, b)):
                if w.u[j]-w.u[i] < 600 or np.median(uz[i:j+1]) < 200: continue
                h = O(); h.t0, h.t1 = w.u[i], w.u[j]; h.start = not (n == 0 and h.t0-off < 480); h.end = n < len(a)-1; w.h.append(h)
            f = np.r_[False, g < .1, False]; s = np.flatnonzero(~f[:-1] & f[1:]); e = np.flatnonzero(f[:-1] & ~f[1:])   # clicks s..e
            keep = lambda s, e: (s[e-s >= 10], e[e-s >= 10])
            def join(s, e):
                if not len(s): return s, e
                far = w.t[s[1:]]-w.t[e[:-1]] >= 1; return s[np.r_[True, far]], e[np.r_[far, True]]
            s, e = keep(*join(s, e)) if join_first else join(*keep(s, e))
            w.b0, w.b1 = w.t[s], w.t[e]
            W[tag] = w
    for date, v in DATES.items():
        for tag in v:
            w = W[tag]; out = []
            for o in v:
                if o == tag: continue
                c = W[o].u; G, C = np.diff(w.u), np.diff(c)
                for i in range(len(w.u)-4):
                    lo, hi = np.searchsorted(c, [w.u[i]-2.5, w.u[i]+2.5], 'left')
                    for j in range(lo, min(hi+1, len(c)-4)):
                        if abs(c[j]-w.u[i]) <= 2.5 and (np.abs(C[j:j+4]-G[i:i+4]) <= .002).all(): out += list(w.u[i:i+5]); break
            w.shared = np.unique(out)

def norway():
    x = rdata.read_rda(os.path.join(sys.argv[1], 'S160W', 'Supplementary_data.Rdata')); m = x['mtab'].assign(base=np.asarray(x['fitBool_baseline'], bool)); R = {}
    for tag in ('sw19_241a', 'sw19_241b'):
        q = m[m.ind == tag].sort_values('datetime'); T = q.datetime.to_numpy(float); dep = q.depth_first.to_numpy(float); w = W[tag]; t = w.t-w.off
        def err(s0):
            p = s0+T-T[0]; i = np.clip(np.searchsorted(t, p), 1, len(t)-1); ok = (p > t[0]) & (p < t[-1]) & (t[i]-t[i-1] < 5) & np.isfinite(dep)
            return np.median(np.abs(np.interp(p[ok], t, w.z)-dep[ok])) if ok.sum() > 100 else np.inf
        s = min(np.arange(-7200, 14400, 5.), key=err); s = min(np.arange(s-10, s+10, .1), key=err)
        R[tag] = dict(first_row_at_tag_second=float(s), median_depth_error_m=float(err(s)), tag_zero_utc=T[0]-s, rows=T-T[0]+s+w.off, base=q.base.to_numpy())
    return R

def in_base(tag, h, N):
    r = N[tag]; k0 = np.searchsorted(r['rows'], h.t0, 'right')-1; k1 = np.searchsorted(r['rows'], h.t1, 'right')-1
    if k0 < 0 or h.t1 >= r['rows'][-1]+60: return False
    return bool(r['base'][k0:k1+1].all())

def excess(w, lo, hi, opt):
    """(count - expected) per 600 s of hunting in [lo, hi]; also hunting seconds. Buzz start >= lo, end <= hi."""
    H = [h for h in w.h if h.start and (not opt.get('whole') or (h.end and h.t1-h.t0 <= 4200))]
    if opt.get('no_sonar_usual') and w.date == '2019-08-29': U = [h for h in H if in_base(w.tag, h, NOR)]
    else: U = H
    n = sec = exp = 0.
    for h in H:
        a, b = max(lo, h.t0), min(hi, h.t1)
        if b <= a: continue
        sec += b-a; n += ((w.b0 >= lo) & (w.b1 >= a) & (w.b1 <= b)).sum()
        edges = [(a-h.t0, b-h.t0)]
        if opt.get('curve'):
            c = np.r_[a-h.t0, np.arange(np.floor((a-h.t0)/60)+1, np.ceil((b-h.t0)/60))*60, b-h.t0]; edges = list(zip(c[:-1], c[1:]))
        for p, q in edges:
            k = s = 0.
            P, Q = (np.floor(p/60)*60, np.floor(p/60)*60+60) if opt.get('curve') else (p, q)
            for o in U:
                if o is h: continue
                x, y = o.t0+P, min(o.t0+Q, o.t1)
                if y > x: s += y-x; k += ((w.b1 >= x) & (w.b1 <= y)).sum()
            if s == 0: return None, sec
            exp += k/s*(q-p)
    return (600*(n-exp)/sec, sec) if sec > 0 else (None, 0.)
def hunting(w, lo, hi, opt):
    return sum(max(0, min(hi, h.t1)-max(lo, h.t0)) for h in w.h if h.start and (not opt.get('whole') or (h.end and h.t1-h.t0 <= 4200)))

def cases(opt={}):
    C = Counter(); S = []; per = defaultdict(Counter)
    for tag in TAGS:
        w = W[tag]
        for h in w.h:
            L = h.t1-h.t0; T = h.t0+1200; C['hunting dives'] += 1
            if not h.start: r = 'start unseen'
            elif not h.end: r = 'end unseen'
            elif L <= 1200: r = 'at most 20 min'
            elif L > 4200: r = 'longer than 70 min'
            elif len(w.shared) and np.abs(w.shared-h.t1).min() <= 60 and (w.date in SHARED or not opt.get('shared_two')): r = 'end beside clicks on both tags'
            elif w.date == '2019-08-29' and not in_base(tag, h, NOR): r = 'not in baseline minutes'
            else:
                comp = [W[o] for o in DATES[w.date] if o != tag and hunting(W[o], h.t0, T, opt) >= 600]
                val = [excess(c, h.t0, T-5, opt)[0] for c in comp]; own = excess(w, h.t0, T-5, opt)[0]; val = [v for v in val if v is not None]
                if not comp: r = 'companion hunted under 10 of 20 min'
                elif not val or own is None: r = 'no usual rate at that phase'
                else:
                    s = O(); s.tag, s.date, s.cue, s.own, s.stay = tag, w.date, float(np.mean(val)), own, (h.t1-T)/60
                    nx = [excess(W[o], T, T+1200, opt)[0] for o in DATES[w.date] if o != tag and hunting(W[o], T, T+1200, opt) >= 600]
                    nx = [v for v in nx if v is not None]; s.next = float(np.mean(nx)) if nx else None; S.append(s); continue
            C[r] += 1; per[w.date][r] += 1
    n = Counter(s.tag for s in S); C['listener with under three cases'] = sum(n[s.tag] < 3 for s in S)
    return [s for s in S if n[s.tag] >= 3], C, per

def dm(v, g): return v-np.array([v[g == k].mean() for k in g])
def slope(S, key='cue'):
    g = np.array([s.tag for s in S]); f = lambda k: dm(np.array([getattr(s, k) for s in S], float), g)
    return np.linalg.lstsq(np.c_[f(key), f('own')], f('stay'), rcond=None)[0]
def perm(S, seed, n=9999):
    g = np.array([s.tag for s in S]); c, o, y = (dm(np.array([getattr(s, k) for s in S], float), g) for k in ('cue', 'own', 'stay'))
    rng = np.random.default_rng(seed); ix = np.tile(np.arange(len(S)), (n, 1))
    for k in np.unique(g):
        q = np.flatnonzero(g == k); ix[:, q] = q[np.argsort(rng.random((n, len(q))), 1)]
    O_, Y = o[ix], y[ix]; co, cy, oy, oo, cc = O_@c, Y@c, o@y, o@o, c@c
    b = (cy*oo-co*oy)/(cc*oo-co**2); obs = slope(S)[0]
    return obs, (1+(b >= obs-1e-12).sum())/(n+1), b
def three(S):
    n = Counter(s.tag for s in S); return [s for s in S if n[s.tag] >= 3]

prepare(); NOR = norway()
S, C, per = cases(); obs, p, b = perm(S, 1); p2 = perm(S, 2)[1]
wo = {d: float(slope([s for s in S if s.date != d])[0]) for d in DATES}
N = three([s for s in S if s.next is not None]); nxt = float(slope(N, 'next')[0]); g = np.array([s.tag for s in S])
sd = lambda k: float(np.sqrt((dm(np.array([getattr(s, k) for s in S]), g)**2).sum()/(len(S)-len(set(g)))))
v = 'not supported' if p > .05 else 'supported on reused recordings' if min(wo.values()) > 0 and obs > nxt else 'inconclusive'
out = dict(cases=len(S), by_date=dict(Counter(s.date for s in S)), by_listener=dict(Counter(s.tag for s in S)), listeners=len(set(g)), exclusions=C,
  exclusions_by_date=per, hunts_per_tag={t: len(W[t].h) for t in TAGS}, buzzes_per_tag={t: len(W[t].b0) for t in TAGS}, shared_clicks={t: len(W[t].shared) for t in TAGS},
  norway={t: {k: r[k] for k in ('first_row_at_tag_second', 'median_depth_error_m')} for t, r in NOR.items()},
  norway_b_minus_a_s=NOR['sw19_241b']['tag_zero_utc']-NOR['sw19_241a']['tag_zero_utc'],
  slope_min_per_buzz=float(obs), own_slope=float(slope(S)[1]), p_seed1=p, p_seed2=p2, null_mean=float(b.mean()), null_sd=float(b.std()),
  slope_without_date=wo, slope_next_20=nxt, next_cases=len(N), main_slope_on_next_cases=float(slope(N)[0]),
  by_date_slope={d: float(slope(q)[0]) for d in DATES if len(q := [s for s in S if s.date == d]) > 4},
  cue_sd_within=sd('cue'), stay_sd_within=sd('stay'), verdict=v)
print(json.dumps(out, indent=1, default=float))
if __name__ == '__main__':
    print('--- sensitivity (declared in choices.md)')
    def show(name, opt={}):
        S, C, _ = cases(opt); o, p, _ = perm(S, 1); print(f'{name}: cases {len(S)} slope {o:.4f} p {p:.4f}', dict(Counter(s.date for s in S)))
    show('shared clicks only on 2018 and 2021', dict(shared_two=True)); show('companion whole hunts up to 70 min', dict(whole=True))
    show('usual rate by minute curve', dict(curve=True)); show('usual rate without sonar hunts', dict(no_sonar_usual=True))
    prepare(join_first=True); show('fast runs joined before the ten-gap rule')
