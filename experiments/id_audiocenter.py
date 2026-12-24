"""Fixed cuts, same historic gallery, synchronous channel pairs."""
import csv
from collections import Counter
from hashlib import sha256
from itertools import product
from pathlib import Path
import sys
import warnings
import numpy as np
from scipy.signal import resample_poly
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])
sys.path[:0] = [str(here),str(here/'s07-join-audit')]
import id_blockreject as br
from common import load_dc,load_map,read_pcm,clip_detections,pattern,match_counts


def write(key,rows):
    with (here/f'id-audiocenter-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def positions(times,pred):
    times = np.sort(times)
    if not len(times):
        return {}
    offsets = np.arange(.495,.505125,.00025)
    _,scale,start = max((int(n),s,o) for s in (.99,1.,1.01)
                        for n,o in zip(match_counts(times,pred*s,offsets,.002),offsets))
    out = {}
    for j,t in enumerate(pred*scale+start):
        a = times[np.argmin(abs(times-t))]
        if abs(a-t)<=.002:
            out[j] = a
    return out


lags = np.arange(89,221)
starts = np.flatnonzero(np.diff(lags*10000//44100,prepend=-1))


def profile(x,centers):
    curves = []
    for t in centers:
        v = x[t-88:t+353]
        assert len(v)==441
        c = np.correlate(v-v.mean(),v-v.mean(),'full')[440:]
        curves.append(abs(c[lags])/c[0] if c[0] else np.zeros(len(lags)))
    return np.maximum.reduceat(np.mean(curves,axis=0),starts)


features,x = br.inputs(root)
labels = np.array([r['label'] for r in features])
dc = load_dc(root/'S01/DominicaCodas.csv')
links = load_map()
linked = {int(r['clip']) for r in br.read(here/'id-sequence.csv',
          '82c24412b21b703165a3fe1356a1d6406d6875f61bae0a7418b53996556316ce') if r['channel']=='1'}
assert len(linked)==13 and len(set(links)&set(range(1204,1423)))==200
manifest = {}
for path in ('lead-runs/more.sha256','stereo-caller-label.sha256'):
    manifest.update(dict(reversed(s.split()) for s in (here/path).read_text().splitlines()))
inventory,queries,selected = [],[],[]
for i in [*range(777,817),*range(1204,1423)]:
    path = root/f'S07/{i}.wav'
    assert sha256(path.read_bytes()).hexdigest()==manifest[f'S07/{i}.wav']
    pcm,rate = read_pcm(str(path))
    assert pcm.shape[1]==2 and rate in (96000,120000)
    same = int(np.array_equal(pcm[:,0],pcm[:,1]))
    row = dict(clip=i,rate=rate,copy=same,different=float(np.mean(pcm[:,0]!=pcm[:,1])),
               corr=np.corrcoef(pcm.T.astype(float))[0,1],day='',n='',common='',max_us='',med_us='',
               positions='',reason='outside',valid='',close='',changed='',paired='',a='',b='')
    inventory.append(row)
    if i not in links or (rate==96000 and i not in linked):
        continue
    r = dc[links[i]]
    assert max(a['day'] for a in features)<r['date']
    row.update(day=r['date'],n=r['n'])
    if not r['ok'] or not 4<=r['n']<=10:
        row['reason']='timing'
        continue
    _,_,ts,_,live = clip_detections(str(path))
    if not all(live):
        row['reason']='inactive'
        continue
    a,b = [positions(t,pattern(r['ici'])) for t in ts]
    slots = sorted(a.keys()&b.keys())
    centers = [round(44100*(a[k]+b[k])/2) for k in slots]
    row['common'] = len(set(centers))
    if min(len({a[k] for k in slots}),len({b[k] for k in slots}),len(set(centers)))<4:
        row['reason']='weak'
        continue
    if len(centers)!=len(set(centers)):
        print('duplicate center',i,centers)
    centers=sorted(set(centers))
    delta = [abs(a[k]-b[k])*1e6 for k in slots]
    row.update(max_us=max(delta),med_us=np.median(delta),positions=' '.join(map(str,centers)),reason='used')
    z = resample_poly(pcm.astype(float),147,320 if rate==96000 else 400,axis=0)
    prefix = [r['n']]+r['ici']+[0]*(10-r['n'])
    paired = sorted(set((round(a[k]*44100),round(b[k]*44100)) for k in slots))
    ca,cb = zip(*paired)
    ok = len(set(ca))==len(set(cb))==len(paired) and len(paired)>=4
    row.update(valid=int(ok),close=int(max(delta)<=2000+1e-8),changed=sum(t!=u for t,u in paired),
               paired=len(paired),a=' '.join(map(str,ca)),b=' '.join(map(str,cb)))
    queries.append([np.r_[prefix,profile(v,marks)] for v in z.T for marks in (ca,cb,centers)])
    selected.append(row)
write('inventory',inventory)
print(Counter((r['rate'],r['reason']) for r in inventory))
for rate in (96000,120000):
    for k in ('corr','different','max_us','med_us'):
        print(rate,k,np.percentile([r[k] for r in inventory if r['rate']==rate and r[k]!=''],[0,50,100]))

records = []
for bank,start in [('full',0),('profile',10)]:
    scaler = StandardScaler().fit(x[:,start:])
    train = scaler.transform(x[:,start:])
    model = LogisticRegression(solver='liblinear',multi_class='ovr',class_weight='balanced',
                               C=1,random_state=1,max_iter=500,tol=.0001)
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',FutureWarning)
        model.fit(train,labels)
    test = np.asarray(queries)[:,:,start:]
    test = scaler.transform(test.reshape(-1,train.shape[1]))
    p = model.predict_proba(test).reshape(len(queries),6,-1)

    for j,r in enumerate(selected):
        line = dict(clip=r['clip'],day=r['day'],valid=r['valid'],close=r['close'],changed=r['changed'],paired=r['paired'],model=bank)
        for c,view in enumerate(('aa','ab','am','ba','bb','bm')):
            order = np.argsort(-p[j,c])
            w = model.classes_[order[0]]
            assert p[j,c,order[0]]>p[j,c,order[1]]
            v = np.linalg.norm(train[labels==w]-test[j*6+c],axis=1)
            line[view+'_order']=' '.join(model.classes_[order])
            line[view+'_winner']=w
            line[view+'_p']=p[j,c,order[0]]
            line[view+'_near']=-v.min()
            line[view+'_gate']=w if p[j,c,order[0]]>=.9 else ''
        records.append(line)
prior = br.read(here/'id-audiochannel-scores.csv',
                '604b944c5b873234f0bbdbd607374da8ffc1f77526ace452c3b4fff7028bda3c')
for old,new in zip(prior,records,strict=True):
    assert old['clip']==str(new['clip']) and old['model']==new['model']
    for side in 'ab':
        assert old[side+'_order']==new[side+'m_order']
        assert abs(float(old[side+'_p'])-new[side+'m_p'])<1e-12
    for field in ('winner','order','gate'):
        a,b,c,d = [new[v+'_'+field] for v in ('aa','ab','ba','bb')]
        channel = (a!=c or b!=d)
        detector = (a!=b or c!=d)
        new[field+'_source'] = ('both' if channel and detector else 'channel' if channel
                                else 'center' if detector else 'neither')
    a,b,c,d = [new[v+'_p'] for v in ('aa','ab','ba','bb')]
    new.update(channel=abs((a+b-c-d)/2),center=abs((a+c-b-d)/2),interaction=abs((a-b)-(c-d)))
    if not new['changed']:
        assert a==b and c==d
write('scores',records)
contrasts = [('channel_A','aa','ba'),('channel_B','ab','bb'),('center_A','aa','ab'),
             ('center_B','ba','bb'),('own','aa','bb'),('midpoint','am','bm')]
tables,summary = [],[]
for day,bank,scope in product(sorted({r['day'] for r in records}),('full','profile'),('all','close')):
    g = [r for r in records if r['day']==day and r['model']==bank and r['valid']
         and (scope=='all' or r['close'])]
    meta = dict(day=day,bank=bank,scope=scope,n=len(g))
    for label,u,v in contrasts:
        diffs = np.array([abs(r[u+'_p']-r[v+'_p']) for r in g])
        result = dict(meta,contrast=label,mean=diffs.mean(),median=np.median(diffs),maximum=diffs.max())
        for field in ('winner','order','gate'):
            result[field]=sum(r[u+'_'+field]!=r[v+'_'+field] for r in g)
        tables.append(result)
    stats = dict(meta,slots=sum(r['paired'] for r in g),changed=sum(r['changed'] for r in g),
                 clips_changed=sum(r['changed']>0 for r in g))
    for field in ('channel','center','interaction'):
        stats[field] = np.mean([r[field] for r in g])
    for field,role in product(('winner','order','gate'),('channel','center','both','neither')):
        stats[field+'_'+role] = sum(r[field+'_source']==role for r in g)
    summary.append(stats)
write('contrasts',tables)
write('summary',summary)
