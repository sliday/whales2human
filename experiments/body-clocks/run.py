"""T02. All timings in microseconds on the recorder hosting the A stream."""
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
from runpy import run_path
from math import cos,pi
from decimal import Decimal
import sys
import json

src = run_path(str(Path(__file__).with_name('sensors.py')))
S,SEEN,PAIRS = src['US'],src['SEEN'],src['PAIRS']


def group(v, key):
    d = defaultdict(list)
    for r in v:
        d[key(r)].append(r)
    return dict(sorted(d.items()))


def dates(v):
    return group(v,lambda r:r['day'])


def mean_dates(v, f):
    return mean(mean(f(r) for r in sub) for sub in dates(v).values())


def stable(h):
    return len(h)==3 and all(1250000<=q['t']-p['t']<=10000000 for p,q in zip(h,h[1:]))


def own_clock(blocks, motion):
    ledger,counts = [],Counter()
    for (tag,rec),block in blocks.items():
        a = [z for z in block if z['role']==1]
        for j,r in enumerate(a):
            h = a[max(0,j-2):j+1]
            if not stable(h):
                counts['history']+=1
                continue
            if not all(q['own'] for q in h):
                counts['disputed history']+=1
                continue
            m = motion.sample(tag,r['t'])
            if m is None:
                counts['no sensor']+=1
                continue
            p = (r['t']-a[j-2]['t'])/(2*S)
            if j+1==len(a):
                why = 'end of block'
            elif not a[j+1]['own']:
                why = 'disputed return'
            elif not 0<a[j+1]['t']-r['t']<=15*S:
                why = 'interval'
            else:
                why = 'scored'
            counts[why]+=1
            y = (a[j+1]['t']-r['t'])/S if why=='scored' else None
            ledger.append(dict(day=r['day'],tag=tag,rec=rec,i=r['i'],t=r['t'],p=p,
                               y=y,reason=why,h=1000/m['a']['mhz'],m=m))
    print('single screen',dict(counts))
    return ledger


def single_summary(name,rows,detail=False):
    v = [dict(r) for r in rows if r['y'] is not None]
    if not v:
        print(name,len(rows),'no score')
        return
    for sub in group(v,lambda r:(r['tag'],r['m']['dir'])).values():
        for r in sub:
            p,h,y = r['p'],r['h'],r['y']
            r['score'] = [abs(y-q) for q in [p,h,(p+h)/2,(p+5)/2,5]]
            r['score'] += [mean(abs(y-(p+z['h'])/2) for z in sub),cos(2*pi*y/h),
                           mean(cos(2*pi*y/z['h']) for z in sub)]
    daily = {k:[mean(col) for col in zip(*(r['score'] for r in sub))]
             for k,sub in dates(v).items()}
    d = [mean(q) for q in zip(*daily.values())]
    gains = [x[0]-x[2] for x in daily.values()]
    loo = [(sum(gains)-x)/(len(gains)-1) for x in gains] if len(gains)>1 else []
    print(name,'issued/score/dates',len(rows),len(v),len(daily),'P H mix fixedmix five rotate cos cos0',
          *(round(x,5) for x in d),'%gain',round(100*(1-d[2]/d[0]),2),
          'LOO', [round(q,4) for q in [min(loo),max(loo)]] if loo else '-')
    if detail:
        for day,sub in dates(v).items():
            print(' ',day,len(sub),*(round(x,4) for x in daily[day]))


def forecasts(a,b,offset,direct):
    used = set()
    for j,r in enumerate(a):
        t = r['t']
        h = a[max(0,j-2):j+1]
        if not stable(h) or j+1<len(a) and a[j+1]['t']<=t+S:
            continue
        past = [v for v in b if v['t']+offset<=t+S]
        if not past:
            continue
        last = past[-1]
        if last['i'] in used or last['t']+offset<t-5*S:
            continue
        w = [v for v in past if v['rec']==last['rec']][-3:]
        if not stable(w):
            continue
        da,db = t-h[0]['t'],last['t']-w[0]['t']
        if da<4*S or 2*(last['t']+offset)+db<=2*(t+S):
            continue
        if direct and not all(v['own'] for v in h+w):
            continue
        used.add(last['i'])
        y = a[j+1] if j+1<len(a) else None
        z = next((v for v in b if v['rec']==last['rec'] and v['t']+offset>t+S),None)
        x = dict(tag=r['tag'],day=r['day'],key=(r['rec'],last['rec']),t=t,i=r['i'],
                 a=[q['i'] for q in h],b=[q['i'] for q in w],pred=[da/(2*S),(last['t']+offset-t+db/2)/S])
        if not y or not z or max(y['t'],z['t']+offset)>t+15*S:
            x['why']='missing'
        elif direct and not (y['own'] and z['own']):
            x['why']='uncertain'
        else:
            ea,eb = 2*(y['t']-t)-da,2*(z['t']-last['t'])-db
            x.update(why='score' if ea and eb else 'tie',na=y['i'],nb=z['i'],
                     earlyA=ea<0,earlyB=eb<0,same=ea*eb>0,
                     separation=abs(y['t']-z['t']-offset)/S)
        yield x


def allowed(tag,t):
    return not (tag=='091a' and t<6432*S or tag=='078c' and t>=16316*S)


def paired(blocks, rows, shift=0, reverse=False):
    direct = []
    flow = Counter()
    for left,right,delay in PAIRS:
        delay += shift
        if reverse:
            left,right,delay = right,left,-delay
        b = sorted([v for v in rows.values() if v['tag']==right and v['role']==1
                    and allowed(right,v['t'])],key=lambda v:(v['t'],v['i']))
        for (tag,rec),q in blocks.items():
            if tag!=left:
                continue
            a = [v for v in q if v['role']==1 and allowed(tag,v['t'])]
            for r in forecasts(a,b,delay,True):
                flow[left,r['why']]+=1
                if r['why']=='score':
                    direct.append(r)
    print('direct screen',shift,reverse,dict(flow))
    return direct


def match(v,other,delay):
    if not v['other'] or not v['gaps'] or min(v['gaps'])<=0:
        return False
    return sum(z['own'] and abs(z['t']+delay-v['t'])<=500000 and
               len(v['gaps'])==len(z['gaps']) and min(z['gaps'])>0 and
               all(abs(a-b)<=Decimal('.002') for a,b in zip(v['gaps'],z['gaps']))
               for z in other)==1


def observed(records):
    return [r for v in group(records,lambda r:(r['tag'],r['key'])).values()
            if len(v)>1 for r in v]


def summary(label,records,details=False):
    v = observed(records)
    daily = {}
    for d,day in dates(v).items():
        baseline = 0
        for seq in group(day,lambda r:(r['tag'],r['key'])).values():
            n = len(seq)
            a,b = (sum(r[k] for r in seq) for k in ('earlyA','earlyB'))
            baseline += (a*b+(n-a)*(n-b))/n
        daily[d] = len(day),sum(r['same'] for r in day),baseline
    base = sum(z[2] for z in daily.values())
    hits = sum(r['same'] for r in v)
    gains = [(k-f)/n for n,k,f in daily.values()]
    loo = [(sum(gains)-x)/(len(gains)-1) for x in gains] if len(gains)>1 else []
    print(label,'raw',sum(r['same'] for r in records),len(records),'scored',hits,len(v),
          'null',round(base,3),'days',len(gains),'pooled/date pp',
          round(100*(hits-base)/len(v),2) if v else '-',round(mean(gains)*100,2) if gains else '-',
          'loo',[round(min(loo)*100,2),round(max(loo)*100,2)] if loo else '-')
    if details:
        for d,day in dates(records).items():
            print('  ',d,sum(r['same'] for r in day),len(day),daily.get(d,'-'))


def attach(records,rows,motion,shift,local=False):
    linked = []
    by_tag = group(rows.values(),lambda v:v['tag'])
    for a,b,off in PAIRS:
        for left,right,delay in [(a,b,off+shift),(b,a,-off-shift)]:
            for r in records:
                if r['tag']!=left:
                    continue
                t = r['t']
                if not allowed(left,t) or not allowed(right,t-delay):
                    continue
                x,y = motion.sample(left,t),motion.sample(right,t-delay)
                if x is None or y is None:
                    continue
                f,g = x['a']['mhz'],y['a']['mhz']
                z = dict(r,first=left==a,other=right,x=x,y=y,
                         speed=abs(x['speed']-y['speed'])>=.5,
                         opposite={x['dir'],y['dir']}=={'up','down'},
                         cycles=x['good'] and y['good'],mag=x['m_ok'] and y['m_ok'],
                         different=5*max(f,g)>=6*min(f,g))
                if local:
                    marks = by_tag.get(right,[])
                    z['matched'] = [match(rows[k],marks,delay) for k in r['b']+[r['nb']]]
                    z['worn'] = all(rows[k]['own'] for k in r['a']+[r['na']])
                linked.append(z)
    return linked


def panels(title,items,full=False,local=False):
    print(title)
    summary('all',items,full)
    if full:
        summary('all apart',[z for z in items if z['separation']>.25])
        if local:
            summary('first recorder',[z for z in items if z['first']])
    if local:
        print('B outcome / all four / both reliable',
              sum(z['matched'][-1] for z in items),sum(all(z['matched']) for z in items),
              sum(all(z['matched']) and z['worn'] for z in items))
    for groupname,cut in [('speed diff',lambda z:z['speed']),('speed close',lambda z:not z['speed']),
                          ('opposite',lambda z:z['opposite']),
                          ('rate diff',lambda z:z['cycles'] and z['different']),
                          ('rate close',lambda z:z['cycles'] and not z['different']),
                          ('rate diff M',lambda z:z['mag'] and z['different']),
                          ('rate close M',lambda z:z['mag'] and not z['different'])]:
        sub = [z for z in items if cut(z)]
        detail = full and groupname in ('speed diff','rate diff')
        summary(groupname,sub,detail)
        if detail:
            summary('  apart',[z for z in sub if z['separation']>.25])
            if local:
                summary('  first',[z for z in sub if z['first']])


def main(root,file):
    rows,blocks = src['inputs'](root)
    motion = src['Motion'](root)
    single = own_clock(blocks,motion)
    for key,cut in [('both','m_ok'),('A','good'),('pitch','pitch_ok'),('any',None)]:
        for march in (False,True):
            subset = [z for z in single if (z['day']==SEEN)==march and (cut is None or z['m'][cut])]
            single_summary(key+(' March' if march else ' main'),subset,key=='both')
    old = [x for q in blocks.values() for x in forecasts([z for z in q if z['role']==1],
            [z for z in q if z['role']==2],0,False) if x['why']=='score']
    for march,n,h in [(False,192,116),(True,140,72)]:
        subset = [r for r in old if (r['day']==SEEN)==march]
        summary('prior '+str(march),subset)
        orig = observed(subset)
        assert len(orig)==n and sum(r['same'] for r in orig)==h
    result = dict(single=single)
    for shift in (0,-500000,500000):
        views = attach(observed(old),rows,motion,shift,True)
        for march in (False,True):
            panels('context '+str(shift)+' March '+str(march),
                   [r for r in views if (r['day']==SEEN)==march],shift==0,True)
        direct = attach(paired(blocks,rows,shift),rows,motion,shift)
        panels('direct '+str(shift),direct,shift==0)
        if not shift:
            rev = attach(paired(blocks,rows,reverse=True),rows,motion,0)
            panels('reverse',rev,True)
            result.update(context=views,direct=direct,reverse=rev)
    file.write_text(json.dumps(result,sort_keys=True,allow_nan=False))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    main(Path(sys.argv[1]),Path(sys.argv[2]))
