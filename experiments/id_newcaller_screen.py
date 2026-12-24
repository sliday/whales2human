"""Shared post-score correction for T-2529. Exclude both sides before eligibility."""
from collections import defaultdict
import csv
from datetime import datetime
from decimal import Decimal
from hashlib import sha256

LIMIT = Decimal('0.002')


def screen(path):
    assert sha256(path.read_bytes()).hexdigest()=='53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'
    rows,groups,raw_first = [],defaultdict(list),{}
    with path.open(encoding='utf-8-sig') as file:
        for i,r in enumerate(csv.DictReader(file)):
            d = datetime.strptime(r['Date'].replace('-','/'),'%d/%m/%Y').date()
            n = int(r['nClicks'])
            g = tuple(Decimal(r[f'ICI{j}'] or 0) for j in range(1,n))
            if g:
                groups[d,n].append((g,i))
            w = r['IDN']
            raw_first[w] = min(d,raw_first.get(w,d))
            gaps = tuple(round(float(x),4) for x in g) if 3<=n<=10 else ()
            rows.append((d,n,r['CodaType'].upper(),r['Unit'],w,round(float(r['Duration']),4),gaps))
    removed,conflict = set(),set()
    audit = []
    for (d,n),items in sorted(groups.items()):
        items.sort()
        pairs = disputed = 0
        for k,(g,i) in enumerate(items):
            for j in range(k+1,len(items)):
                h,other = items[j]
                if h[0]-g[0]>=LIMIT:
                    break
                if all(abs(a-b)<LIMIT for a,b in zip(g,h)):
                    pairs += 1
                    removed.update((i,other))
                    u,v = rows[i][4],rows[other][4]
                    if u!=v and known(u) and known(v):
                        conflict.update((i,other))
                        disputed += 1
        if pairs:
            audit.append(dict(day=d,n=n,pairs=pairs,removed=sum(i in removed for _,i in items),
                              disputed_pairs=disputed,disputed_rows=sum(i in conflict for _,i in items)))
    batches = defaultdict(lambda: defaultdict(list))
    first = {}
    for i,(d,n,t,u,w,length,g) in enumerate(rows):
        if i in removed:
            continue
        first[w] = min(d,first.get(w,d))
        if (g and min(g)>0 and length>0 and len(u)==1 and u.isalpha()
                and known(w) and t and 'NOISE' not in t):
            batches[d][u,t,n].append((w,(tuple(x/sum(g) for x in g),(length,))))
    # On the pinned file no retained query changes first-date status.
    assert all((first[w]==d)==(raw_first[w]==d) for d,batch in batches.items()
               for group in batch.values() for w,_ in group)
    return batches,first,audit


def known(w):
    return len(w)==4 and w.isdigit() and int(w)>0
