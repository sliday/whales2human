"""Re-read two catalogues, original stereo audio and the same tag's pressure. No derived event table required."""
from __future__ import annotations
import argparse, bisect, csv, json, math
from pathlib import Path
import numpy as np
from scipy import ndimage, signal
from scipy.io import loadmat, wavfile
from inputs import BASE, CLIPS, S01, S06, S19, digest, inventory, mapping, retrieve

FS=120000
REF=(1392,1393,1394,1395)
EARLIER=tuple(range(1408,1415))

def gaps(r):
    return np.array([float(r[f'ICI{i}']) for i in range(1,int(r['nClicks']))])

def sound(path):
    fs,x=wavfile.read(path)
    if fs!=FS or x.dtype!=np.int16 or x.ndim!=2 or x.shape[1]!=2:
        raise ValueError('Expected two signed 16-bit, 120 kHz channels')
    return x

def envelope(x,upper=23500):
    sos=signal.butter(4,[2300,upper],fs=FS,btype='bandpass',output='sos')
    return np.abs(signal.hilbert(signal.sosfiltfilt(sos,x.astype(float)/32768.,axis=0),axis=0))

def bands_fit(bands,elapsed):
    for ev in bands:
        physical=[]
        for q in elapsed:
            j=round((.5+q)*FS);two_ms=240
            lo,hi=j-two_ms,j+two_ms+1
            if lo<0 or hi>=len(ev):return False
            k=lo+np.argmax(ev[lo:hi],axis=0);physical.append(k/FS)
            refs=np.concatenate([ev[j+round(a*FS):j+round(b*FS)] for a,b in
                                 [(-.024,-.020),(-.014,-.010),(.010,.014),(.020,.024)]])
            level=ev[k,[0,1]]
            if np.any(20*np.log10((level+1e-12)/(np.quantile(refs,.95,axis=0)+1e-12))<6):
                return False
        if np.max(abs(np.diff(physical,axis=0)-np.diff(elapsed)[:,None]))>.002:return False
    return True

def index_rows(table):
    db=[]
    with table.open(encoding='utf-8-sig',newline='') as fd:
        for row in csv.DictReader(fd):
            try:
                g=gaps(row);d=float(row['Duration'])
            except (ValueError,KeyError):continue
            if len(g)<2 or not all(np.isfinite(g)) or np.any(g<=0):continue
            db.append((d,row,np.r_[0,np.cumsum(g)]))
    db.sort(key=lambda s:s[0]);return db,[s[0] for s in db]

def join(db,raw,bands):
    rows,durations=db;dur=len(raw)/FS-1.
    lo=bisect.bisect_left(durations,dur-.005);hi=bisect.bisect_right(durations,dur+.005)
    return [r for _,r,g in rows[lo:hi] if bands_fit(bands,g)]

def level(raw):
    env=envelope(raw)
    # Replicate the original input's 13-sample channel-coincidence tolerance.
    sl=ndimage.maximum_filter1d(env,13,axis=0,mode='nearest')
    return env,sl

def coverage(meta,frames,start,stop):
    ranges=[]
    for c,r in meta.items():
        if c not in frames:continue
        t=float(r['TsTo']);l=max(start,t-.5);h=min(stop,t-.5+frames[c]/FS)
        if l<h:ranges.append((l,h))
    ranges.sort();merged=[]
    for l,h in ranges:
        if not merged or l>merged[-1][1]:merged.append([l,h])
        else:merged[-1][1]=max(merged[-1][1],h)
    missing=[b[0]-a[1] for a,b in zip(merged,merged[1:])]
    return dict(span=stop-start,available=sum(h-l for l,h in merged),longest_missing=max(missing),
                separate_missing=len(missing))

def stereo_lag(raw,anchors):
    # Recheck inequality of paths only, not who emitted the clicks or who received them.
    filtered=signal.sosfiltfilt(signal.butter(4,[2000,24000],btype='bandpass',fs=FS,output='sos'),
                                raw.astype(float)/32768.,axis=0)
    lags=[]
    for t in anchors:
        j=round(t*FS);q=j-240+np.argmax(abs(filtered[j-240:j+241]).sum(axis=1))
        z=filtered[q-60:q+60]*np.hanning(120)[:,None];a,b=z[:,0],z[:,1]
        k=np.arange(-26,27);cov=np.correlate(b,a,'full')[len(a)-1+k]
        f=np.arange(-5,5+1/32,1/32);r=np.sinc(f[:,None]-k)@cov/(np.linalg.norm(a)*np.linalg.norm(b))
        im=int(np.argmax(r))
        if im in (0,len(f)-1) or r[im]<.7:continue
        if np.max(abs(raw[q-60:q+61].astype(float)))/32768.>=.9999:continue
        lags.append(float(1e6*f[im]/FS))
    if len(lags)<3:raise ValueError('Path comparison lacks three usable clicks')
    return lags

def audit(root,all_starts=False):
    retrieve(root,inventory(root,all_starts))
    cat=mapping(root/S19);dbs=[index_rows(root/f) for f in (S19,S01)]
    ids=set(CLIPS)
    if all_starts:ids.update(c for c,r in cat.items() if r['Focal']=='1.0')
    refs={}; frames={};raw_cue={};matched={}
    for c in sorted(ids):
        r=cat[c];w=sound(root/f'S07/{c}.wav');frames[c]=len(w)
        if c in CLIPS:
            bands=[envelope(w),envelope(w,44000)]
            verified=[]
            for db in dbs:
                hits=join(db,w,bands)
                # A pure-order mapping is not an independent source attribution.
                # Compare only after scoring all candidates.
                reliable=[u for u in hits if u['REC']==r['REC'] and u['Whale']==r['Whale']
                          and abs(float(u['TsTo'])-float(r['TsTo']))<=.001]
                verified.append((len(hits),len(reliable)))
            matched[c]=verified
            if c in EARLIER+(1415,1396) and verified!=[(1,1),(1,1)]:
                raise ValueError(f'Archive identification ambiguous for cue {c}: {verified}')
            raw_cue[c]=w
        if r['Focal']=='1.0':
            ev=bands[0] if c in CLIPS else envelope(w)
            refs[c]=ev[59760:60241].max(axis=0)
    groups={'four_previous':REF}
    if all_starts:
        groups.update(all_108=list(refs),same_50=[c for c in refs if
                          cat[c]['guy_coda_type']==cat[c]['decision_tree_coda_type']=='1+1+3'])
    results=[]
    moving=loadmat(root/S06,variable_names=['p','fs'],squeeze_me=True)
    assert moving['fs']==10;depth=moving['p']
    for c in EARLIER+(1415,):
        r=cat[c];assert r['Focal']=='0.0' and r['Whale']=='2' and r['IDN']=='0'
        raw=raw_cue[c];g=gaps(r);ts=.5+np.r_[0.,np.cumsum(g)]
        ev,sl=level(raw);position=[]
        for t in ts:
            j=round(t*FS);position.append((j-240+np.argmax(ev[j-240:j+241],axis=0))/FS)
        position=np.array(position);dt=np.arange(len(raw))/FS
        t0=float(np.mean(position[0]));t1=float(np.mean(position[-1]))
        # Include both complete boundary pulses, not just nominal times.
        edges={'whole_cue_plus_2ms':(t0-.002,t1+.002),'core':(t0,t1),
               'interior_away_8ms':(t0,t1),'nearly_whole_file':(.02,len(raw)/FS-.02)}
        summary={}
        for group,members in groups.items():
            floor=np.vstack([refs[k] for k in members]).min(axis=0)
            target=(sl/floor).min(axis=1);summary[group]={}
            for name,(a,b) in edges.items():
                mask=(dt>=a)&(dt<=b)
                if name=='interior_away_8ms':
                    for v in position:mask&=(abs(dt[:,None]-v[None,:])>.008).all(axis=1)
                summary[group][name]=float(target[mask].max())
        t=float(r['TsTo']);di=round(10*t)
        results.append(dict(clip=c,form=r['guy_coda_type'],source=2,signal_span_s=float(sum(g)),
                          first_two_contrast_ms=1000*float(g[1]-g[0]),depth_m=float(depth[di]),
                          prior_depth_change_10s=float(depth[di]-depth[di-100]),levels=summary))
    a,b=raw_cue[1415],raw_cue[1396];delta=float(cat[1396]['TsTo'])-float(cat[1415]['TsTo'])
    # Offset selected by matched samples near printed time; reject reversed copy/no true contiguous match.
    beta=round(delta*FS)
    exact=[]
    for d in range(beta-180,beta+181):
        count=min(len(a)-d,len(b))
        if count>=3600 and np.array_equal(a[d:d+count],b[:count]):exact.append((d,count))
    if len(exact)!=1:raise ValueError(f'Not one unambiguous sample-perfect overlap: {exact}')
    shift,same_samples=exact[0]
    def markers(c,x):
        ts=.5+np.r_[0,np.cumsum(gaps(cat[c]))];ev=envelope(x);ks=[]
        for t in ts:
            j=round(t*FS);ks.append(j-240+np.argmax(ev[j-240:j+241],axis=0))
        return np.asarray(ks)
    aa,bb=markers(1415,a),markers(1396,b)+shift
    src=stereo_lag(a,.5+np.r_[0,np.cumsum(gaps(cat[1415]))]);wear=stereo_lag(b,.5+np.r_[0,np.cumsum(gaps(cat[1396]))])
    lags=dict(path_medians_us=[float(np.median(v)) for v in (src,wear)],count=[len(src),len(wear)])
    # Descriptive comparison of the returning wearer's native intervals, NOT a copying test.
    g_return=np.diff(bb,axis=0)*1000./FS
    prior_ref={k:np.diff(markers(k,raw_cue[k]),axis=0)*1000./FS for k in REF}
    prior_peer={k:np.diff(markers(k,raw_cue[k]),axis=0)*1000./FS for k in EARLIER
                if cat[k]['guy_coda_type']==cat[k]['decision_tree_coda_type']=='1+1+3'}
    def errors(history):
        stack=np.stack(list(history.values()))
        return dict(last=np.mean(abs(g_return-stack[-1]),axis=0).tolist(),
                    nearest=np.mean(abs(g_return-stack),axis=1).min(axis=0).tolist(),
                    median_template=np.mean(abs(g_return-np.median(stack,axis=0)),axis=0).tolist())
    context=dict(previous_wearer=errors(prior_ref),previous_complete_other=errors(prior_peer),
                 overlapping_other=np.mean(abs(g_return-np.diff(aa,axis=0)*1000./FS),axis=0).tolist())
    cover=coverage(cat,frames,float(cat[1395]['TsTo']),float(cat[1396]['TsTo']))
    return dict(independent_dates=1,source_matches=matched,cues=results,
                gap_audio=cover,return_timing_mean_absolute_gap_error_ms=context,last_pair=dict(shared_samples_per_channel=int(same_samples),
                   after_first_ms=((bb[0]-aa[0])*1000/FS).tolist(),after_fourth_ms=((bb[0]-aa[3])*1000/FS).tolist(),
                   before_fifth_ms=((aa[4]-bb[0])*1000/FS).tolist(),**lags),
                number_of_references={k:len(v) for k,v in groups.items()})

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('data',type=Path)
    ap.add_argument('--all-starts',action='store_true');ap.add_argument('--out',type=Path)
    args=ap.parse_args();res=audit(args.data,args.all_starts)
    text=json.dumps(res,allow_nan=False,indent=2)
    if args.out:args.out.write_text(text+'\n')
    else:print(text)
