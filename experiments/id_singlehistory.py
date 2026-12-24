"""Chronological score-only medians on frozen singleton offers."""
from pathlib import Path
import csv
import sys
from statistics import median

here = Path(__file__).resolve().parent


def read(path):
    with Path(path).open() as f:
        return list(csv.DictReader(f))


def write(name,items):
    with (here/f'id-singlehistory-{name}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f, fieldnames=items[0],lineterminator='\n')
        out.writeheader()
        out.writerows(items)


rows = read(sys.argv[1])
multi = read(sys.argv[2])
assert len(rows)==1668 and len(multi)==408
assert not {(r['file'],r['block']) for r in rows} & {(r['file'],r['block']) for r in multi}
assert all(bool(r['winner'])==bool(int(r['timing'])) for r in rows)
assert all(bool(r['winner'])==bool(r['call']) for r in multi)
days = sorted({r['day'] for r in rows})
history = [[(r['day'],float(r['winner'])) for r in source if r['winner']] for source in (multi,rows)]
assert {d for h in history for d,x in h}<=set(days)


def cutoff(day,omit):
    a,b = [[(d,x) for d,x in h if d<day and d!=omit] for h in history]
    overlap = {d for d,x in a} & {d for d,x in b}
    result = dict(day=day,omitted=omit)
    for name,p in [('multi',a),('single',b),('calendar_multi',[(d,x) for d,x in a if d in overlap]),
                   ('calendar_single',[(d,x) for d,x in b if d in overlap])]:
        result[name+'_n'] = len(p)
        result[name] = median(x for d,x in p) if p else None
    return result


def decide(r,cut):
    return int(bool(r['winner']) and cut is not None and float(r['winner'])>=cut)


def block(r):
    return (r['file'],r['block'])


def report(part,method,baseline='multi'):
    yes = [r for r in part if r[method]]
    gained = [r for r in yes if not r[baseline]]
    lost = [r for r in part if r[baseline] and not r[method]]
    def hits(z):
        return sum(int(r['known']) for r in z)
    return dict(method=method,known=hits(part),outside=len(part)-hits(part),
                timing_refused=sum(not r['winner'] for r in part),
                review_refused=sum(bool(r['winner']) for r in part)-len(yes),
                hits=hits(yes),errors=len(yes)-hits(yes),blocks=len(set(map(block,part))),
                error_blocks=len({block(r) for r in yes if not int(r['known'])}),
                gained=hits(gained),lost=hits(lost),new_errors=len(gained)-hits(gained),
                removed_errors=len(lost)-hits(lost))


cuts,decisions,details,omits = [],[],[],[]
for omit in ['none']+days:
    schedule = {d:cutoff(d,omit) for d in days}
    cuts.extend(schedule.values())
    subset = []
    for r in rows:
        t = schedule[r['day']]
        current = {k:r[k] for k in ('panel','file','day','block','sample','known','winner')}
        current.update({k:decide(r,t[k]) for k in ('multi','single','calendar_multi','calendar_single')})
        current['support'] = ('shared' if r['threshold'] else
                              'both_cold' if r['day']==days[0] else 'single_only')
        if omit=='none':
            assert int(r['past'])==t['multi_n'] and current['multi']==int(r['prior'])
            if r['threshold']:
                assert float(r['threshold'])==t['multi'] and t['single_n']>0
                assert current['calendar_multi']==current['multi']
            else:
                assert bool(t['single_n'])==(current['support']=='single_only')
            decisions.append(current)
        subset.append(current)
    for panel in ['transfer','interior']:
        part = [r for r in subset if r['panel']==panel]
        for group in ['all','shared','both_cold','single_only']:
            z = [r for r in part if group in ('all',r['support'])]
            if not z:
                continue
            for m in ['multi','single']+(['calendar_single'] if group=='shared' else []):
                out = dict(panel=panel,group=group,omitted=omit,**report(z,m))
                omits.append(out)
                if omit=='none':
                    if len(omits)==1:
                        print(*out.keys())
                    print(*out.values())
        if omit=='none':
            for unit in sorted({v['day'] for v in part}) + sorted({':'.join(block(v)) for v in part}):
                z = [v for v in part if unit in (v['day'],':'.join(block(v)))]
                for m in ['multi','single','calendar_single']:
                    details.append(dict(panel=panel,unit=unit,**report(z,m)))
write('thresholds',cuts)
write('calls',decisions)
write('breakdown',details)
write('omissions',omits)
