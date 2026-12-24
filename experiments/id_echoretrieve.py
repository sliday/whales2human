"""Offline consensus-spacing retrieval from four pinned public CSVs only."""
from collections import Counter,defaultdict
import csv
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
DIGEST={
    'spacing':'ce07f6fa73036da578b43906437c2d2b60a55311a9213961dda3d656daa58a05',
    'pairs':'ad0d48efe32a4d050bb08bbb2091cf1e55c98a713614302a2e548638b4c1dd88',
    'files':'7f1c1060241fc6d11641a21a96fafeb68595d27ec22ae1b1984b283da8686bf0',
    'trains':'f4b9157ae8ef92ea8d8648e6f2d140e4404afef1535514aae50cf602ec96e533'}


def read(root,name):
    path=root/(name+'.csv')
    if sha256(path.read_bytes()).hexdigest()!=DIGEST[name]:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def save(name,rows):
    with (HERE/f'id-echoretrieve-{name}.csv').open('w') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def issue(query,candidates):
    if query is None or not candidates:
        return {},[],None
    distances={k:abs(value-query) for k,value in candidates.items()}
    best=min(distances.values())
    top=[k for k,d in distances.items() if d==best]
    inside=[k for k,d in distances.items() if d<=Decimal('0.15')]
    return distances,top,inside[0] if len(inside)==1 else None


def join(ids):
    return '|'.join(sorted(ids,key=int))


def analyze(root):
    spacing={r['row']:r for r in read(root,'spacing')}
    trains={(r['file'],r['train']):r for r in read(root,'trains')}
    files={Path(r['path']).stem for r in read(root,'files')}
    edges=read(root,'pairs')
    links=defaultdict(set)
    degree=Counter()
    pools=defaultdict(dict)
    for k,r in spacing.items():
        pools[r['file']][k]=Decimal(r['spacing_ms']) if r['spacing_ms'] else None
    ledger=[]
    for edge in edges:
        a,b=edge['first_recorder'],edge['second_recorder']
        u,v=spacing[a],spacing[b]
        assert u['recorder']=='BLE3' and v['recorder']=='BLE4'
        assert u['file'] in files and trains[u['file'],u['train']]['echo']=='no'
        assert b not in links[a]
        links[a].add(b)
        degree[b]+=1
        ledger.append(dict(a=a,b=b,first=u['file'],second=v['file'],
                           measured_a=int(bool(u['spacing_ms'])),measured_b=int(bool(v['spacing_ms']))))
    assert len(ledger)==448 and len(links)==408
    assert len({(r['first'],r['second']) for r in ledger})==len({r['first'] for r in ledger})==len({r['second'] for r in ledger})==91
    save('edges',ledger)
    for a,truth in links.items():
        first=spacing[a]['file']
        second,={spacing[b]['file'] for b in truth}
        value=pools[first][a]
        allrows=pools[second]
        pool={k:v for k,v in allrows.items() if v is not None}
        remaining={k:v for k,v in pool.items() if k not in truth}
        observed=truth&pool.keys()
        unique=len(truth)==1 and degree[next(iter(truth))]==1
        dist,top,pick=issue(value,pool)
        masked,_,forced=issue(value,remaining)
        if value is None:
            state='missing_query'
        elif not pool:
            state='empty'
        elif not observed:
            state='missing_reference'
        elif len(pool)==1:
            state='singleton'
        else:
            state='competition'
        yield dict(a=a,day=first.split('.')[1][:8],first=first,second=second,
                   partners=join(truth),unique=int(unique),state=state,
                   primary=int(unique and state=='competition'),
                   rows=len(allrows),measured=len(pool),measured_partners=len(observed),
                   query_ms='' if value is None else value,candidates=join(pool),
                   nearest=join(top),tied=int(len(top)>1),
                   credit=len(set(top)&truth)/len(top) if top else 0,
                   chance=len(observed)/len(pool) if top else 0,
                   inside=sum(d<=Decimal('0.15') for d in dist.values()),
                   picked=pick or '',correct=int(pick in truth),
                   wrong=int(pick is not None and pick not in truth),
                   after_mask=len(masked),masked_pick=forced or '',
                   false_masked=int(forced is not None))


def balanced(rows,field):
    per_file=defaultdict(list)
    for r in rows:
        per_file[r['day'],r['first']].append(r[field])
    daily=defaultdict(list)
    for (day,_),values in per_file.items():
        daily[day].append(sum(values)/len(values))
    return sum(sum(v)/len(v) for v in daily.values())/len(daily)


def summary(rows):
    for name,p in [('all',rows),('primary',[r for r in rows if r['primary']]),
                   ('three',[r for r in rows if r['primary'] and r['measured']>=3]),
                   ('competitive',[r for r in rows if r['state']=='competition']),
                   ('natural',[r for r in rows if r['state']=='missing_reference'])]:
        dates=sorted({r['day'] for r in p})
        for d in ['all',*dates,*['-'+day for day in dates]]:
            use=[r for r in p if d in ('all',r['day']) or (d.startswith('-') and d[1:]!=r['day'])]
            if not use:
                continue
            out=dict(panel=name,scope=d,n=len(use),files=len({r['first'] for r in use}),
                     days=len({r['day'] for r in use}),scorable=sum(bool(r['nearest']) for r in use),
                     rejects=sum(not r['picked'] for r in use),
                     crowded=sum(r['inside']>1 for r in use),
                     mask_scorable=sum(r['after_mask']>0 for r in use),
                     correct_to_wrong=sum(r['correct']*r['false_masked'] for r in use),
                     correct_to_reject=sum(r['correct']*(1-r['false_masked']) for r in use))
            for k in ('tied','credit','chance','correct','wrong','false_masked'):
                out[k]=sum(r[k] for r in use)
                out['balanced_'+k]=balanced(use,k)
            yield out


if __name__=='__main__':
    data=list(analyze(Path(sys.argv[1])))
    save('decisions',data)
    save('results',list(summary(data)))
