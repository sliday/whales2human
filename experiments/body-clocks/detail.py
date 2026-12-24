"""Descriptive follow-ups specified after the two primary panels."""
from pathlib import Path
from statistics import mean
from runpy import run_path
from collections import Counter
import sys
import json
import numpy as np

R = run_path(str(Path(__file__).with_name('run.py')))
src = R['src']
group, dates, balance = R['group'], R['dates'], R['mean_dates']
S = R['S']


def extra(rows, motion):
    for march in [False,True]:
        own = [r for r in rows if r['y'] is not None and (r['day']==R['SEEN'])==march]
        full = [r for r in own if r['m']['m_ok']]
        counts = Counter((r['tag'],r['m']['dir']) for r in full)
        print('single',march,len(full),'rotatable',sum(n for n in counts.values() if n>1))
        for key in ('own','blend'):
            def loss(x):
                pred = x['p'] if key=='own' else (x['p']+x['h'])/2
                return abs(x['y']-pred)
            x = [r for r in full if r['day'] not in ('2016-05-12','2016-05-13')]
            avg = mean(mean(mean(loss(r) for r in seq) for seq in
                            group(sub,lambda r:(r['tag'],r['rec'])).values())
                       for sub in dates(full).values())
            print('  ',key,'pool/bout/omit May',*(round(q,4) for q in
                  [mean(map(loss,full)),avg,balance(x,loss)]))
        for quality in ('good','m_ok'):
            v = []
            for r in own:
                if not r['m'][quality]:
                    continue
                prev = motion.sample(r['tag'],r['t']-20*S)
                if not prev or not prev[quality]:
                    continue
                step = r['h']-1000/prev['a']['mhz']
                v.append(dict(r,delta=step))
            if v:
                signs = [z['delta']*(z['y']-z['p']) for z in v]
                print('change',quality,len(v),len(dates(v)),'same/nonzero',
                      sum(q>0 for q in signs),sum(q!=0 for q in signs),'P/update/reverse',
                      *[round(balance(v,lambda r:abs(r['y']-r['p']-c*r['delta'])),4)
                        for c in (0,.5,-.5)])


def pitch(motion,tag,t):
    hz,q = motion.load(tag)
    assert hz==10
    j = -(-t//100000)
    x = q[j-200:j,6]
    if len(x)!=200 or not np.isfinite(x).all():
        return None
    line = src['basis'](10)[1]
    y = x-line@(line.T@x)
    return y if np.sqrt(np.mean(y*y))>=np.pi/180 else None


def corr(m,left,right,t,u):
    a,b = pitch(m,left,t),pitch(m,right,u)
    if a is None or b is None:
        return None
    return float(a@b/(np.linalg.norm(a)*np.linalg.norm(b)))


def nearby(a,b,offset,lag):
    # Both lists are sorted by time, each mark used at most once.
    i=j=0
    links = []
    while i<len(a) and j<len(b):
        dt = b[j]['t']+offset+lag-a[i]['t']
        if dt < -250000:
            j+=1
        elif dt>250000:
            i+=1
        else:
            links.append((a[i],b[j],dt))
            i+=1
            j+=1
    return links


def cohorts(x,y,r):
    flags = ['all','speed diff' if abs(x['speed']-y['speed'])>=.5 else 'speed close']
    if {x['dir'],y['dir']}=={'up','down'}:
        flags.append('opposite')
    if x['good'] and y['good']:
        h,k = x['a']['mhz'],y['a']['mhz']
        flags.append('rate diff' if max(h,k)*5>=6*min(h,k) else 'rate close')
    elif x['good']!=y['good']:
        flags.append('one cycle')
    else:
        flags.append('weak')
    if r is not None:
        flags.append('tilt apart' if r<=0 else 'tilt together')
    return flags


def starts(rows,m,positions,reverse):
    pairs,all_views=[],[]
    raw = group(rows.values(),lambda v:v['tag'])
    for a,b,o in R['PAIRS']:
        if a in ('061b','133a'):
            continue
        if reverse:
            a,b,o=b,a,-o
        def usable(tag):
            on,off = m.bounds[tag]
            return sorted([r for r in raw[tag] if r['own'] and on*S<=r['t']<off*S and
                           R['allowed'](tag,r['t'])],key=lambda r:(r['t'],r['i']))
        aa,bb=usable(a),usable(b)
        for z in aa:
            t=z['t']
            if not any(abs(r['t']+o-t)<=10*S for r in raw[b]):
                continue
            if not R['allowed'](b,t-o):
                continue
            x,y = m.sample(a,t),m.sample(b,t-o)
            if not x or not y:
                continue
            cr = [corr(m,a,b,t,t-o-k) for k in (-500000,0,500000)]
            def position(tag,s):
                return next((r['tag_position'] for r in positions[tag]
                             if int(r['start_s'])*S<=s<int(r['end_s'])*S),None)
            item = dict(tag=a,other=b,day=z['day'],i=z['i'],t=t,x=x,y=y,
                        cohort=cohorts(x,y,cr[1]),tilt=cr,pos=[position(a,t),position(b,t-o)])
            all_views.append(item)
        pairs.append((a,b,o,bb))
    for label in ('all','speed diff','speed close','opposite','rate diff','rate close',
                  'one cycle','weak','tilt apart','tilt together'):
        pick=[r for r in all_views if label in r['cohort']]
        delays=[0,-100000,100000]+[s*S for s in range(-9,10) if s]
        results=[]
        for lag in delays:
            links = []
            for a,b,o,bb in pairs:
                sample=[z for z in pick if z['tag']==a]
                for x,y,dt in nearby(sample,bb,o,lag):
                    if lag==0:
                        ok = R['match'](dict(rows[x['i']],other=True),
                                        [dict(v,own=v['other']) for v in raw[b]],o)
                        ok &= R['match'](dict(y,other=True),
                                        [dict(v,own=v['other']) for v in raw[a]],-o)
                        links.append((x['i'],y['i'],dt,ok))
                        if label=='all':
                            x.update(peer=y['i'],lag=dt,reciprocal=ok)
                    else:
                        links.append(dt)
            results.append(links)
        controls=[len(x) for x in results[3:]]
        print('start',reverse,label,len(pick),'hits/checked/−100/+100',len(results[0]),
              sum(r[3] for r in results[0]),len(results[1]),len(results[2]),'ctrl min/mean/max',
              min(controls),round(mean(controls),3),max(controls),
              'date counts',dict(Counter(r['day'] for r in pick)))
        if label=='all':
            print('matched lines',results[0])
    for z in all_views:
        if 'peer' in z:
            print('  example',z['i'],z['peer'],z['pos'],z['cohort'],
                  [round(c,3) if c is not None else None for c in z['tilt']])
    return all_views


def main(root,file,out):
    d=json.loads(file.read_text())
    for z in d["context"] + d["direct"]:
        z["key"] = tuple(z["key"])
    rows,blocks=src['inputs'](root)
    m=src['Motion'](root)
    pos=group(src['read'](src['LAB']/'bouts.csv','bouts'),lambda q:q['tag'][-4:])
    extra(d['single'],m)
    # Retrospective sensitivity to the archived tag-position flag at t.
    for march in [False,True]:
        obs = [z for z in d['single'] if z['y'] and z['m']['m_ok']
               and (z['day']==R['SEEN'])==march]
        clean = [z for z in obs if any(q['tag_position']=='ok' and
                 int(q['start_s'])*S<=z['t']<int(q['end_s'])*S for q in pos[z['tag']])]
        if clean:
            print('position ok',march,len(clean),len(dates(clean)),
                  balance(clean,lambda z:abs(z['y']-z['p'])),
                  balance(clean,lambda z:abs(z['y']-(z['p']+z['h'])/2)))
        else:
            print('position ok',march,0)
    for march in (True,False):
        v=[z for z in d['context'] if (z['day']==R['SEEN'])==march]
        for label,cut in [('speed diff',lambda z:z['speed']),
                          ('rate diff',lambda z:z['cycles'] and z['different']),
                          ('all',lambda z:True)]:
            q=[r for r in v if cut(r)]
            cred=[r for r in q if r['worn'] and all(r['matched'])]
            print('  validated',march,label,len(cred),'of',len(q),[r['i'] for r in cred])
        if march:
            for close in (True,False):
                sub=[z for z in v if (abs(z['x']['depth']-z['y']['depth'])<10)==close]
                R['summary']('March <10 '+str(close),sub)
                print('   different speed',sum(z['speed'] for z in sub),len(sub))
    lags={a:o for a,b,o in R['PAIRS']}
    for z in d['direct']:
        t=z['t']
        z['tilt']=[corr(m,z['tag'],z['other'],t,t-lags[z['tag']]-k)
                   for k in (-500000,0,500000)]
        z['cohort']=cohorts(z['x'],z['y'],z['tilt'][1])
        print('direct tilt',z['i'],z['same'],z['cohort'],
              [round(q,3) if q is not None else None for q in z['tilt']])
    for kind in ('tilt apart','tilt together','one cycle'):
        R['summary'](kind,[z for z in d['direct'] if kind in z['cohort']])
    for reverse in [False,True]:
        d['starts'+str(int(reverse))]=starts(rows,m,pos,reverse)
    out.write_text(json.dumps(d,sort_keys=True,allow_nan=False))


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
