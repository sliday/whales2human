"""Concordant four-peak splits and matched per-recording gain controls."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import csv
import sys

here = Path(__file__).parent.resolve()
methods = ('lag','log_rms')
rules = ('agree',*methods,'all_lag','all_log_rms')


def save(name,rows):
    with (here/f'id-splitagreement-{name}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def read(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        yield from csv.DictReader(f)


def gain(r):
    if r['method']=='log_rms':
        return float(r['gain'])
    factor = {'S04':60,'Remote':96,'S07':1}[r.get('panel','S07')]
    a,b,c,d = sorted(round(float(v)*factor) for v in r['values'].split())
    g = Fraction(2*(c-b),d-a+c-b)
    assert abs(float(g)-float(r['gain']))<1e-12
    return g


def freeze(paths):
    data = defaultdict(dict)
    blocks = defaultdict(list)
    for path,digest in zip(paths,('7a4f1b05ff1230c3201154d7cb6366bac7818676304bdb62fd9d904c73ed5f41',
                                  '23c2927c84a8d548dfb11b072d5bcff98c08ff299982b15742e889845f41dafd'),strict=True):
        for r in read(path,digest):
            key = r.get('panel','S07'),r['day'],r.get('file',r.get('component')),r['second']
            assert r['method'] not in data[key]
            data[key][r['method']] = r
    assert len(data)==7671
    for key in data:
        p,d,f,_ = key
        blocks[p,d,d if p=='S07' else f].append(key)
    frozen = {}
    for keys in blocks.values():
        for key in keys:
            l,r = (data[key][m] for m in methods)
            a,b = l['paired_rank'],r['paired_rank']
            state = ('unavailable' if int(l['unavailable']) or int(r['unavailable']) else
                     'agree' if a and a==b else 'different' if a and b else
                     'lag_only' if a else 'rms_only' if b else 'neither')
            frozen[key] = dict(state=state,agree=int(state=='agree'))
        budget = sum(frozen[k]['agree'] for k in keys)
        for m in methods:
            g = {k:gain(data[k][m]) for k in keys if int(data[k][m]['issued'])}
            if budget:
                cut = sorted(g.values(),reverse=True)[budget-1]
                weight = Fraction(budget-sum(v>cut for v in g.values()),sum(v==cut for v in g.values()))
            for k in keys:
                frozen[k][m] = (weight if g[k]==cut else int(g[k]>cut)) if budget and k in g else 0
                frozen[k]['all_'+m] = int(k in g)
            assert sum(frozen[k][m] for k in keys)==budget
    return data,frozen


def evaluate(data,frozen):
    counts = defaultdict(Counter)
    for (p,d,f,t),selection in frozen.items():
        rec = data[p,d,f,t]
        c = rec['lag']['category']
        assert c==rec['log_rms']['category']
        for rule in rules:
            src = rec['lag' if rule=='agree' else rule.removeprefix('all_')]
            w = selection[rule]
            v = counts[p,d,rule]
            v['seconds'] += 1
            v['balanced'] += int(c=='2+2')
            v['offers'] += w
            if w:
                assert int(src['issued'])
                outcome = ('exact' if int(src['exact']) else 'wrong') if c=='2+2' else c
                v[outcome] += w
                v['clean_errors'] += w*int(outcome not in ['exact','incomplete'])
    cols = ('seconds','balanced','offers','exact','wrong','4+0','3+1','other','clean_errors','incomplete')
    for p in ('Remote','S04','S07'):
        days = sorted({d for q,d,m in counts if q==p})
        for rule in rules:
            total = sum((counts[p,d,rule] for d in days),Counter())
            samples = [('all',total)]+[(d,counts[p,d,rule]) for d in days]+[('omit '+d,total-counts[p,d,rule]) for d in days]
            for day,v in samples:
                assert v['offers']==v['exact']+v['clean_errors']+v['incomplete']
                yield dict(panel=p,day=day,rule=rule,**{k:v[k] for k in cols})


if __name__=='__main__':
    data,frozen = freeze(list(map(Path,sys.argv[1:])))
    save('weights',[dict(panel=p,day=d,recording=f,second=t,**v) for (p,d,f,t),v in frozen.items()])
    rows = list(evaluate(data,frozen))
    save('summary',rows)
    for p in ('Remote','S04','S07'):
        print(p,Counter(v['state'] for k,v in frozen.items() if k[0]==p))
        for m in methods:
            delta = []
            for r in rows:
                if r['panel']==p and r['day'].startswith('omit ') and r['rule']=='agree' and r['balanced'] and r['offers']:
                    s = next(x for x in rows if x['panel']==p and x['day']==r['day'] and x['rule']==m)
                    delta.append((r['exact']-s['exact'],r['clean_errors']-s['clean_errors']))
            print(m,len(delta),[(str(min(x)),str(max(x))) for x in zip(*delta)])
