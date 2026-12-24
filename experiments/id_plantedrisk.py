"""T-2231. Fixed review budget over agreed simulated train estimates."""
import csv
from collections import Counter
from decimal import Decimal
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import sys

here = Path(__file__).parent
root = Path(sys.argv[1])


def read(name,digest):
    p = root/name
    if sha256(p.read_bytes()).hexdigest()!=digest:
        raise ValueError(p)
    with p.open() as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-plantedrisk-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        for row in rows:
            out.writerow({k:float(v) if isinstance(v,F) else v for k,v in row.items()})


def candidates():
    hosts = read('planted-hosts.csv','781ed2bbfcd2d08189691b7d6887253e631abaed2f0a8db64c9f091b84ec53f1')
    by_seed = {r['seed']:r for r in hosts}
    assert len(by_seed)==len({r['path'] for r in hosts})==144
    rows = read('planted.csv','ce71a1fd31eb74b79a0187ae3a1d8549072db65d07ad0185fd01cf8d95efcc0a')
    assert len(rows)==347
    for r in rows:
        meta = by_seed[r['seed']]
        assert Path(meta['path']).stem==r['host']
        if not (r['first_ms'] and r['second_ms']):
            continue
        a,b = Decimal(r['first_ms']),Decimal(r['second_ms'])
        if abs(a-b)>Decimal('.3'):
            continue
        avg = (a+b)/2
        bare = int(r['one_pulse'])
        errors = {}
        for key in ('sound','whale'):
            err = abs(avg-Decimal(r[key+'_ms']))
            errors[key+'_error'] = '' if bare else err
            for cut in (30,15):
                errors[key+str(cut)] = int(not bare and err>Decimal(cut)/100)
        yield dict(seed=r['seed'],host=r['host'],date=r['host'].split('.')[1][:8],
                   recorder=meta['recorder'],kind=meta['kind'],source=r['seed']+'-'+r['whale'],
                   train=r['train'],gap=abs(a-b),clicks=int(r['clicks_used']),mean=avg,bare=bare,**errors)


def weights(pool,scheme,rule):
    count = Counter(r[scheme] for r in pool) if scheme!='train' else None
    w = [F(1,count[r[scheme]]) if count else F(1) for r in pool]
    if rule in ('uniform','all'):
        return [v*(F(4,5) if rule=='uniform' else 1) for v in w]
    key = [r['gap'] if rule=='gap' else -r['clicks'] for r in pool]
    mass = Counter()
    for k,v in zip(key,w):
        mass[k] += v
    remaining = sum(w)*F(4,5)
    credit = {}
    for k in sorted(mass):
        credit[k] = min(F(1),remaining/mass[k])
        remaining -= credit[k]*mass[k]
    result = [v*credit[k] for k,v in zip(key,w)]
    assert sum(result)==sum(w)*F(4,5)
    return result


def summarize(pool,scheme,split):
    for rule in ('all','gap','clicks','uniform'):
        w = weights(pool,scheme,rule)
        if split=='total':
            for r,v in zip(pool,w):
                r[scheme+'_'+rule] = v
        groups = [('all',list(range(len(pool))))]
        if split=='total' and scheme=='train':
            for key in ('recorder','kind'):
                for v in sorted(set(r[key] for r in pool)):
                    groups.append((v,[i for i,r in enumerate(pool) if r[key]==v]))
        for group,idx in groups:
            kept = sum(w[i] for i in idx)
            s = dict(scheme=scheme,split=split,group=group,rule=rule,n=len(idx),kept=kept)
            for k in ('bare','sound30','whale30','sound15','whale15'):
                s[k] = sum(w[i]*pool[i][k] for i in idx)
            s['both30'] = sum(w[i]*pool[i]['sound30']*pool[i]['whale30'] for i in idx)
            s['sound_ok'] = kept-s['bare']-s['sound30']
            s['whale_ok'] = kept-s['bare']-s['whale30']
            if split=='total' and group=='all':
                print(scheme,rule,*[round(float(v),4) for v in list(s.values())[5:]])
            yield s


if __name__=='__main__':
    data = list(candidates())
    assert len(data)==125
    results = []
    print('weight rule kept bare sound30 whale30 sound15 whale15 both30 sound_ok whale_ok')
    for key in ('train','source','host','date'):
        results.extend(summarize(data,key,'total'))
        if key=='train':
            continue
        comparisons = Counter()
        for val in sorted(set(r[key] for r in data)):
            pool = [r for r in data if r[key]!=val]
            rows = list(summarize(pool,'train','drop_'+key+'='+val))
            results.extend(rows)
            _,g,c,u = [r['sound30'] for r in rows]
            comparisons['better' if g<min(c,u) else 'other'] += 1
        print(key,'omissions',sorted(comparisons.items()))
    write('decisions',data)
    write('summary',results)
