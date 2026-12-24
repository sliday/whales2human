"""Retain observed bout and wearer motion; displace all nonwearer clocks together, not independent random trials."""
import json,sys
from pathlib import Path
from collections import defaultdict,Counter
from decimal import Decimal as D
from same_dive_inventory import rows,clock,run
def score(root,isolated=True):
    out=run(root,D('1e-9'));l,h=map(D,map(str,out['dive']));by={r['own']:r for r in out['details']}
    keys=lambda p:tuple(a.quantize(D('1e-9')) for a in clock(p))
    ann=defaultdict(list)
    for r in rows(root/'S19A/retag.csv'):
        if r['Tag']=='sw061b':ann[r['Whale'],keys(r)].append(r)
    source=[r for r in rows(root/'S01/sperm-whale-dialogues.csv') if r['REC']=='sw061b003' and l<=D(r['TsTo'])<h]
    freq=Counter((r['Whale'],keys(r))for r in source);items=[]
    for j,r in enumerate(source):
        a=clock(r);k=(r['Whale'],keys(r));rr=ann[k];mark=None
        if len(rr)==freq[k]==1:mark=rr[0]
        idx=mark['codaNUM2018'] if mark else None
        role=r['Whale'];target=(role!='1' and mark is not None and mark['Focal']=='0.0' and mark['nClicks']=='5' and mark['guy_coda_type']==mark['decision_tree_coda_type']=='1+1+3')
        items.append((j,a[0],a[-1],role,idx,target))
    result={}
    for cutoff in (12,8,20):
        bs=[]
        for m in sorted(items,key=lambda m:(m[1],m[0])):
            if not bs or m[1]-bs[-1][1]>cutoff: bs.append([m[1],m[2],[m]])
            else:bs[-1][1]=max(m[2],bs[-1][1]);bs[-1][2].append(m)
        grouped=[]
        for lo,hi,marks in bs:
            take=[m for m in marks if m[4] in by and m[1]-10>=lo and m[2]+10<=hi]
            if take:grouped.append((take,marks))
        def positives(shift):
            count=Counter();good=[]
            for targets,marks in grouped:
                sl=[(j,s+(shift if r!='1'else 0),e+(shift if r!='1'else 0),r,k,f) for j,s,e,r,k,f in marks]
                for self,t,q,_,sid,_ in targets:
                    success=[]
                    for j,b,e,_,v,isother in sl:
                        if not isother or not b+D('.020')<=t<=e-D('.020'):continue
                        if not isolated or not any(k not in (j,self) and s<=max(e,q) and end>=b for k,s,end,_,_,_ in sl): success.append(v)
                    if success:
                        if isolated:assert len(success)==1
                        good.append(sid);count[by[sid]['phase']]+=1
            return dict(sorted(count.items())),good
        shifts=[0,*range(-8,-1),*range(2,9)];ret={s:positives(s)for s in shifts}
        cohort=[m[4]for take,marks in grouped for m in take];obs=[i for i in cohort if by[i]['inside_other']]
        if isolated:assert sorted(obs)==sorted(ret[0][1])
        result[cutoff]=dict(all_bouts=len(bs),retained_bouts=len(grouped),all_calls=len(items),retained=len(cohort),classes=dict(Counter(by[i]['phase'] for i in cohort)),outcomes=ret)
    return result
if __name__=='__main__':
    import argparse
    q=argparse.ArgumentParser(description=__doc__);q.add_argument('data',type=Path)
    q.add_argument('--allow-other-overlaps',action='store_true',help='do not require an isolated pair')
    args=q.parse_args()
    for bound,data in score(args.data,not args.allow_other_overlaps).items():
        counts={s:sum(c.values())for s,(c,ids) in data['outcomes'].items()}
        print('bout gap',bound,'retained calls',data['retained'],'in',data['retained_bouts'],
              'bouts; fixed cohort by motion',data['classes'])
        print('offset seconds: strict overlaps' if not args.allow_other_overlaps else 'offset seconds: any overlap',counts)
