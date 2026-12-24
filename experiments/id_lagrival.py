"""T-2246. Query-only rival ranking of frozen ADEON recording links."""
import csv
from collections import defaultdict
from datetime import datetime
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import sys

here = Path(__file__).resolve().parent


def read(name, digest):
    path = Path(sys.argv[1])/name
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(name)
    with path.open() as f:
        return list(csv.DictReader(f))


def write(key, rows):
    with (here/f'id-lagrival-{key}.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def integer(text, scale=10000):
    x = Decimal(text)*scale
    assert int(x)==x
    return int(x)


def stamp(obj):
    return datetime.strptime(obj.split('.')[-2],'%Y%m%dT%H%M%SZ')


def group(r):
    return r['site'],r['amar'],r['season']


def decisions(tab, panel):
    pool = [r for r in tab if r['split']!='DEV' and
            (panel=='nondev' or r['split']=='BLIND_UNTOUCHED')]
    for q in pool:
        if Decimal(q['aft_z_joint_h'] or '0')<Decimal('4.5'):
            continue
        t = stamp(q['aft_obj'])
        elig = sorted((s for s in pool if group(s)==group(q) and
                       Decimal(s['bef_z_joint_h'] or '0')>=Decimal('4.5') and
                       stamp(s['bef_obj'])<t),key=lambda s: stamp(s['bef_obj']))
        lag = integer(q['aft_ipi_ms'])
        delta = {s['station_day']:abs(lag-integer(s['bef_ipi_ms'])) for s in elig}
        nearest = [k for k in delta if delta[k]==min(delta.values()) and delta[k]<=2500]
        pick = nearest[0] if len(nearest)==1 else ''
        query = q['station_day']
        present = int(query in delta)
        outcome = ('hold' if not pick else 'hit' if pick==query else
                   'wrong' if present else 'missing')
        alt = q['aft_lg_nonharm_ms']
        sep = abs(integer(alt)-lag) if alt else ''
        kind = 'unmeasured' if sep=='' else 'self' if sep==0 else 'distinct'
        yield dict(panel=panel,site=q['site'],amar=q['amar'],season=q['season'],
                   day=query,present=present,n=len(delta),candidates=' '.join(delta),
                   near=pick,outcome=outcome,peak=kind,separation=sep,
                   rankable=int(bool(pick) and kind=='distinct'),
                   rival=integer(q['aft_lg_nonharm_z'],1000) if alt else '',
                   distance=delta.get(pick,''),height=integer(q['aft_z_joint_h'],1000))


methods = ['rival','distance','height','uniform']


def allocate(rows):
    groups = defaultdict(list)
    for r in rows:
        if r['rankable']:
            groups[group(r)].append(r)
        for key in methods:
            r[key+'_weight'] = Fraction(0)
    for batch in groups.values():
        for key in methods:
            order = defaultdict(list)
            for r in batch:
                val = 0 if key=='uniform' else -r[key] if key=='height' else r[key]
                order[val].append(r)
            left = Fraction(len(batch),2)
            for _,ties in sorted(order.items()):
                w = min(1,left/len(ties))
                for r in ties:
                    r[key+'_weight'] = w
                left -= len(ties)*w
            assert left==0


def summaries(panel, rows):
    for season in ['all',*sorted(set(r['season'] for r in rows))]:
        part = [r for r in rows if season=='all' or season==r['season']]
        subsets = {'all':part}
        for site in sorted(set(r['site'] for r in part)):
            subsets['only_'+site] = [r for r in part if r['site']==site]
            subsets['drop_'+site] = [r for r in part if r['site']!=site]
        for subset,batch in subsets.items():
            for method in ['original','self','distinct',*methods]:
                def weight(r):
                    if method=='original':
                        return 1
                    if method in ('self','distinct'):
                        return int(r['peak']==method)
                    return r[method+'_weight']
                counters = {o:sum(weight(r) for r in batch if r['outcome']==o)
                            for o in ('hit','wrong','missing')}
                n = len(batch)
                calls = sum(counters.values())
                out = dict(panel=panel,season=season,subset=subset,method=method,
                           queries=n,present=sum(r['present'] for r in batch),
                           absent=sum(1-r['present'] for r in batch),
                           self_peaks=sum(r['peak']=='self' for r in batch),
                           unmeasured=sum(r['peak']=='unmeasured' for r in batch),
                           rankable=sum(r['rankable'] for r in batch),
                           calls=calls,**counters,holds=n-calls)
                if subset=='all':
                    print(*out.values())
                yield out


tab = read('adeon-wideband-ipi-days.csv','75c667f90c3c72f8a68d13a6bec133b0756dcc0d15e2c3202ddf202943671a76')
old = read('id-ipiprospect-decisions.csv','6275d2dec1ae32a6e1c529a8c951c756b045902aa25eb575c5c7e24ebddbeafc')
results, summary = [], []
print('panel season subset method queries present absent self_peaks unmeasured rankable calls hit wrong missing holds')
for panel in ('nondev','untouched'):
    rows = list(decisions(tab,panel))
    prior = {r['day']:r for r in old if r['panel']==panel}
    assert sorted(prior)==sorted(r['day'] for r in rows)
    for r in rows:
        assert all(str(r[k])==prior[r['day']][k] for k in ('site','amar','season','near','present','n','candidates'))
    allocate(rows)
    results.extend(rows)
    summary.extend(summaries(panel,rows))
write('decisions',results)
write('summary',summary)
