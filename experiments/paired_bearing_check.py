"""Recount the acoustic support ceiling from S19A alone, standard library."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import sys

source = Path(sys.argv[1])/'dswp-2014-2016-retagged-maor-2025.csv'
if sha256(source.read_bytes()).hexdigest() != '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856':
    raise ValueError('S19A version mismatch')

rows = defaultdict(list)
gaps, start, role = {}, {}, {}
with source.open(newline='') as f:
    for i, row in enumerate(csv.DictReader(f), 2):
        # Links and vetoes require equal counts, so other counts cannot affect these.
        if int(row['nClicks']) != 5:
            continue
        gaps[i] = [float(row[f'ICI{j}']) for j in range(1, 5)]
        if min(gaps[i]) <= 0:
            continue
        rows[row['Tag']].append(i)
        start[i] = float(row['TsTo'])
        flag, whale = row['Focal'], row['Whale']
        role[i] = int((flag, whale) == ('1.0', '1')) - int(flag == '0.0' and whale not in ('', '1'))


def margin(i):
    return gaps[i][0]-gaps[i][3]


for x, y, lag in [('sw078a','sw078c',-2466.838), ('sw090a','sw090b',-1449.715),
                  ('sw091a','sw091b',-2000.202)]:
    for tag in (x, y):
        focal = [i for i in rows[tag] if role[i] == 1]
        assert focal
        print(tag, 'focal and ordinary', len(focal), sum(margin(i) <= 0 for i in focal))
    links, veto = defaultdict(list), set()
    for i in rows[x]:
        for j in rows[y]:
            if any(abs(a-b) > .002000000001 for a,b in zip(gaps[i], gaps[j])):
                continue
            if role[i] == role[j] == 1:
                veto.update([i, j])
            delta = start[j]-start[i]-lag
            if abs(delta) <= .5 and abs(delta+sum(gaps[j])-sum(gaps[i])) <= .5:
                links[i].append(j)
                links[j].append(i)
    counts = Counter()
    for i, partners in links.items():
        if role[i] != 1 or i in veto or len(partners) != 1:
            continue
        j = partners[0]
        if len(links[j]) != 1 or role[j] != -1:
            continue
        counts['links'] += 1
        counts['ordinary'] += margin(i) <= 0
        counts['different class'] += (margin(i) > 0) != (margin(j) > 0)
        counts['quick by more than tolerance'] += margin(i) > .004000000002
        if margin(i) <= 0:
            print('ordinary source lines', i, j)
    print(x, y, counts)
