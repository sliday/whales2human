"""Packet 01. usage: python -I calc.py DATA_FOLDER"""
import sys, json
from collections import Counter
import numpy as np, pandas as pd

DATE = {'sw106a': '2014-04-16', 'sw114b': '2014-04-24', 'sw119a': '2014-04-29', 'sw061b': '2015-03-02',
        'sw078a': '2015-03-19', 'sw085a': '2015-03-26', 'sw090a': '2015-03-31'}
RELEASE = {'sw061b': 26830, 'sw078a': 35600, 'sw085a': 34260, 'sw106a': 30655, 'sw114b': 23390, 'sw119a': 33470}

def load(data):
    d = pd.read_csv(data + '/S01/sperm-whale-dialogues.csv'); ici = d[[f'ICI{i}' for i in range(1, 29)]].to_numpy()
    return [dict(row=i, rec=r.REC, tag=r.REC[:6], n=int(r.nClicks), role=int(r.Whale), t=float(r.TsTo),
                 gaps=ici[i, :int(r.nClicks) - 1], clicks=r.TsTo + np.r_[0, np.cumsum(ici[i, :int(r.nClicks) - 1])])
            for i, r in enumerate(d.itertuples())]

def flags(marks, any_role=False):
    """role-1 rows of a scored tag repeated on another tag of the same date"""
    out = set()
    for m in marks:
        if m['tag'] not in DATE or m['role'] != 1 or m['n'] < 2: continue
        for o in marks:
            if o['tag'][:5] == m['tag'][:5] and o['tag'] != m['tag'] and o['n'] == m['n'] and (any_role or o['role'] == 1) \
               and (np.abs(o['gaps'] - m['gaps']) < 0.002).all():
                out.add(m['row']); break
    return out

def shape(m): g = np.log(m['gaps'][:4]); return g - g.mean()
def rms(a, b): return float(np.sqrt(np.mean((a - b) ** 2)))

def issues(marks, flagged):
    recs = {}
    for m in marks:
        if m['tag'] in DATE: recs.setdefault(m['rec'], []).append(m)
    out = []; no = Counter()
    for rec, ms in recs.items():
        ms = sorted(ms, key=lambda m: m['t']); tag = rec[:6]; limit = RELEASE.get(tag, np.inf) - 30
        starts = Counter(m['t'] for m in ms); used = set()
        for a in ms:
            if a['role'] != 2: continue
            if a['n'] < 5: no['A under five clicks'] += 1; continue
            t0, dec = a['t'], a['clicks'][4]
            if dec >= limit: no['at or after the release limit'] += 1; continue
            pa = [m for m in ms if m['role'] == 2 and m['t'] < t0]; pb = [m for m in ms if m['role'] == 1 and m['t'] < t0]
            if not pa: no['no prior A'] += 1; continue
            if len(pb) < 2: no['fewer than two prior B'] += 1; continue
            hist = a0, b0, b1 = pa[-1], pb[-1], pb[-2]
            if any(t0 - h['t'] > 30 for h in hist): no['history older than 30 s'] += 1; continue
            if any(starts[m['t']] > 1 for m in (a, *hist)): no['tied start'] += 1; continue
            if any(h['n'] < 5 for h in hist): no['history under five clicks'] += 1; continue
            if any(h['clicks'][4] > t0 for h in hist): no['history click five after A starts'] += 1; continue
            if any(m is not a and t0 <= m['t'] <= dec for m in ms): no['another start during the prefix'] += 1; continue
            if any(m is not a and np.abs(m['clicks'][:, None] - a['clicks'][:5]).min() <= 0.002 for m in ms):
                no['another click within 2 ms'] += 1; continue
            if b0['row'] in flagged or b1['row'] in flagged: no['B history flagged across tags'] += 1; continue
            if b0['row'] in used: no['repeat cue for the same B0'] += 1; continue
            used.add(b0['row'])
            sa, sa0, s0, s1 = map(shape, (a, a0, b0, b1)); sd = rms(np.sort(sa), np.sort(sa0))
            recent = [m for m in ms if t0 - 30 <= m['t'] < t0]
            x = np.r_[[np.log(m['gaps'][:4].sum()) for m in (a, a0, b0, b1)], sa, s0, s1, np.sort(sa), np.sort(sa0),
                      t0 - a0['t'], t0 - b0['t'], b0['t'] - b1['t'], rms(s0, s1), sd, len(recent), sum(m['role'] == 1 for m in recent)]
            q = dict(date=DATE[tag], rec=rec, t=t0, x=x, cue=max(0.0, rms(sa, sa0) - sd), y=np.nan)
            nxt = [m for m in ms if m['role'] == 1 and m['t'] > dec]; b = nxt[0] if nxt else None
            if b is None: q['why'] = 'no follow-up: no later B in the excerpt'
            elif b['t'] - dec > 10: q['why'] = 'no follow-up: next B later than 10 s'
            elif b['t'] - dec < 0.25: q['why'] = 'early start under 0.25 s'
            elif starts[b['t']] > 1: q['why'] = 'target start tied'
            elif b['n'] < 5: q['why'] = 'target under five clicks'
            elif b['row'] in flagged: q['why'] = 'target flagged across tags'
            elif b['clicks'][4] >= limit: q['why'] = 'target past the release limit'
            else:
                q.update(why='scored', y=rms(shape(b), s0), wait=b['t'] - dec, clear=not any(dec < m['t'] < b['t'] for m in ms))
            out.append(q)
    return out, no

def weights(dates, scale='one'):
    n = Counter(dates); w = np.array([1 / (len(n) * n[d]) for d in dates])
    return w * {'one': 1, 'dates': len(n), 'rows': len(dates)}[scale]

def ridge(X, y, w, plain=False):
    v = np.full(len(y), 1 / len(y)) if plain else w / w.sum()
    m = v @ X; s = np.sqrt(v @ (X - m) ** 2); ok = s > 1e-12; s1 = np.where(ok, s, 1)
    Z = (X - m) / s1 * ok; wn = w / w.sum(); zm, ym = wn @ Z, wn @ y; Zc = Z - zm
    b = np.linalg.solve((Zc * w[:, None]).T @ Zc + 0.2 * np.eye(X.shape[1]), (Zc * w[:, None]).T @ (y - ym))
    return b, lambda Q: np.maximum(0, ym + ((Q - m) / s1 * ok - zm) @ b)

def wmedian(y, w):
    i = np.argsort(y); return y[i][np.searchsorted(np.cumsum(w[i]) / w.sum(), 0.5)]

def score(rows, cue='cue', scale='one', plain=False):
    dates = np.array([r['date'] for r in rows]); y = np.array([r['y'] for r in rows]); X = np.array([r['x'] for r in rows])
    XC = np.c_[X, [r[cue] for r in rows]]; ds = sorted(set(dates)); e = {}; coef = {}
    for d in ds:
        tr, te = dates != d, dates == d; w = weights(dates[tr], scale)
        _, f = ridge(X[tr], y[tr], w, plain); b, g = ridge(XC[tr], y[tr], w, plain); coef[d] = b[-1]
        err = lambda p: float(np.mean(np.abs(y[te] - p)))
        e[d] = dict(n=int(te.sum()), context=err(f(X[te])), cue=err(g(XC[te])), repeat_B0=err(0), median=err(wmedian(y[tr], w)))
    mean = {k: float(np.mean([e[d][k] for d in ds])) for k in ('context', 'cue', 'repeat_B0', 'median')}
    return mean, e, coef

def main(data):
    marks = load(data); fl = flags(marks); iss, no = issues(marks, fl); rows = [q for q in iss if q['why'] == 'scored']
    mean, by, coef = score(rows); size = Counter(r['date'] for r in rows); big = size.most_common(1)[0][0]
    less = score([r for r in rows if r['date'] != big])[0]
    groups = {}
    for q in iss: groups.setdefault(q['rec'], []).append(q)
    for g in groups.values():
        for i, q in enumerate(g): q['movable'] = len(g) > 1; q['plus'] = g[i - 1]['cue']; q['minus'] = g[(i + 1) % len(g)]['cue']
    mv = [r for r in rows if r['movable']]
    shift = {k: score(mv, k)[0]['cue'] for k in ('cue', 'plus', 'minus')}
    gain = 1 - mean['cue'] / mean['context']; dg = {d: v['context'] - v['cue'] for d, v in by.items()}
    checks = {'30 turns on five dates': len(rows) >= 30 and len(size) >= 5, 'at least 5% lower error': gain >= 0.05,
              'better than both simple forecasts': mean['cue'] < min(mean['repeat_B0'], mean['median']),
              'cue coefficient positive in every fold': all(c > 0 for c in coef.values()),
              'gain on most dates': sum(v > 0 for v in dg.values()) > len(dg) / 2, 'gain without the largest date': less['cue'] < less['context'],
              'shift support': len(mv) >= 15 and len({r['date'] for r in mv}) >= 3, 'beats both shifts': shift['cue'] < min(shift['plus'], shift['minus'])}
    keys = list(checks)
    verdict = ('inconclusive' if not checks[keys[0]] else 'retired' if not all(checks[k] for k in keys[1:6]) else
               'inconclusive' if not checks[keys[6]] else 'candidate' if checks[keys[7]] else 'retired')
    out = dict(flagged_rows=len(fl), role2_marks=sum(m['tag'] in DATE and m['role'] == 2 for m in marks), cue_exclusions=dict(no), issues=len(iss),
               issues_by_date=dict(sorted(Counter(q['date'] for q in iss).items())), targets=dict(Counter(q['why'] for q in iss)),
               scored=len(rows), scored_by_date=dict(sorted(size.items())), scored_with_competing_marks=sum(not r['clear'] for r in rows),
               scored_wait_over_half_second=sum(r['wait'] >= 0.5 for r in rows), error=mean, gain_share=gain, by_date=by, cue_coef=coef,
               largest_date=big, without_largest=less, shift=dict(n=len(mv), dates=len({r['date'] for r in mv}), error=shift), checks=checks, verdict=verdict)
    var = {}
    for name, kw in {'weights sum to dates': dict(scale='dates'), 'weights sum to rows': dict(scale='rows'), 'plain scaling': dict(plain=True)}.items():
        m = score(rows, **kw)[0]; var[name] = dict(context=m['context'], cue=m['cue'], gain=1 - m['cue'] / m['context'])
    i2, _ = issues(marks, flags(marks, True)); r2 = [q for q in i2 if q['why'] == 'scored']; m = score(r2)[0]
    var['flag against any role'] = dict(issues=len(i2), scored=len(r2), context=m['context'], cue=m['cue'], gain=1 - m['cue'] / m['context'])
    for name, k in (('0.5 s guard', lambda r: r['wait'] >= 0.5), ('no intervening start', lambda r: r['clear'])):
        s = [r for r in rows if k(r)]; m = score(s)[0]; var[name] = dict(scored=len(s), context=m['context'], cue=m['cue'], gain=1 - m['cue'] / m['context'])
    out['variants'] = var
    print(json.dumps(out, indent=1, default=lambda v: v.item()))

if __name__ == '__main__':
    main(sys.argv[1])
