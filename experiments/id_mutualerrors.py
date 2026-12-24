"""Exact bidirectional event ledger for independent BLE early link rules."""
from collections import Counter, defaultdict
from pathlib import Path
import csv
from hashlib import sha256
import json
import sys

HERE = Path(__file__).resolve().parent
F,R = map(Path,sys.argv[1:])


def checked(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    return path


def write(name,rows):
    with (HERE/f'id-mutualerrors-{name}.csv').open('w') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


forward = checked(HERE/'id-lagtag-windows.jsonl','972e061035e0fc9bd910ef6cd1e7d6546caa556be00b2ca6f50d79ed67a8a6d0')
reverse = checked(R/'id-weakreverse-windows.jsonl','632bef9684a1e4065868fe932bb146c842edad2ed652b3c99d376363a2a6734d')
windows = {}
for direct,table in [('F',forward),('R',reverse)]:
    for w in map(json.loads,table.read_text().splitlines()):
        anchor,other = (w['first'],w['second']) if direct=='F' else (w['second'],w['first'])
        obs = [(round(q[0]*16000),q[1]) for q in w['queries']] if direct=='F' else w['queries']
        pool = sorted({round(t*16000) for _,v in w['receiver'] for t in v}) if direct=='F' else w['pool']
        lags = {s[0]:16*s[2] for s in w['seeds' if direct=='F' else 'links']}
        offset = w['offset']*16000
        start = w['block']*320000
        windows[anchor,w['block']] = (other,start+(offset if direct=='R' else 0),
                                       start+(offset if direct=='F' else 0),obs,pool,lags)

bank = defaultdict(list)
calls = []
seen = set()
for direct,path in [
    ('F',checked(F/'id-weakangle-decisions.csv','7dfbdad42d642d31248e6de6113a4a3ba792813ca969614780d52fda875996bf')),
    ('R',checked(R/'id-weakreverse-decisions.csv','34f36146f4f9391e9168f6b06ec993a44415908dddee3fc6740c3482a9d6eb8c'))
]:
    with path.open() as f:
        for r in csv.DictReader(f):
            file,t,i = r['file'],int(r['sample']),int(r['index'])
            block = t//320000 if direct=='F' else int(r['block'])
            other,base,otherbase,obs,pool,lags = windows[file,block]
            q,truth = obs[i]
            mask = r['kind']=='mask'
            if q+base!=t or (file,block,i,mask) in seen or (mask and truth not in lags):
                raise ValueError('query mismatch')
            seen.add((file,block,i,mask))
            votes = {}
            for k,lag in lags.items():
                if mask and k==truth:
                    continue
                ds = [abs(u-q-lag) for u in pool]
                if min(ds)<=160:
                    votes[k] = [otherbase+u for u,d in zip(pool,ds) if d==min(ds)]
            pick = next(iter(votes)) if len(votes)==1 else None
            if (int(pick is not None),int(pick==truth),'' if pick is None else str(pick))!=(int(r['called']),int(r['hit']),r['seed']):
                raise ValueError('call mismatch')
            category = 'mask' if mask else 'outside' if truth not in lags else 'hit' if pick==truth else 'wrong'
            targets = votes.get(pick,[])
            if direct=='F' and targets and int(r['event'])!=min(targets):
                raise ValueError('event mismatch')
            row = dict(panel=r['panel'],day=r['day'],direction=direct,file=file,sample=t,index=i,
                       block=block,mask=int(mask),category=category,other=other,
                       event=targets[0] if len(targets)==1 else '',tie=int(len(targets)>1),wave=int(r['keep_winner'] or 0))
            bank[file,t,mask].append(row)
            if targets:
                calls.append(row)
expected = sum(len(obs)+sum(t in lags for q,t in obs) for _,_,_,obs,_,lags in windows.values())
if len(seen)!=expected:
    raise ValueError('incomplete coverage')


def check(r,backmask):
    other,block,t = r['other'],r['block'],r['event']
    if r['tie']:
        return 'first_tie',None
    if len(bank[r['file'],r['sample'],bool(r['mask'])])!=1:
        return 'first_ambiguous',None
    if (other,block) not in windows:
        return 'no_block',None
    if not 192320<=t-windows[other,block][1]<256000:
        return 'outside_gate',None
    candidates = bank[other,t,backmask]
    if not candidates:
        return ('no_mask' if backmask else 'missing'),None
    if len(candidates)!=1:
        return 'ambiguous',None
    back = candidates[0]
    if back['tie']:
        return 'return_tie',None
    if back['event']=='':
        return 'refusal',None
    if back['other']!=r['file'] or back['event']!=r['sample']:
        return 'different',back
    return 'exact',back


audit,ledger = [],{}
for row in calls:
    for backmask in range(1+row['mask']):
        status,back = check(row,bool(backmask))
        audit.append(dict(**row,backmask=backmask,status=status,backwave=back['wave'] if back else '',
                          backcategory=back['category'] if back else ''))
        if status=='exact':
            a,b = (row,back) if row['direction']=='F' else (back,row)
            key = a['file'],a['sample'],b['file'],b['sample'],a['mask'],b['mask']
            ledger[key] = dict(panel=a['panel'],day=a['day'],file384=a['file'],sample384=a['sample'],
                               file705=b['file'],sample705=b['sample'],forward=a['category'],
                               reverse=b['category'],wave384=a['wave'],wave705=b['wave'])
write('calls',audit)
write('scenarios',list(ledger.values()))
unique = {}
for r in ledger.values():
    identity = {k:r[k] for k in ('panel','day','file384','sample384','file705','sample705')}
    entry = unique.setdefault(tuple(identity.values()),dict(**identity,natural='',mask384='',mask705='',both_masked=''))
    col = ('natural','mask384','mask705','both_masked')[int(r['forward']=='mask')+2*int(r['reverse']=='mask')]
    entry[col] = f"{r['forward']}/{r['reverse']}/{r['wave384']}/{r['wave705']}"
write('pairs',list(unique.values()))
print('panel date direction backmask filter category issued unsupported refused different exact_but_wave_dropped retained')
for panel in ('transfer','interior'):
    p = [r for r in audit if r['panel']==panel]
    for date in ['all']+sorted({r['day'] for r in p}):
        for d in ('F','R'):
            for bm in (0,1):
                for wave in (0,1):
                    for cat in (['mask'] if bm else ['hit','wrong','outside','mask']):
                        part = [r for r in p if r['direction']==d and r['backmask']==bm and r['category']==cat
                                and r['wave']>=wave and date in ('all',r['day'])]
                        c = Counter(r['status'] for r in part)
                        keep = sum(r['status']=='exact' and r['backwave']>=wave for r in part)
                        print(panel,date,d,bm,wave,cat,len(part),len(part)-c['exact']-c['refusal']-c['different'],
                              c['refusal'],c['different'],c['exact']-keep,keep)
    for wave in (0,1):
        for key,n in sorted(Counter((r['forward'],r['reverse']) for r in ledger.values()
                                   if r['panel']==panel and min(r['wave384'],r['wave705'])>=wave).items()):
            print('pairs',panel,wave,*key,n)
