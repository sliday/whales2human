"""Packet 03. usage: python -I calc.py DATA_FOLDER"""
import sys, json, warnings
import numpy as np, pandas as pd

GROUPS = {
 '2003-09-10': {'sw03_253a': 0, 'sw03_253b': 582.55, 'sw03_253c': 2363.91},
 '2018-05-20': {'sw18_140a': 0, 'sw18_140b': 2093.46},
 '2019-08-29': {'sw19_241a': 0, 'sw19_241b': 4230},
 '2021-08-03': {'sw21_215a': 0, 'sw21_215b': 13570.05},
}
LOOK, LAG, NEED = 1200, 5, 600

def load(data):
    tags = [t for g in GROUPS.values() for t in g]
    return pd.concat([c[c.tag.isin(tags)] for c in pd.read_csv(data + '/S429C/clall.txt', sep=' ', header=None, skiprows=1,
                      names=['i', 'sss', 'tag', 'z'], usecols=['sss', 'tag', 'z'], chunksize=2_000_000)])

def buzz_ends(t):
    """ends of buzzes: runs of >= 10 gaps < 0.1 s, runs less than 1 s apart joined"""
    fast = np.diff(t) < 0.1
    e = np.flatnonzero(np.diff(np.r_[0, fast.astype(int), 0]))
    runs = [(t[a], t[b]) for a, b in zip(e[::2], e[1::2]) if b - a >= 10]
    out = []
    for a, b in runs:
        if out and a - out[-1][1] < 1: out[-1][1] = b
        else: out.append([a, b])
    return np.array([b for _, b in out])

def tag_record(t, z, off):
    t, i = np.unique(t, return_index=True); z = z[i]
    near = np.diff(t) <= 0.2
    u = ~(np.r_[False, near] | np.r_[near, False])
    ut, uz = t[u], z[u]
    cut = np.flatnonzero(np.diff(ut) >= 480) + 1
    a, b = np.r_[0, cut], np.r_[cut, len(ut)]
    hunts = []
    for k, (i, j) in enumerate(zip(a, b)):
        s, e = ut[i], ut[j - 1]
        if e - s < 600 or np.median(uz[i:j]) < 200: continue
        hunts.append(dict(s=s + off, e=e + off, whole=not (k == 0 and s < 480) and k < len(a) - 1))
    return dict(hunts=hunts, buzz=buzz_ends(t) + off, usual=ut + off, click_t=t, click_z=z, off=off)

def shared(x, y):
    """times of clicks on x that also stand on y: 5 usual clicks, 4 gaps within 2 ms, starts within 2.5 s"""
    dx, dy = np.diff(x), np.diff(y); hit = np.zeros(len(x), bool)
    if len(dy) < 4: return x[hit]
    Y = np.lib.stride_tricks.sliding_window_view(dy, 4)
    for i in range(len(x) - 4):
        lo, hi = np.searchsorted(y, [x[i] - 2.5, x[i] + 2.5]); hi = min(hi, len(Y))
        if lo < hi and (np.abs(Y[lo:hi] - dx[i:i + 4]) <= 0.002).all(axis=1).any(): hit[i:i + 5] = True
    return x[hit]

def baseline_minutes(data, tag, rec):
    """start times (listener's own tag clock) of baseline minutes; table UTC is fitted to click depths"""
    import rdata
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        r = rdata.read_rda(data + '/S160W/Supplementary_data.Rdata')
    m = r['mtab']; ok = np.asarray(r['fitBool_baseline'], bool)
    k = (m.ind == tag).to_numpy(); rel = m.datetime.to_numpy()[k]; rel0 = rel[0]; rel = rel - rel0
    depth = m.depth_first.to_numpy()[k]; ts = m.TS.to_numpy()[k].astype(bool); ok = ok[k]
    t, z = rec['click_t'], rec['click_z']
    def err(shift):
        w = rel + shift; j = np.clip(np.searchsorted(t, w), 1, len(t) - 1)
        good = (w > t[0]) & (w < t[-1]) & (t[j] - t[j - 1] < 3)
        return np.median(np.abs(np.interp(w[good], t, z) - depth[good])) if good.sum() > 100 else np.inf
    grid = np.arange(-2000, 20000, 5.0); best = grid[np.argmin([err(s) for s in grid])]
    fine = np.arange(best - 10, best + 10, 0.2); e = [err(s) for s in fine]; best = fine[int(np.argmin(e))]
    return dict(shift=float(best), err_m=float(min(e)), utc0=float(rel0 - best), start=rel + best, ok=ok, ts=ts)

def overlap(a, b, h): return max(0.0, min(b, h['e']) - max(a, h['s']))

def excess(rec, a, b, hunts, by_minute=False):
    """buzzes per 10 min in (a, b], inside hunts, minus the usual at the same ages of the other hunts"""
    n = usual = secs = 0.0
    bz = rec['buzz']
    count = lambda lo, hi: np.searchsorted(bz, hi, 'right') - np.searchsorted(bz, lo, 'right')
    for h in hunts:
        lo, hi = max(a, h['s']), min(b, h['e'])
        if hi <= lo: continue
        edges = [(lo, hi)]
        if by_minute:
            q = np.arange(lo, hi, 60); edges = list(zip(q, np.r_[q[1:], hi]))
        for x, y in edges:
            p, r = x - h['s'], y - h['s']; c = d = 0.0
            for o in hunts:
                if o is h: continue
                u, v = o['s'] + p, min(o['s'] + r, o['e'])
                if v > u: c += count(u, v); d += v - u
            if d == 0: continue
            n += count(x, y); usual += c / d * (y - x); secs += y - x
    return (n - usual) / secs * 600 if secs else np.nan

def slope(lis, y, own, cue):
    """partial slope of the cue with one constant per listener"""
    g = pd.Series(lis); dm = lambda v: (pd.Series(v) - pd.Series(v).groupby(g).transform('mean')).to_numpy()
    return np.linalg.lstsq(np.c_[dm(own), dm(cue)], dm(y), rcond=None)[0][1]

def cases(rec, base, comp_rule='all', by_minute=False, usual_base=False, drop_ts=False, use_shared=True):
    rows = []; ex = []
    for d, g in GROUPS.items():
        for tag in g:
            R = rec[tag]
            def pool(t):
                hs = rec[t]['hunts']
                if comp_rule in ('whole', 'whole70'): hs = [h for h in hs if h['whole']]
                if comp_rule == 'whole70': hs = [h for h in hs if h['e'] - h['s'] <= 4200]
                if usual_base and t in base: hs = [h for h in hs if in_base(h, base[t], rec[t]['off'], False)]
                return hs
            for h in R['hunts']:
                why = None; L = h['e'] - h['s']; T = h['s'] + LOOK
                if not h['whole']: why = 'an end not seen'
                elif L <= 1200: why = '20 min or shorter'
                elif L > 4200: why = 'longer than 70 min'
                elif use_shared and any(len(q) and np.abs(q - h['e']).min() <= 60 for q in R['shared']): why = 'end beside shared clicks'
                elif tag in base and not in_base(h, base[tag], R['off'], drop_ts): why = 'not in baseline minutes'
                cue, nxt = [], []
                if why is None:
                    for o in g:
                        if o == tag: continue
                        hs = pool(o)
                        if sum(overlap(h['s'], T, q) for q in hs) >= NEED:
                            v = excess(rec[o], h['s'], T - LAG, hs, by_minute)
                            if not np.isnan(v): cue.append(v)
                        if sum(overlap(T, T + LOOK, q) for q in hs) >= NEED:
                            v = excess(rec[o], T, T + LOOK, hs, by_minute)
                            if not np.isnan(v): nxt.append(v)
                    if not cue: why = 'companion hunted under 10 min'
                if why: ex.append((d, tag, why)); continue
                own = excess(R, h['s'], T - LAG, [q for q in R['hunts'] if q is h or q in pool(tag)], by_minute)
                rows.append(dict(date=d, tag=tag, stay=(h['e'] - T) / 60, own=own, cue=np.mean(cue), next=np.mean(nxt) if nxt else np.nan,
                                 companions=len(cue)))
    df = pd.DataFrame(rows); n = df.groupby('tag').tag.transform('size'); few = df[n < 3]
    ex += [(r.date, r.tag, 'listener has under three cases') for r in few.itertuples()]
    return df[n >= 3].reset_index(drop=True), pd.DataFrame(ex, columns=['date', 'tag', 'why'])

def in_base(h, b, off, drop_ts):
    s, e = h['s'] - off, h['e'] - off
    ok = b['ok'] & ~b['ts'] if drop_ts else b['ok']
    if s < b['start'][0] or e > b['start'][-1] + 60: return False
    k = (b['start'] + 60 > s) & (b['start'] <= e)
    return bool(ok[k].all())

def ptest(df, draws=9999, seed=1):
    s = slope(df.tag, df.stay, df.own, df.cue); rng = np.random.default_rng(seed)
    g = df.tag.to_numpy(); idx = [np.flatnonzero(g == t) for t in pd.unique(g)]
    dm = lambda v: v - pd.Series(v).groupby(g).transform('mean').to_numpy()
    y, o, c = dm(df.stay.to_numpy()), dm(df.own.to_numpy()), dm(df.cue.to_numpy())
    oo, cc, oy = o @ o, c @ c, o @ y; sims = np.empty(draws)
    for k in range(draws):
        p = np.arange(len(y))
        for i in idx: p[i] = rng.permutation(i)
        oc, cy = o[p] @ c, c @ y[p]
        sims[k] = (oo * cy - oc * oy) / (oo * cc - oc ** 2)
    return s, (1 + (sims >= s).sum()) / (draws + 1), sims

def main(data):
    raw = load(data); rec = {}
    for d, g in GROUPS.items():
        for tag, off in g.items():
            x = raw[raw.tag == tag]; rec[tag] = tag_record(x.sss.to_numpy(), x.z.to_numpy(), off)
    for d, g in GROUPS.items():
        for tag in g: rec[tag]['shared'] = [shared(rec[tag]['usual'], rec[o]['usual']) for o in g if o != tag]
    base = {t: baseline_minutes(data, t, rec[t]) for t in GROUPS['2019-08-29']}
    df, ex = cases(rec, base); s, p, sims = ptest(df)
    nx = df.dropna(subset=['next'])
    out = dict(
        clock_fit={t: dict(shift_s=b['shift'], error_m=b['err_m'], tag_start_utc=b['utc0']) for t, b in base.items()},
        clock_difference_b_minus_a=base['sw19_241b']['utc0'] - base['sw19_241a']['utc0'],
        hunting_dives={t: len(r['hunts']) for t, r in rec.items()}, buzzes={t: len(r['buzz']) for t, r in rec.items()},
        shared_clicks={t: sum(map(len, r['shared'])) for t, r in rec.items()},
        hunts=len(df), by_date=df.date.value_counts().sort_index().to_dict(), by_listener=df.tag.value_counts().sort_index().to_dict(),
        excluded=ex.why.value_counts().to_dict(),
        excluded_by_date={d: g.why.value_counts().to_dict() for d, g in ex.groupby('date')},
        slope=s, p=p, p_seed2=ptest(df, seed=2)[1], null_mean=sims.mean(), null_sd=sims.std(),
        without_date={d: slope(*(df[df.date != d][c] .reset_index(drop=True) for c in ('tag', 'stay', 'own', 'cue'))) for d in GROUPS},
        each_date={d: slope(*(df[df.date == d][c].reset_index(drop=True) for c in ('tag', 'stay', 'own', 'cue'))) for d in GROUPS if (df.date == d).any()},
        next20=dict(n=len(nx), slope=slope(*(nx[c].reset_index(drop=True) for c in ('tag', 'stay', 'own', 'next')))),
        cue_sd=df.cue.std(), stay_sd=(df.stay - df.groupby('tag').stay.transform('mean')).std())
    out['variants'] = {}
    for name, kw in {'companion whole hunts': dict(comp_rule='whole'), 'companion whole hunts up to 70 min': dict(comp_rule='whole70'),
                     'usual minute by minute': dict(by_minute=True), 'usual from baseline hunts': dict(usual_base=True),
                     'no TS minutes': dict(drop_ts=True), 'no shared-click rule': dict(use_shared=False)}.items():
        v, _ = cases(rec, base, **kw); a, q, _ = ptest(v, 1999); out['variants'][name] = dict(n=len(v), by_date=v.date.value_counts().sort_index().to_dict(), slope=a, p=q)
    print(json.dumps(out, indent=1, default=float))

if __name__ == '__main__':
    main(sys.argv[1])
