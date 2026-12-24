"""A second program from the text of plan.md, sharing no code with second_voice.py.  python3 -I check.py TABLE"""
import csv, sys
from statistics import median as med
rows = []
for x in csv.DictReader(open(sys.argv[1], encoding='utf-8-sig')):
    n = int(float(x['nClicks'])); t = [float(x['TsTo'])]
    for k in range(1, min(n - 1, 40) + 1): t.append(t[-1] + float(x['ICI%d' % k] or 0))
    v = [float(x['IPI%d' % k] or 0) for k in range(1, min(n, 40) + 1)]
    f = x['Focal'] in ('1', '1.0'); d = x['Date']
    for h, m in (('מרץ', '03'), ('אפר', '04'), ('מאי', '05')): d = d.replace(h, m)
    rows.append([x['Tag'], x['REC'], ('W', x['Tag']) if f else (x['REC'], x['Whale']), d, t, v, med(v)])
N = len(rows); over = [[j for j in range(N) if j != i and rows[j][1] == rows[i][1] and not (rows[j][4][0] > rows[i][4][-1] or rows[i][4][0] > rows[j][4][-1])] for i in range(N)]
alone = {}
for i in range(N):
    if not over[i]: alone.setdefault(rows[i][2], []).append(i)
own = {w: med(rows[i][6] for i in l) for w, l in alone.items() if len(l) > 2}
allp = [(i, j) for i in range(N) for j in over[i] if i < j]
use = [(i, j) for i, j in allp if rows[i][2] in own and rows[j][2] in own and rows[i][2] != rows[j][2] and abs(own[rows[i][2]] - own[rows[j][2]]) >= .2]
size = {}
for i, _ in use: size[rows[i][3], rows[i][0]] = size.get((rows[i][3], rows[i][0]), 0) + 1
tag = {}
for (d, t), n in sorted(size.items()): tag[d] = max(tag.get(d, (0, '')), (n, t))
use = [(i, j) for i, j in use if tag[rows[i][3]][1] == rows[i][0]]
is_ = lambda v, s: abs(v - s) <= .1
def lone(w, o):
    l = alone[w]; h = p = c = n = 0
    for i in l:
        s = med(rows[k][6] for k in l if k != i)
        if is_(rows[i][6], s): h += 1; n += len(rows[i][5]); c += sum(is_(q, own[o]) and not is_(q, s) for q in rows[i][5])
        elif is_(rows[i][6], own[o]): p += 1
    return h / len(l), p / len(l), c / n if n else 0
one = two = same = bad = exp = tot = 0
for i, j in use:
    a, b = rows[i][2], rows[j][2]; A, B = lone(a, b), lone(b, a); x, y = rows[i][6], rows[j][6]
    same += (is_(x, own[a]) and is_(y, own[a])) or (is_(x, own[b]) and is_(y, own[b]))
    two += A[0] * B[1] + A[1] * B[0]; one += (A[0] ** 2 + A[1] ** 2 + B[0] ** 2 + B[1] ** 2) / 2
    if is_(x, own[a]) and is_(y, own[b]):
        bad += sum(is_(q, own[b]) for q in rows[i][5]) + sum(is_(q, own[a]) for q in rows[j][5])
        exp += len(rows[i][5]) * A[2] + len(rows[j][5]) * B[2]; tot += len(rows[i][5]) + len(rows[j][5])
def copy(x, y):
    m = min(len(x), len(y))
    return max(sum(any(abs(u + b - a - w) <= .002 for u in x) for w in y) for a in x for b in y) >= max(4, m - 1)
t = [(i, j) for i, j in allp if min(len(rows[i][4]), len(rows[j][4])) > 3]
print(len(allp), 'overlapping pairs,', len(use), 'used on', len({rows[i][3] for i, _ in use}), 'dates')
print(f'sound like one whale {same}, if two {two:.1f}, if one {one:.1f}, false share {(same - two) / (one - two):+.3f}')
print(f'clicks like the partner {bad} of {tot}, expected {exp:.1f}, excess {(bad - exp) / tot:+.4f}')
print('copied rhythm', sum(copy(rows[i][4], rows[j][4]) for i, j in t), 'of', len(t))
