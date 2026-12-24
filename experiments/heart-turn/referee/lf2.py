exec(open('rate.py').read())
exec(open('lf.py').read().split("print('channels'")[0].split("rate.py').read())")[1])
# plain spectra .05-.5Hz pre and post, plus figure; dominant low-frequency peak of each channel in both parts
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(12,8,figsize=(26,30))
rr=[]
for i,(k,j,s,L) in enumerate(rests(True)):
    d=seg(k,s,L); A=d['Aw']; X=chans(d,A); t=np.arange(len(A))/fs; z,t1,t2=turn_time(k,s,L); f=X[:,-1]
    row=[]
    for nm,(a,b),c in (('pre',(max(20,t1-240),t1-5),'b'),('post',(t2+5,min(t2+300,L-25)),'r')):
        m=(t>=a)&(t<b); fr,P=welch(X[m].T,fs=fs,nperseg=600,nfft=2048,detrend='linear'); w=(fr>.05)&(fr<.6); hr=block(f,a,b)[0]/60
        ww=(fr>.1)&(fr<.4); pk=fr[ww][(P[:,ww]*fr[ww]**1).argmax(1)]; row.append((hr,pk,np.sqrt((P[:,(fr>.1)&(fr<.4)]).sum(1)*fr[1])))
        for q in range(8): ax[i,q].semilogy(fr[w],P[q,w],c); ax[i,q].axvline(hr,c=c,ls=':'); ax[i,q].set_title(f'{k} {s} {CH[q]}',fontsize=8)
    print(k,s,'beat Hz pre/post',np.round([row[0][0],row[1][0]],3),'LF peak pre',np.round(row[0][1],2),'post',np.round(row[1][1],2),'rms.1-.4 pre',np.round(row[0][2],2),'post',np.round(row[1][2],2),flush=True)
plt.tight_layout();plt.savefig('lf.png',dpi=45)
