import csv,sys
from bisect import bisect_left, bisect_right
from collections import defaultdict
from decimal import Decimal
p=sys.argv[1];canonical='--canonical' in sys.argv[2:]
datecodes={'sw106a':'2014-04-16','sw106b':'2014-04-16','sw114a':'2014-04-24','sw114b':'2014-04-24','sw119a':'2014-04-29','sw119b':'2014-04-29','sw061b':'2015-03-02','sw078a':'2015-03-19','sw078b':'2015-03-19','sw078c':'2015-03-19','sw085a':'2015-03-26','sw090a':'2015-03-31','sw090b':'2015-03-31'}
canon={'sw106a','sw114b','sw119b','sw061b','sw078a','sw085a','sw090a'}
records=defaultdict(list)
first_gaps = {}
with open(p,newline='',encoding='utf-8-sig') as f:
    for line,row in enumerate(csv.DictReader(f),2):
        rec=row['REC']; tag=next((k for k in datecodes if rec.startswith(k)),None); day=datecodes.get(tag)
        if day is None or (canonical and tag not in canon): continue
        try: t=Decimal(row['TsTo']); end=t+Decimal(row['Duration']); n=int(row['nClicks']); role=int(row['Whale'])
        except: continue
        records[rec].append((t,line,role,n,end,day))
        if not canonical and tag in {"sw090a", "sw090b", "sw119a", "sw119b"}:
            first_gaps[line] = tuple(Decimal(row[f"ICI{i}"]) for i in range(1, n))
for rows in records.values(): rows.sort(key=lambda z:(z[0],z[1]))
for adjacency in (False,True):
    dates=defaultdict(list)
    total_pool = neighbor_pool = 0
    first_starts = defaultdict(list)
    for rec,rows in records.items():
        cnt=defaultdict(int)
        for z in rows:cnt[z[0]]+=1
        times = [z[0] for z in rows]
        for a,b in zip(rows,rows[1:]):
            ta,_,wa,na,_,day=a; tb,_,wb,nb,_,_=b
            lag=abs(ta-tb)
            if wa==wb or na<2 or nb<2 or lag>Decimal('1.5'):continue
            if cnt[ta]>1 or cnt[tb]>1:continue
            t0=min(ta,tb)
            ah=[z for z in rows if z[2]==wa and z[3]>=2 and t0-16<=z[0]<t0 and z[4]<=t0]
            bh=[z for z in rows if z[2]==wb and z[3]>=2 and t0-16<=z[0]<t0 and z[4]<=t0]
            if len(ah)<2 or len(bh)<2:continue
            pool=[]
            for x in ah:
                for y in bh:
                    if abs(x[0]-y[0]) > Decimal("1.5"):
                        continue
                    left, right = sorted((x[0], y[0]))
                    neighbors = bisect_right(times, left) >= bisect_left(times, right)
                    if not adjacency or neighbors:
                        pool.append(right-left <= Decimal(".25"))
                        neighbor_pool += neighbors
            if pool:
                dates[day].append((lag<=Decimal('.25'),pool))
                total_pool += len(pool)
                if a[1] in first_gaps:
                    first_starts[rec[:6]].append(first_gaps[a[1]])
    ov=[];pv=[]
    for d in sorted(dates):
        xs=dates[d];ov.append(sum(x[0] for x in xs)/len(xs));pv.append(sum(sum(x[1])/len(x[1]) for x in xs)/len(xs))
    print('adjacency' if adjacency else 'primary', 'dates',len(dates),'pairs',sum(map(len,dates.values())),'obs',sum(ov)/len(ov),'pseudo',sum(pv)/len(pv),'diff',sum(ov)/len(ov)-sum(pv)/len(pv))
    if not adjacency:
        print("primary pool entries with no strictly intervening start", neighbor_pool, "/", total_pool)
        if not canonical:
            for stamp in ("sw090", "sw119"):
                view_a = first_starts[stamp + "a"]
                view_b = first_starts[stamp + "b"]
                matches = sum(
                    any(
                        len(a) == len(b) and all(abs(x-y) <= Decimal(".002") for x, y in zip(a, b))
                        for b in view_b
                    )
                    for a in view_a
                )
                print(stamp, "matching first codas", matches, "/", len(view_a),
                      "against", len(view_b), "view-b candidates")
