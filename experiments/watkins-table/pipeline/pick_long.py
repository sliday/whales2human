"""Groups of 4 or more clicks with likeness >= 0.7 in long cuts, one per moment (channels of a cut share the clock), as windows for the sheets."""
import json,csv
R={r['id']:r for r in json.load(open('long.json'))}; U=[r for r in csv.DictReader(open('uniq.csv')) if r['id'] in R]; T={r['id']:r for r in csv.DictReader(open('tech.csv'))}; O=[]
seen={}
for u in sorted(U,key=lambda u:-float(u['dur'])):
    r=R[u['id']]; key=(u['id'][:5],T[u['id']]['cue'])
    C=[c for c in r['C'] if c[0]>=.7 and len(c[1])>=4]
    for s,t,l in C:
        k=seen.setdefault(key,[])
        if key[1] and any(t[0]<b and t[-1]>a for a,b in k): continue
        k.append((t[0],t[-1])); d=min(r['dur'],max(3.2,t[-1]-t[0]+2.4)); a=max(0,min((t[0]+t[-1])/2-d/2,r['dur']-d))
        O.append(dict(id=u['id'],a=round(a,3),d=round(d,3),t=[round(x-a,3) for x in t],s=s))
json.dump(O,open('long_pick.json','w')); print('windows',len(O),'s',round(sum(o['d'] for o in O)),'cuts',len({o['id'] for o in O}))
