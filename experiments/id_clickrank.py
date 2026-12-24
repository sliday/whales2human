"""Rank every local peak before suppression. Fit on S04 and Remote only."""
from collections import defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.ndimage import maximum_filter1d
from scipy.optimize import minimize
from scipy.signal import butter, find_peaks, sosfiltfilt
from scipy.special import expit
import soundfile as sf
import xlrd

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])
bootstrap = runpy.run_path(str(here/'id_bootstrap.py'))
methods = ('height','local','fit')


def intervals(remote):
    paths = bootstrap['paths'](root,remote)
    for name,file in sorted(paths.items()):
        x,fs = sf.read(file['.wav' if remote else '.flac'],always_2d=True)
        assert fs==(96000 if remote else 60000)
        sheet = xlrd.open_workbook(str(file['.xls'])).sheet_by_index(0)
        rows = {}
        for j in range(0 if remote else 1,sheet.nrows):
            t = tuple(round(v*fs) for v in sheet.row_values(j)[0 if remote else 4:]
                      if isinstance(v,(int,float)))
            if t:
                rows.setdefault(t,j+1)
        raw = sorted((t,j) for row,j in rows.items() for t in row)
        marks = [(v,j) for k,(v,j) in enumerate(raw)
                 if (k==0 or v-raw[k-1][0]>fs//100)
                 and (k==len(raw)-1 or raw[k+1][0]-v>fs//100)]
        used = set()
        end = -1
        grid = fs//20
        margin = round(.045*fs)
        for start in range(len(marks)-6):
            t,labels = zip(*marks[start:start+7])
            lo = t[0]//grid*grid-margin
            hi = -((-t[-1])//grid)*grid+margin
            if (t[-1]-t[0]>2*fs or lo<=end or hi>=len(x) or used.intersection(labels)):
                continue
            end = hi
            used.update(labels)
            yield name,x[lo:hi+1,0],fs,np.array(t)-lo,np.array(labels)


def peaks(x,fs):
    sos = butter(4,[3000,20000],fs=fs,btype='bandpass',output='sos')
    z = abs(sosfiltfilt(sos,x))
    p = find_peaks(z)[0]
    return z,p[(p>=round(.02*fs))&(p<len(x)-round(.02*fs))]


def features(z,p,fs):
    power = np.r_[0,np.cumsum(z*z)]
    def frames(ms):
        return round(ms*fs/1000)
    def energy(a,b):
        return power[p+frames(b)]-power[p+frames(a)]
    def rms(a,b):
        return np.sqrt(energy(a,b)/(frames(b)-frames(a)))
    def ratio(a,b):
        return np.log(np.maximum(a,1e-12)/np.maximum(b,1e-12))
    noise = np.sqrt((energy(-18,-8)+energy(8,18))/(2*(frames(18)-frames(8))))
    center = rms(-2,2)
    maximum = maximum_filter1d(z,size=2*frames(2)+1)[p]
    return np.column_stack([ratio(z[p],noise),ratio(z[p],center),ratio(z[p],maximum),
                            ratio(rms(-.25,.25),center)]+
                           [ratio(rms(a,b),noise) for a,b in [(-8,-2),(-2,0),(0,2),(2,8)]])


def fit(panels=(False,True)):
    blocks,targets = [],[]
    for remote in panels:
        n = pos = neg = 0
        files = set()
        for name,x,fs,t,_ in intervals(remote):
            files.add(name)
            n += 1
            z,p = peaks(x,fs)
            positive = []
            remaining = np.ones(len(p),dtype=bool)
            for u in t:
                group = abs(p-u)<=round(.002*fs)
                if group.any():
                    positive.append(p[group][np.argmax(z[p[group]])])
                remaining &= ~group
            other = p[remaining]
            rank = np.argsort(-z[other],kind='stable')
            tail = np.sort(other[rank[100:]])
            sample = tail[np.linspace(0,len(tail)-1,min(100,len(tail)),dtype=int)]
            negative = np.r_[other[rank[:100]],sample]
            pos += len(positive)
            neg += len(negative)
            blocks.append(features(z,np.r_[np.array(positive,dtype=int),negative],fs))
            targets.append(np.r_[np.ones(len(positive)),np.zeros(len(negative))])
        print('Remote' if remote else 'S04','files intervals pos neg',len(files),n,pos,neg)
    x,y = np.vstack(blocks),np.concatenate(targets)
    mu,sd = x.mean(0),x.std(0)
    sd[sd==0] = 1
    design = np.column_stack((np.ones(len(y)),(x-mu)/sd))
    w = np.where(y>0,.5/y.mean(),.5/(1-y.mean()))

    def loss(b):
        h = design@b
        return (w@(np.logaddexp(0,h)-y*h)+.5*(b[1:]@b[1:]),
                design.T@(w*(expit(h)-y))+np.r_[0,b[1:]])

    model = minimize(loss,np.zeros(design.shape[1]),method='BFGS',jac=True,tol=1e-8)
    b = model.x
    # Finish a stalled fit using the exact logistic Hessian.
    if abs(model.jac).max()>=1e-4:
        prob = expit(design@b)
        H = design.T@((w*prob*(1-prob))[:,None]*design)
        H[1:,1:] += np.eye(x.shape[1])
        b = b-np.linalg.solve(H,model.jac)
    assert abs(loss(b)[1]).max()<1e-4
    for name,vec in [('mean',mu),('sd',sd),('coef',b)]:
        print(name,np.round(vec,6))
    return lambda v: b[0]+((v-mu)/sd)@b[1:]


def select(p,score,spacing=441):
    picked = []
    for q in p[np.argsort(-score,kind='stable')]:
        if all(abs(q-other)>spacing for other in picked):
            picked.append(q)
            if len(picked)==7:
                break
    return np.array(sorted(picked),dtype=int)


def evaluate(predict):
    folder = Path(sys.argv[5])
    script = folder/'id_sevensearch.py'
    if sha256(script.read_bytes()).hexdigest()!='f259755fe108d67ae517f23076d03ca7c5cbfa0ecf72f0ea0287ea140214761a':
        raise ValueError('Unexpected #2175 SHA-256')
    parent = runpy.run_path(str(script))
    read = parent['base']['read']
    anchors = read(Path(sys.argv[3]),'5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
    crops = defaultdict(dict)
    for a in anchors:
        crops[a['component']][int(a['clip'])] = int(a['offset'])
    cases = read(folder/'id-sevensearch-decisions.csv','4d344437a4266fc49615a2490910276c45b1901cd850eef27abc6b83ee388861')
    labels = {r['component']:np.fromstring(r['clips'],sep=' ',dtype=int)
              for r in read(Path(sys.argv[4])/'id-riskmono-support.csv',parent['pins']['id-riskmono-support.csv'])}
    rng = np.random.default_rng(2163)
    for r in cases:
        k = r['component']
        lo,hi = int(r['first'])-882,int(r['last'])+882
        audio = parent['pcm'](crops[k],lo,hi)
        z,p = peaks(audio.astype(float)/32768,44100)
        v = features(z,p,44100)
        order = rng.permutation(7)
        t = np.fromstring(r['reference'],sep=' ',dtype=int)-lo
        for key,score in zip(methods,(z[p],v[:,0],predict(v))):
            selected = select(p,score)
            positions = parent['stringify'](selected+lo)
            if key=='height':
                assert positions==r['picked']
            linked = (abs(selected[:,None]-t)<=88).any(0)
            s = parent['classify'](audio,selected,labels[k],order,linked.all())
            row = dict(component=k,day=r['day'],rows=int(r['rows']),method=key,picked=positions,
                       matches=int(linked.sum()),quiet='',loud='',**s)
            if row['rows']==2:
                cuts = audio[t[:,None]+np.arange(-88,353)].astype(float)
                rms = np.sqrt(((cuts-cuts.mean(1,keepdims=True))**2).mean(1))
                q,l = sorted((np.median(rms[labels[k]==j]),linked[labels[k]==j].mean())
                             for j in set(labels[k]))
                assert q[0]<l[0]
                row.update(quiet=q[1],loud=l[1])
            yield row


def report(label,data):
    for method in methods:
        rows = [r for r in data if r['method']==method]
        doubles = [r for r in rows if r['rows']==2]
        rates = [round(np.mean([r[key] for r in doubles]),6) if doubles else None
                 for key in ('quiet','loud')]
        counts = []
        for panel in ('S04','Remote'):
            calls = [r for r in rows if r[panel+'_issue']]
            counts.extend([len(calls),sum(r['credit'] for r in calls)])
        print(label,method,len(rows),sum(r['matches'] for r in rows),sum(r['matches']==7 for r in rows),
              len(doubles),sum(r['matches']==7 for r in doubles),*rates,*counts)


if __name__=='__main__':
    predict = fit()
    data = list(evaluate(predict))
    print('subset method n marks full doubles full_doubles quiet loud S04_issued correct Remote_issued correct')
    report('all',data)
    for day in sorted({r['day'] for r in data}):
        report(day,[r for r in data if r['day']==day])
        report('omit'+day,[r for r in data if r['day']!=day])
    with (here/'id-clickrank-decisions.csv').open('w') as f:
        out = csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n')
        out.writeheader()
        out.writerows(data)
