exec(open('rate.py').read())
# band energy, clipping, mag crosstalk, vertical speed, depth vs rate inside parts, rate around the turn in 30 s blocks
al=[]; ho=[]
for k,j,s,L in rests(True):
    d=seg(k,s,L); A=d['Aw']; z,t1,t2=turn_time(k,s,L); y,e=env(A); f=feat(e); ref=ref_rate(f); t=np.arange(len(f))/fs
    g=lambda x,a,b: x[int(max(0,a)*fs):int(b*fs)]
    rmsp,rmsq=[np.sqrt((g(y,a,b)**2).mean(0))*1e3 for a,b in ((t1-120,t1),(t2,t2+120))]
    M=d['Mw']/np.linalg.norm(d['Mw'],axis=1).mean(); fm=feat(np.linalg.norm(bp(M,1,4.6),axis=1)); a,b=t2+5,min(t2+400,L-22)
    T,l,C=acg(g(fm,a,b),50.); T,l,Ca=acg(g(f,a,b),50.); rr=block(f,a,b,ref=ref)[0]; i=np.abs(FF-rr).argmin()
    dz=lambda a,b:(np.median(g(d['p'],b-10,b))-np.median(g(d['p'],a,a+10)))/(b-a)*60
    fine=[block(f,z+c-17.5,z+c+17.5,W=34.,ref=ref)[0] for c in range(-100,141,20)]; al.append(np.array(fine)/block(f,t1-120,t1,ref=ref)[0])
    print(k,s,'band rms mg pre',np.round(rmsp,2),'post',np.round(rmsq,2),'score at beat: mag',round(sc(l,C.mean(0))[i],2),'acc',round(sc(l,Ca.mean(0))[i],2),'depth speed m/min pre',round(dz(max(0,t1-120),t1),1),'post',round(dz(t2,t2+120),1),flush=True)
al=np.array(al); print('35 s blocks centred on zero crossing',list(range(-100,141,20)));print(np.round(np.median(al,0),3));print(np.round(al.std(0)/12**.5,3))
