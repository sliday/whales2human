"""Packet 06: single names with one unresolved pair.  usage: python calc.py DATA_FOLDER  (reads ./tables beside this file)"""
import csv, os, sys, json, itertools, collections
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = sys.argv[1]   # the data folder itself is not needed
NAMES = ('5560', '5561', '5703', '5727'); MAIN = ('5560', '5561'); CAL = '2005-01-23'
rows = [r for r in csv.DictReader(open(os.path.join(HERE, 'tables/experiments__id-tailgate-costs.csv'))) if r['panel'] == 'all' and r['method'] == 'profile']
member = {(r['clip'], r['channel']): r for r in csv.DictReader(open(os.path.join(HERE, 'tables/experiments__id-tailgate-member.csv')))}
cal = [r for r in rows if r['date'] == CAL]
known = [r for r in rows if r['date'].startswith('2005') and r['date'] != CAL and r['label'] in NAMES]
out5130 = [r for r in rows if r['date'].startswith('2005') and r['label'] == '5130']
late = {c: [r for r in rows if r['date'].startswith('2007') and r['channel'] == c] for c in ('1', '2')}
assert (len(cal), len(known), len(out5130), len(late['1']), len(late['2'])) == (78, 137, 16, 13, 13)

def decide(q, removed=()):
    names = [n for n in NAMES if n not in removed]
    cost = {n: float(q[n]) for n in names}; best = min(cost.values()); win = [n for n in names if cost[n] == best]
    if len(win) != 1: return None
    w = win[0]
    if not float(member[q['clip'], q['channel']][w]) > 0.10: return None
    neg = [float(r[w]) for r in cal if r['label'] in names and r['label'] != w]
    k = sum(c <= best for c in neg)
    return w if (1 + k) * 10 * len(names) <= 1 + len(neg) else None      # (1+k)/(1+n) <= .10/len(names)

full = {id(q): decide(q) for q in known + out5130 + late['1'] + late['2']}
mask = {}
for q in known:
    for other in (None,) + tuple(n for n in NAMES if n != q['label']):
        mask[id(q), other] = decide(q, {q['label'], other} - {None})
n_name = collections.Counter(q['label'] for q in known)
rate = lambda qs, other: sum(mask[id(q), other] is not None for q in qs) / len(qs)

def control(pair, qs):
    a, b = [], []
    for t in pair:
        p = pair[1 - pair.index(t)]; mine = [q for q in qs if q['label'] == t]
        if not mine: return None
        a.append(rate(mine, p)); b.append(sum(rate(mine, o) for o in NAMES if o not in pair) / 2)
    return sum(a) / 2, sum(b) / 2, a, b

def evaluate(pair):
    c = collections.Counter(); ex, gr, ms = collections.Counter(), collections.Counter(), collections.Counter()
    for q in known:
        t, w = q['label'], full[id(q)]
        if w is None: c['withheld'] += 1
        elif w in pair:
            c['pair_right' if t in pair else 'pair_wrong'] += 1; gr[t] += t in pair
        else:
            c['single_right' if t == w else 'single_wrong'] += 1; ex[t] += t == w; gr[t] += t == w
        partner = pair[1 - pair.index(t)] if t in pair else None
        ms[t] += mask[id(q), partner] is not None
    s, p = c['single_right'] + c['single_wrong'], c['pair_right'] + c['pair_wrong']
    r = dict(pair='/'.join(pair) or 'none', **{k: c[k] for k in ('single_right', 'single_wrong', 'pair_right', 'pair_wrong', 'withheld')},
             review_edges=s + 2*p, masked=sum(ms.values()), out5130=sum(full[id(q)] is not None for q in out5130),
             late1=sum(full[id(q)] is not None for q in late['1']), late2=sum(full[id(q)] is not None for q in late['2']),
             review_edges_5130=sum((2 if full[id(q)] in pair else 1) for q in out5130 if full[id(q)]),
             review_edges_2007=[sum((2 if full[id(q)] in pair else 1) for q in late[ch] if full[id(q)]) for ch in ('1', '2')],
             masked_by_name={n: f'{ms[n]}/{n_name[n]}' for n in NAMES}, exact_by_name={n: f'{ex[n]}/{n_name[n]}' for n in NAMES}, group_by_name={n: f'{gr[n]}/{n_name[n]}' for n in NAMES})
    r['single_precision'] = c['single_right'] / s if s else None; r['pair_precision'] = c['pair_right'] / p if p else None
    r['exact_per_all_known'] = c['single_right'] / len(known); r['masked_pooled_rate'] = r['masked'] / len(known)
    r['exact_equal_names'] = sum(ex[n] / n_name[n] for n in NAMES) / 4; r['group_equal_names'] = sum(gr[n] / n_name[n] for n in NAMES) / 4
    r['masked_equal_names'] = sum(ms[n] / n_name[n] for n in NAMES) / 4
    ok = dict(singleton_precision_90=bool(s) and r['single_precision'] >= .9, exact_25=r['exact_per_all_known'] >= .25,
              pair_precision_90=bool(p) and r['pair_precision'] >= .9, masked_10=r['masked_pooled_rate'] <= .1,
              outsider_1_16=r['out5130'] <= 1, late_1_13_ch1=r['late1'] <= 1, late_1_13_ch2=r['late2'] <= 1)
    if pair:
        x = control(pair, known); r['paired_target_masked'], r['two_partner_control'] = x[0], x[1]; r['paired_by_target'], r['control_by_target'] = x[2], x[3]
        ok['below_control'] = x[0] < x[1]; r['drop_date'] = {}
        for d in sorted({q['date'] for q in known + out5130}):
            y = control(pair, [q for q in known if q['date'] != d]); r['drop_date'][d] = None if y is None else (y[0], y[1], y[0] < y[1])
        ok['below_control_each_date_dropped'] = all(v[2] for v in r['drop_date'].values() if v)
    r['conditions'] = ok; r['all_met'] = all(ok.values()) if pair else None
    return r

if __name__ == '__main__':
    R = {}
    for pair in [()] + list(itertools.combinations(NAMES, 2)):
        r = evaluate(pair); R[r['pair']] = r
        print(f"{r['pair']:10s} single {r['single_right']}/{r['single_wrong']} pair {r['pair_right']}/{r['pair_wrong']} withheld {r['withheld']} edges {r['review_edges']} masked {r['masked']}/137 | 5130 {r['out5130']}/16 2007 {r['late1']}/13 {r['late2']}/13 | "
              f"exact {r['exact_per_all_known']:.6f} equal-name exact {r['exact_equal_names']:.6f} group {r['group_equal_names']:.6f} masked {r['masked_equal_names']:.6f}", end='')
        print(f" | paired masked {r['paired_target_masked']:.6f} control {r['two_partner_control']:.6f} met {r['all_met']} fails {[k for k, v in r['conditions'].items() if not v]}" if pair else '')
    m = R['/'.join(MAIN)]; print(json.dumps(m, indent=1))
    print('issued name by true name, full roster:', sorted(collections.Counter((q['label'], full[id(q)]) for q in known + out5130 + late['1'] + late['2']).items(), key=str))
    print('issued name after removing the true pair:', sorted(collections.Counter((q['label'], mask[id(q), MAIN[1 - MAIN.index(q['label'])] if q['label'] in MAIN else None]) for q in known).items(), key=str))
    print('smallest reachable rank with two names left:', {f'{a} against {b}': round(1 / (1 + sum(r['label'] == b for r in cal)), 4) for a in NAMES for b in NAMES if a != b})
    print('by date:', {d: dict(collections.Counter(('withheld' if full[id(q)] is None else 'pair' if full[id(q)] in MAIN else 'single') + ('' if full[id(q)] is None else ' right' if (full[id(q)] == q['label'] or (full[id(q)] in MAIN and q['label'] in MAIN)) else ' wrong') for q in known + out5130 if q['date'] == d)) for d in sorted({q['date'] for q in known + out5130})})
    json.dump(R, open(os.path.join(HERE, 'numbers.json'), 'w'), indent=1)
