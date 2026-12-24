"""Second program by the same agent: plain Python, its own reader and loops, and another chance level
(forms borrowed from another moment instead of flipped days). python3 -I check.py whistles.csv"""
import collections, csv, random, sys
W, T = 5.94, .25
rows = [dict(r, a=float(r['onset']), z=float(r['offset']), L=float(r['recording_duration']),
             day='_'.join(r['name'].split('_')[1:4]) or 'x') for r in csv.DictReader(open(sys.argv[1]))]
rows.sort(key=lambda r: (r['name'], r['a']))
rec = collections.defaultdict(list)
for r in rows: rec[r['name']].append(r)
for q in rec.values():
    for j, r in enumerate(q):
        nxt = q[j + 1] if j + 1 < len(q) else None
        r['A'] = None if nxt is None or nxt['a'] - r['z'] >= W else int(nxt['category'] != r['category'])
        oth = [x for x in q if x['category'] != r['category']]
        tch = any(x['a'] < r['z'] + T and x['z'] > r['a'] - T for x in oth)
        edge = r['a'] < W or r['z'] + W > r['L']
        r['B'] = None if edge or tch else int(any(r['z'] < x['a'] <= r['z'] + W for x in oth))
        r['M'] = None if edge or tch else r['B'] - int(any(r['a'] - W <= x['z'] < r['a'] for x in oth))
        r['B0'] = None if edge else int(any(r['z'] < x['a'] <= r['z'] + W for x in oth))
        r['M0'] = None if edge else r['B0'] - int(any(r['a'] - W <= x['z'] < r['a'] for x in oth))
        r['O'] = None if edge or tch else int(any(r['z'] < x['a'] <= r['z'] + W for x in q if x['category'] == r['category']))


def effect(out, form, train=None):
    """returns flagged-minus-rest effect and the sum of score times outcome"""
    train = train or out
    use = [i for i, r in enumerate(rows) if r[out] is not None]
    grp = collections.defaultdict(list)
    for i in use: grp[rows[i]['name'], rows[i]['category']].append(i)
    ct, cy = {}, {}
    for g in grp.values():
        m = sum(rows[i][train] for i in g) / len(g); y = sum(rows[i][out] for i in g) / len(g)
        for i in g: ct[i] = rows[i][train] - m; cy[i] = rows[i][out] - y
    S = collections.Counter(); N = collections.Counter(); Sd = collections.Counter(); Nd = collections.Counter()
    for i in use:
        f, d = form[i], rows[i]['day']; S[f] += ct[i]; N[f] += 1; Sd[f, d] += ct[i]; Nd[f, d] += 1
    num = den = tot = 0.0
    for g in grp.values():
        sc = [(S[form[i]] - Sd[form[i], rows[i]['day']]) / (N[form[i]] - Nd[form[i], rows[i]['day']] + 20) for i in g]
        fl = [float(x > 0) for x in sc]; m = sum(fl) / len(g)
        for i, x, k in zip(g, fl, sc): num += (x - m) * cy[i]; den += (x - m) ** 2; tot += k * cy[i]
    return num / den, tot


real = [r['whistle_type'] for r in rows]; idx = collections.defaultdict(list)
for i, r in enumerate(rows): idx[r['category']].append(i)
random.seed(5); K = 1000
fake = []
for _ in range(K):
    f = list(real)
    for g in idx.values():
        lo = min(50, len(g) // 4); s = random.randint(lo, len(g) - lo)
        for j, i in enumerate(g): f[i] = real[g[(j + s) % len(g)]]
    fake.append(f)
for lab, out, tr in (('A next whistle has another name', 'A', None), ('B another name starts', 'B', None), ('M B minus its mirror', 'M', 'B'),
                     ('own name again (after the score)', 'O', None), ('B with touching sounds kept (after the score)', 'B0', None),
                     ('M with touching sounds kept (after the score)', 'M0', 'B0')):
    e, t = effect(out, real, tr); z = [effect(out, f, tr)[1] for f in fake]
    print('%-46s n %d effect %+.3f; borrowed forms reach it in %.4f' % (lab, sum(r[out] is not None for r in rows), e, (1 + sum(x >= t for x in z)) / (K + 1)))
