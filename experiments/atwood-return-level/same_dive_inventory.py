"""Whole-dive, not whole-population, census of a consensus five and whether another ongoing five was actually marked."""
import csv,hashlib,json,sys
from pathlib import Path
from decimal import Decimal as D
from collections import Counter,defaultdict
import numpy as np
from scipy.io import loadmat
PINS={'S01/sperm-whale-dialogues.csv':'1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2','S19A/retag.csv':'17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856','S58B/codamd.csv':'e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899','S58B/codasp.csv':'770af6f8057d6b88ccbf18b815015955795cbd7b20ae65733153d28cf117cb5b','S06/sw15_061bprh10.mat':'3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861'}
def rows(p):
    with p.open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def clock(r):
    t=[D(r['TsTo'])]
    for j in range(1,int(r['nClicks'])):
        x=D(r['ICI'+str(j)])
        if not x.is_finite() or x<=0:return tuple(t[:1])
        t.append(t[-1]+x)
    return tuple(t)
def run(root,quantum=None):
    # Change only join precision, not the original-time movement/overlap measurements.
    def stamp_key(t):return tuple(q.quantize(quantum) for q in t) if quantum else t
    for n,h in PINS.items():
        with (root/n).open('rb') as f: assert hashlib.file_digest(f,'sha256').hexdigest()==h
    names=list(PINS);orig=[r for r in rows(root/names[0]) if r['REC'].startswith('sw061b')]; ret=[r for r in rows(root/names[1])if r['Tag']=='sw061b']
    md,sp=[{r['codanum']:r for r in rows(root/n)} for n in names[2:4]]
    z=loadmat(root/names[4],squeeze_me=True,variable_names=['fs','p']);assert z['fs']==10;z=z['p'];assert np.isfinite(z).all()
    cod={r['codaNUM2018']:r for r in ret};ref=sorted(round(float(cod[i]['TsTo'])*10)for i in ('5453','5646'))
    left=(np.flatnonzero(z[:ref[0]+1]<=10)[-1]+1)/10;right=(ref[1]+np.flatnonzero(z[ref[1]:]<=10)[0])/10
    numer=defaultdict(list);raw=defaultdict(list);intervals=defaultdict(list);counts=Counter();details=[]
    for k,r in enumerate(orig):
        c=clock(r);raw[r['Whale'],stamp_key(c)].append(k);intervals[r['REC']].append((k,c[0],c[-1]))
    for r in ret:
        c=clock(r); hits=raw.get((r['Whale'],stamp_key(c)),[]);idx=r['codaNUM2018']
        if len(hits)!=1:continue
        # Scope reannotation drop-by-event does not invent a second measurement.
        numer[hits[0]].append(r)
    for i,r in enumerate(orig):
        a=clock(r);w=float(a[0])
        if r['Whale']!='1' or not left<=w<right:continue
        counts['original_wearer_marks']+=1
        rr=numer[i]
        if len(rr)!=1:counts['no_unique_retag']+=1;continue
        q,=rr;key=q['codaNUM2018']
        if not(q['Name']=='ATWOOD' and q['Focal']=='1.0' and q['nClicks']=='5' and q['guy_coda_type']==q['decision_tree_coda_type']=='1+1+3'):continue
        counts['broad_fives']+=1
        if key not in md or key not in sp:counts['no_cross_spectra']+=1;continue
        x,y=md[key],sp[key];assert x['whale']==y['whale']=='ATWOOD' and x['focal']==y['focal']=='True' and abs(D(q['Duration'])-D(x['Duration']))<D('.001')
        counts['labels:'+x['handv']+'/'+y['autovpkcodastr']]+=1
        if x['handv']!='a' or y['autovpkcodastr']!='aaaaa':continue
        assert y['autovbycoda']=='a'
        delta=[z[round((w+off+hi)*10)]-z[round((w+off+lo)*10)] for lo,hi in [(-16,-10),(-10,-4),(4,10),(10,16)] for off in [-2,-1,0,1,2]]
        phase='descending' if min(delta)>=1.2 else ('ascending' if max(delta)<=-1.2 else 'ambiguous')
        counts[phase]+=1;window=intervals[r['REC']];candidates=[]
        for j,b,e in window:
            if orig[j]['Whale']=='1' or not b+D('.020')<=a[0]<=e-D('.020'):continue
            if len(numer[j])!=1:continue
            t,=numer[j]
            if not(t['nClicks']=='5' and t['Focal']=='0.0' and t['guy_coda_type']==t['decision_tree_coda_type']=='1+1+3'):continue
            if any(k not in (i,j) and f<=max(e,a[-1]) and b<=g for k,f,g in window):continue
            candidates.append(t['codaNUM2018'])
        if candidates:counts['inside_other:'+phase]+=1
        details.append(dict(own=key,inside_other=candidates,phase=phase,depth=round(float(z[round(w*10)]),2),above_guard=[round(float(min(delta)),2),round(float(max(delta)),2)],prior_1155=key in ['5458','5459','5651','5652']))
    return {'dive':[left,right],'count':dict(counts),'details':details}
if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data',type=Path)
    parser.add_argument('--precision-check',action='store_true',help='also check the source joins at 1 ns, 0.1 us, 1 us and 10 us')
    parser.add_argument('--details',action='store_true',help='show IDs of all selected observations (derived only)')
    a=parser.parse_args()
    for scale in ([None,D('1e-9'),D('1e-7'),D('1e-6'),D('1e-5')] if a.precision_check else [None]):
        x=run(a.data,scale)
        print('field time: exact Decimal' if scale is None else 'join timing rounded to '+str(scale)+' s',
              '| one dive:',x['dive'],'|',json.dumps(x['count'],sort_keys=True))
        print('marked overlaps:',[(v['own'],v['inside_other'],v['phase']) for v in x['details'] if v['inside_other']])
        if a.details:print(json.dumps(x['details'],indent=1))
