src=open('wave2.py').read().split("print('A:")[0]; exec(src)
print('per single judged axis: template from post of other rests, applied to pre and post, trigger one axis; cc (null mean); sign flip would show as negative')
for tr in (0,1,2):
    out={0:[],1:[]}
    for (k,s),(y,f,w,b) in D2.items():
        tm=learn([(q[0],q[3][1]) for kk,q in D2.items() if kk[0]==k and kk[1]!=s],[tr])
        for part in (0,1):
            m=stack(y,fit(y,b[part],tm,[tr])).mean(0); nu=np.mean([[cc(v[:,q],tm[:,q]) for q in range(3)] for v in [stack(y,fit(y,rng.integers(*w[part],len(b[part])),tm,[tr])).mean(0) for _ in range(20)]],0); out[part].append([cc(m[:,q],tm[:,q]) for q in range(3)]+list(nu))
    for part in (0,1):
        o=np.array(out[part]); print('trigger','xyz'[tr],['pre','post'][part],'cc x,y,z mean',np.round(o[:,:3].mean(0),2),'null',np.round(o[:,3:].mean(0),2),'by whale',[np.round(o[a:c,:3].mean(0),2).tolist() for a,c in ((0,3),(3,7),(7,12))],flush=True)
