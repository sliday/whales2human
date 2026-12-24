from collections import defaultdict
import csv, hashlib, re, sys
from decimal import Decimal, ROUND_HALF_EVEN
from pathlib import Path

PIN='1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
MAP={}
for line in Path('experiments/s01-recording-dates.tsv').read_text().splitlines()[1:]:
    if line.strip():
        t,d=line.split('\t')[:2]; MAP[t]=d

def main(path):
    raw=Path(path).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==PIN
    rows=list(csv.DictReader(raw.decode('utf-8-sig').splitlines()))
    recs=defaultdict(list); digits=defaultdict(list)
    for i,r in enumerate(rows,2):
        rec=r['REC']; tag=re.match(r'(sw\d+[a-z])',rec).group(1)
        assert tag in MAP
        r['_i']=i; r['_tag']=tag; r['_date']=MAP[tag]; r['_t']=Decimal(r['TsTo'])
        recs[rec].append(r); digits[r['_date']].append(len(r['TsTo'].partition('.')[2]))
    calls=[]
    def n(r): return int(float(r['nClicks']))
    def gap(r,k): return Decimal(r.get('ICI%d'%k,'') or '0')
    def end(r): return r['_t']+Decimal(r['Duration'])
    def prev(items,t): return max((x for x in items if x['_t']<t),key=lambda x:x['_t'],default=None)
    for rec,rs in recs.items():
        rs.sort(key=lambda r:(r['_t'],r['_i']))
        by=defaultdict(list)
        for r in rs: by[r['Whale']].append(r)
        for a,b in zip(rs,rs[1:]):
            if a['Whale']==b['Whale'] or abs(a['_t']-b['_t'])>Decimal('1.5') or min(n(a),n(b))<2: continue
            t=min(a['_t'],b['_t']); pa,pb=prev(by[a['Whale']],t),prev(by[b['Whale']],t)
            if pa is None or pb is None or end(pa)>t or end(pb)>t or a['_t']-pa['_t']>16 or b['_t']-pb['_t']>16: continue
            def split(r):
                if n(r)!=5:return False
                g=[gap(r,k) for k in range(1,5)]
                return Decimal('.200')<=g[0]<=Decimal('.320') and Decimal('.200')<=g[1]<=Decimal('.320') and Decimal('.100')<=g[2]<=Decimal('.200') and Decimal('.100')<=g[3]<=Decimal('.200') and g[0]+g[1]>=Decimal('1.4')*(g[2]+g[3])
            calls.append({'a':a,'b':b,'joint':split(a) and split(b),'date':a['_date'],'rec':rec})
    # Keep canonical view of duplicate pair-equivalents by start order.
    calls.sort(key=lambda o:(o['a']['_tag'],o['a']['REC'],o['a']['_t']))
    def same(x,y):
        if n(x)!=n(y): return False
        return all(abs(gap(x,k)-gap(y,k))<Decimal('.003') for k in range(1,n(x)))
    kept=[]
    for o in calls:
        if o['date']>='2015-04-01':continue
        dupe=any(k['date']==o['date'] and k['a']['_tag']!=o['a']['_tag'] and same(k['a'],o['a']) and same(k['b'],o['b']) for k in kept)
        if not dupe: kept.append(o)
    def qtime(t,q,phase=Decimal(0)):
        return ((t+phase)/q).quantize(Decimal('1'),rounding=ROUND_HALF_EVEN)*q
    def val(phase_by,q=None):
        per=defaultdict(lambda:[0,0,0,0])
        ties=rev=0
        for o in kept:
            x,y=o['a']['_t'],o['b']['_t']
            if q is not None:
                ph=phase_by.get(o['rec'],Decimal(0)); x=qtime(x,q,ph); y=qtime(y,q,ph)
            d=o['date']; c=abs(x-y)<=Decimal('.250'); z=per[d]
            if c: z[0]+=o['joint']; z[1]+=1
            else: z[2]+=o['joint']; z[3]+=1
            if x==y:ties+=1
            if (o['a']['_t']-o['b']['_t'])*(x-y)<0:rev+=1
        diffs=[(x/j-y/k) for x,j,y,k in per.values() if j and k]
        return sum(diffs)/len(diffs),per,ties,rev
    base=val({})
    print('rows=3840 sha256=OK opportunities=%d dev_dedup=%d'% (len(calls),len(kept)))
    print('development TsTo decimal digits by date:')
    for d in sorted(digits):
        if d<'2015-04-01':
            from collections import Counter
            print(d,dict(sorted(Counter(digits[d]).items())))
    def show(label,res,q=None,phase_by=None):
        m,per,ties,rev=res; print(label,'equal_date_mean_pp',round(m*100,5),'ties',ties,'order_reversals',rev)
        for d in sorted(per):
            cj,cn,fj,fn=per[d]; print(' ',d,f'{cj}/{cn}',f'{fj}/{fn}')
        leave=[]
        for omitted in sorted(per):
            ds=[(x/j-y/k) for d,(x,j,y,k) in per.items() if d!=omitted and j and k]
            if ds: leave.append((omitted,round(sum(ds)/len(ds)*100,5)))
        print(' leave_one_date_out_pp',leave)
        tied=[]; reversed_=[]
        for o in kept:
            x,y=o['a']['_t'],o['b']['_t']
            if q is not None:
                ph=(phase_by or {}).get(o['rec'],Decimal(0)); xr=qtime(x,q,ph); yr=qtime(y,q,ph)
                if xr==yr and x!=y:tied.append((o['a']['REC'],o['a']['_i'],o['b']['_i']))
                if (x-y)*(xr-yr)<0:reversed_.append((o['a']['REC'],o['a']['_i'],o['b']['_i']))
        print(' newly_tied_locators',tied)
        print(' reversed_order_locators',reversed_)
    show('exact',base)
    for ms in ('.1','1','2','5','10','20','50'):
        q=Decimal(ms)/1000
        phases=defaultdict(Decimal)
        z=val(phases,q); show(ms+'ms-zero',z,q,phases)
        entering=leaving=0
        for o in kept:
            old=abs(o['a']['_t']-o['b']['_t'])<=Decimal('.250')
            new=abs(qtime(o['a']['_t'],q)-qtime(o['b']['_t'],q))<=Decimal('.250')
            entering += int(not old and new); leaving += int(old and not new)
        print(' zero_phase_threshold_crossings_far_to_close',entering,'close_to_far',leaving,
              'eligible_margin_bound_pairs',sum(int(abs(abs(o['a']['_t']-o['b']['_t'])-Decimal('.250'))<=q) for o in kept))
        ctr=[]
        for j in range(999):
            phases={r: q*Decimal(j)/Decimal(999) for r in recs}
            ctr.append(val(phases,q)[0])
        rank=sum(v<=z[0] for v in ctr)
        print(' phase_percentile_low',round(100*rank/999,3),'ctrl_range_pp',round(min(ctr)*100,5),round(max(ctr)*100,5))
if __name__=='__main__': main(sys.argv[1])
