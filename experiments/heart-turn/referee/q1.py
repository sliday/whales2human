exec(open('rate.py').read())
import json
res={}
print('blocks',BL)
turns={}
for k,j,s,L in rests(True):
    d=seg(k,s,L); z,t1,t2=turn_time(k,s,L); f=feat(env(d['Aw'])[1]); b,ref=blocks(f,t1,t2); turns[(k,s)]=(t1,t2)
    fine,_=blocks(f,t1,t2,[(-40*(i),-40*(i-1)) for i in range(6,0,-1)]+[(40*i,40*(i+1)) for i in range(12)])
    dep=d['p']; dp=[round(float(np.median(dep[int(max(0,(t1 if y<=0 else t2)+x)*fs):int(max(1,(t1 if y<=0 else t2)+y)*fs)])),1) for x,y in BL if (t2+x)<L-30]
    res[f'{k}_{s}']=dict(b=b.tolist(),fine=fine.tolist(),t=(z,t1,t2)); print(k,s,'t1',round(t1),'t2',round(t2),'ref',round(ref,1),np.round(b,2),'step',round(b[2]-b[1],2),'depth',dp,flush=True)
X=np.array([r['b'] for r in res.values()]); print('mean',np.round(np.nanmean(X,0),2)); 
Fi=np.array([r['fine'] for r in res.values()]); G=Fi/np.nanmean(Fi[:,3:6],1)[:,None]; print('fine 40s rel to last 2 min pre (median, sem)');print(np.round(np.nanmedian(G,0),3));print(np.round(np.nanstd(G,0)/np.sqrt((~np.isnan(G)).sum(0)),3))
print('placebo: same minutes in no-turn rests, all 12 turn times')
pl=[];per={}
for k,j,s,L in rests(False):
    f=feat(env(seg(k,s,L)['Aw'])[1]); o=[]
    for (t1,t2) in turns.values():
        if t2+120<L-20:
            b,ref=blocks(f,t1,t2,BL[:4]); o.append(b)
    o=np.array(o); per[f'{k}_{s}']=o.tolist(); print(k,s,'pre',np.round(np.median(o[:,1]),2),'post',np.round(np.median(o[:,2]),2),'step mean',np.round(np.mean(o[:,2]-o[:,1]),2),'sd',np.round(np.std(o[:,2]-o[:,1]),2),'max',np.round((o[:,2]-o[:,1]).max(),2),flush=True)
json.dump(dict(turn=res,placebo=per),open('q1.json','w'))
