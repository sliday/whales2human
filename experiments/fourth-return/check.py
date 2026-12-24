"""Independent decimal clocks, reverse enumeration and exact count convolution."""
import csv
import hashlib
import re
import sys
from datetime import datetime
from collections import Counter, defaultdict
from decimal import Decimal as D
from fractions import Fraction
from itertools import groupby, product
from pathlib import Path
import xlrd

root = Path(sys.argv[1])
exp = Path(__file__).resolve().parents[1]


def manifest(name, prefix, size):
    rows = [line.split() for line in (exp/name).read_text().splitlines() if line.strip()]
    files = {f: h for h, f in rows if f.startswith(prefix) and f.endswith('.xls')}
    if len(files) != size:
        raise ValueError(f'Expected {size} files under {prefix}')
    return files


may = manifest('inputs.sha256', 'S04/', 27)
remote = manifest('paired-opening.sha256', 'Remote/', 33)
pins = {'roles.csv': '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
        'dialogues.csv': '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2',
        'birth.csv': 'a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7'}
if sys.argv[2:] not in ([], ['--catalogues']):
    raise SystemExit('check.py DATA [--catalogues]')
catalogues = len(sys.argv) > 2
if catalogues:
    pins['med.csv'] = '67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71'
    pins['pacific_coda_data.csv'] = '96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf'
for name, digest in {**pins, **may, **remote}.items():
    if hashlib.sha256((root/name).read_bytes()).hexdigest() != digest:
        raise ValueError(f'Unexpected input {name}')
print('verified SHA-256', len(pins)+len(may)+len(remote), 'files')


def read(path):
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def symbol(gaps):
    if not 2 <= len(gaps) <= 40 or any(not g.is_finite() or g <= 0 for g in gaps):
        return None
    r = round(gaps[-1]*(len(gaps)-1)/sum(gaps[:-1]), 9)
    return 0 if r < D('.8') else 2 if r > D('1.25') else 1


dates = {'sw'+v[5:]: r['date'] for r in read(exp.parent/'tools/encounters.csv')
         for v in r['views'].split() if v.startswith('S19A:')}
parts = [(D(r['TsTo']), r['REC'][6:9]) for r in read(root/'dialogues.csv')
         if r['REC'].startswith('sw061b')]
blocks = defaultdict(list)
slots = {}
valid = defaultdict(list)
for i, r in enumerate(read(root/'roles.csv'), 2):
    if int(r['Whale']) not in (1, 2):
        continue
    tag, rec, t = r['Tag'], r['REC'], D(r['TsTo'])
    if rec == 'sw061b00':
        part, = {v for u, v in parts if abs(u-t) <= D('.0001')}
        rec += '_'+part
    n = int(r['nClicks'])
    gaps = [D(r['ICI'+str(j)]) for j in range(1, n)] if 3 <= n <= 41 else []
    s = symbol(gaps)
    slots[tag, i] = int(r['Whale'])
    if s is not None:
        valid[dates[tag], n].append((tag, i, gaps))
    blocks['S19A', dates[tag], tag+'_'+rec].append((t, i, s))

days = {'CETI22-027': '2022-07-09'}
for number, day in [(70, 1), (86, 2), (104, 3), (109, 4), (116, 4), (157, 7),
                    (184, 10), (192, 10), (205, 13), (221, 13), (225, 13), (232, 15)]:
    days[f'CETI23-{number:03d}'] = f'2023-03-{day:02d}'
for name in [*may, *remote]:
    tag = Path(name).stem
    sh = xlrd.open_workbook(str(root/name)).sheet_by_index(0)
    if name in may:
        if not set(sh.col_values(1)[1:]) <= {0, 1}:
            continue
        key = ('S04', '2018-05-23' if tag.startswith('sw143') else '2018-05-20', tag)
    else:
        key = ('S62R' if tag in days else 'undated', days.get(tag, 'unknown'), tag)
    for j in range(int(name in may), sh.nrows):
        start = 4 if name in may else 0
        clicks = [D(str(t)) for t in sh.row_values(j)[start:] if t != '']
        if not clicks or (name in remote and len(clicks)<2):
            continue
        if name in may:
            clicks.sort()
        s = symbol([b-a for a,b in zip(clicks,clicks[1:])])
        if name in may and sh.cell_value(j, 0) != len(clicks):
            s = None
        if name in may:
            slots[tag, j+1] = int(sh.cell_value(j, 1))
        blocks[key].append((clicks[0], j+1, s))

for i, r in enumerate(read(root/'birth.csv'), 2):
    gaps = [D(r['ICI'+str(j)] or 'NaN') for j in range(1, 40)]
    while gaps and (gaps[-1].is_nan() or gaps[-1] == 0):
        gaps.pop()
    blocks['S05', '2023-07-08', r['Recording']].append((D(r['TfS']), i, symbol(gaps)))


if catalogues:
    for panel, file, field in [('S02','pacific_coda_data.csv','coda_number'), ('S782M','med.csv','codanum')]:
        for i, r in enumerate(read(root/file), 2):
            if len(r['date']) == 4 or r.get('file') == '18':
                continue
            day = r['date']
            if panel == 'S782M':
                day = datetime.strptime(day, '%m/%d/%Y').date().isoformat()
            prefix, suffix = re.fullmatch(r'(.*?)([0-9]+)', r[field]).groups()
            key = panel, day, (r['loc'], r.get('file',r['grpvar']), prefix)
            gaps = [D(r['ICI'+str(j)]) for j in range(1,int(r['nclicks']))]
            blocks[key].append((int(suffix), i, symbol(gaps)))


def pieces(events, numbered):
    if numbered and len({t for t,_,_ in events}) != len(events):
        raise ValueError('Nonunique suffixes')
    seq = []
    previous = None
    for t, i, s in sorted(events):
        if s is None or (previous is not None and t-previous > (1 if numbered else 10)):
            if len(seq) >= 4:
                yield tuple(seq)
            seq.clear()
        previous = t
        if s is not None:
            seq.append(s)
            if len(seq) == 24:
                yield tuple(seq)
                seq.clear()
    if len(seq) >= 4:
        yield tuple(seq)


def hits(seq):
    windows = list(zip(seq,seq[1:],seq[2:],seq[3:]))
    cycle = sum(a == d and len({a,b,c}) == 3 for a,b,c,d in windows)
    double = sum(a == d and b == c and b != a for a,b,c,d in windows)
    return cycle, double, double


def runs(seq):
    lengths = [(s,len(list(g))) for s,g in groupby(seq)]
    return lengths[0], lengths[-1], tuple(sorted(lengths))


def enumerate_back(seq):
    # Build right to left. All copies of a triple share a single branch.
    edges = Counter(zip(seq, seq[1:], seq[2:]))
    heads = defaultdict(list)
    for a,b,c in edges:
        heads[b,c].append(a)
    cycle, double, matched = Counter(), Counter(), Counter()
    first, last, lengths = runs(seq)
    closed = []

    def visit(b, c, d, left, ncycle, ndouble, length):
        if not left:
            if (b,c) == seq[:2]:
                cycle[ncycle] += 1
                double[ndouble] += 1
                if ((b,length) == first and (not closed or closed[0] == last)
                        and sorted(closed+[(b,length)]) == list(lengths)):
                    matched[ndouble] += 1
            return
        for a in heads[b,c]:
            edge = (a,b,c)
            if edges[edge]:
                edges[edge] -= 1
                if a != b:
                    closed.append((b,length))
                hit = a == d and a != b
                visit(a, b, c, left-1, ncycle+(hit and b!=c and c!=a),
                      ndouble+(hit and b==c), length+1 if a==b else 1)
                if a != b:
                    closed.pop()
                edges[edge] += 1

    if seq[-2] != seq[-1]:
        closed.append((seq[-1],1))
    visit(*seq[-2:], None, len(seq)-2, 0, 0, 1 if closed else 2)
    return cycle, double, matched


def combine(rows):
    counts = Counter({0:1})
    for _, _, h in rows:
        new = Counter()
        for (a,n), (b,m) in product(counts.items(), h.items()):
            new[a+b] += n*m
        counts = new
    return counts


def summary(label, rows):
    hist = combine(rows)
    n = sum(hist.values())
    obs = sum(v for _,v,_ in rows)
    expectation = Fraction(sum(k*v for k,v in hist.items()), n)
    tail = sum(v for k,v in hist.items() if k >= obs)
    lower = sum(v for k,v in hist.items() if k <= obs)
    tilted = sum(v << k for k,v in hist.items())
    rejected = running = 0
    for k in sorted(hist, reverse=True):
        running += hist[k]
        if running*20 <= n:
            rejected += hist[k] << k
    print(label, 'pieces', len(rows), 'movable', sum(len(h)>1 for _,_,h in rows),
          'windows', sum(w for w,_,_ in rows), 'observed', obs, 'expected', float(expectation),
          'range', min(hist), max(hist), 'tail', tail/n, 'lower', lower/n,
          'best', format(D(hist[max(hist)])/D(n), '.12E'), 'power', rejected/tilted)
    return obs-expectation


# Check all margins on seven-symbol sequences by literal enumeration.
short = defaultdict(Counter)
for seq in product(range(3), repeat=7):
    key = seq[:2], seq[-2:], tuple(sorted(zip(seq,seq[1:],seq[2:])))
    for k, v in enumerate(hits(seq)):
        short[k, key, runs(seq) if k == 2 else None][v] += 1
for seq in product(range(3), repeat=7):
    key = seq[:2], seq[-2:], tuple(sorted(zip(seq,seq[1:],seq[2:])))
    for k, h in enumerate(enumerate_back(seq)):
        if h != short[k, key, runs(seq) if k == 2 else None]:
            raise ValueError(seq)

panels = defaultdict(lambda: defaultdict(list))
for (panel, day, block), events in sorted(blocks.items()):
    rows = panels[panel][day]  # Retain sampled dates without eligible pieces.
    for seq in pieces(events, panel in ('S02','S782M')):
        scores = list(zip(hits(seq), enumerate_back(seq)))
        if any(not h[v] for v,h in scores):
            raise ValueError((day, block, seq))
        rows.append([(len(seq)-3, v, h) for v,h in scores])
for k, kind in enumerate(('XYZX', 'XYYX', 'XYYX-matched')):
    print(kind)
    for panel, dates in panels.items():
        delta = [summary(day, [r[k] for r in rows]) for day, rows in dates.items()]
        total = summary(panel, [r[k] for rows in dates.values() for r in rows])
        if len(delta)>1:
            print('date deletion range', float(total-max(delta)), float(total-min(delta)))


# Corrected views. Index by date and count first, then compare all gaps.
disputed, matches = set(), Counter()
for same in valid.values():
    for pos, (tag, i, gaps) in enumerate(same):
        for other, j, ref in same[:pos]:
            if tag != other and all(abs(x-y) < D('.002') for x,y in zip(gaps,ref)):
                pair = tuple(sorted((slots[tag,i], slots[other,j])))
                matches[pair] += 1
                if pair == (1,1):
                    disputed.update([(tag,i), (other,j)])
print('cross-tag pairs', sorted(matches.items()), 'disputed rows', len(disputed))


def frequencies(symbols, length):
    # Each role contributes a consecutive circular substring to a window.
    n = len(symbols)
    counts = Counter((symbols*2)[j:j+length] for j in range(n))
    return {key: Fraction(count,n) for key,count in counts.items()}


def schedule(seq):
    shapes, roles = zip(*seq)
    by_role = {r: tuple(x for x,t in seq if t == r) for r in set(roles)}
    double = hits(shapes)[1]
    abba = both = 0
    expected = subset = Fraction()
    for i in range(len(seq)-3):
        window = roles[i:i+4]
        prob = Fraction()
        factors = {r: frequencies(by_role[r], window.count(r)) for r in set(window)}
        for x,y in product(range(3), repeat=2):
            if x == y:
                continue
            mass = Fraction(1)
            for r, table in factors.items():
                part = tuple(s for s,t in zip((x,y,y,x),window) if t == r)
                mass *= table.get(part, 0)
            prob += mass
        expected += prob
        if hits(window)[1]:
            abba += 1
            both += hits(shapes[i:i+4])[1]
            subset += prob
    return len(seq)-3, hits(shapes)[0], double, expected, abba, both, subset


for panel in ('S19A', 'S04'):
    tags = defaultdict(set)
    for p, day, name in blocks:
        if p == panel:
            tags[day].add(name.split('_')[0])
    for view in (min,max):
        totals = []
        breaks = 0
        for (p, day, name), events in blocks.items():
            if p != panel or name.split('_')[0] != view(tags[day]):
                continue
            if name in ('sw140b_Coda_27','sw143a_Coda_8'):
                continue
            tag = name.split('_')[0] if p == 'S19A' else name
            marked = []
            for t,i,s in events:
                if (tag,i) in disputed:
                    s = None
                    breaks += 1
                marked.append((t,i,None if s is None else (s,slots[tag,i])))
            totals.extend(schedule(seq) for seq in pieces(marked,False))
        n, cycle, double, mean, abba, both, subset = map(sum,zip(*totals))
        print('corrected',panel,view.__name__,'breaks',breaks,'pieces',len(totals),
              'windows',n,'XYZX',cycle,'XYYX',double,'rotation mean',float(mean),
              'ABBA windows',abba,'hits',both,'rotation mean',float(subset))
