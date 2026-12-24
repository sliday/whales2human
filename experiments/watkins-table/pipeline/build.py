"""Codas per cut from the blind labels. Writes out/codas.json (one row per coda) and out/cuts.json."""
import json,csv,pathlib,numpy as np,collections; from rhythm import rhythm
O=pathlib.Path(__file__).parents[1]/'out'; T={r['id']:r for r in csv.DictReader(open(O/'tech.csv'))}; U={r['id']:r for r in csv.DictReader(open(O/'uniq.csv'))}
from labels import read
def gate(l): return bool(l['t'] and len(l['t'])==l['n'] and l['iso']>=1.5 and np.std(l['lv'])<=2.5 and abs((l['t'][0]+l['t'][-1])/2-l['c'])<=.06)
C=[]; pl=[0,0,0]
for m in('short','long'):
    S=read(O/f'eye_{m}_2.txt'); H=read(O/f'eye_{m}_2_haiku.txt')   # the Haiku reading is kept for the record and decides nothing
    for r in json.load(open(O/f'measured_{m}.json')):
        for l in r['labels']:
            g=l['t'] if gate(l) else None
            if r['kind']=='plant':
                if r['t'][0]-.1<=l['c']<=r['t'][-1]+.1:
                    pl[0]+=1; pl[1]+=bool(g); pl[2]+=bool(g and len(g)==len(r['t']) and np.abs(np.diff(g)-np.diff(r['t'])).max()<=.01)
                continue
            if r['kind']!='real': continue
            how='clicks' if g else None
            if m=='long' and abs((r['t'][0]+r['t'][-1])/2-l['c'])<=.08 and len(r['t'])==l['n']: g=r['t']; how='finder'
            near,old=([d[2] for d in L.get(r['n'],[]) if abs(l['c']-d[1])<.4] for L in(S,H)); two='y' in near; full=l['y']=='y' and not l['e'] and l['n']>=4
            C.append(dict(cut=r['id'],where=m,at=round(r['a']+l['c'],2),n=l['n'],eye=l['y'],cut_off=l['e'],second='yes' if two else 'unsure' if near else '',haiku='yes' if 'y' in old else 'unsure' if old else '',conf='low' if l['y']=='u' else ('high' if full and two else 'medium' if full or two else 'low'),gaps=g and np.diff(g).round(3).tolist(),how=how))
print('planted: labelled',pl[0],'gap gate passed',pl[1],'all gaps right within 10 ms',pl[2])
# the same coda in overlapping windows of one cut, then in copies of the sound
C.sort(key=lambda c:(c['cut'],c['at'])); K=[]
rank={'high':0,'medium':1,'low':2}
def best(k,c): k.update({r:max(k[r],c[r],key=('','unsure','yes').index) for r in('second','haiku')})   # a reader who marked the coda in any window has marked it
def same(a,b):
    if a['cut']==b['cut']: return abs(a['at']-b['at'])<.35
    return a['cut'][:5]==b['cut'][:5] and a['gaps'] and b['gaps'] and len(a['gaps'])==len(b['gaps'])>=3 and np.abs(np.array(a['gaps'])-b['gaps']).max()<=.005
for c in sorted(C,key=lambda c:(rank[c['conf']],c['gaps'] is None)):
    k=next((k for k in K if same(k,c)),None)
    if k: k['also']=sorted(set(k['also'])|({c['cut']}-{k['cut']})); best(k,c)
    else: K.append(dict(c,also=[]))
for k in K: k['rhythm']=rhythm(k['gaps']) if k['gaps'] else None
# the same coda in overlapping cuts of a tape (recuts.py): put every mark on the clock of the longest cut of its stretch
W={}
for u in csv.DictReader(open(O/'uniq_joined.csv')):
    for q in u['clock'].split(): i,m,c=q.split(':'); W[i]=(u['id'],float(m),float(c))
F=[]
for k in sorted(K,key=lambda c:(rank[c['conf']],c['gaps'] is None,c['cut'],c['at'])):
    k['stretch'],m,c=W[k['cut']]; k['clock']=round(m*k['at']+c,2); k['same_as']=None
    q=[(abs(f['clock']-k['clock']),f['cut'],f['at'],f) for f in F if f['stretch']==k['stretch'] and k['cut'] not in f['seen']]
    if q and min(q)[0]<.35: f=min(q)[3]; k['same_as']=f"{f['cut']}@{f['at']:.2f}"; f['seen'].append(k['cut']); best(f,k)
    else: k['seen']=[k['cut']]; F.append(k)
K.sort(key=lambda c:(c['cut'],c['at'])); json.dump(K,open(O/'codas.json','w'))
with open(O/'codas.csv','w',newline='') as f:
    w=csv.writer(f,lineterminator='\n'); w.writerow('cut confidence judged_as at_seconds clicks rhythm gaps_ms second_reader haiku_reader stretch stretch_s same_as'.split())
    for k in K: g=k['how']=='finder'; w.writerow([k['cut'],{'low':'unsure'}.get(k['conf'],k['conf']),k['where'],f"{k['at']:.2f}",k['n'],k['rhythm'] if g else '',' '.join(f'{1000*v:.0f}' for v in k['gaps']) if g else '',k['second'],k['haiku'],k['stretch'],f"{k['clock']:.2f}",k['same_as'] or ''])
print('marks',len(K),'sure',sum(k['conf']!='low' for k in K),'| different',len(F),'sure',sum(k['conf']!='low' for k in F),collections.Counter(k['conf'] for k in F),'stretches with a sure coda',len({k['stretch'] for k in F if k['conf']!='low'}))
print('labels on real panels',len(C),'different codas',len(K),collections.Counter(k['conf'] for k in K),'with copies',sum(bool(k['also']) for k in K),'gaps',sum(bool(k['gaps']) for k in K))
cuts=collections.Counter(k['cut'] for k in K); print('moments with a coda',len(cuts)); print(collections.Counter(k['cut'][:5] for k in K).most_common(40)); print(collections.Counter(k['rhythm'] for k in K).most_common(20)); print(collections.Counter(k['n'] for k in K))
