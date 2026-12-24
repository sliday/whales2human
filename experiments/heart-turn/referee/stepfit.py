exec(open('rate.py').read())
# smooth recovery a+b*exp(-t/tau)+c*t versus the same plus a step at turn+delta. 30 s non-overlapping blocks, turn itself excluded, block rate in log
W=30; TAU=(30,60,120,240,480)
def series(f,ref,L,gap=None):
    c=[];r=[]
    segs=[(20,gap[0]),(gap[1],L-20)] if gap else [(20,L-20)]
    for a,b in segs:
        n=int((b-a)//W); o=(b-n*W) if a==20 else a
        for i in range(n): c.append(o+W*(i+.5)); r.append(np.log(block(f,o+W*i,o+W*(i+1),ref=ref,W=29.)[0]/ref))
    c=np.array(c);r=np.array(r);g=np.isfinite(r); return c[g],r[g]
def rob(M,y):
    w=np.ones(len(y))
    for _ in range(15):
        c=np.linalg.lstsq(M*w[:,None],y*w,rcond=None)[0]; e=y-M@c; s=1.48*np.median(np.abs(e))+1e-3; w=np.sqrt(np.minimum(1,1.5*s/np.maximum(np.abs(e),1e-9)))
    return c,np.minimum(np.abs(e)/.08,2).__pow__(2).sum()
def fit(c,r,t0,step=True):
    best=(9e9,)
    for tau in TAU:
        M=[np.ones(len(c)),np.exp(-c/tau),(c-c.mean())/300]+([(c>t0)*1.] if step else []); co,ss=rob(np.array(M).T,r)
        if ss<best[0]: best=(ss,co[-1],tau)
    return best
S=[]; D=np.arange(-150,331,30)
for k,j,s,L in rests(True):
    f=feat(env(seg(k,s,L)['Aw'])[1]); ref=ref_rate(f); z,t1,t2=turn_time(k,s,L); c,r=series(f,ref,L,(t1,t2)); s0=fit(c,r,z,False)[0]; g=fit(c,r,z)
    gain=[s0-fit(c,r,(z+d if d==0 else (t1+d if d<0 else t2+d)))[0] for d in D]; S.append((g[1],*gain)); print(k,s,'step over smooth trend %',round(100*g[1],1),'tau',g[2],'gain at turn',round(s0-g[0],1),flush=True)
S=np.array(S); print('mean step %',100*S[:,0].mean().round(3),'sem',(100*S[:,0].std(ddof=1)/12**.5).round(1),'median',100*np.median(S[:,0]).round(3)); print('delta',D.tolist());print('summed gain',np.round(S[:,1:].sum(0),1).tolist())
N=[]
for k,j,s,L in rests(False):
    f=feat(env(seg(k,s,L)['Aw'])[1]); ref=ref_rate(f); c,r=series(f,ref,L); N+= [fit(c,r,t)[1] for t in range(180,int(min(L-200,520)),30)]
N=np.array(N)*100; print('no-turn same model: n',len(N),'mean',N.mean().round(1),'sd',N.std().round(1),'| z of mean of 12 vs null sd/sqrt12',((100*S[:,0].mean()-N.mean())/(N.std()/12**.5)).round(1))
