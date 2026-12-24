"""Opened last: does the catalogue note mention codas? One vote per moment; channels and copies follow uniq.csv. Writes out/notes_flag.json (yes/no only)."""
import json,csv,re,pathlib,collections; from load import rows,sperm
O=pathlib.Path(__file__).parents[1]/'out'; N={r['record_number']:r for r in rows() if sperm(r)}
NEG=re.compile(r"\b(no|not|without|non|never)\b[^.;]{0,25}\bcodas?\b",re.I)
def says(t): t=t or ''; return bool(re.search(r'\bcodas?\b',NEG.sub('',t),re.I))
if __name__=='__main__':
    F={k:says(r.get('note')) for k,r in N.items()}; json.dump(F,open(O/'notes_flag.json','w'))
    print('rows',len(F),'say coda',sum(F.values()),'negated',[ (k,m[0]) for k,r in N.items() for m in [NEG.search(r.get('note') or '')] if m][:20])
    U=list(csv.DictReader(open(O/'uniq_joined.csv'))); K=json.load(open(O/'codas.json')); C=collections.defaultdict(list)
    for k in K:
        if not k['same_as']: C[k['stretch']].append(k)
    t=collections.defaultdict(collections.Counter)
    for u in U:
        note=any(F.get(i,False) for i in [u['id']]+u['cuts'].split()); c=C.get(u['id'],[]); b='high' if any(k['conf']=='high' for k in c) else 'medium' if any(k['conf']=='medium' for k in c) else 'low' if c else 'none'
        g='long' if float(u['dur'])>=15 else 'under 3 clicks' if int(u['clicks'])<3 else 'short'; t[g][('note coda' if note else 'silent',b)]+=1
    for g in t: print(g,dict(t[g]))
    d=collections.defaultdict(collections.Counter)
    for u in U:
        note=any(F.get(i,False) for i in [u['id']]+u['cuts'].split()); c=C.get(u['id'],[]); d[u['id'][:5]][('N' if note else '-')+('C' if any(k['conf']!='low' for k in c) else '-')]+=1
    print({k:dict(v) for k,v in d.items() if any('N' in a or 'C' in a for a in v)})
