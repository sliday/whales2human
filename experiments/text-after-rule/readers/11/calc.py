"""Acoustic surprise and the next recorded start. Usage: python calc.py DATA_DIR
Follows plan.md; readings are numbered as in choices.md."""
import bisect, collections, csv, json, math, os, sys
import numpy as np

DEV = ['sw106a', 'sw114b', 'sw119a', 'sw061b', 'sw078a', 'sw085a', 'sw090a']
LATE = ['sw091a', 'sw097a', 'sw100b', 'sw103a', 'sw115b', 'sw133a', 'sw134a']
EDGES = [.050, .080, .110, .150, .200, .270, .370]
TOL, EPS = .002, 1e-9
LO, HI = .10, 5.0
RECENT = 10.0
LAMBDA = 10.0


def load(path):
    rows = []
    for i, r in enumerate(csv.DictReader(open(path, encoding='utf-8-sig'))):
        n = int(float(r['nClicks']))
        raw = [float(r[f'ICI{k}'] or 0) for k in range(1, 41)]
        gaps = [x for x in raw if x > 0][:n - 1]
        t = float(r['TsTo'])
        clicks = [t]
        for g in gaps:
            clicks.append(clicks[-1] + g)
        rows.append(dict(i=i, tag=r['Tag'], date=r['Tag'][:5], rec=r['REC'], t=t, n=n, gaps=gaps, clicks=clicks,
                         focal=r['Focal'] in ('1', '1.0'), whale=r['Whale'], idn=r['IDN'],
                         broken=any(x <= 0 for x in raw[:n - 1])))
    return rows


def binof(g):
    return bisect.bisect_right(EDGES, g)


def disputed_set(rows, focal_only=True):
    bydate = collections.defaultdict(list)
    for r in rows:
        bydate[r['date']].append(r)
    out = set()
    for r in rows:
        if not r['focal'] or r['n'] < 2:
            continue
        for q in bydate[r['date']]:
            if q['tag'] == r['tag'] or q['n'] != r['n'] or (focal_only and not q['focal']):
                continue
            if len(q['gaps']) == len(r['gaps']) and all(abs(a - b) <= TOL + EPS for a, b in zip(r['gaps'], q['gaps'])):
                out.add(r['i'])
                break
    return out


def cases_of(tag, rows, disputed, lo=LO):
    """All forecasts of one tag with their fate."""
    recs = collections.defaultdict(list)
    for r in rows:
        if r['tag'] == tag:
            recs[r['rec']].append(r)
    count = collections.Counter()
    cases = []
    for rec, rr in recs.items():
        rr.sort(key=lambda r: (r['t'], r['i']))
        B = [r for r in rr if r['focal']]
        Bt = [b['t'] for b in B]
        clicks = sorted((c, r['i']) for r in rr for c in r['clicks'])
        ct = [c for c, _ in clicks]
        Bclicks = sorted(c for b in B for c in b['clicks'])
        # clean openings of every non-wearer row
        clean = {}
        for a in rr:
            if a['focal']:
                continue
            count['other_rows'] += 1
            if len(a['gaps']) < 2:
                count['x_no_two_gaps'] += 1
                continue
            g1, g2 = a['gaps'][:2]
            if not all(.015 - EPS <= g <= .600 + EPS for g in (g1, g2)):
                count['x_gap_range'] += 1
                continue
            t3 = a['clicks'][2]
            hit = False
            for c in a['clicks'][:3]:
                k = bisect.bisect_left(ct, c - TOL - EPS)
                while k < len(ct) and ct[k] <= c + TOL + EPS:
                    if clicks[k][1] != a['i'] and ct[k] <= t3 + EPS:
                        hit = True
                    k += 1
            if hit:
                count['x_shared_click'] += 1
                continue
            copy = any(q['i'] != a['i'] and 0 < a['t'] - q['t'] <= 1 + EPS and len(q['gaps']) >= 2
                       and abs(q['gaps'][0] - g1) <= TOL + EPS and abs(q['gaps'][1] - g2) <= TOL + EPS
                       and q['clicks'][2] <= t3 + EPS for q in rr)
            if copy:
                count['x_near_copy'] += 1
                continue
            clean[a['i']] = a
        count['clean_openings'] += len(clean)
        groups = collections.defaultdict(list)
        for a in clean.values():
            t0, t3 = a['t'], a['clicks'][2]
            hist = [q for q in clean.values() if q['whale'] == a['whale'] and q['clicks'][2] < t0]
            if not hist:
                count['x_no_history'] += 1
                continue
            k = bisect.bisect_left(Bt, t0) - 1          # last wearer start before A's onset
            if k < 0 or t0 - Bt[k] > 10 + EPS:
                count['x_no_prior_B_10s'] += 1
                continue
            j = bisect.bisect_left(Bclicks, t0 - EPS)
            if j < len(Bclicks) and Bclicks[j] <= t3 + EPS:
                count['x_B_click_in_opening'] += 1
                continue
            groups[Bt[k]].append((t3, t0, a, hist, k))
        for bt, g in groups.items():
            g.sort(key=lambda x: (x[0], x[1]))
            count['eligible'] += len(g)
            t3, t0, a, hist, k = g[0]
            count['forecasts'] += 1
            m = bisect.bisect_right(Bt, t3 + EPS)
            tie = (len(g) > 1 and abs(g[1][0] - t3) <= EPS) or any(abs(x - t3) <= EPS for x in Bt)
            if m >= len(Bt) or Bt[m] - t3 > HI + EPS:
                count['o_no_return'] += 1
                continue
            if tie or (m + 1 < len(Bt) and abs(Bt[m + 1] - Bt[m]) <= EPS):
                count['o_tie'] += 1
                continue
            wait = Bt[m] - t3
            if wait <= lo + EPS:
                count['o_too_early'] += 1
                continue
            recentB = [q for q in B[:k + 1] if t3 - q['t'] <= RECENT + EPS]
            used = {B[k]['i'], B[m]['i']} | {q['i'] for q in recentB} | ({B[k - 1]['i']} if k > 0 else set())
            if used & disputed:
                count['o_disputed'] += 1
                continue
            count['scored'] += 1
            g1, g2 = a['gaps'][:2]
            i1, i2 = binof(g1), binof(g2)
            pairs = [(binof(q['gaps'][0]), binof(q['gaps'][1])) for q in hist]
            N = len(pairs)
            pm = [(sum(p[1] == j for p in pairs) + .5) / (N + 4) for j in range(8)]
            n1 = sum(p[0] == i1 for p in pairs)
            pc = (sum(p == (i1, i2) for p in pairs) + 4 * pm[i2]) / (n1 + 4)
            others = [q for q in rr if not q['focal'] and q['i'] != a['i'] and 0 <= t0 - q['t'] <= RECENT + EPS]
            last_iv = Bt[k] - Bt[k - 1] if k > 0 else None
            pace = [math.log(t3 - Bt[k]), math.log(last_iv) if last_iv else float('nan'), 0. if last_iv else 1.,
                    math.log1p(len(recentB))]
            raw = [math.log(g1), math.log(g2), abs(math.log(g2 / g1)), math.log(g1 + g2),
                   math.log1p(sum(q['whale'] == a['whale'] for q in others)),
                   math.log1p(sum(q['whale'] != a['whale'] for q in others)), math.log1p(N)]
            sm, sc = -math.log2(pm[i2]), -math.log2(pc)
            cases.append(dict(tag=tag, rec=rec, role=a['whale'], t3=t3, wait=wait, y=math.log(wait), sm=sm, sc=sc,
                              x=pace + raw + [sm, math.log1p(n1)] + [sc]))
    return cases, count


SIZES = dict(pace=4, raw=11, marginal=13, full=14)


def fit(cases, p):
    X = np.array([c['x'][:p] for c in cases], float)
    y = np.array([c['y'] for c in cases])
    fill = np.nanmean(X, axis=0)
    X = np.where(np.isnan(X), fill, X)
    mu, sd = X.mean(0), X.std(0)
    ok = sd > 1e-12
    Z = np.where(ok, (X - mu) / np.where(ok, sd, 1), 0)
    w = np.linalg.solve(Z.T @ Z + LAMBDA * np.eye(p), Z.T @ (y - y.mean()))
    return dict(p=p, fill=fill, mu=mu, sd=np.where(ok, sd, 1), ok=ok, w=w, b=y.mean())


def predict(m, X):
    X = np.asarray(X, float)[:, :m['p']]
    X = np.where(np.isnan(X), m['fill'], X)
    Z = np.where(m['ok'], (X - m['mu']) / m['sd'], 0)
    return np.clip(m['b'] + Z @ m['w'], math.log(LO), math.log(HI))


def datemean(vals, dates):
    d = collections.defaultdict(list)
    for v, t in zip(vals, dates):
        d[t].append(v)
    return float(np.mean([np.mean(v) for v in d.values()]))


def panel(test_tags, train_tags, cases, wearer):
    """Score each date with training dates of other wearers."""
    rows, preds, rot_real, rot_shift, rot_date = [], collections.defaultdict(list), [], [], []
    for tag in test_tags:
        te = cases[tag]
        if not te:
            continue
        tr = [c for t in train_tags if t != tag and wearer[t] != wearer[tag] for c in cases[t]]
        models = {k: fit(tr, p) for k, p in SIZES.items()}
        X = [c['x'] for c in te]
        for k, m in models.items():
            preds[k] += list(predict(m, X))
        rows += te
        groups = collections.defaultdict(list)
        for c in sorted(te, key=lambda c: c['t3']):
            groups[c['rec'], c['role']].append(c)
        for g in groups.values():
            n = len(g)
            if n < 2:
                continue
            Y = np.array([c['y'] for c in g])
            G = np.array([c['x'] for c in g], float)
            real = (predict(models['full'], G) - Y) ** 2
            acc = np.zeros(n)
            for s in range(1, n):
                H = G.copy()
                H[:, 13] = np.roll(G[:, 13], s)
                acc += (predict(models['full'], H) - Y) ** 2
            rot_real += list(real)
            rot_shift += list(acc / (n - 1))
            rot_date += [tag] * n
    y = np.array([c['y'] for c in rows])
    dates = [c['tag'] for c in rows]
    out = dict(n=len(rows), dates=len(set(dates)), movable=len(rot_real), rows_per_date=dict(collections.Counter(dates)))
    for k in SIZES:
        p = np.array(preds[k])
        out['mse_' + k] = datemean((p - y) ** 2, dates)
        out['mae_s_' + k] = datemean(np.abs(np.exp(p) - np.exp(y)), dates)
    e = {k: (np.array(preds[k]) - y) ** 2 for k in SIZES}
    diff = e['marginal'] - e['full']
    per = {t: float(np.mean([d for d, q in zip(diff, dates) if q == t])) for t in dict.fromkeys(dates)}
    out['gain'] = float(np.mean(list(per.values())))
    out['gain_share'] = out['gain'] / out['mse_marginal']
    out['gain_per_date'] = per
    out['dates_positive'] = sum(v > 0 for v in per.values())
    if len(per) > 1:
        dele = [np.mean([v for t, v in per.items() if t != d]) for d in per]
        out['gain_date_deletion_range'] = [float(min(dele)), float(max(dele))]
    if rot_real:
        out['mse_full_movable'] = datemean(rot_real, rot_date)
        out['mse_full_rotated'] = datemean(rot_shift, rot_date)
    out['logloss_conditional'] = datemean([c['sc'] for c in rows], dates)
    out['logloss_marginal'] = datemean([c['sm'] for c in rows], dates)
    out['logloss_conditional_rowmean'] = float(np.mean([c['sc'] for c in rows]))
    out['logloss_marginal_rowmean'] = float(np.mean([c['sm'] for c in rows]))
    return out


def analyse(rows, disputed, lo=LO):
    wearer = {t: next(r['idn'] for r in rows if r['tag'] == t and r['focal']) for t in DEV + LATE}
    cases, counts = {}, {}
    for t in DEV + LATE:
        cases[t], counts[t] = cases_of(t, rows, disputed, lo)
    res = dict(counts=counts)
    res['development'] = panel(DEV, DEV, cases, wearer)
    res['later'] = panel(LATE, DEV, cases, wearer)
    allrows = [c for t in DEV for c in cases[t]]
    res['slope_full_training'] = float(fit(allrows, 14)['w'][13])
    big = max(DEV, key=lambda t: len(cases[t]))
    rest = [t for t in DEV if t != big]
    res['largest_date'] = big
    res['gain_without_largest_dev'] = panel(rest, rest, cases, wearer)['gain']
    res['gain_without_largest_late'] = panel(LATE, rest, cases, wearer)['gain']
    res['slope_without_largest'] = float(fit([c for t in rest for c in cases[t]], 14)['w'][13])
    return res


def verdict(res):
    checks, supported = {}, {}
    for name, key in (('development', 'dev'), ('later', 'late')):
        p = res[name]
        supported[name] = p['n'] >= 30 and p['dates'] >= 3 and p['movable'] >= 10
        checks[name] = {
            'gain >= 2%': p['gain_share'] >= .02, 'below pace': p['mse_full'] < p['mse_pace'],
            'below raw': p['mse_full'] < p['mse_raw'], 'majority of dates': p['dates_positive'] > p['dates'] / 2,
            'better than rotations': p.get('mse_full_movable', 9) < p.get('mse_full_rotated', 0),
            'positive without largest date': res[f'gain_without_largest_{key}'] > 0,
            'lower acoustic log loss': p['logloss_conditional'] < p['logloss_marginal']}
    slope_ok = res['slope_full_training'] < 0
    fail = [n for n in supported if supported[n] and res[n]['gain'] <= 0]
    if supported['development'] and not slope_ok:
        fail.append('slope')
    if fail:
        v = 'fails'
    elif all(supported.values()) and slope_ok and all(all(c.values()) for c in checks.values()):
        v = 'supported'
    else:
        v = 'inconclusive'
    return v, fail, supported, checks, slope_ok


if __name__ == '__main__':
    rows = load(os.path.join(sys.argv[1], 'S19A', 'retag.csv'))
    print('rows', len(rows), 'rows with broken gaps', sum(r['broken'] for r in rows),
          'of them on the 14 tags', sum(r['broken'] for r in rows if r['tag'] in DEV + LATE))
    disp = disputed_set(rows)
    res = analyse(rows, disp)
    total = {k: sum((res['counts'][t] for t in tags), collections.Counter()) for k, tags in (('development', DEV), ('later', LATE))}
    print(json.dumps(res, indent=1))
    print('totals', json.dumps(total, indent=1))
    print('disputed wearer rows', dict(collections.Counter(r['tag'] for r in rows if r['i'] in disp)))
    v = verdict(res)
    print('verdict', v[0], 'failed on', v[1], json.dumps(dict(supported=v[2], checks=v[3], slope_negative=v[4]), indent=1))
    print('--- sensitivities (not part of the verdict)')
    for name, r2 in (('any row on another tag disputes', analyse(rows, disputed_set(rows, False))),
                     ('no dispute rule', analyse(rows, set())), ('wait > 0.30 s', analyse(rows, disp, .30))):
        print(name, {p: (r2[p]['n'], r2[p]['dates'], round(r2[p]['gain'], 6), round(r2[p]['gain_share'], 6)) for p in ('development', 'later')},
              'slope', round(r2['slope_full_training'], 6), verdict(r2)[0])
