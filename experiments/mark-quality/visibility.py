"""Offline agreement of annotations between paired tags. See visibility-plan.md."""
from collections import Counter, defaultdict
from decimal import Decimal as D
from functools import lru_cache
from itertools import combinations
import json
from math import ceil
from pathlib import Path
from statistics import mean
import sys
import numpy as np
from scipy.io import loadmat
from quiet_offsets import windows
from two_listeners import load, same, workbook
from recount_quiet import HASHES, STOP, BREAK, verify

DAYS = [('119a','119b'), ('078b','078c'), ('090a','090b'), ('091a','091b')]


@lru_cache(None)
def sensors(folder, tag):
    year = '14' if tag.startswith('119') else '15'
    path = folder / f'sw{year}_{tag}prh10.mat'
    verify(path, HASHES[tag])
    mat = loadmat(path, variable_names=['fs','p','A'], squeeze_me=True)
    assert mat['fs']==10 and mat['A'].shape==(len(mat['p']),3)
    return mat


def activity(root,tag,time):
    tag = tag[2:]
    a = sensors(root,tag)['A']
    t = ceil(time*10)
    if (t-73<0 or t+1>min(len(a),10*STOP.get(tag,999999))-300
        or t-73 <= BREAK.get(tag,-1)*10 < t+1 or not np.isfinite(a[t-73:t+1]).all()):
        return None
    def rms(s):
        x = np.diff(a[t-22+s:t-2+s],axis=0)
        return float(np.sqrt(np.mean(np.sum(x*x,axis=1))))
    return {s:rms(s) for s in (-50,-1,0,1)}


def valid(q):
    return 4 <= len(q.gaps) <=39 and min(q.gaps)>0


def project(a,b,folder,labels):
    ref = sorted((m for m in a if valid(m)),key=lambda m:(m.onset,m.line))
    candidates = [m for m in b if valid(m)]
    edges = {m.line:[v for v in candidates if same(m.gaps,v.gaps)] for m in ref}
    counts = defaultdict(Counter)
    accepted = []
    for q in ref:
        role = 'ext' if q.external else 'own' if q.wearer else 'other'
        if role=='other':
            counts[role]['skip'] += 1
            continue
        f = counts[role]
        f['queries'] += 1
        left = [v for v in ref if 1<=q.onset-v.onset<=60]
        right = [v for v in ref if 1<=v.onset-q.onset<=60]
        if not left or not right:
            f['no_flanks'] += 1
            continue
        l,r = left[-1],right[0]
        if l.rec!=q.rec or r.rec!=q.rec:
            f['mixed_A'] += 1
            continue
        if len(edges[l.line])!=1 or len(edges[r.line])!=1:
            f['nonunique_or_missing'] += 1
            continue
        x,y = edges[l.line][0],edges[r.line][0]
        d1,d2 = x.onset-l.onset,y.onset-r.onset
        z = q.onset+(d1+d2)/2
        if (x.rec!=y.rec or x.onset>=y.onset or abs(d1-d2)>D('.1')
            or min(abs(x.onset-z),abs(y.onset-z))<=D('.1')):
            f['clock_or_mixed_B'] += 1
            continue
        av,bv = activity(folder,q.tag,q.onset),activity(folder,x.tag,z)
        if av is None or bv is None:
            f['motion_coverage'] += 1
            continue
        starts = [u for u in b if u.rec==x.rec and abs(u.onset-z)<=D('.1')]
        def hits(shift):
            return [u for u in edges[q.line] if u.rec==x.rec and abs(u.onset-z-shift)<=D('.1')]
        full = hits(0)
        out = dict(any_start=bool(starts),full=bool(full),external=any(m.external for m in full),
                   early=bool(hits(-5)),late=bool(hits(5)),many_full=len(full)>1,
                   many_starts=len(starts)>1)
        f['kept'] += 1
        f.update({k:int(v) for k,v in out.items()})
        accepted.append(dict(day=q.day, role=role, line=q.line, at=q.onset, bt=z,
                             group=(q.day,q.rec,x.rec,role,len(q.gaps)+1),
                             A=av,B=bv,urn=labels.get(q.line),**out))
    return accepted,dict(counts)


def stats(v):
    if not v:
        return {'dates':0}
    return dict(dates=len(v),gain=mean(v.values()),omit={d:mean(y for k,y in v.items() if k!=d)
                   for d in v} if len(v)>1 else {})


def contrast(rows,role='ext',side='B',lag=0,metric='full',conditional=False,disjoint=False):
    groups=defaultdict(list)
    for x in rows:
        if (role=='both' or role==x['role']) and (not conditional or x['any_start']):
            groups[x['group']].append(x)
    counts,bydate,ids=defaultdict(Counter),defaultdict(list),defaultdict(set)
    for key,group in sorted(groups.items()):
        day=key[0]
        choices=[]
        for a,b in combinations(group,2):
            dt=abs(a['at']-b['at'])
            if dt<2 or abs(a['bt']-b['bt'])<2:
                continue
            x,y=sorted([a,b],key=lambda t:t[side][lag])
            u,v=x[side][lag],y[side][lag]
            if u<v and 1.5*u<=v:
                choices.append((dt,a['line'],b['line'],x,y))
        used=set()
        scores=[]
        for _,i,j,x,y in sorted(choices):
            if disjoint and (i in used or j in used):
                continue
            used.update([i,j])
            gain=int(x[metric])-int(y[metric])
            scores.append(gain)
            counts[day]['lower_only' if gain==1 else 'higher_only' if gain==-1 else 'tie']+=1
            counts[day]['pairs']+=1
            counts[day]['lower_hits']+=int(x[metric])
            counts[day]['higher_hits']+=int(y[metric])
        if scores:
            ids[day].update(used)
            bydate[day].append(mean(scores))
    effect={d:mean(v) for d,v in bydate.items()}
    for d,val in effect.items():
        counts[d].update(dict(queries=len(ids[d]),groups=len(bydate[d])))
        counts[d]['gain']=val
    ans=stats(effect)
    n=sum(map(len,ids.values()))
    supported=sum(len(v)>=5 for v in ids.values())>=3 and n>=30
    passed=supported and ans['gain']>=.1 and min(ans['omit'].values())>=.1 and sum(
        y>0 for y in effect.values())>=3
    return dict(**ans,n=n,pairs=sum(v['pairs'] for v in counts.values()),days=dict(counts),
                verdict='insufficient support' if not supported else 'candidate' if passed else 'miss')


def vessel(rows,strict):
    cells=defaultdict(lambda:[[],[]])
    raw=Counter()
    for x in rows:
        if x['role']!='own' or x['urn'] not in ['0','1']:
            continue
        key=x['group'] if strict else (x['day'],x['group'][-1])
        cells[key][int(x['urn'])].append(int(x['full']))
        raw[x['urn']]+=1
    days=defaultdict(list)
    for key,(a,b) in cells.items():
        if a and b:
            days[key[0]].append((len(a),len(b),mean(a)-mean(b)))
    daily={day:dict(n0=sum(r[0] for r in v),n1=sum(r[1] for r in v),
                    gain=mean(r[2] for r in v)) for day,v in days.items()}
    return dict(known=raw,byday=daily,adequate=sum(min(k['n0'],k['n1'])>=3 for k in daily.values())>=3,
                **stats({d:v['gain'] for d,v in daily.items()}))


def main(root,noise):
    table=root/'retagged.csv'
    marks=load(table)
    links,urn=workbook(noise/'Results.xlsx',marks)
    parent=[m.line for pair in windows(table) for m in pair]
    coverage=dict(original_lines=len(parent),mapped=sum(i in links for i in parent),
                  known=sum(i in urn for i in parent),linked_all=len(links),known_all=len(urn),
                  known_external=sum(m.external and m.line in urn for m in marks))
    assert len(parent)==102 and len(set(parent))==102
    groups=defaultdict(list)
    for m in marks:
        groups[m.tag[2:]].append(m)
    result={'coverage':coverage}
    for rev in [False,True]:
        flow,rows={},[]
        for pair in DAYS:
            a,b=pair[::-1] if rev else pair
            eligible,flow[a+'-'+b]=project(groups[a],groups[b],root/'S06',urn)
            rows.extend(eligible)
        checks=dict(primary={},any_start={'metric':'any_start'},external={'metric':'external'},
            conditional={'conditional':True},other_tag={'side':'A'},earlier={'lag':-50},
            minus_sample={'lag':-1},plus_sample={'lag':1},disjoint={'disjoint':True},
            all_roles={'role':'both'},own={'role':'own'},early={'metric':'early'},late={'metric':'late'})
        result['reverse' if rev else 'forward']=dict(flow=flow,
            contrasts={k:contrast(rows,**args) for k,args in checks.items()},
            ship_noise=vessel(rows,False),ship_same_rec=vessel(rows,True))
    return result


if __name__=='__main__':
    data=main(Path(sys.argv[1]),Path(sys.argv[2]))
    print(json.dumps(data,indent=2,allow_nan=False))
