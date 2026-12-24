"""T-2239. Concordance between two trackers on the same recordings."""
import csv
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from statistics import mean
import sys

here = Path(__file__).parent
root = Path(sys.argv[1])


def read(name,digest,folder=root):
    p = folder/(name+'.csv')
    if sha256(p.read_bytes()).hexdigest()!=digest:
        raise ValueError(p)
    with p.open() as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-trackoverlap-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def ledger():
    files = read('files','7f1c1060241fc6d11641a21a96fafeb68595d27ec22ae1b1984b283da8686bf0')
    trains = read('trains','f4b9157ae8ef92ea8d8648e6f2d140e4404afef1535514aae50cf602ec96e533')
    dates = read('dates','ccdeff6202496391d4bf63a02b21dca0a54322ca935405f9e9f64faebf9cbeb6')
    meetings = {}
    before = {}
    for r in sorted(dates,key=lambda x:x['date']):
        s,t = r['site'].lower(),date.fromisoformat(r['date'])
        d = s+t.strftime('%Y%m%d')
        meetings[d] = before[s][1] if s in before and (t-before[s][0]).days<=2 else d
        before[s] = t,meetings[d]
    byname = {Path(r['path']).name:r for r in files}
    assert len(byname)==len(files)==624
    spans = defaultdict(dict)
    for r in trains:
        name = r['file']+'.flac'
        assert r['train'] not in spans[name] and r['recorder']==byname[name]['recorder']
        spans[name][r['train']] = r
    tables = [
        ('season','c3492c8f3610004604cc1155e1c5f10f5e621cc0d1e376d9d884de3857884b70',None,None),
        ('first','192657f7e3693d977810f49cb6985cf687a34cd9f358475457be0748798c7d1c',
         'first','f120926c4910ca3a6c1fd0a9ae0e0043d95af3be51bea410cd0b11941f4f03eb'),
        ('vertical','329478cc4f76296885aff414c4cf6d55b6eb172a6563cec455a87f876c177d93',
         'heading','3f813fd2ca99ec8a6b8b51ea6d26f0ac3798aaf2a638c1e89e55c101c33c205d')]
    for panel,digest,pairkey,hashpair in tables:
        data = read(panel+'-minutes',digest,here/'adeon')
        overlap = set(r['recording'] for r in data)&byname.keys()
        print(panel,'overlap',len(overlap))
        if panel=='season':
            assert not overlap
            continue
        pairs = defaultdict(list)
        for r in read(pairkey+'-pairs',hashpair,here/'adeon'):
            pairs[r['recording']].append({r['whale_a'],r['whale_b']})
        tracks = defaultdict(set)
        size = {}
        for r in data:
            f = r['recording']
            if f not in overlap:
                continue
            d,n,k = r['station_day'],int(r['minutes']),int(r['minute'])
            assert d==byname[f]['recorder'][:3].lower()+f.split('.')[1][:8]
            assert 0<=k<n and size.setdefault(f,n)==n and r['whale'] not in tracks[f,k]
            tracks[f,k].add(r['whale'])
        for f,n in sorted(size.items()):
            d = byname[f]['recorder'][:3].lower()+f.split('.')[1][:8]
            assert 0<60*n-float(byname[f]['seconds'])<4
            assert len(spans[f])==int(byname[f]['trains'])
            for k in range(n):
                ids = tracks[f,k]
                active = {i:r for i,r in spans[f].items() if
                          min(60*(k+1),Decimal(r['end_s']))-max(60*k,Decimal(r['start_s']))>=36}
                steady = [r for r in active.values() if r['echo']=='no']
                echoes = [r for r in active.values() if r['echo']=='yes']
                joint = sum(r['echo_of'] in active for r in echoes)
                yield dict(panel=panel,encounter=meetings[d],day=d,file=f,n=n,minute=k,
                           depth=len(ids),apart=int(any(p<=ids for p in pairs[f])),raw=int(len(ids)>=2),
                           base=len(steady),strict=sum(int(r['echo_minutes'])==0 for r in steady),
                           echoes=len(steady)+len(echoes),all=len(active),repeats=joint,
                           co=int(joint>0),added=int(len(steady)<2<=len(steady)+len(echoes)),
                           untested=len(active)-len(steady)-len(echoes))


def scores(pool,mode,target,control):
    groups = defaultdict(list)
    for r in pool:
        if control!='inner' or 0<r['minute']<r['n']-1:
            groups[r['file']].append(r)
    other = defaultdict(list)
    for rows in groups.values():
        for r in rows:
            other[r['day'],r['n'],r['minute']].append(r)
    for f,rows in groups.items():
        for r in rows:
            refs = other[r['day'],r['n'],r['minute']] if control=='position' else rows
            rivals = [s for s in refs if s is not r]
            if not rivals:
                continue
            a,b = int(r[mode]>=2),r[target]
            agree = int(a==b)
            loss = abs(r[mode]-r['depth'])
            null = mean(int((s[mode]>=2)==b) for s in rivals)
            err = mean(abs(s[mode]-r['depth']) for s in rivals)
            yield dict(panel=r['panel'],encounter=r['encounter'],day=r['day'],file=f,
                       agree=agree,shift=null,excess=agree-null,mae=loss,shift_mae=err,
                       improvement=err-loss,tp=a*b,fp=a*(1-b),fn=(1-a)*b,tn=(1-a)*(1-b),
                       zero=int(r['depth']==0),flag_empty=int(a and not r['depth']),
                       copied=r['co'],added_unpaired=r['added']*(1-b),
                       varies_a=int(len({s[mode]>=2 for s in rows})>1),
                       varies_b=int(len({s[target] for s in rows})>1))


def reduce(data,mode,target,control,split,weight):
    nf = Counter(r['file'] for r in data)
    days = {r['file']:r['day'] for r in data}
    encounters = {r['day']:r['encounter'] for r in data}
    nd = Counter(days.values())
    ne = Counter(encounters.values())
    w = []
    for r in data:
        if weight=='minute':
            w.append(1/len(data))
        else:
            den = len(nd) if weight=='day' else len(ne)*ne[r['encounter']]
            w.append(1/(den*nd[r['day']]*nf[r['file']]))
    assert abs(sum(w)-1)<1e-10
    out = dict(panel=data[0]['panel'],mode=mode,target=target,control=control,split=split,
               weight=weight,minutes=len(data),files=len(nf),days=len(nd),encounters=len(ne))
    for k in ('agree','shift','excess','mae','shift_mae','improvement'):
        out[k] = round(sum(v*r[k] for v,r in zip(w,data)),9)
    for k in ('tp','fp','fn','tn','zero','flag_empty','copied','added_unpaired'):
        out[k] = sum(r[k] for r in data)
    diff = defaultdict(float)
    for r in data:
        diff[r['file']] += r['excess']
    out.update(variable_a=len({r['file'] for r in data if r['varies_a']}),
               variable_b=len({r['file'] for r in data if r['varies_b']}),
               variable_both=len({r['file'] for r in data if r['varies_a'] and r['varies_b']}),
               tied_files=sum(abs(v)<1e-9 for v in diff.values()))
    if split=='total' and weight=='encounter':
        print(*list(out.values())[:20])
    return out


def summarize(rows):
    for panel in ('first','vertical'):
        pool = [r for r in rows if r['panel']==panel]
        for mode,target,ctrl in [('base','apart','shift'),('base','raw','shift'),
                                 ('strict','apart','shift'),('echoes','apart','shift'),
                                 ('all','apart','shift'),('base','apart','inner'),('base','apart','position')]:
            data = list(scores(pool,mode,target,ctrl))
            for w in ('minute','day','encounter'):
                yield reduce(data,mode,target,ctrl,'total',w)
            for key in ('day','encounter'):
                for val in sorted(set(r[key] for r in data)):
                    for drop in (False,True):
                        subset = [r for r in data if (r[key]==val)!=drop]
                        if subset:
                            yield reduce(subset,mode,target,ctrl,('drop_' if drop else '')+key+'='+val,'encounter')


if __name__=='__main__':
    rows = list(ledger())
    write('minutes',rows)
    print('panel mode target control split weight minutes files days encounters agree shifted excess mae shifted_mae improvement tp fp fn tn')
    write('summary',list(summarize(rows)))
