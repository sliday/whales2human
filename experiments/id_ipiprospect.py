"""T-2227. Past-only before files for late-only ADEON query eligibility."""
import csv
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from datetime import datetime
import sys

here = Path(__file__).resolve().parent
path = Path(sys.argv[1])/'adeon-wideband-ipi-days.csv'
if sha256(path.read_bytes()).hexdigest()!='75c667f90c3c72f8a68d13a6bec133b0756dcc0d15e2c3202ddf202943671a76':
    raise ValueError('Expected #2222 table')
with path.open() as f:
    rows = list(csv.DictReader(f))
assert len(rows)==len(set(r['station_day'] for r in rows))==249
assert len(set(r[k] for r in rows for k in ('bef_obj','aft_obj')))==498
for r in rows:
    assert r['bef_raw_sr']==r['aft_raw_sr']
    assert float(r['bef_dt_s'])<0<float(r['aft_dt_s'])
    dev = r['site']=='ble' and r['season']=='2018-2019' and '2018-11-01'<=r['date']<='2019-01-31'
    assert dev==(r['split']=='DEV')
    qualified = all(float(r[k+'_z_joint_h'] or 0)>=4.5 for k in ('bef','aft'))
    assert qualified==bool(int(r['pair_both_qual']))


def ipi(r,key):
    v = Decimal(r[key+'_ipi_ms'])*10000
    assert v==int(v)
    return int(v)


def write(key,rows):
    with (here/f'id-ipiprospect-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def stamp(key):
    return datetime.strptime(key.split('.')[-2],'%Y%m%dT%H%M%SZ')


for r in rows:
    for side in ('bef','aft'):
        r[side] = stamp(r[side+'_obj'])
        assert (r[side]-stamp(r['primary_recording'])).total_seconds()==float(r[side+'_dt_s'])
        r[side+'_ok'] = float(r[side+'_z_joint_h'] or 0)>=4.5


def group(r):
    return r['site'],r['season'],r['amar']


def select(q,pool,paired):
    d = {s['station_day']:abs(ipi(q,'aft')-ipi(s,'bef')) for s in pool
         if not paired or s['aft_ok']}
    inside = [k for k in d if d[k]<=2500]
    nearest = [k for k in d if d[k]==min(d.values())]
    one = nearest[0] if len(nearest)==1 and nearest[0] in inside else ''
    single = inside[0] if len(inside)==1 else ''
    true = q['station_day']
    return dict(n=len(d),inside=len(inside),collisions=sum(k!=true for k in inside),
                near=one,single=single,credit=Fraction(int(true in nearest),len(nearest)) if nearest else 0)


def panel(mode):
    base = [r for r in rows if r['split']!='DEV' and
            (mode=='nondev' or r['split']=='BLIND_UNTOUCHED')]
    for r in base:
        if not r['aft_ok']:
            continue
        pool = sorted((s for s in base if group(r)==group(s) and s['bef_ok'] and s['bef']<r['aft']),
                      key=lambda s:s['bef'])
        ref = select(r,pool,True)
        primary = select(r,pool,False)
        last = pool[-1] if pool else None
        latest = last['station_day'] if last else ''
        same = latest if last and last['bef'].date()==r['aft'].date() else ''
        assert (r in pool)==r['bef_ok']
        yield dict(panel=mode,site=r['site'],season=r['season'],amar=r['amar'],day=r['station_day'],
                   present=int(r in pool),**primary,latest=latest,same=same,
                   lag=int((r['aft']-last['bef']).total_seconds()) if last else '',
                   candidates=' '.join(s['station_day'] for s in pool),
                   **{'ref_'+k:v for k,v in ref.items()})


def match(rows):
    by_group = defaultdict(list)
    for r in rows:
        by_group[group(r)].append(r)
    for batch in by_group.values():
        valid = [r for r in batch if r['n']]
        for method in ('single','near'):
            n = sum(bool(r[method]) for r in batch)
            for r in batch:
                w = 0
                if r['n']:
                    ahead = sum(s['lag']<r['lag'] for s in valid)
                    tied = sum(s['lag']==r['lag'] for s in valid)
                    w = Fraction(min(tied,max(0,n-ahead)),tied)
                r[method+'_time'] = w
                r[method+'_random'] = Fraction(n,len(valid)) if r['n'] else 0
            assert sum(r[method+'_time'] for r in batch)==n
            assert sum(r[method+'_random'] for r in batch)==n


def evaluate(rows,label,method):
    hit = wrong = false = 0
    known = sum(r['present'] for r in rows)
    for r in rows:
        if method in ('forced','random') or method.endswith('_random'):
            w = r[method] if method.endswith('_random') else int(bool(r['n']))
            h = r['credit'] if method=='forced' else Fraction(r['present'],r['n']) if r['n'] else 0
        elif method.endswith('_time'):
            w,h = r[method],int(r['latest']==r['day'])
        else:
            w,h = int(bool(r[method])),int(r[method]==r['day'])
        hit += w*h
        wrong += w*(r['present']-h)
        false += w*(1-r['present'])
    issued = hit+wrong+false
    if label in ('all','atleast3'):
        print(rows[0]['panel'],label,method,len(rows),known,*(round(float(x),3) for x in (hit,wrong,false,issued)))
    return dict(panel=rows[0]['panel'],split=label,rule=method,n=len(rows),known=known,missing=len(rows)-known,
                correct=float(hit),wrong_present=float(wrong),issued_missing=float(false),
                withheld=float(len(rows)-issued),precision=float(hit/issued) if issued else '',
                coverage=float(hit/known) if known else '',false_rate=float(false/(len(rows)-known)) if known<len(rows) else '')


def summarize(rows):
    splits = [('all',rows),('atleast3',[r for r in rows if r['n']>=3])]
    for k in ('site','season','amar','n'):
        for v in sorted(set(r[k] for r in rows)):
            splits.append((k+'='+str(v),[r for r in rows if r[k]==v]))
            if k in ('site','season'):
                splits.append(('drop='+v,[r for r in rows if r[k]!=v]))
    for label,batch in splits:
        match(batch)
        for method in ('forced','random','latest','same','single','single_time','single_random',
                       'near','near_time','near_random','ref_single','ref_near'):
            yield evaluate(batch,label,method)
    match(rows)


if __name__=='__main__':
    data,results = [],[]
    print('panel split rule queries known correct wrong_present issued_missing issued')
    for mode in ('nondev','untouched'):
        cases = list(panel(mode))
        results.extend(summarize(cases))
        data.extend(cases)
        print(mode,'extra references, collisions, changed singleton, changed nearest',
              sum(r['n']-r['ref_n'] for r in cases),sum(r['collisions']-r['ref_collisions'] for r in cases),
              sum(r['single']!=r['ref_single'] for r in cases),sum(r['near']!=r['ref_near'] for r in cases))
    write('decisions',[{k:float(v) if isinstance(v,Fraction) else v for k,v in r.items()} for r in data])
    write('summary',results)
