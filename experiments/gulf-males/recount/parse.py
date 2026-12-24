import zipfile,re,sys,numpy as np,datetime as D,os
from multiprocessing import Pool
Z='gulf.zip'
BL=re.compile(rb'<Detection>(.*?)</Detection>',re.S)
TAG=re.compile(rb'<([A-Za-z_\-]+)>([^<]*)</\1>')
BASE=D.datetime(2010,1,1)
KEYS=[b'Count',b'Bin_Effort_sec',b'AdultFemale_Offspring',b'Mid-size',b'Adult_Male']
def one(n):
    with zipfile.ZipFile(Z) as z: b=z.read(n)
    rows=[];tags={}
    eff=re.search(rb'<Effort>.*?<Start>(.*?)</Start>.*?<End>(.*?)</End>',b,re.S)
    for m in BL.finditer(b):
        d=TAG.findall(m.group(1)); dd=dict(d)
        for k in dd: tags[k]=tags.get(k,0)+1
        if len(dd)!=len(d): tags[b'REPEAT']=tags.get(b'REPEAT',0)+1
        s=dd[b'Start'].decode()
        t=D.datetime.strptime(s[:19],'%Y-%m-%dT%H:%M:%S')
        if s[19:]!='.000Z': tags[b'FRAC'+s[19:].encode()]=1
        r=[(t-BASE).total_seconds()]
        for k in KEYS:
            v=dd.get(k)
            if v is None: r.append(-1.)
            else:
                try: r.append(float(v))
                except: r.append(-9.); tags[b'BAD'+k+b':'+v]=tags.get(b'BAD'+k+b':'+v,0)+1
        rows.append(r)
    n2=b.count(b'<Detection>')
    return n,(eff.group(1).decode(),eff.group(2).decode()),np.array(rows).reshape(-1,6),tags,n2
if __name__=='__main__':
    with zipfile.ZipFile(Z) as z: names=sorted(x for x in z.namelist() if x.endswith('.xml'))
    with Pool(8) as p: R=p.map(one,names,chunksize=1)
    al={};out={'DT':[],'GC':[],'MC':[]}
    print(len(names))
    for n,e,r,t,n2 in R:
        for k,v in t.items(): al[k]=al.get(k,0)+v
        b=os.path.basename(n); s=b[:2]; ym=b[9:15]
        assert n2==len(r)
        tt=r[:,0]; months={(BASE+D.timedelta(seconds=x)).strftime('%Y%m') for x in (tt.min(),tt.max())}
        notes=[]
        if months!={ym}: notes.append('months %s'%sorted(months))
        dt=np.diff(tt)
        if (dt<=0).any(): notes.append('nonincreasing %d'%(dt<=0).sum())
        if (np.mod(tt,300)!=0).any(): notes.append('offgrid %d'%(np.mod(tt,300)!=0).sum())
        if len(np.unique(tt))!=len(tt): notes.append('dups %d'%(len(tt)-len(np.unique(tt))))
        es=(D.datetime.strptime(e[0][:19],'%Y-%m-%dT%H:%M:%S')-BASE).total_seconds(); ee=(D.datetime.strptime(e[1][:19],'%Y-%m-%dT%H:%M:%S')-BASE).total_seconds()
        full=(ee-es)/300
        if tt.min()!=es or full-len(tt)>1: notes.append('effort %s..%s first %s slots %d of %.0f'%(e[0],e[1],BASE+D.timedelta(seconds=tt.min()),len(tt),full))
        if notes: print(b,notes)
        out[s].append(np.column_stack([r,np.full(len(r),int(ym))]))
    print(al)
    np.savez(sys.argv[1],**{k:np.vstack(v) for k,v in out.items()})
