"""Independent view scores predict forced channel disagreement."""
import csv
from collections import Counter
from hashlib import sha256
from itertools import product
from math import ceil
from statistics import mean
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
import stereo_caller_label as st
import id_blockreject as br
from common import load_dc,load_map,read_pcm,clip_detections,pattern,match_counts


def write(key,rows):
    with (here/f'id-audiomargin-{key}.csv').open('w',newline='') as f:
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

st.verify(root)
cs = st.load_rows(root/st.S19A_NAME)
st.clusters(cs)
clusters = {i:r['cluster'] for i,r in st.join_clips(cs)}
original = br.read(here/'id-audiocenter-inventory.csv',
                   'a4132dabefc7c7765ca6ac7088e08ec52e086778bd661c821cba142e548e318f')
old = {int(r['clip']) for r in original if r['reason']=='used'}
inventory,queries,selected = [],[],[]
for i in sorted(linked | (set(links)&set(range(1204,1423)))):
    path = root/f'S07/{i}.wav'
    assert sha256(path.read_bytes()).hexdigest()==manifest[f'S07/{i}.wav']
    pcm,rate = read_pcm(str(path))
    r = dc[links[i]]
    row = dict(day=r['date'],clip=i,episode=clusters.get(i,''),original=int(i in old),
               n=r['n'],slots_a='',slots_b='',common='',reason='timing')
    inventory.append(row)
    if not r['ok'] or not 4<=r['n']<=10:
        continue
    _,_,ts,_,live = clip_detections(str(path))
    if not all(live) or not np.ptp(pcm.astype(float),axis=0).all():
        row['reason']='inactive'
        continue
    a,b = [positions(t,pattern(r['ici'])) for t in ts]
    centers = [sorted(set(round(v*44100) for v in m.values())) for m in (a,b)]
    row.update(slots_a=len(centers[0]),slots_b=len(centers[1]),common=len(a.keys()&b.keys()))
    if min(map(len,centers))<4:
        row['reason']='weak'
        continue
    row['reason']='used'
    z = resample_poly(pcm.astype(float),147,320 if rate==96000 else 400,axis=0)
    prefix = [r['n']]+r['ici']+[0]*(10-r['n'])
    queries.append([np.r_[prefix,profile(v,c)] for v,c in zip(z.T,centers)])
    selected.append(row)
write('inventory',inventory)
assert old<={r['clip'] for r in selected}
print(Counter((r['day'],r['reason']) for r in inventory))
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
        line = dict(clip=r['clip'],day=r['day'],episode=r['episode'],original=r['original'],model=bank)
        for c,view in enumerate(('a','b')):
            order = np.argsort(-p[j,c])
            w = model.classes_[order[0]]
            assert p[j,c,order[0]]>p[j,c,order[1]]
            v = np.linalg.norm(train[labels==w]-test[j*3+c],axis=1)
            line[view+'_gap']=p[j,c,order[0]]-p[j,c,order[1]]
            line[view+'_order']=' '.join(model.classes_[order])
            line[view+'_winner']=w
            line[view+'_p']=p[j,c,order[0]]
            line[view+'_near']=-v.min()
            line[view+'_gate']=w if p[j,c,order[0]]>=.9 else ''
        line['changed']=int(line['a_winner']!=line['b_winner'])
        records.append(line)
write('scores',records)

def ranking(g,key):
    changed = [r[key] for r in g if r['changed']]
    stable = [r[key] for r in g if not r['changed']]
    auc = mean(int(a<b)+.5*int(a==b) for a,b in product(changed,stable)) if changed and stable else ''
    k = ceil(len(g)/5)
    threshold = sorted(r[key] for r in g)[k-1]
    below = sum(r[key]<threshold for r in g)
    tied = sum(r[key]==threshold for r in g)
    capture = sum(x<threshold for x in changed)+(k-below)*sum(x==threshold for x in changed)/tied
    return auc,capture


out = []
for bank,side,panel in product(('full','profile'),('a','b'),('all','original')):
    for day in sorted({r['day'] for r in records}):
        rows = [r for r in records if r['day']==day and r['model']==bank and (panel=='all' or r['original'])]
        episodes = sorted({r['episode'] for r in rows if r['episode']!=''})
        for cut,value in [('all','')]+list(product(('episode','drop'),episodes)):
            g = [r for r in rows if cut=='all' or (r['episode']==value)==(cut=='episode')]
            if not g:
                continue
            k = ceil(len(g)/5)
            row = dict(day=day,bank=bank,side=side,panel=panel,cut=cut,value=value,n=len(g),
                       changed=sum(r['changed'] for r in g),quota=k)
            for metric in ('gap','p'):
                auc,captured = ranking(g,side+'_'+metric)
                row[metric+'_auc']=auc
                row[metric+'_captured']=captured
                row[metric+'_false']=k-captured
            row['delta_auc']=row['gap_auc']-row['p_auc'] if row['gap_auc']!='' else ''
            row['delta_captured']=row['gap_captured']-row['p_captured']
            out.append(row)
write('summary',out)
for bank,side,panel in product(('full','profile'),('a','b'),('all','original')):
    g = [r for r in out if r['day']=='2015-03-02' and r['bank']==bank and r['side']==side and r['panel']==panel]
    ep = [r for r in g if r['cut']=='episode' and r['gap_auc']!='']
    drop = [r for r in g if r['cut']=='drop' and r['gap_auc']!='']
    print(bank,side,panel,len(ep),len(drop),[mean(r[k] for r in ep) for k in ('gap_auc','p_auc')] if ep else '',
          [(min(r[k] for r in drop),max(r[k] for r in drop)) for k in ('delta_auc','delta_captured')] if drop else '')
