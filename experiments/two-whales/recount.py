"""Second program for S, p and p_year: standard library, plain loops, no code shared with core.py.
Usage: recount.py CSV"""
import csv, sys
from itertools import combinations, product

codas = []
with open(sys.argv[1], encoding='utf-8-sig', newline='') as f:
    for r in csv.DictReader(f):
        if r['IDN'] in ('5722', '5727'):
            d, m, y = r['Date'].replace('-', '/').split('/')
            gaps = []
            for i in range(1, 9):
                if float(r[f'ICI{i}']) == 0:
                    break
                gaps.append(float(r[f'ICI{i}']))
            codas.append((int(r['codaNUM2018']), r['IDN'], f'{y}-{int(m):02d}-{int(d):02d}', [0.0] * (8 - len(gaps)) + gaps))
near = []
for n, w, day, v in codas:
    far = sorted((round(sum((a - b) ** 2 for a, b in zip(v, u)), 12), k, x, e) for k, x, e, u in codas if e != day)
    near.append([(x, e) for _, _, x, e in far[:5]])
members = {}
for i, (_, w, day, _) in enumerate(codas):
    members.setdefault((w, day), []).append(i)
# group equal vote patterns to keep the loops short
pattern = {}
for b, idx in members.items():
    if len(idx) >= 3:
        c = {}
        for i in idx:
            k = tuple(sorted(near[i]))
            c[k] = c.get(k, 0) + 1
        pattern[b] = (len(idx), list(c.items()))


def S(name):
    share = {'5722': [], '5727': []}
    for b, (n, pats) in pattern.items():
        right = sum(c for ks, c in pats if (sum(name[k] == '5722' for k in ks) >= 3) == (name[b] == '5722'))
        share[name[b]].append(right / n)
    return sum(sum(v) / len(v) for v in share.values()) / 2


real = {b: b[0] for b in members}
days = sorted({d for _, d in members})
both = [d for d in days if ('5722', d) in members and ('5727', d) in members]
alone = [b for b in sorted(members) if b[1] not in both]
s = S(real)
print(f'S {s:.4f}')


def arrangements(groups):
    options = [list(combinations(g, sum(b[0] == '5722' for b in g))) for g in groups]
    for swap in product((0, 1), repeat=len(both)):
        base = dict(real)
        for d, x in zip(both, swap):
            if x:
                base['5722', d], base['5727', d] = '5727', '5722'
        for chosen in product(*options):
            took = {b for c in chosen for b in c}
            for b in alone:
                base[b] = '5722' if b in took else '5727'
            yield base


for label, groups in (('p', [alone]), ('p_year', [[b for b in alone if b[1][:4] == y] for y in sorted({b[1][:4] for b in alone})])):
    n = hit = 0
    for name in arrangements(groups):
        n += 1
        hit += S(name) >= s - 1e-9
    print(f'{label} {hit}/{n} = {hit / n:.6f}')
