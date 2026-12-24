"""Other-day comparison: two separately timed sets of annotations plus two measured pressure traces.

SALLY/TBB overlap was already reported in #789. Do not treat catalogue roles as sound localization.
No original tables, field audio, coordinates or tag streams are written or distributed by this script.
"""
import argparse
import csv
import json
from decimal import Decimal as D
from pathlib import Path
import numpy as np
from scipy.ndimage import median_filter
from inputs import BASE, S01, S19, retrieve
from movement import FS, pressure

FILES = {k: BASE[k] for k in (S01, S19)}
PATH = 'https://elsevier.digitalcommonsdata.com/public-files/datasets/msvscjgtfp/files/'
for key, uid, pin in (
    ('a', 'db0de7b4-56c8-41eb-826a-b4d0aa7cbc72', '1b7cfcc18195c63bcd6e800f76269859ed84606be88e7f3a7a2a66c3b5648f48'),
    ('b', 'aee25f53-1201-420d-abaf-8125b012f5c8', '782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e')):
    FILES['S06/sw14_119'+key+'prh10.mat'] = (pin,PATH+uid+'/file_downloaded')

CASES = [('SALLY','a','6052',(3415,3416),(3509,3510)),('TBB','b','5759',(3510,3511),(3604,3605))]

def records(path):
    with path.open(newline='') as stream:
        return list(csv.DictReader(stream))

def gaps(v):
    return [D(v[f'ICI{i}']) for i in range(1,int(v['nClicks']))]

def cumulative(v):
    tt=[D(v['TsTo'])]
    for gap in gaps(v):
        assert gap>0
        tt.append(tt[-1]+gap)
    return tt

def rd(x):return round(float(x),4)

def deltas(z,t,pairs):
    at=lambda dt: float(z[round((t+dt)*FS)])
    return {f'{a}:{b}':rd(at(b)-at(a)) for a,b in pairs}

def trajectory(z,t):
    sample=lambda dt: float(z[round((t+dt)*FS)])
    out={'depth_m':{str(i):rd(sample(i)) for i in (-60,-30,-10,-5,0,5,10,30,60)},'pre_post':{},'already_deepening_range_m':{},'thresholds_s':{}}
    pairs=[(-60,-5),(-20,-5),(-10,-2),(2,10),(5,20),(5,60)]
    for w in (1,11,51):
        v=z if w==1 else median_filter(z,size=w,mode='nearest')
        estimates=[deltas(v,t+e,pairs) for e in (-2,-1,0,1,2)]
        out['pre_post'][str(w)]={key:[min(d[key] for d in estimates),max(d[key] for d in estimates)] for key in estimates[0]}
        ii=round(t*FS);where=ii+np.arange(-30*FS,2*FS+1);mv=float(np.min(v[where]));mi=where[np.flatnonzero(v[where]==mv)[-1]]
        out.setdefault('last_min_t_in_minus30_to_plus2',{})[str(w)]=[rd(mi/FS-t),rd(mv),rd(where[v[where]<=mv+.25][-1]/FS-t)]
        # Cut at ±120 s; ignore an interval with its start censored by the left boundary.
        idx=ii+np.arange(-120*FS,120*FS+1)
        for level in (4,5,6,7,8,10,15,20,30):
            mask=v[idx]>=level
            e=np.diff(np.r_[False,mask,False].astype(int));a,b=np.flatnonzero(e==1),np.flatnonzero(e==-1)
            for hold in (5,10,30):
                eligible=[(idx[x]/FS-t,(y-x)/FS) for x,y in zip(a,b) if x>0 and y-x>=hold*FS]
                # Closest sustained crossing *within this window*, not a called dive start.
                near=min(eligible,key=lambda q:abs(q[0])) if eligible else None
                out['thresholds_s'][f'{w}:{level}:{hold}']=None if near is None else rd(near[0])
    lo=min(d['-10:-2'][0] for d in out['pre_post'].values());hi=max(d['-10:-2'][1] for d in out['pre_post'].values());out['already_deepening_range_m']=[lo,hi];out['predefined_1m_criterion']=lo>1
    return out

def run(data,fetch=False):
    retrieve(data,FILES,fetch)
    orig,ret=records(data/S01),records(data/S19)
    result={};times={}
    for wearer,tag,ident,ii,jj in CASES:
        x0,x1=[orig[k-2] for k in ii];y0,y1=[ret[k-2] for k in jj];ts=[cumulative(x) for x in (x0,x1)]
        assert x0['REC']==x1['REC'] and x0['REC'].startswith('sw119'+tag)
        assert [len(s) for s in ts]==[5,3]
        assert [v['Whale'] for v in (x0,x1)]==(['2','1'] if tag=='a' else ['1','2'])
        for x,y,lab in zip((x0,x1),(y0,y1),('1+1+3','3R')):
            assert y['TsTo']==x['TsTo'] and x['REC']==y['REC'] and cumulative(x)==cumulative(y) and y['Whale']==x['Whale']
            assert y['Date']=='29-04-2014' and y['Name']==wearer and y['guy_coda_type']==lab
            # Three physical clicks on both: the tree's 3D on tag B disagrees with its 3R on A.
            tree='3D' if (tag,lab)==('b','3R') else lab
            assert y['decision_tree_coda_type']==tree
            assert (y['Focal'],y['IDN'])==(('1.0',ident) if x['Whale']=='1' else ('0.0','0'))
        n=sum(t<ts[1][0] for t in ts[0]); assert ts[0][1]<ts[1][0]<ts[1][-1]<ts[0][2] and n==2
        competing=[]
        for k,v in enumerate(orig,2):
            if v['REC']==x0['REC'] and k not in ii:
                q=cumulative(v)
                if q[0]<=ts[0][-1] and q[-1]>=ts[0][0]:competing.append(k)
        assert not competing
        result[wearer]={'after_first_ms':rd((ts[1][0]-ts[0][0])*1000),'before_fifth_ms':rd((ts[0][-1]-ts[1][0])*1000),'before_third_after_last_join_mark_ms':rd((ts[0][2]-ts[1][-1])*1000),'number_incoming_before_join':n,'pressure':trajectory(pressure(data/f'S06/sw14_119{tag}prh10.mat'),float(ts[0][0]))}
        times[tag]=ts
    # Remove the common clock offset with each track, not by transplanting a single tag onto both.
    offset=[[a-b for a,b in zip(aa,bb)] for aa,bb in zip(times['a'],times['b'])]
    path=[1000*(a-b) for a in offset[0] for b in offset[1]]
    result['opposite_role_difference_ms_min_max']=[rd(min(path)),rd(max(path))]
    return result

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('data',type=Path);ap.add_argument('--fetch',action='store_true');ap.add_argument('--detail',action='store_true');args=ap.parse_args();v=run(args.data,args.fetch)
    if not args.detail:
        for who in ('SALLY','TBB'):
            p=v[who]['pressure'];v[who]['pressure']={k:p[k] for k in ('depth_m','already_deepening_range_m','predefined_1m_criterion')}
    print(json.dumps(v,indent=2,allow_nan=False))
