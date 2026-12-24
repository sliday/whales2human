"""T-2235. Frozen planted gap screen on BLE3 queries only."""
from collections import Counter, defaultdict
from decimal import Decimal as D
from fractions import Fraction as F
import csv
from hashlib import sha256
from pathlib import Path
import sys

here = Path(__file__).parent
root = Path(sys.argv[1])


def read(name,digest):
    p = root/(name+'.csv')
    if sha256(p.read_bytes()).hexdigest()!=digest:
        raise ValueError(p)
    with p.open() as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-spacingtransfer-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        for row in rows:
            out.writerow({k:float(v) if isinstance(v,F) else v for k,v in row.items()})


def audit():
    planted = read('id-plantedrisk-decisions','8e80f77c1ea357f8a08f2e2b2ab65ca818729b0423ba3842dfa928f788f00df7')
    ref = read('id-echoretrieve-decisions','458b6481a1b408c1a9b7989ca5c3000f385974cd663d19dc6864e343a460fa09')
    raw = read('spacing','ce07f6fa73036da578b43906437c2d2b60a55311a9213961dda3d656daa58a05')
    edges = read('pairs','ad0d48efe32a4d050bb08bbb2091cf1e55c98a713614302a2e548638b4c1dd88')
    cut = max(D(r['gap']) for r in planted if D(r['train_gap'])==1)
    assert cut==D('.0530') and sum(D(r['gap'])<=cut for r in planted)==100
    hosts = {r['host'] for r in planted}
    pools = defaultdict(dict)
    links = defaultdict(set)
    spacing = {r['row']:r for r in raw}
    for r in raw:
        if r['spacing_ms']:
            pools[r['file']][r['row']] = D(r['spacing_ms'])
    for r in edges:
        links[r['first_recorder']].add(r['second_recorder'])
    assert len(links)==len(ref)==408
    for r in ref:
        a = r['a']
        s = spacing[a]
        assert s['file']==r['first'] and s['spacing_ms']==r['query_ms']
        assert links[a]==set(r['partners'].split('|'))
        assert {spacing[b]['file'] for b in links[a]}=={r['second']}
        pool = pools[r['second']]
        assert set(pool)==set(filter(None,r['candidates'].split('|')))
        value = s['spacing_ms']
        gap = abs(D(s['first_ms'])-D(s['second_ms'])) if value else ''
        d = {b:abs(v-D(value)) for b,v in pool.items()} if value else {}
        nearest = {k for k in d if d[k]==min(d.values())}
        score = F(len(nearest&links[a]),len(nearest)) if nearest else F()
        assert float(score)==float(r['credit'])
        inside = [k for k,v in d.items() if v<=D('.15')]
        remaining = [k for k in inside if k not in links[a]]
        assert (inside[0] if len(inside)==1 else '')==r['picked']
        assert (remaining[0] if len(remaining)==1 else '')==r['masked_pick']
        pairs = [d[k] for k in sorted(links[a]&d.keys())]
        n = len(pairs)
        tight = sum(v<=D('.15') for v in pairs)
        loose = sum(v<=D('.3') for v in pairs)
        yield dict(a=a,day=r['day'],file=s['file'],other=r['second'],state=r['state'],
                   overlap=int(s['file'] in hosts or r['second'] in hosts),primary=int(r['primary']),
                   clicks=int(s['clicks_used']),gap=gap,keep=int(bool(value) and gap<=cut),
                   differences=' '.join(map(str,pairs)),edges=n,raw_tight=tight,raw_loose=loose,
                   tight=F(tight,n or 1),loose=F(loose,n or 1),mad=sum(map(F,pairs),F())/(n or 1),
                   credit=score,correct=int(r['picked'] in links[a]),
                   wrong=int(bool(r['picked']) and r['picked'] not in links[a]),masked=int(len(remaining)==1))


def rank(batch):
    n = sum(r['keep'] for r in batch)
    clicks = Counter(r['clicks'] for r in batch)
    for r in batch:
        higher = sum(v for k,v in clicks.items() if k>r['clicks'])
        r['click'] = F(min(clicks[r['clicks']],max(0,n-higher)),clicks[r['clicks']])
        r['random'] = F(n,len(batch))
        r['base'] = 1
    assert sum(r['click'] for r in batch)==n


def summarize(data):
    for clean in (0,1):
        pool = [r for r in data if r['gap']!='' and not (clean and r['overlap'])]
        panels = [('measured',pool),('paired',[r for r in pool if r['edges']]),
                  ('primary',[r for r in pool if r['primary']])]
        panels.extend((state,[r for r in pool if r['state']==state]) for state in sorted(set(r['state'] for r in pool)))
        for panel,group in panels:
            for mode in ('query','issued','masked'):
                batch = [r for r in group if mode=='query' or
                         (r['masked'] if mode=='masked' else r['correct']+r['wrong'])]
                if not batch:
                    continue
                dates = sorted(set(r['day'] for r in batch))
                splits = [('total',batch)]
                for d in dates:
                    subset = [r for r in batch if r['day']==d]
                    rank(subset)
                    splits.append((d,subset))
                    if len(dates)>1:
                        splits.append(('drop'+d,[r for r in batch if r['day']!=d]))
                for split,rows in splits:
                    for method in ('base','keep','click','random'):
                        s = dict(clean=clean,panel=panel,mode=mode,split=split,rule=method,n=len(rows),
                                 retained=sum(r[method] for r in rows))
                        for k in ('edges','raw_tight','raw_loose','tight','loose','mad','credit','correct','wrong','masked'):
                            s[k] = sum(r[k]*r[method] for r in rows)
                        s['held'] = len(rows)-s['correct']-s['wrong']
                        if s['retained'] and all(r['edges'] for r in rows):
                            s['tight_rate'] = s['tight']/s['retained']
                            s['mean_abs_ms'] = s['mad']/s['retained']
                        else:
                            s['tight_rate'] = s['mean_abs_ms'] = ''
                        if split=='total' and mode=='query' and panel in ('paired','primary','missing_reference','measured'):
                            print(clean,panel,method,*(round(float(v),3) for v in list(s.values())[5:18]))
                        yield s


if __name__=='__main__':
    data = list(audit())
    print('state,eligible,kept',sorted(Counter((r['state'],r['keep']) for r in data).items()))
    print('clean panel rule n retained edges raw_tight raw_loose tight loose sum_abs credit correct wrong masked held')
    write('decisions',data)
    write('summary',list(summarize(data)))
