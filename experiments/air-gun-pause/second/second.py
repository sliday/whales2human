#!/usr/bin/env python3
import os
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS'):
    os.environ[key]='1'
import sys, json, gzip, hashlib, io, time, urllib.request, datetime, random
from pathlib import Path
import multiprocessing as mp
import numpy as np
import soundfile as sf
from scipy import fft, signal, ndimage

L=61.4
K=np.array([0,-5,-4,-3,-2,2,3,4,5])
DB=20/np.log(10)

def rng(*args):
    return np.random.default_rng(int.from_bytes(hashlib.sha256(str(args).encode()).digest()[:8]))

def load(name):
    url='https://storage.googleapis.com/noaa-passive-bioacoustic/'+urllib.parse.quote(name)
    for i in range(4):
        try:
            with urllib.request.urlopen(url,timeout=45) as f:
                x,r=sf.read(io.BytesIO(f.read()),dtype='float32')
            break
        except (OSError,sf.LibsndfileError):
            if i==3: raise
            time.sleep(2**i)
    if r!=8000 or x.ndim!=1: raise ValueError(name)
    return x

def bands(x,high_only=False):
    n=fft.next_fast_len(len(x),real=True)
    a=fft.rfft(x-x.mean(),n)
    def band(lo,hi,rate,avg):
        b=a[int(np.ceil(lo*n/8000)):int(hi*n/8000)+1]
        b*=signal.windows.tukey(len(b),.1).astype('f')
        m=fft.next_fast_len(int(rate*n/8000))
        p=np.abs(fft.ifft(b,m))**2
        r=m*8000/n/avg
        p=p[:int(len(x)/8000*r)*avg]
        if avg>1: p=p.reshape(-1,avg).mean(1)
        return np.maximum(p[round(r):int((len(x)/8000-.5)*r)],1e-30),r
    h=band(2000,3800,3000,1)
    return h if high_only else (band(40,160,144,3),h)

def background(x,n):
    m=len(x)//n
    z=np.median(x[:m*n].reshape(m,n),axis=1)
    return np.interp(np.arange(len(x)),(np.arange(m)+.5)*n-.5,z)

def unit(a):
    b=a-a.mean(-1,keepdims=True)
    return b/np.maximum(np.linalg.norm(b,axis=-1,keepdims=True),1e-12)

def detect(p,r):
    z=ndimage.uniform_filter1d(.5*np.log(p),5)
    z=np.clip(z-background(z,round(30*r)),-1,3)
    ac=signal.correlate(z,z,method='fft')[len(z)-1:]/np.arange(len(z),0,-1)
    lo=int(np.ceil(6*r)); d=lo+ac[lo:int(16*r)+1].argmax()
    a=max(lo,round(d/2)-15); b=round(d/2)+16
    if b>a and ac[a:b].max()>.8*ac[d]: d=a+ac[a:b].argmax()
    w=np.lib.stride_tricks.sliding_window_view(z,d)
    t=np.arange(0,len(z)-3*d+1,round(d/4))
    u,v,f=[unit(w[t+j*d]) for j in range(3)]
    start=int(t[((u+f)*v).sum(1).argmax()])
    model=w[start:start+3*d:d].mean(0)
    def align(at,width,ref):
        left=max(0,round(at)-width); right=min(len(w),round(at)+width+1)
        if left>=right: return None,None
        c=unit(w[left:right])@unit(ref); j=c.argmax()
        return int(left+j),float(c[j])
    found={}
    for sign in (1,-1):
        ref=model; period=float(d); at=start; miss=0; j=0
        while miss<3:
            pos,c=align(at,25,ref)
            if pos is None: break
            if c>=.40:
                found[j]=pos
                if j and not miss: period+=.2*sign*(pos-at)
                at=pos; ref=.9*ref+.1*w[pos]; miss=0
            else: miss+=1
            at+=sign*period; j+=sign
    nums=sorted(found); nums=np.array(nums,dtype=int)
    times=[]; like=rise=0.
    if len(nums):
        ref=w[list(found.values())].mean(0)
        pos,c=zip(*(align(found[j],10,ref) for j in nums))
        ref=w[list(pos)].mean(0)
        delta=np.roll(ref,-7)-np.roll(ref,8)
        rise=float(delta.max()*DB); like=float(np.median(c))
        times=(1+(np.array(pos)+delta.argmax())/r).tolist()
        nums-=nums[0]
    yes=len(nums)>=20 and len(nums)>=.9*(nums[-1]+1) and like>=.65 and rise>=3
    return dict(shots=times,numbers=nums.tolist(),like=like,rise=rise,state='yes' if yes else 'none' if len(nums)<8 else 'unclear')

def phases(t,s):
    return np.interp(t,s['shots'],s['numbers'],left=np.nan,right=np.nan)

def leakage(p,r,s):
    n=round(.05*r); z=DB*.5*np.log(np.median(p[:len(p)//n*n].reshape(-1,n),axis=1))
    z=np.clip(z-background(z,600),-3,3)
    ph=phases(1+(np.arange(len(z))+.5)*n/r,s); ok=np.isfinite(ph)
    vals=[]
    for k in K:
        bins=((ph[ok]*(1+k/np.ptp(s['numbers']))%1)*20).astype(int)
        h=np.bincount(bins,z[ok])/np.bincount(bins)
        vals.append(np.max(abs(h-np.median(h))))
    return float(vals[0]-np.mean(vals[1:]))

def peaks(p,r,j):
    z=ndimage.uniform_filter1d(p,round(.001*r))
    h=DB*.5*np.log(z/background(z,round(2*r)))
    ix=signal.find_peaks(h,height=7,distance=.03*r)[0]
    if len(ix)>400: ix=np.sort(ix[np.argpartition(h[ix],-400)[-400:]])
    return np.round(1+j*L+ix/r,4),np.round(h[ix],1)

def chain(t,q,trace):
    n=len(t); h=1.5*(q-5); gain=np.minimum(h/15,2)
    lo,hi,end,begin=np.searchsorted(t,np.array([t+.35,t+2.20000001,t-2.2,t-10]))
    width=max(1,int(max(hi-lo))); score=np.full((n,width),-np.inf)
    prev=np.full((n,width),-1,int); interval=np.zeros_like(score)
    best=np.full(n,-np.inf); parent=np.full(n,-1,int); restart=np.full(n,-1,int)
    log2=np.log(2)
    for i in range(n):
        a,b=lo[i],hi[i]
        dt=np.log(t[a:b]-t[i]); m=b-a
        base=gain[i]-1
        if begin[i]<end[i]:
            j=begin[i]+best[begin[i]:end[i]].argmax()
            if best[j]-4>0: base+=best[j]-4; restart[i]=j
        values=np.full(m,base); effective=dt.copy()
        left=np.searchsorted(hi,i,side='right'); right=np.searchsorted(lo,i,side='right')
        if right>left:
            ix=np.arange(left,right); col=i-lo[ix]; last=score[ix,col]
            parent[i]=left+last.argmax(); best[i]=last.max()
            diff=dt[None,:]-interval[ix,col,None]
            cost=np.minimum(4,50*diff**2); skip=1.5+np.minimum(4,50*(diff-log2)**2)
            v=last[:,None]-np.minimum(cost,skip)
            arg=v.argmax(0); cols=np.arange(m); take=v[arg,cols]>base
            values[take]=v[arg,cols][take]; prev[i,:m][take]=ix[arg[take]]
            effective[take & (skip[arg,cols]<cost[arg,cols])]-=log2
        score[i,:m]=values+gain[a:b]-np.minimum(3,.02*(h[a:b]-h[i])**2)
        interval[i,:m]=effective
    i,c=np.unravel_index(score.argmax(),score.shape); val=score[i,c]
    if not trace: return val
    if not np.isfinite(val): return val,np.array([],dtype=int)
    out=[lo[i]+c]
    while i>=0:
        out.append(i); j=prev[i,out[-2]-lo[i]]
        if j<0 and restart[i]>=0:
            out.append(restart[i]); j=parent[out[-1]]
        i=j
    return val,np.array(out[::-1])

def whale(t,q,g):
    if len(t)<25: return None
    val,ix=chain(t,q,True); tc=t[ix]
    if len(ix)<25 or np.ptp(tc)<=20 or not .004<=np.median(abs(np.diff(np.log(np.diff(tc)))))<=.15: return None
    for _ in range(5):
        tt=t+g.uniform(-.5,.5,len(t)); order=tt.argsort()
        if val<=1.5*chain(tt[order],q[order],False): return None
    return dict(tc=tc.tolist(),q=q[ix].tolist())

def pieces(p,r):
    for j in range(int(len(p)/r/L)):
        yield j,p[round(j*L*r):round((j+1)*L*r)]

def scan(row):
    station,day,name=row; x=load(name)
    out=dict(station=station,day=day,file=name,pieces=[],leak=None,loud=None)
    if len(x)<4800000: return dict(out,state='short',shots=[],numbers=[])
    low,(p,r)=bands(x); s=detect(*low); out.update(s)
    quiet,loud=np.percentile(np.sqrt(low[0]),[10,98])
    out['loud']=float(DB*np.log(loud/quiet))
    if s['state']=='yes': out['leak']=leakage(p,r,s)
    allp=[]
    for j,part in pieces(p,r):
        t,q=peaks(part,r,j); allp.append([t.tolist(),q.tolist()]); out['pieces'].append(whale(t,q,rng(name,j)))
    if any(out['pieces']) and (station in ('stn14','stn16') or s['state']=='yes'): out['peaks']=allp
    return out

def rows(path):
    path=Path(path)
    for file in sorted(path.iterdir()) if path.is_dir() else [path]:
        if not file.is_file(): continue
        with (gzip.open if file.suffix=='.gz' else open)(file,'rt') as f:
            for line in f: yield json.loads(line)

def run(fun,jobs,out):
    done=set()
    with open(out,'a+b') as f:
        f.seek(0)
        while line:=f.readline():
            if not line.endswith(b'\n'): f.truncate(f.tell()-len(line)); break
            done.add(json.loads(line)['file'])
        with mp.Pool(int(os.environ.get('SECOND_WORKERS',4))) as pool:
            for result in pool.imap_unordered(fun,(job for job in jobs if job[2] not in done)):
                f.write((json.dumps(result,separators=(',',':'),allow_nan=False)+'\n').encode()); f.flush()


def measure(pieces,s):
    yy=[]; xx=[]; pp=[]
    for piece in pieces:
        if not piece or len(piece['tc'])<8: continue
        t=np.asarray(piece['tc']); z=np.log(np.diff(t))
        window=np.lib.stride_tricks.sliding_window_view(np.pad(z,3,constant_values=np.nan),7)
        y=z-np.nanmedian(window[:,[0,1,2,4,5,6]],axis=1)
        x=phases(t[:-1],s)
        ok=np.isfinite(x)&(abs(y)<.45)
        xx.extend(x[ok]); yy.extend(y[ok]); pp.extend(x[np.isfinite(x)&(y>np.log(2.5))])
    n=len(xx)
    if n<100 or np.ptp(xx)<20: return None
    lim=2*1.4826*np.median(np.abs(yy))
    if not lim: return None
    y=np.clip(yy,-lim,lim); y-=y.mean(); total=y@y
    scores=[]
    for scale in 1+K/np.ptp(xx):
        bins=np.floor(np.asarray(xx)*scale%1*24).astype(int)
        count=np.bincount(bins); used=count>0; m=used.sum()
        between=np.sum(np.bincount(bins,y)[used]**2/count[used])
        if m<2 or total<=between: return None
        delay=between/(m-1)*(n-m)/(total-between)
        pause=(abs(np.exp(2j*np.pi*scale*np.asarray(pp)).sum())**2/len(pp)-1)/2 if len(pp)>1 else 0
        scores.append((delay,pause))
    return [*(np.array(scores[0])-np.mean(scores[1:],axis=0)),n,len(pp)]

def owners(t,tc):
    # Index of the direct click responsible for each peak (-1 for background).
    owner=np.full(len(t),-1,int)
    direct=np.searchsorted(t,tc)
    if not np.allclose(t[direct],tc,rtol=0,atol=.00011): raise ValueError('missing direct peak')
    owner[direct]=np.arange(len(tc))
    i,j=np.where(np.ones((len(t),4),bool))
    j=np.searchsorted(tc,t[i])-1-j
    lag=t[i]-tc[j.clip(min=0)]
    ok=(j>=0)&(lag>=.004)&(lag<=2)&(owner[i]<0)
    i,j,lag=i[ok],j[ok],lag[ok]
    for _ in range(4):
        threshold=len(tc)*(.2+.012*np.sum(owner<0)/L)
        if len(i)<threshold: break
        best=0
        for slope in np.linspace(-.0025,.0025,51):
            v=lag-slope*(tc[j]-tc[0])
            order=v.argsort(); u=v[order]
            counts=np.searchsorted(u,u+.012,side='right')-np.arange(len(u))
            a=counts.argmax()
            if counts[a]>best:
                best=counts[a]; ids=order[a:a+best]
        if best<threshold: break
        owner[i[ids]]=j[ids]
        keep=owner[i]<0; i,j,lag=i[keep],j[keep],lag[keep]
    return owner

def arrivals(s,g):
    t=np.asarray(s['shots']); nums=np.asarray(s['numbers']); period=np.median(np.diff(t)/np.diff(nums))
    ts=np.r_[t[0]-2*period,t[0]-period,t,t[-1]+period]
    ts+=g.uniform(0,period)+g.uniform(-1.2,1.2)*(ts-t[0])/678
    pauses=g.random(len(ts))<.05
    return ts,ts[pauses],ts[pauses]+g.uniform(1.5,5,pauses.sum())

def move(t,events,kind):
    if kind==0: return t
    ts,a,b=events
    if kind==1: return t+.008*np.searchsorted(ts,t)
    return np.where(np.searchsorted(a,t)>np.searchsorted(b,t),np.nan,t)

def rechain(t,q,j,g):
    ok=(t>=1+j*L)&(t<1+(j+1)*L); t,q=t[ok],q[ok]
    if len(t)<25: return None
    order=t.argsort(); t,q=t[order],q[order]
    if np.any(np.diff(t)<.03):
        keep=np.ones(len(t),bool)
        for i in q.argsort()[::-1]:
            if keep[i]:
                keep[np.searchsorted(t,t[i]-.02999999):np.searchsorted(t,t[i]+.02999999)]=False
                keep[i]=True
        t,q=t[keep],q[keep]
    return whale(t,q,g)

def unpack(pair):
    if isinstance(pair,dict):
        return np.asarray(pair.get('t',pair.get('tc'))),np.asarray(pair.get('q',pair.get('h')))
    if len(pair)==2: return tuple(map(np.asarray,pair))
    return np.asarray(pair).T

def planted(w,s):
    data=[]
    for p,pair in zip(w['pieces'],w['peaks'],strict=True):
        if not p: data.append(None); continue
        t,q=unpack(pair); tc=np.asarray(p['tc']); owner=owners(t,tc)
        data.append((t,q,tc,owner))
    results=[]
    for trial in range(2):
        events=arrivals(s,rng(w['file'],s['file'],trial))
        for kind in (1,2):
            found=[]
            for j,item in enumerate(data):
                if item is None: found.append(None); continue
                t,q,tc,owner=item
                shift=np.r_[move(tc,events,kind)-tc,0.]
                found.append(rechain(t+shift[owner],q,j,rng(w['file'],j)))
            results.append(measure(found,s))
    return results

def staged(w,s):
    p,r=bands(load(s['file']),True)
    events=arrivals(s,rng(w['file'],s['file'],'stage'))
    out=[]
    for kind in range(3):
        found=[]
        for j,part in pieces(p,r):
            piece=w['pieces'][j] if j<len(w['pieces']) else None
            if not piece: found.append(None); continue
            t=move(np.array(piece['tc']),events,kind)-1-j*L
            ok=(t>=0)&(t<L)
            a=part.copy(); width=round(.001*r)
            power=np.median(part)*(10**(np.array(piece['q'])[ok]/10)-1)
            for idx,v in zip(np.rint(t[ok]*r).astype(int),power):
                start=max(0,idx-width//2); a[start:start+width]+=v
            found.append(whale(*peaks(a,r,j),rng(s['file'],j)))
        out.append(measure(found,s))
    return out

def week(day):
    d=datetime.date.fromisoformat(day)
    return (d-datetime.timedelta(days=(d.weekday()+1)%7)).isoformat()

def score(job):
    w,s,name,group=job
    result=dict(file=name,group=group)
    if not group: return result
    result.update(station=s['station'],source=w['file'],stage=s['file'],weeks=sorted({week(a['day']) for a in (w,s)}),loud=s['loud'],leak=s['leak'])
    if group=='deaf':
        base,*plants=staged(w,s)
    else:
        base=measure(w['pieces'],s)
        plants=planted(w,s) if base else []
    if base:
        result.update(base=base,plants=plants)
        result['added']=[float(np.mean([v[i]-base[i] if v else 0 for v in plants[i::2]])) for i in range(2)]
    return result

def development(a):
    return str(a['station']).lower().removeprefix('stn') in ('14','16')

def jobs(manifest,folder,k,n):
    entries=json.load(open(manifest)); index={row[2]:row[:2] for row in entries}
    if len(index)!=len(entries): raise ValueError('duplicate manifest entry')
    selected=list(index)[k::n]
    wanted=set(selected)
    data={}
    for row in rows(folder):
        name=row['file']
        if name not in index: continue
        if name in data or index[name]!=[row['station'],row['day']]: raise ValueError('duplicate or inconsistent scan '+name)
        # All shards need the same donor/stage lottery, not other shards' hearing whales.
        if name not in wanted:
            row.pop('peaks',None)
            if not development(row):
                if row['state']=='yes' and not any(row['pieces']):
                    row={key:row[key] for key in ('file','station','day','state','pieces')}
                elif row['state']!='none' or not any(row['pieces']):
                    data[name]=None
                    continue
        if 'peaks' in row:
            row['peaks']=[unpack(pair) for pair in row['peaks']]
        for piece in row['pieces']:
            if piece:
                for field in ('tc','q'): piece[field]=np.asarray(piece[field])
        data[name]=row
    if len(data)!=len(index): raise ValueError('missing scans: '+str(len(index)-len(data)))
    g=random.Random(2184); assignments={}
    for dev in (False,True):
        records=[data[key] for key in index if data[key] and development(data[key])==dev]
        shots=[a for a in records if a['state']=='yes']
        whales=[a for a in records if any(a['pieces'])]
        if dev:
            g.shuffle(shots); g.shuffle(whales)
            for w in whales:
                if w['state']=='none': continue
                s=next((x for x in shots if x['day']!=w['day']),None)
                if s: assignments[w['file']]=(w,s,'heard'); shots.remove(s)
        else:
            for a in shots:
                if any(a['pieces']): assignments[a['file']]=(a,a,'heard')
        donors=[a for a in whales if a['state']=='none' and max(p['tc'][-1] for p in a['pieces'] if p)-min(p['tc'][0] for p in a['pieces'] if p)>240]
        stages=[a for a in records if a['state']=='yes' and not any(a['pieces'])]
        g.shuffle(donors); g.shuffle(stages)
        for s in stages[:10_000]:
            if not donors: break
            if dev:
                donor=next((w for w in reversed(donors) if w['day']!=s['day']),None)
                if not donor: continue
                donors.remove(donor)
            else: donor=donors.pop()
            assignments[s['file']]=(donor,s,'deaf')
    for name in selected:
        w,s,group=assignments.get(name,(None,None,None))
        yield w,s,name,group

def estimate(items,metric,terms):
    # One row contributes to each of its distinct weeks, but only once to the total.
    totals=np.zeros((len(terms),2)); deleted={}
    for row in items:
        for i,(group,factor,field) in enumerate(terms):
            if row['group']!=group: continue
            weight=row['base'][2] if metric==0 else 1
            value=(factor*row[field][metric]*weight,weight)
            totals[i]+=value
            for wk in row['weeks']:
                if wk not in deleted: deleted[wk]=np.zeros_like(totals)
                deleted[wk][i]+=value
    result=dict(weeks=len(deleted),value=None,error=None,value_over_error=None)
    if not totals[:,1].all(): return result
    result['value']=float(np.sum(totals[:,0]/totals[:,1]))
    if len(deleted)<2: return result
    leave=totals-np.stack(list(deleted.values()))
    if leave[:,:,1].all():
        means=(leave[:,:,0]/leave[:,:,1]).sum(1)
        result['error']=float(np.std(means)*np.sqrt(len(means)-1))
    if result['error']: result['value_over_error']=result['value']/result['error']
    return result

def compare(items,metric,cross):
    real=('heard',1,'base'); deaf=('deaf',1,'base'); added=('heard',1,'added')
    negative=('heard',-1,'base')
    terms={'heard':[real],'added':[added],'added-heard':[added,negative]}
    if not cross:
        terms.update({'deaf':[deaf],'deaf_added':[('deaf',1,'added')],'heard-deaf':[real,('deaf',-1,'base')],'added-heard+deaf':[added,negative,deaf]})
    stats={key:estimate(items,metric,v) for key,v in terms.items()}
    realrows=[a for a in items if a['group']=='heard']
    stations={}
    for st in sorted({a['station'] for a in realrows}):
        subset=[a for a in realrows if a['station']==st]
        stations[st]=dict(count=len(subset),**estimate(subset,metric,[real]))
    eligible=[a for a in stations.values() if a['count']>=100]
    zero=0 if cross else stats['deaf']['value']
    majority=zero is not None and sum(a['value']>zero for a in eligible)>len(eligible)/2
    def exceeds(key):
        a=stats[key]; return a['error'] is not None and a['value']>2.24*a['error']
    valid=len(realrows)>=500 and all(a['weeks']>=20 and a['error'] is not None for a in stats.values())
    yes=valid and majority and exceeds('heard') and (cross or exceeds('heard-deaf'))
    no=valid and exceeds('added') and exceeds('added-heard') and (cross or exceeds('added-heard+deaf')) and stats['heard']['value']>=-2.24*stats['heard']['error']
    names={'heard':'whales that heard shots − zero','deaf':'deaf whales − zero',
           'heard-deaf':'whales that heard shots − deaf whales',
           'added':'planted reaction − zero','deaf_added':'planted reaction in deaf whales − zero',
           'added-heard':'planted reaction − (whales that heard shots − zero)',
           'added-heard+deaf':'planted reaction − (whales that heard shots − deaf whales)'}
    return dict(verdict='yes' if yes else 'no' if no else 'undecided',both=yes and no,valid=valid,
                stations=stations,statistics={names[key]:a for key,a in stats.items()})

def verdict(records,cross=False):
    rows=sorted((a for a in records if 'base' in a),key=lambda a:a['file'])
    levels=[a['loud'] for a in rows if a['group']=='heard' and a['leak']<=.1]
    cut=float(np.median(levels)) if levels else None
    report={'against':'zero only' if cross else 'zero and deaf','loud_cut':cut}
    for name,predicate in [('primary',lambda a:a['leak']<=.1),('louder',lambda a:cut is not None and a['leak']<=.1 and a['loud']>=cut),('leak',lambda a:a['leak']>.1)]:
        subset=[a for a in rows if predicate(a)]
        block={key:compare(subset,i,cross) for i,key in enumerate(('delay','pause'))}
        answers=[a['verdict'] for a in block.values()]
        block['combined']='yes' if 'yes' in answers else 'no' if answers==['no','no'] else 'undecided'
        block['counts']={group:sum(a['group']==group for a in subset) for group in ('heard','deaf')}
        report[name]=block
    return json.dumps(report,indent=2,allow_nan=False,ensure_ascii=False)

def cross_jobs(path):
    for a in rows(path):
        if development(a): raise ValueError('cross cannot use development days')
        if len(a['shots'])>=20 and any(a['pieces']) and a['like']>=.65 and a['rise']>=3 and len(a['shots'])>=.9*(np.ptp(a['numbers'])+1):
            yield a,a,a['file'],'heard'

def selftest():
    g=rng('test'); x=g.normal(0,.01,678*8000).astype('f')
    shots=np.arange(5,676,11)
    t=np.arange(12000)/8000
    for at in shots: x[at*8000:at*8000+len(t)]+=np.sin(2*np.pi*87*t)*np.exp(-t*5)
    clicks=2+np.cumsum(g.normal(.55,.012,105))
    for at in clicks:
        i=round(at*8000); x[i:i+8]+=np.sin(np.arange(8)*2*np.pi*2900/8000)*.3
    low,(p,r)=bands(x); s=detect(*low)
    assert s['state']=='yes' and len(s['shots'])>=55 and np.max(abs((np.array(s['shots'])-5+5.5)%11-5.5))<.2, s
    j,part=next(pieces(p,r)); w=whale(*peaks(part,r,j),rng('jitter'))
    assert w and len(w['tc'])>=100 and np.max(np.min(abs(np.subtract.outer(w['tc'],clicks)),axis=1))<.002
    print(len(s['shots']),'shots,',len(w['tc']),'clicks recovered')

if __name__=='__main__':
    cmd,*args=sys.argv[1:]
    if cmd=='scan':
        manifest,out,k,n=args
        run(scan,json.load(open(manifest))[int(k)::int(n)],out)
    elif cmd=='score':
        manifest,folder,out,k,n=args
        run(score,jobs(manifest,folder,int(k),int(n)),out)
    elif cmd=='verdict': print(verdict(rows(*args)))
    elif cmd=='cross':
        table,out=args
        checkpoint=out+'.scores.jsonl'
        run(score,cross_jobs(table),checkpoint)
        Path(out).write_text(verdict(rows(checkpoint),True)+'\n')
    elif cmd=='self-test': selftest()
    else: raise SystemExit('scan | score | verdict | cross | self-test')
