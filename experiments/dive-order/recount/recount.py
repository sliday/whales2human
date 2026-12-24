"""Independent recount written from METHOD.md only.
usage: python -I recount.py konrad.xlsx [peek|test|real]"""
import zipfile, sys, re, math
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
import numpy as np
NS='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'

def read_xlsx(path):
    z=zipfile.ZipFile(path)
    ss=[]
    for si in ET.fromstring(z.read('xl/sharedStrings.xml')):
        ss.append(''.join(t.text or '' for t in si.iter(NS+'t')))
    rows=[]; hdr=None
    for ev,el in ET.iterparse(z.open('xl/worksheets/sheet1.xml')):
        if el.tag!=NS+'row': continue
        d={}
        for c in el:
            v=c.find(NS+'v')
            if v is None or v.text is None: continue
            col=re.match('[A-Z]+',c.get('r')).group()
            t=c.get('t')
            d[col]=ss[int(v.text)] if t=='s' else (v.text if t in('str','e','b') else float(v.text))
        if hdr is None: hdr={k:str(v).strip() for k,v in d.items()}
        else:
            r={hdr[k]:v for k,v in d.items() if k in hdr}; r['_row']=int(el.get('r')); rows.append(r)
        el.clear()
    return rows

if __name__=='__main__' and len(sys.argv)>2 and sys.argv[2]=='peek':
    R=read_xlsx(sys.argv[1]); print(len(R)); print(list(R[0]))
    for k in ('Part','Class','Q','Year','Males','Adults','Calves','Cluster','Organization'):
        c=Counter(str(r.get(k)) for r in R); print(k,len(c),c.most_common(60))
    print('IDN types',Counter(type(r.get('IDN')).__name__ for r in R), Counter(r.get('IDN') for r in R).most_common(12))
    print('strIDN',Counter(r['IDN'] for r in R if isinstance(r.get('IDN'),str)))
    print('DT types',Counter(type(r.get('DateTime')).__name__ for r in R))
    t=[r['DateTime'] for r in R if isinstance(r.get('DateTime'),float)]
    print(min(t),max(t),'monotone?',sum(b<a for a,b in zip(t,t[1:])))
    print('cluster types',Counter(type(r.get('Cluster')).__name__ for r in R))

def norm_id(v):
    if v is None: return None
    if isinstance(v,float): return str(int(v)) if v==int(v) else str(v)
    v=str(v).strip()
    try: f=float(v); return str(int(f)) if f==int(f) else v
    except ValueError: return v or None

def prep(R):
    """plain tuples: t(sec), day, whale, cluster, part, class, row, enc, year, q"""
    out=[]
    for r in R:
        dt=r['DateTime']; s=int(round(dt*86400))
        out.append(dict(t=s,day=s//86400,w=norm_id(r.get('IDN')),c=norm_id(r.get('Cluster')),
            part=str(r.get('Part') or '').strip(),cl=str(r.get('Class') or '').strip(),row=r['_row'],
            enc=norm_id(r.get('Encounter')),year=int(r['Year']) if r.get('Year') else None,q=r.get('Q'),org=str(r.get('Organization') or '')))
    return out

OPT=dict(gap=120,lo=3,hi=300,part='begins',male='exact',unid=True,minimum_days=2,calf='upper')
def build(X,**kw):
    o=dict(OPT,**kw)
    good=lambda w: w is not None and w!='0' and (o['unid'] or w!='UNID')
    if o['male']=='exact': mal=lambda c:c.upper()=='M'
    else: mal=lambda c:c.upper().startswith('M')
    males={x['w'] for x in X if good(x['w']) and mal(x['cl'])}
    ca=defaultdict(lambda:[0,0])
    for x in X:
        if good(x['w']):
            c=x['cl'].upper()
            if c.startswith('C'): ca[x['w'],x['day']][0]+=1
            elif c.startswith('A'): ca[x['w'],x['day']][1]+=1
    if o['part']=='begins': isf=lambda p:p.upper().startswith('F')
    elif o['part']=='F': isf=lambda p:p.upper() in('F','FF','FFF')
    by=defaultdict(list)
    for x in X:
        if good(x['w']) and isf(x['part']): by[x['w'],x['day']].append(x)
    dives=[]; allf=0
    for (w,d),L in by.items():
        L.sort(key=lambda x:(x['t'],x['row']))
        cur=[]
        prev=None
        for x in L:
            if prev is None or x['t']-prev>=o['gap']: cur.append(dict(w=w,day=d,t=x['t'],c=x['c'],row=x['row'],n=0,year=x['year'],enc=x['enc'],q=x['q'],org=x['org'],part=x['part']))
            prev=x['t']; cur[-1]['n']+=1; cur[-1]['last']=x['t']
        allf+=len(cur)
        if w in males: continue
        c,a=ca[w,d]
        if c>a: continue
        dives+= [v for v in cur if v['c'] is not None]
    return dives,allf

def joints(dives,**kw):
    o=dict(OPT,**kw)
    g=defaultdict(dict)
    for v in sorted(dives,key=lambda v:(v['t'],v['row'])):
        g[v['day'],v['c']].setdefault(v['w'],v)
    J=[]
    for (d,c),m in sorted(g.items()):
        L=sorted(m.values(),key=lambda v:(v['t'],v['w']))
        for i in range(len(L)):
            for j in range(i+1,len(L)):
                dt=L[j]['t']-L[i]['t']
                if o['lo']<=dt<=o['hi']:
                    J.append(dict(day=d,c=c,first=L[i]['w'],second=L[j]['w'],dt=dt,size=len(L),year=L[i]['year'],enc=L[i]['enc'],t=L[i]['t'],rows=(L[i]['row'],L[j]['row'])))
    return J

def keep_pairs(J,k=2):
    dd=defaultdict(set)
    for j in J: dd[frozenset((j['first'],j['second']))].add(j['day'])
    return [j for j in J if len(dd[frozenset((j['first'],j['second']))])>=k]

def arrays(J):
    """pair-day table: w = firsts of a minus firsts of b, n = joint dives"""
    T=defaultdict(lambda:[0,0])
    for j in J:
        a,b=sorted((j['first'],j['second'])); e=T[(a,b),j['day']]
        e[0]+=1 if j['first']==a else -1; e[1]+=1
    K=sorted(T); pairs=sorted({k[0] for k in K}); days=sorted({k[1] for k in K})
    P=np.array([pairs.index(k[0]) for k in K]); D=np.array([days.index(k[1]) for k in K])
    W=np.array([T[k][0] for k in K]); N=np.array([T[k][1] for k in K])
    return P,D,W,N,pairs,days

def scorer(P,W,N,D,mode='other'):
    m=len(P)
    A=(P[:,None]==P[None,:])
    if mode=='other': A=A&~np.eye(m,dtype=bool)
    else: A=A&(D[None,:]<D[:,None])   # column earlier than row
    use=A.any(1); A=A.astype(np.float64); tot=N[use].sum()
    def f(S): # S draws x m of signed W
        F=np.sign(S@A.T)
        return .5+(F*S)[:,use].sum(1)/(2*tot)
    return f,int(tot)

def run(J,mode='other',draws=20000,seed=1,unit=None):
    P,D,W,N,pairs,days=arrays(J)
    f,tot=scorer(P,W,N,D,mode)
    real=f(W[None,:].astype(float))[0]
    rng=np.random.default_rng(seed); out=[]
    U=D if unit is None else unit(pairs,days,P,D)
    nu=U.max()+1
    for k in range(0,draws,2000):
        s=rng.integers(0,2,(min(2000,draws-k),nu))*2.-1
        out.append(f(s[:,U]*W))
    z=np.concatenate(out)
    return dict(score=real,mean=z.mean(),sd=z.std(),p=(1+(z>=real-1e-12).sum())/(1+len(z)),tot=tot,npairs=len(pairs),ndays=len(days),z=z)

def slow_score(J,mode='other'):
    """direct reading of step 6, dive by dive, as a check of the fast one"""
    s=0;n=0
    for j in J:
        a,b=j['first'],j['second']; A=B=0; seen=False
        for k in J:
            if {k['first'],k['second']}=={a,b} and (k['day']!=j['day'] if mode=='other' else k['day']<j['day']):
                seen=True
                if k['first']==a: A+=1
                else: B+=1
        if not seen: continue
        n+=1; s+=1 if A>B else .5 if A==B else 0
    return s/n,n

def show(tag,r): print(f"{tag:46s} score {100*r['score']:.1f}  chance {100*r['mean']:.1f} (sd {100*r['sd']:.1f})  p {r['p']:.4f}  n {r['tot']} pairs {r['npairs']} days {r['ndays']}",flush=True)
