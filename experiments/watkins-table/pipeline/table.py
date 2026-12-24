"""The table: one row per cut, totals, tapes. No note text, no catalogue columns beyond the cut number; places are our own coarse words."""
import csv,json,collections,pathlib; from load import rows,sperm,years; from notes import says
O=pathlib.Path(__file__).parents[1]/'out'; N={r['record_number']:r for r in rows() if sperm(r)}; T={r['id']:r for r in csv.DictReader(open(O/'tech.csv'))}; Y=years()
W={'52008':'Bermuda','61027':'Off the US east coast','62031':'Off the US east coast','66026':'Madeira','72007':'Off the US east coast','72009':'Off the US east coast','75005':'Nova Scotia','75006':'Nova Scotia','75007':'Nova Scotia','75008':'Nova Scotia','75009':'Nova Scotia','75010':'Nova Scotia','75011':'Nova Scotia','75012':'Nova Scotia','77028':'Nova Scotia','77035':'Nova Scotia','81024':'St Vincent and Bequia','81038':'St Vincent and Bequia','83019':'St Vincent and Bequia','83034':'St Vincent and Bequia','85002':'Mediterranean','85003':'Mediterranean','85004':'Mediterranean','85005':'Mediterranean','85009':'Mediterranean','85010':'Mediterranean','87009':'Canary Islands','88002':'Mediterranean','94201':'Mediterranean'}
U=list(csv.DictReader(open(O/'uniq_joined.csv'))); K=collections.defaultdict(list); P={}
for k in json.load(open(O/'codas.json')):
    if not k['same_as']: K[k['stretch']].append(k)
for u in U:
    for i in [u['id']]+u['cuts'].split(): P[i]=u
R=[]; short=lambda L:' '.join(L)
for i in sorted(N):
    u=P.get(i); c=sorted(K[u['id']],key=lambda k:k['at']) if u else []; firm=[k for k in c if k['conf']!='low']; n=says(N[i]['note'])
    how='no sound file' if i not in T else 'copy of its channels, not used' if not u else 'long: finder, then eye' if float(u['dur'])>=15 else 'under 3 clicks' if int(u['clicks'])<3 else 'short: all by eye'
    R.append(dict(cut=i,year=Y[i],place=W.get(i[:5],'Dominica'),seconds=T[i]['dur'] if i in T else '',judged=how,same_moment=u['id'] if u else '',clicks=u['clicks'] if u else '',codas_high=sum(k['conf']=='high' for k in c) if u else '',codas_medium=sum(k['conf']=='medium' for k in c) if u else '',codas_unsure=sum(k['conf']=='low' for k in c) if u else '',at_seconds=short(f"{k['at']:g}" for k in firm),clicks_per_coda=short(str(k['n']) for k in firm),rhythm=short(k['rhythm'] if k['how']=='finder' else '?' for k in firm),note_mentions_coda='yes' if n else 'no',agrees='' if not u else 'both' if n and firm else 'neither' if not n and not firm else 'note only' if n else 'sound only'))
F=list(R[0]); 
with open(O/'cuts.csv','w',newline='') as f: w=csv.DictWriter(f,F,lineterminator='\n'); w.writeheader(); w.writerows(R)
M=[r for r in R if r['same_moment']==r['cut']]
def total(key,name):
    q=collections.OrderedDict()
    for r in sorted(M,key=key): q.setdefault(key(r),[]).append(r)
    all_=collections.Counter(key(r) for r in R); L=[]
    for k,v in q.items():
        a=collections.Counter(r['agrees'] for r in v); L.append({name:k,'cuts':all_[k],'moments':len(v),'minutes':round(sum(float(P[r['cut']]['dur']) for r in v)/60,1),'moments_with_coda':sum(bool(r['at_seconds']) for r in v),'codas':sum(r['codas_high']+r['codas_medium'] for r in v),'of_these_high':sum(r['codas_high'] for r in v),'unsure':sum(r['codas_unsure'] for r in v),'note_mentions':a['both']+a['note only'],'both':a['both'],'sound_only':a['sound only']})
    with open(O/f'by_{name}.csv','w',newline='') as f: w=csv.DictWriter(f,list(L[0]),lineterminator='\n'); w.writeheader(); w.writerows(L)
    print(open(O/f'by_{name}.csv').read())
total(lambda r:r['year'][:3]+'0s','decade'); total(lambda r:r['place'],'place'); total(lambda r:r['cut'][:5],'tape')
print('all',len(R),len(M),collections.Counter(r['judged'] for r in M),collections.Counter(r['agrees'] for r in M)); fk=[k for v in K.values() for k in v if k['conf']!='low']
print('firm codas',len(fk),'high',sum(k['conf']=='high' for k in fk),'clicks',sorted(collections.Counter(k['n'] for k in fk).items()),'rhythm finder',collections.Counter(k['rhythm'] for k in fk if k['how']=='finder').most_common(9))
