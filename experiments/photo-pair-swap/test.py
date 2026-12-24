"""Within-day exchange of two photo labels. Uses the printed precision."""
from collections import defaultdict
from decimal import Decimal
from itertools import combinations
from pathlib import Path
from statistics import mean, median
import sys
import hashlib

p = Path(sys.argv[1])
assert hashlib.sha256(p.read_bytes()).hexdigest() == 'edee5098c567f9d4d506df1621d8e209a55917fe652222d803027cff1500a774'
values = defaultdict(list)
for line in p.read_text().splitlines()[2:41]:
    sheet, whale, day, recording, ipi = [s.strip() for s in line.split('|')[1:6]]
    values[sheet,whale,day].append(Decimal(ipi))
pool = {key:median(x) for key,x in values.items()}
dates = sorted({k[2] for k in pool})
print('files',sum(map(len,values.values())),'whale-sheet-days',len(pool),'dates',len(dates))


def credit(a,b):
    return 1 if a < b else 0 if a > b else .5


def score(omit):
    primary, secondary = [], []
    for day in dates:
        if day == omit:
            continue
        names = [(s,w) for s,w,d in pool if d == day]
        pairs = 0
        two_scores, one_scores = [], []
        for (s,a),(t,b) in combinations(names,2):
            if s != t:
                continue
            pairs += 1
            costs = []
            for u,v in [(a,b),(b,a)]:
                ref = [m for (j,k,d),m in pool.items()
                       if j == s and k == u and d not in (day,omit)]
                if ref:
                    m = median(ref)
                    x,y = abs(pool[s,u,day]-m),abs(pool[s,v,day]-m)
                    one_scores.append(credit(x,y))
                    costs.append((x,y))
            if len(costs) == 2:
                two_scores.append(credit(*map(sum,zip(*costs))))
        if two_scores:
            primary.append(mean(two_scores))
        if one_scores:
            secondary.append(mean(one_scores))
        if omit is None:
            print(day,'pairs',pairs,'two',two_scores,'one',one_scores)
    return [(len(x), round(mean(x),5) if x else 'NA') for x in (primary,secondary)]


for drop in [None]+dates:
    print('omit',drop,*score(drop))

# Post hoc: when the same two names recur, wins can be dependent.
# Fix singleton identities and swap only the six eligible daily pairs.
from itertools import product
original = pool.copy()
blocks = []
for day in dates:
    for sheet in sorted({s for s,w,d in pool if d == day}):
        keys = [key for key in pool if key[0] == sheet and key[2] == day and
                any(s == sheet and w == key[1] and d != day for s,w,d in pool)]
        if len(keys) >= 2:
            assert len(keys) == 2
            blocks.append(keys)
observed = score('full')[0][1]
null = []
for mask in product((0,1),repeat=len(blocks)):
    pool = original.copy()
    for flip,(a,b) in zip(mask,blocks):
        if flip:
            pool[a],pool[b] = pool[b],pool[a]
    null.append(score('full')[0][1])
print('post hoc swaps with refit',sum(x>=observed for x in null),'of',len(null))
