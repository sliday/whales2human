"""T-1616 stereo level sensitivity; aggregate JSON plus private derived table."""
import csv, json, pathlib, sys, hashlib
import numpy as np
import pandas as pd
import scipy.io.wavfile
import scipy.ndimage
import scipy.signal

table, clips, outdir = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3])
outdir.mkdir(parents=True, exist_ok=True)
digest=hashlib.sha256(table.read_bytes()).hexdigest()
if digest != "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856": raise ValueError(f"unexpected S19A SHA-256: {digest}")
d = pd.read_csv(table).iloc[:218].copy()
order = d.assign(line=np.arange(218), part=d.REC.map({r:i for i,r in enumerate(d.REC.unique())})).sort_values(["part","Whale","line"]).line.to_numpy()
nums = dict(zip(order, [c for c in range(1204,1423) if c != 1390]))
trains = [t + np.r_[0, np.cumsum(g[g>0])] for t,g in zip(d.TsTo.to_numpy(), d[[f"ICI{k}" for k in range(1,41)]].fillna(0).to_numpy())]
all_clicks=np.concatenate(trains)

def filt(x, fs):
    return scipy.signal.sosfiltfilt(scipy.signal.butter(4,(2000,20000),"bandpass",fs=fs,output="sos"), x, axis=0)
def anchor(y, train, fs, pooled):
    env=np.log10(np.abs(y).max(1)+1e-6)
    loud=scipy.ndimage.maximum_filter1d(env,int(.002*fs))
    at=np.round((train-train[0])*fs).astype(int)
    tries=np.arange(int(.490*fs),int(.510*fs))
    fit=np.mean([loud[np.minimum(k+tries,len(y)-1)] for k in at],0)
    return train[0]-int(tries[np.argmax(fit)])/fs
def lev(raw,y,fs,clicks,others):
    v=[]; tail=[]; sat=[]; rail=[]; tsat=[]; trail=[]; kept=0; overlapped=0; boundary=0
    for t in clicks:
        if len(others) and np.abs(others-t).min()<.020: overlapped+=1; continue
        i=int(t*fs); a=max(i-int(.003*fs),0); b=min(i+int(.003*fs),len(y))
        if b-a<int(.004*fs): boundary+=1; continue
        top=a+int(np.argmax(np.abs(y[a:b]).max(1)))
        s=max(top-int(.001*fs),0); e=min(top+int(.004*fs),len(y))
        rawseg=raw[s:e]; v.append(10*np.log10((y[s:e]**2).mean()+1e-12))
        sat.append(bool((np.abs(rawseg)>=.999).any())); rail.append(bool(((np.rint(rawseg*32768)==32767)|(np.rint(rawseg*32768)==-32768)).any()))
        s2=top+int(.005*fs); e2=min(top+int(.014*fs),len(y))
        if e2>s2 and e2-s2>int(.005*fs):
            rawseg=raw[s2:e2]; tail.append(10*np.log10((y[s2:e2]**2).mean()+1e-12)); tsat.append(bool((np.abs(rawseg)>=.999).any())); trail.append(bool(((np.rint(rawseg*32768)==32767)|(np.rint(rawseg*32768)==-32768)).any()))
        else: tail.append(np.nan); tsat.append(False); trail.append(False)
        kept+=1
    if kept<2:return (np.nan,np.nan,0,0,0,0,kept,int(sum(np.isfinite(tail))),len(clicks),overlapped,boundary)
    pv=np.asarray(v); tv=np.asarray(tail); pv[np.asarray(sat)]=np.inf; tv[np.asarray(tsat)]=np.inf
    return (float(np.median(pv)),float(np.nanmedian(tv)),int(sum(sat)),int(sum(rail)),int(sum(tsat)),int(sum(trail)),kept,int(sum(np.isfinite(tail))),len(clicks),overlapped,boundary)

def lev_shift(raw,y,fs,clicks,others):
    v=[]; tail=[]; overlapped=0; boundary=0
    for t in clicks:
        if len(others) and np.abs(others-t).min()<.020: overlapped+=1;continue
        i=int(t*fs); a=max(i-int(.003*fs),0); b=min(i+int(.003*fs),len(y))
        if b-a<int(.004*fs) or not np.isfinite(y[a:b]).all():boundary+=1;continue
        top=a+int(np.argmax(np.abs(y[a:b]).max(1))); s=max(top-int(.001*fs),0); e=min(top+int(.004*fs),len(y))
        if not np.isfinite(y[s:e]).all():boundary+=1;continue
        pv=10*np.log10((y[s:e]**2).mean()+1e-12)
        rawseg=raw[s:e]
        if np.isfinite(rawseg).all() and (np.abs(rawseg)>=.999).any(): pv=np.inf
        s2=top+int(.005*fs); e2=min(top+int(.014*fs),len(y))
        if e2<=s2 or e2-s2<=int(.005*fs) or not np.isfinite(y[s2:e2]).all():boundary+=1;continue
        v.append(pv);tail.append(10*np.log10((y[s2:e2]**2).mean()+1e-12))
    return (float(np.median(v)) if len(v)>=2 else np.nan,float(np.median(tail)) if len(tail)>=2 else np.nan,len(v),len(tail),len(clicks),overlapped,boundary)

records=[]
for idx,tr in enumerate(trains):
    clip=clips/f"{nums[idx]}.wav"; fs,x=scipy.io.wavfile.read(clip)
    if fs!=120000 or x.ndim!=2 or x.shape[1]!=2 or x.dtype!=np.int16: raise ValueError(f"bad WAV header {clip.name}")
    raw=x.astype(float)/32768; y=filt(raw,fs)
    zero=anchor(y,tr,fs,True)
    others=np.concatenate([q for j,q in enumerate(trains) if j!=idx])-zero
    others=others[(others>-1)&(others<len(y)/fs+1)]
    clicks=tr-zero
    pooled=lev(raw,y,fs,clicks,others)
    channels=[]
    for ch in range(2):
        yc=y[:,ch:ch+1]; rc=raw[:,ch:ch+1]
        zc=anchor(yc,tr,fs,False)
        oc=np.concatenate([q for j,q in enumerate(trains) if j!=idx])-zc
        oc=oc[(oc>-1)&(oc<len(yc)/fs+1)]
        channels.append(lev(rc,yc,fs,tr-zc,oc))
    # Offset surface: shift channel 2's data on the annotation clock, without wrapping.
    offset_rows=[]
    for delta in range(-1200,1201,30):
        ys=y.copy(); rs=raw.copy()
        if delta>0: ys[:-delta,1]=y[delta:,1]; rs[:-delta,1]=raw[delta:,1]; ys[-delta:,1]=np.nan; rs[-delta:,1]=np.nan
        elif delta<0: k=-delta; ys[k:,1]=y[:-k,1]; rs[k:,1]=raw[:-k,1]; ys[:k,1]=np.nan; rs[:k,1]=np.nan
        # Joint windows touching the invalid edge are naturally excluded by finite-window check below.
        # The offset arm is scored with no padding/wrap and same coda/click timestamps.
        q=lev_shift(rs,ys,fs,clicks,others)
        offset_rows.append((delta/120000*1000,q))
    records.append(dict(idx=idx,focal=bool(d.Focal.iloc[idx]==1),on=float(tr[0]),off=float(tr[-1]),pooled=pooled,ch1=channels[0],ch2=channels[1],offsets=offset_rows))

def contrast(levels):
    r=pd.DataFrame({"on":[q['on'] for q in records],"off":[q['off'] for q in records],"wearer":[q['focal'] for q in records],"y":levels}).sort_values(["on"]).reset_index(drop=True)
    on,off,own,y=(r[k].to_numpy() for k in ("on","off","wearer","y")); gap=np.r_[False,on[1:]-np.maximum.accumulate(off)[:-1]>60]
    got=[]; markall=[]
    for part in np.unique(np.cumsum(gap)):
        m=np.cumsum(gap)==part; a,e,w,v=on[m],off[m],own[m],y[m]; ii=np.flatnonzero(w)
        if len(ii)<2:continue
        overlap=np.array([np.any((a[~w]<e[k])&(e[~w]>a[k])) for k in ii]); after=np.array([np.any((e[~w]<=a[k])&(a[k]-e[~w]<5)) for k in ii]); mark=overlap|after
        for j,k in enumerate(ii):
            near=(~w)&(~np.isin(np.arange(len(w)),ii[mark]))&np.isfinite(v)&(np.abs(a-a[k])<60); near[k]=False
            if mark[j] and np.isfinite(v[k]) and near.any():got.append(v[k]-v[near].mean())
        markall.append((mark,np.zeros(len(mark),bool)))
    return float(np.mean(got)) if len(got)>=5 else np.nan, len(got)

base=[q[1] for q in [r['pooled'] for r in records]]
# Use exact T-1616 score form for per-variant contrast and seeded circular rotations.
def score(v):
    # score.py's one-run sw061b call-level condition; nearby baseline is all unmarked finite focal calls within 60 s.
    vals=[]
    for i,r in enumerate(records):
        if not r['focal'] or not np.isfinite(v[i]):continue
        cond=any((o['on']<r['off'] and o['off']>r['on']) or (0<=r['on']-o['off']<5) for o in records if not o['focal'])
        if cond:
            near=[v[j] for j,o in enumerate(records) if o['focal'] and j!=i and np.isfinite(v[j]) and abs(o['on']-r['on'])<60 and not any((z['on']<o['off'] and z['off']>o['on']) or (0<=o['on']-z['off']<5) for z in records if not z['focal'])]
            if near:vals.append(v[i]-np.mean(near))
    return (float(np.mean(vals)) if len(vals)>=5 else None,len(vals))

def permutation(v,rng):
    # Reproduce score.py's within-run circular rotations; enumerate each run's shifts,
    # then draw the same independent per-run shift family with its frozen RNG seed.
    order=np.argsort([r['on'] for r in records]); rr=[records[i] for i in order]; vv=np.asarray(v)[order]
    on=np.array([r['on'] for r in rr]); off=np.array([r['off'] for r in rr]); own=np.array([r['focal'] for r in rr],bool)
    gap=np.r_[False,on[1:]-np.maximum.accumulate(off)[:-1]>60]
    groups=[]
    for part in np.unique(np.cumsum(gap)):
        ix=np.flatnonzero(np.cumsum(gap)==part); a,e,w,y=on[ix],off[ix],own[ix],vv[ix]
        ii=np.flatnonzero(w)
        if len(ii)<2:continue
        ov=np.array([np.any((a[~w]<e[k])&(e[~w]>a[k])) for k in ii]); aft=np.array([np.any((e[~w]<=a[k])&(a[k]-e[~w]<5)) for k in ii])
        groups.append((a[ii],y[ii],ov|aft,np.zeros(len(ii),bool)))
    def one(masks):
        got=[]
        for (a,y,_,_), (mark,drop) in zip(groups,masks):
            for k in np.flatnonzero(mark & np.isfinite(y)):
                near=(~mark)&(~drop)&np.isfinite(y)&(np.abs(a-a[k])<60); near[k]=False
                if near.any():got.append(float(y[k]-y[near].mean()))
        return float(np.mean(got)) if len(got)>=5 else np.nan
    base=[(g[2],g[3]) for g in groups]; real=one(base)
    if not np.isfinite(real): return None
    per=[]
    for a,y,mark,drop in groups:
        sums=[]; counts=[]
        for shift in range(len(mark)):
            m=np.roll(mark,shift); z=np.roll(drop,shift); ds=[]
            for k in np.flatnonzero(m & np.isfinite(y)):
                near=(~m)&(~z)&np.isfinite(y)&(np.abs(a-a[k])<60); near[k]=False
                if near.any():ds.append(float(y[k]-y[near].mean()))
            sums.append(sum(ds)); counts.append(len(ds))
        per.append((np.asarray(sums),np.asarray(counts)))
    null=[]
    for _ in range(10000):
        sm=ct=0
        for sums,counts in per:
            j=int(rng.integers(len(sums))); sm+=sums[j]; ct+=counts[j]
        null.append(sm/ct if ct>=5 else np.nan)
    null=np.asarray(null); null=null[np.isfinite(null)]; center=float(null.mean()); half=float(np.quantile(np.abs(null-center),.95)); delta=real-center
    p=float((1+np.sum(np.abs(null-center)>=abs(delta)))/(1+len(null)))
    return {"observed_db":real,"null_mean_db":center,"centered_db":delta,"ci95":[delta-half,delta+half],"p_two_sided":p,"null_n":int(len(null))}

def sat_summary(field,totalfield,ch):
    a=[r[ch][field] for r in records if r['focal']]
    n=[r[ch][totalfield] for r in records if r['focal']]
    return {"hits":sum(a),"windows":sum(n),"fraction":sum(a)/sum(n) if sum(n) else None}

def coverage(key,values):
    co=al=co_click=al_click=foc_click=foc_tail=0
    for i,r in enumerate(records):
        q=(r[key] if key!='offset' else r['offsets'][coverage.oi][1])
        pk,tw=(q[6],q[7]) if key!='offset' else (q[2],q[3])
        if r['focal']: foc_click+=pk; foc_tail+=tw
        if not r['focal'] or not np.isfinite(values[i]):continue
        marked=any((o['on']<r['off'] and o['off']>r['on']) or (0<=r['on']-o['off']<5) for o in records if not o['focal'])
        if marked: co+=1; co_click+=pk
        else: al+=1; al_click+=pk
    if key=='offset': counts=[r['offsets'][coverage.oi][1] for r in records]
    else: counts=[r[key] for r in records]
    cand_idx=8 if key!='offset' else 4
    return {"candidate_click_windows":int(sum(x[cand_idx] for x in counts)),"eligible_click_windows":int(sum(x[6] if key!='offset' else x[2] for x in counts)),"eligible_tail_windows":int(sum(x[7] if key!='offset' else x[3] for x in counts)),"eligible_coda_levels":int(sum(np.isfinite(v) for v in values)),"eligible_focal_click_windows":int(foc_click),"eligible_focal_tail_windows":int(foc_tail),"eligible_focal_coda_levels":int(sum(r['focal'] and np.isfinite(values[i]) for i,r in enumerate(records))),"company_codas":co,"alone_codas":al,"company_click_windows":co_click,"alone_click_windows":al_click,"overlap_excluded_clicks":int(sum(x[9] if key!='offset' else x[5] for x in counts)),"boundary_excluded_clicks":int(sum(x[10] if key!='offset' else x[6] for x in counts))}

result={"n_rows":len(records),"n_focal":sum(r['focal'] for r in records),"channels":{},"offsets":[]}
rng=np.random.default_rng(1)
for name,key in [('pooled','pooled'),('ch1','ch1'),('ch2','ch2')]:
    vals=[r[key][1] for r in records]; peaks=[r[key][0] for r in records]; c,n=score(vals); pc,pn=score(peaks); result['channels'][name]={"company_contrast_db":c,"marked_n":n,"permutation":permutation(vals,rng),"peak_contrast_db":pc,"peak_marked_n":pn,"peak_permutation":permutation(peaks,rng),"coverage":coverage(key,vals),"threshold_tail_sat":sat_summary(4,7,key),"rail_tail":sat_summary(5,7,key),"threshold_peak_sat":sat_summary(2,6,key),"rail_peak":sat_summary(3,6,key)}
for oi in range(81):
    vals=[r['offsets'][oi][1][1] for r in records]; peaks=[r['offsets'][oi][1][0] for r in records]; c,n=score(vals); pc,pn=score(peaks); coverage.oi=oi; result['offsets'].append({"offset_ms":round(-10+oi*.25,2),"contrast_db":c,"marked_n":n,"permutation":permutation(vals,rng),"peak_contrast_db":pc,"peak_marked_n":pn,"peak_permutation":permutation(peaks,rng) if pn>=5 else None,"coverage":coverage('offset',vals)})
diff=[abs(r['ch1'][1]-r['ch2'][1]) for r in records if r['focal'] and np.isfinite(r['ch1'][1]) and np.isfinite(r['ch2'][1])]
signed=[r['ch1'][1]-r['ch2'][1] for r in records if r['focal'] and np.isfinite(r['ch1'][1]) and np.isfinite(r['ch2'][1])]
result['paired']={"n":len(diff),"median_signed_ch1_minus_ch2_db":float(np.median(signed)) if signed else None,"ch1_greater":sum(x>0 for x in signed),"ch2_greater":sum(x<0 for x in signed),"ties":sum(x==0 for x in signed),"median_abs_db":float(np.median(diff)) if diff else None,"p90_abs_db":float(np.quantile(diff,.9)) if diff else None,"share_ge_1db":float(np.mean(np.array(diff)>=1)) if diff else None}
path=outdir/'stereo_level_sensitivity.json'; path.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
with (outdir/'stereo_level_sensitivity_private.tsv').open('w',newline='',encoding='utf-8') as f:
    w=csv.writer(f,delimiter='\t')
    extras=[]
    for tag in ('pooled','ch1','ch2'):
        extras += [f'{tag}_{s}' for s in ('candidate','overlap_excluded','boundary_excluded','eligible_peak','eligible_tail')]
    for i in range(81): extras += [f'offset{i}_{s}' for s in ('candidate','overlap_excluded','boundary_excluded','eligible_peak','eligible_tail')]
    w.writerow(['idx','focal','on','off','pooled_tail','ch1_tail','ch2_tail']+extras+[name+str(i) for i in range(81) for name in ('offset_','peak_')])
    for r in records:
        extras=[]
        for tag in ('pooled','ch1','ch2'):
            q=r[tag]; extras += [q[8],q[9],q[10],q[6],q[7]]
        for ms,q in r['offsets']: extras += [q[4],q[5],q[6],q[2],q[3]]
        w.writerow([r['idx'],int(r['focal']),format(r['on'],'.12g'),format(r['off'],'.12g'),r['pooled'][1],r['ch1'][1],r['ch2'][1]]+extras+[x for ms,q in r['offsets'] for x in (q[1],q[0])])
print(json.dumps({"n_rows":result['n_rows'],"n_focal":result['n_focal'],"channels":result['channels'],"paired":result['paired'],"offset_range":[min(x['contrast_db'] for x in result['offsets'] if x['contrast_db'] is not None),max(x['contrast_db'] for x in result['offsets'] if x['contrast_db'] is not None)]},indent=2))
