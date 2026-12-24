"""Read only #1857's train-quality CSV. Compare intact gain quintets."""
from collections import Counter,defaultdict
from hashlib import sha256
from itertools import permutations
from pathlib import Path
import csv
import sys

HERE=Path(__file__).resolve().parent
DIGEST='cd19dbe289f51e85add963cefc6ff312d3a1b63a72646663aac87ae8ef0ebcf5'
LEVELS=(12,15,18,22,26)


def save(name,rows):
    with (HERE/f'id-levelpath-{name}.csv').open('w') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def date(name):
    return name.split('.')[1][:8]


def groups(path):
    if sha256(path.read_bytes()).hexdigest()!=DIGEST:
        raise ValueError(path)
    byhost=defaultdict(list)
    with path.open() as f:
        for r in csv.DictReader(f):
            byhost[r['host']].append(r)
    assert len(byhost)==150
    for host,g in byhost.items():
        assert all(len({r[k] for r in g})==1 for k in ('donor','donor_train','laid','host_trains','nearest_deg'))
        assert tuple(int(r['level_db']) for r in g)==LEVELS
        label=dict(host=host,donor=g[0]['donor'],train=g[0]['donor_train'],laid=g[0]['laid'],
                   host_trains=g[0]['host_trains'],nearest_deg=g[0]['nearest_deg'])
        points=[]
        for r in g:
            pieces=int(r['pieces'])
            assert bool(pieces)==bool(r['share'])==bool(r['echo'])
            points.append(dict(level=int(r['level_db']),found=int(r['found_clicks']),
                               share=int(round(float(r['share'] or 0)*1000)),
                               pieces=pieces,echo=r['echo'] or 'absent',start_off_s=r['start_off_s']))
        yield label,points


def transition(a,b):
    f=b['found']-a['found']
    s=b['share']-a['share']
    x,y=a['pieces'],b['pieces']
    e,t=a['echo'],b['echo']
    return dict(found_up=int(f>0),found_down=int(f<0),found_flat=int(f==0),
                share_up=int(s>0),share_down=int(s<0),share_flat=int(s==0),
                reversal=int(f>0 and s<0),large=int(f>0 and s<=-50),
                appeared=int(x==0<y),lost=int(y==0<x),split=int(x==1<y),
                consolidated=int(y==1<x),echo_in=int(e!='yes' and t=='yes'),
                echo_out=int(e=='yes' and t!='yes'),echo_kept=int(e==t=='yes'))


def path_counts(path,lookup):
    c=Counter()
    for a,b in zip(path,path[1:]):
        c.update(lookup[a,b])
    for key in ('reversal','large','lost','appeared','split','consolidated','echo_in','echo_out'):
        c['ever_'+key]=int(c[key]>0)
    c['ordered_found']=int(c['found_down']==0)
    c['ordered_share']=int(c['share_down']==0)
    return c


def weighted(pairs,mode):
    if mode=='donor':
        groups=defaultdict(list)
        for label,value in pairs:
            groups[date(label['donor']),label['donor'],label['train']].append(value)
        for _ in range(2):
            above=defaultdict(list)
            for k,v in groups.items():
                above[k[:-1]].append(sum(v)/len(v))
            groups=above
    else:
        groups=defaultdict(list)
        for label,value in pairs:
            groups[date(label['host'])].append(value)
    return sum(sum(v)/len(v) for v in groups.values())/len(groups)


def analysis(source):
    steps,paths=[],[]
    for label,seq in groups(source):
        lookup={(a,b):transition(seq[a],seq[b]) for a,b in permutations(range(5),2)}
        for a,b in [(0,1),(1,2),(2,3),(3,4),(0,4)]:
            steps.append(dict(**label,**{'from_'+k:v for k,v in seq[a].items()},
                              **{'to_'+k:v for k,v in seq[b].items()},**lookup[a,b]))
        observed=path_counts(range(5),lookup)
        null=Counter()
        for perm in permutations(range(5)):
            null.update(path_counts(perm,lookup))
        for k in lookup[0,1]:
            assert null[k]==24*sum(v[k] for v in lookup.values())
        paths.append((label,observed,null))
    save('steps',steps)
    values=[]
    for field in paths[0][1]:
        out=dict(metric=field)
        for mode,idx,scale in [('actual',1,1),('permuted',2,120)]:
            pairs=[(row[0],row[idx][field]/scale) for row in paths]
            out[mode]=sum(v for _,v in pairs)
            for role in ('host','donor'):
                out[mode+'_'+role]=weighted(pairs,role)
        values.append(out)
    save('order',values)
    dates=sorted({date(label[k]) for label,_,_ in paths for k in ('host','donor')})
    omissions=[]
    for d in ['all',*dates]:
        p=[row for row in paths if d not in (date(row[0]['host']),date(row[0]['donor']))]
        out=dict(omit=d,plantings=len(p))
        for field in ('found_up','reversal','large','ever_reversal','ever_large'):
            out[field]=sum(row[1][field] for row in p)
        for field in ('reversal','large'):
            for k in ('host','donor'):
                out[field+'_'+k+'_dates']=len({date(label[k]) for label,r,_ in p if r[field]})
        omissions.append(out)
    save('omissions',omissions)


if __name__=='__main__':
    analysis(Path(sys.argv[1]))
