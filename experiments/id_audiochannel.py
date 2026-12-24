"""Fixed cuts, same historic gallery, synchronous channel pairs."""
import csv
from collections import Counter
from hashlib import sha256
from itertools import combinations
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
    with (here/f'id-audiochannel-{key}.csv').open('w',newline='') as f:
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
               positions='',reason='outside')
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
    queries.append([np.r_[prefix,profile(v,centers)] for v in z.T])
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
    test = scaler.transform(test[:,[0,1,0]].reshape(-1,train.shape[1]))
    p = model.predict_proba(test).reshape(len(queries),3,-1)
    np.testing.assert_allclose(p[:,0],p[:,2],rtol=0,atol=1e-12)
    for j,r in enumerate(selected):
        line = dict(clip=r['clip'],day=r['day'],copy=r['copy'],model=bank)
        for c,view in enumerate(('a','b')):
            order = np.argsort(-p[j,c])
            w = model.classes_[order[0]]
            assert p[j,c,order[0]]>p[j,c,order[1]]
            v = np.linalg.norm(train[labels==w]-test[j*3+c],axis=1)
            line[view+'_order']=' '.join(model.classes_[order])
            line[view+'_winner']=w
            line[view+'_p']=p[j,c,order[0]]
            line[view+'_near']=-v.min()
            line[view+'_gate']=w if p[j,c,order[0]]>=.9 else ''
        records.append(line)
write('scores',records)
summary = []
for bank in ('full','profile'):
    for day,copy in sorted({(r['day'],r['copy']) for r in records}):
        g = [r for r in records if r['model']==bank and r['day']==day and r['copy']==copy]
        row = dict(model=bank,day=day,copy=copy,n=len(g))
        for k in ('winner','order','gate'):
            row[k+'_changes']=sum(r['a_'+k]!=r['b_'+k] for r in g)
        row.update(only_a=sum(bool(r['a_gate']) and not r['b_gate'] for r in g),
                   only_b=sum(bool(r['b_gate']) and not r['a_gate'] for r in g),
                   both=sum(bool(r['a_gate'] and r['b_gate']) for r in g))
        for k in ('p','near'):
            a,b = [[r[side+'_'+k] for r in g] for side in ('a','b')]
            row[k+'_median'],row[k+'_max'] = np.percentile(abs(np.subtract(a,b)),[50,100])
            signs = [np.sign(a[i]-a[j])*np.sign(b[i]-b[j]) for i,j in combinations(range(len(g)),2)]
            row[k+'_pairs']=len(signs)
            row[k+'_reversed']=sum(.5*(1-s) for s in signs)
        summary.append(row)
write('summary',summary)
