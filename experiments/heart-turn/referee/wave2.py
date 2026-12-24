src=open('wave.py').read().split("if __name__")[0]; exec(src)
rng=np.random.default_rng(5); D2={}
for k,j,s,L in rests(True):
    A=seg(k,s,L)['Aw']; y,e=env(A,.7,4.6); y=np.clip(y*1e3,-5,5); z,t1,t2=turn_time(k,s,L); f=feat(env(A)[1]); T,r,*_=track(A,40.); per=600/np.interp(np.arange(len(A))/fs,T,r)
    w=((int(max(20,t1-260)*fs),int((t1-3)*fs)),(int((t2+3)*fs),int(min(t2+300,L-22)*fs))); D2[(k,s)]=(y,f,w,[dp(f,per,*q) for q in w])
def stack(y,b): b=b[(b>H+4)&(b<len(y)-H-5)]; return y[b[:,None]+lag]
def fit(y,b,tm,axs):  # best shift by signed match on axes axs
    b=b[(b>H+4)&(b<len(y)-H-5)]; c=np.array([[(y[q+d+lag][:,axs]*tm[:,axs]).sum() for d in range(-3,4)] for q in b]); return b+c.argmax(1)-3
def learn(items,axs,it=6):
    S=[(y,b[(b>H+7)&(b<len(y)-H-8)]) for y,b in items]; al=np.concatenate([stack(y,b) for y,b in S]); v=al[:,:,axs].reshape(len(al),-1); tm=al[np.abs(v@v.T).sum(1).argmax()]
    for _ in range(it): tm=np.concatenate([stack(y,fit(y,b,tm,axs)) for y,b in S]).mean(0)
    return tm
print('A: trigger axis -> judged axes; template from OTHER rests of the whale (from pre / from post); cc of judged axes with template, this rest pre, post; null = random times 95%')
summ=[]
for ax in (2,1,0):
    ot=[a for a in range(3) if a!=ax]
    for (k,s),(y,f,w,b) in D2.items():
        row=[]
        for src in (0,1):
            tm=learn([(q[0],q[3][src]) for kk,q in D2.items() if kk[0]==k and kk[1]!=s],[ax])
            for part in (0,1):
                c=cc(stack(y,fit(y,b[part],tm,[ax])).mean(0)[:,ot],tm[:,ot]); nu=[cc(stack(y,fit(y,rng.integers(*w[part],len(b[part])),tm,[ax])).mean(0)[:,ot],tm[:,ot]) for _ in range(60)]
                row+= [c,np.mean(np.array(nu)>=c),np.mean(nu)]
        summ.append((ax,*row)); print('xyz'[ax],k,s,'tm pre->pre',np.round(row[0:3],2),'pre->post',np.round(row[3:6],2),'post->pre',np.round(row[6:9],2),'post->post',np.round(row[9:12],2),flush=True)
S=np.array(summ)
for ax in (2,1,0):
    q=S[S[:,0]==ax]; print('xyz'[ax],'mean cc pre->pre,pre->post,post->pre,post->post',np.round(q[:,[1,4,7,10]].mean(0),2),'null',np.round(q[:,[3,6,9,12]].mean(0),2),'n p<.05',(q[:,[2,5,8,11]]<.05).sum(0))
print('B: peak rms amplitude of own-whale template match (projection) pre and post')
for (k,s),(y,f,w,b) in D2.items():
    tm=learn([(q[0],q[3][1]) for kk,q in D2.items() if kk[0]==k and kk[1]!=s],[0,1,2]); g=[]
    for part in (0,1):
        a=stack(y,fit(y,b[part],tm,[0,1,2])).mean(0); n0=np.mean([(stack(y,fit(y,rng.integers(*w[part],len(b[part])),tm,[0,1,2])).mean(0)*tm).sum() for _ in range(30)]); g+= [((a*tm).sum()-n0)/(tm**2).sum(), *[ (a[:,q]*tm[:,q]).sum()/(tm[:,q]**2).sum() for q in range(3)]]
    print(k,s,'gain above random pre',round(g[0],2),'post',round(g[4],2),'| per axis pre',np.round(g[1:4],2),'post',np.round(g[5:],2),flush=True)
