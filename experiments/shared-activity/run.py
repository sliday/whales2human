"""Forecast joint marked activity, transitions and simultaneous flips."""
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path
from runpy import run_path
from decimal import Decimal
from itertools import combinations
import sys
import numpy as np

root = Path(sys.argv[1])
exp = Path(__file__).resolve().parents[1]
load = run_path(str(exp/'half-second/sections.py'))
meta = load['rows'](root/'roles.csv','17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
original = load['rows'](root/'dialogues.csv','1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2')
sections = load['crosswalk'](meta,original)
blocks = defaultdict(lambda: defaultdict(list))
ends = {}
view = sys.argv[2] if len(sys.argv)>2 else 'first'
if view not in ('first','last','review','labelled','original'):
    raise ValueError(view)
def day(r):
    return datetime.strptime(r['Date'].replace('מרץ','03').replace('מאי','05'),'%d-%m-%Y').date()


tags = defaultdict(set)
bucket = defaultdict(list)
for i,r in meta.items():
    if int(r['Whale'])!=1:
        continue
    tags[day(r)].add(r['Tag'])
    n = int(r['nClicks'])
    if 3<=n<=41:
        gaps = [Decimal(r[f'ICI{j}']) for j in range(1,n)]
        if min(gaps)>0:
            bucket[day(r),n].append((i,r['Tag'],gaps))
disputed = set()
for group in bucket.values():
    for (i,a,x),(j,b,y) in combinations(group,2):
        if a!=b and all(abs(g-h)<Decimal('.002') for g,h in zip(x,y)):
            disputed.update((i,j))
print('disputed',len(disputed))
removed = Counter()
for i,r in meta.items():
    tag = r['Tag']
    if view in ('first','last'):
        choose = min if view=='first' else max
        if tag!=choose(tags[day(r)]):
            removed['view'] += 1
            continue
        if i in disputed:
            removed['credit'] += 1
            continue
    if view in ('review','labelled') and tag=='sw133b':
        continue
    if view=='review' and tag in ('sw119b','sw090b','sw091b'):
        continue
    dt = datetime.strptime(r['Date'].replace('מרץ','03').replace('מאי','05'),'%d-%m-%Y').date()
    name = tag+'_'+r['REC']+'_'+str(sections.get(i,''))
    blocks[dt,name][int(r['Whale'])].append((float(r['TsTo']),i))
for sheet in run_path(str(exp/'may_wearer_join.py'))['load_s04'](root):
    if view in ('first','last') and sheet['stem'] in ('sw140b_Coda_27','sw143a_Coda_8'):
        print('disputed-sheet',sheet['stem'],len(sheet['rows']))
        continue
    if any(r['focal'] not in (0,1) for r in sheet['rows']):
        print('skip',sheet['stem'])
        continue
    for r in sheet['rows']:
        if r['times']:
            k = date.fromisoformat(sheet['date']),sheet['stem']
            blocks[k][2-int(r['focal'])].append((float(min(r['times'])),r['line']))
            if 3<=len(r["times"])<=41 and len(r["times"])==r["size"]:
                ends[k,r["line"]] = (float(max(r["times"])),len(r["times"]),"")

for i,r in meta.items():
    n = int(r['nClicks'])
    if not 3<=n<=41:
        continue
    gaps = [float(r[f'ICI{j}']) for j in range(1,n)]
    if min(gaps)>0:
        ends[i] = (float(r['TsTo'])+sum(gaps),n,r['guy_coda_type'])


def segments(mode):
    for k,streams in sorted(blocks.items()):
        if mode=='two' and set(streams)-{1,2}:
            continue
        events = sorted((t,i,r) for r in (1,2) for t,i in streams.get(r,[]))
        cuts = [0]+[j for j in range(1,len(events)) if events[j][0]-events[j-1][0]>30]+[len(events)]
        for lo,hi in zip(cuts,cuts[1:]):
            if hi==lo:
                continue
            start = events[lo][0]+(4 if mode=='offset' else 0)
            size = int((events[hi-1][0]-start)//8)
            if size<3:
                continue
            counts = np.zeros((size,2),int)
            latest = {}
            for t,i,r in events[lo:hi]:
                j = int((t-start)//8)
                if 0<=j<size:
                    counts[j,r-1] += 1
                    if r==1:
                        latest[j] = t,i
            bits = (counts>=2).astype(int)
            codes = bits@[2,1]
            name = k[1]+'@'+str(events[lo][1])
            cues = []
            for j in range(1,size-1):
                if j not in latest:
                    continue
                t,i = latest[j]
                mark = ends.get((k,i) if k[0].year==2018 else i)
                boundary = start+8*(j+1)
                if mark is None or mark[0]>=boundary:
                    continue
                end,n,typ = mark
                x = [*bits[j-1],*bits[j],*counts[j],boundary-t,end-t,int(codes[j]==3)]
                z = [int(n==5),int(typ=='1+1+3'),int(typ=='5R1')]
                cues.append((j,i,int(codes[j]+codes[j+1]==3),x,z))
            yield k[0],name,bits,codes,cues


def emission(p):
    return np.prod(np.where(symbols[:,None,:p.shape[1]],p,1-p),axis=2)


symbols = np.array([[0,0],[0,1],[1,0],[1,1]])


def fit(seqs,init=None):
    # Scaled forward-backward on padded parallel sequences.
    m = len(seqs)
    lengths = np.array([len(s) for s in seqs])
    X = np.zeros((max(lengths),m,seqs[0].shape[1]))
    for j,s in enumerate(seqs):
        X[:len(s),j] = s
    mask = np.arange(len(X))[:,None]<lengths
    idx = X.astype(int)@[2,1][:X.shape[2]]
    T = np.array([[.85,.15],[.15,.85]])
    p = np.tile([[.2],[.8]],(1,X.shape[2]))
    if init is not None:
        T,p = init
    a = np.empty((*mask.shape,len(T)))
    b = np.ones_like(a)
    for _ in range(20):
        E = emission(p)[idx]
        for j in range(len(X)):
            f = E[j]*(1/len(T) if j==0 else a[j-1]@T)
            a[j] = f/f.sum(1,keepdims=True)
        for j in range(len(X)-2,-1,-1):
            g = (b[j+1]*E[j+1])@T.T
            b[j] = np.where(mask[j+1,:,None],g/g.sum(1,keepdims=True),1.)
        gamma = a*b
        gamma = (gamma/gamma.sum(2,keepdims=True))[mask]
        p = (gamma.T@X[mask]+1)/(gamma.sum(0)[:,None]+2)
        xi = a[:-1,:,:,None]*T*(E[1:]*b[1:])[:,:,None,:]
        xi = xi[mask[1:]]
        N = (xi/xi.sum((1,2),keepdims=True)).sum(0)+1
        T = N/N.sum(1,keepdims=True)
    return T,p


def predict(model,seq):
    T,p = model
    dist = np.full(len(T),1/len(T))
    probs = []
    for v in seq[:-1]:
        dist *= np.prod(np.where(v,p,1-p),1)
        dist = (dist/dist.sum())@T
        probs.append(dist@p[:,0] if p.shape[1]==1 else emission(p)@dist)
    return np.array(probs[1:])


def train(rows):
    seqs = [r[2] for r in rows]
    joint = fit(seqs)
    separate = [fit([s[:,i:i+1] for s in seqs]) for i in (0,1)]
    counts = np.ones(4)
    trans = np.ones((4,4))
    changes = []
    for _,_,_,codes,_ in rows:
        counts += np.bincount(codes,minlength=4)
        np.add.at(trans,(codes[:-1],codes[1:]),1)
        changes.extend(codes[2:]!=codes[1:-1])
    return joint,separate,counts/counts.sum(),trans/trans.sum(1,keepdims=True),(sum(changes)+1)/(len(changes)+2)


def split(d,dt):
    return d.year<2018 and abs((d-dt).days)>1


def report(name,scores):
    for may in [False,True]:
        group = [v for d,v in sorted(scores.items()) if (d.year==2018)==may]
        if not group:
            continue
        vals = np.array(group)
        gain = vals[:,1:]-vals[:,0:1]
        loo = (gain.sum(0)-gain)/max(len(vals)-1,1)
        print('mean',name,may,len(vals),*vals.mean(0),'wins',*(gain>0).sum(0))
        print('range',name,may,*loo.min(0),'to',*loo.max(0))


def states(rows,mode):
    scores = defaultdict(dict)
    cache = {}
    alternatives = {}
    calibration = defaultdict(list)
    for dt in sorted({r[0] for r in rows}):
        key = dt if dt.year<2018 else 'may'
        if key not in cache:
            cache[key] = train([r for r in rows if split(r[0],dt)])
        joint,sep,freq,M,rate = cache[key]
        if mode=='main' and key not in alternatives:
            seqs = [r[2] for r in rows if split(r[0],dt)]
            T = np.kron(sep[0][0],sep[1][0])
            p = np.array([[sep[0][1][i,0],sep[1][1][j,0]] for i,j in symbols])
            alternatives[key] = (fit(seqs,(T,p)),
                                 fit(seqs,(np.array([[.85,.15],[.15,.85]]),
                                            np.array([[.2,.8],[.8,.2]]))))
        print('fit',mode,dt,*joint[0].flatten(),*joint[1].flatten())
        losses = defaultdict(list)
        for d,name,bits,codes,_ in rows:
            if d!=dt:
                continue
            P = predict(joint,bits)
            a,b = [predict(sep[i],bits[:,i:i+1]) for i in (0,1)]
            I = np.column_stack([(1-a)*(1-b),(1-a)*b,a*(1-b),a*b])
            sham = bits.copy()
            sham[:,1] = np.roll(bits[:,1],1)
            R = predict(joint,sham)
            if mode=='main':
                four,opposite = [predict(model,bits) for model in alternatives[key]]
            for j in range(1,len(bits)-1):
                c,y = codes[j:j+2]
                probs = np.array([P[j-1],I[j-1],M[c],R[j-1],freq])
                losses['joint'].append(-np.log(probs[:,y]))
                change = 1-probs[:,c]
                change[-1] = rate
                losses['change'].append((change-int(c!=y))**2)
                losses['marginal'].append(((probs[:2]@symbols-bits[j+1])**2).flatten())
                if mode=='main':
                    running = (np.bincount(codes[:j+1],minlength=4)+1)/(j+5)
                    extra = np.array([I[j-1],four[j-1],opposite[j-1],running,M[c],freq])
                    losses['compare'].append(-np.log(extra[:,y]))
                    alt = 1-extra[:,c]
                    calibration[dt.year==2018,alt[0]>=.5].append([alt[0],int(c!=y)])
                    losses['switch'].append((np.r_[alt,rate]-int(c!=y))**2)
                    print('case',dt,name,j,c,y,*probs.flatten(),rate)
        for task,v in losses.items():
            scores[task][dt] = np.mean(v,0)
            print('day',mode,task,dt,len(v),*scores[task][dt])
    for band,obs in calibration.items():
        print('calibration',band,len(obs),*np.mean(obs,0))
    for task,v in scores.items():
        if task!='marginal':
            report(mode+'-'+task,v)


def signal(rows,mode):
    cases = []
    for d,name,_,codes,cues in rows:
        if mode=='same':
            cues = [r for r in cues if codes[r[0]] in (0,3)]
        if mode=='multi' and len(cues)<2 or mode in ('type','labels') and d.year==2018:
            continue
        for h,(j,i,y,x,z) in enumerate(cues):
            q = cues[h-1][-1]
            if mode=='labels':
                x,z,q = x+z[:1],[ends[i][2]],[ends[cues[h-1][1]][2]]
            if mode=='type':
                x,z,q = x+z[:1],z[1:],q[1:]
            cases.append((d,name,j,i,y,x,z,q,codes[j]))
    days = [r[0] for r in cases]
    Y = np.array([r[4] for r in cases])
    scores = {}
    for dt in sorted(set(days)):
        tr = np.array([split(d,dt) for d in days])
        test = np.where([d==dt for d in days])[0]
        freq = Counter(days)
        wt = np.array([1/freq[d] for d in days])[tr]
        avg = np.average(Y[tr],weights=wt)
        ps = []
        for col in [6,5,7]:
            if mode=='labels':
                support = defaultdict(set)
                for row in cases:
                    k = row[6][0]
                    if split(row[0],dt) and k and 'NOISE' not in k:
                        support[k].add(row[0])
                labels = sorted(k for k,v in support.items() if len(v)>=3)
                X = np.array([r[5]+([int(r[col][0]==k) for k in labels] if col!=5 else []) for r in cases])
            else:
                width = 2 if mode=="type" else 1
                X = np.array([r[5]+(r[col][:width] if col!=5 else []) for r in cases])
            mu = np.average(X[tr],0,wt)
            sd = np.sqrt(np.average((X[tr]-mu)**2,0,wt))
            Z = (X-mu)/np.where(sd<1e-10,1,sd)
            H = Z[tr].T*wt
            beta = np.linalg.solve(H@Z[tr]+.5*np.eye(len(mu)),H@(Y[tr]-avg))
            ps.append(np.clip(avg+Z[test]@beta,0,1))
        pred = np.column_stack([*ps,np.full(len(test),avg)])
        scores[dt] = ((pred-Y[test,None])**2).mean(0)
        print('cue-day',mode,dt,len(test),Y[test].sum(),*scores[dt])
        for ix,v in zip(test,pred):
            d,name,j,i,y,x,z,q,c = cases[ix]
            print('cue',mode,d,name,j,i,y,c,*v,*x,*z,*q)
    report('cue-'+mode,scores)


print('removed',removed)
main = list(segments('main'))
states(main,'main')
for mode in ['offset','two']:
    states(list(segments(mode)),mode)
for mode in ['five','type','multi','same','labels']:
    signal(main,mode)
