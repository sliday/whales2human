"""Cross-corpus and optimistic training checks with the same ranking rule."""
from collections import defaultdict
from pathlib import Path
import runpy

import numpy as np


main = runpy.run_path(str(Path(__file__).with_name('id_clickrank.py')))
pooled = main['fit']()
for remote in (True,False):
    model = main['fit']([not remote])
    data = defaultdict(list)
    for name,x,fs,t,labels in main['intervals'](remote):
        z,p = main['peaks'](x,fs)
        v = main['features'](z,p,fs)
        idx = t[:,None]+np.arange(-round(.002*fs),round(.008*fs))
        cuts = x[idx]
        rms = np.sqrt(((cuts-cuts.mean(1,keepdims=True))**2).mean(1))
        for method,score in [('height',z[p]),('local',v[:,0]),('cross',model(v)),('in_sample',pooled(v))]:
            chosen = main['select'](p,score,fs//100)
            hit = (abs(chosen[:,None]-t)<=round(.002*fs)).any(0)
            double = int(len(set(labels))==2)
            q,l = np.nan,np.nan
            if double:
                low,high = sorted((np.median(rms[labels==j]),hit[labels==j].mean()) for j in set(labels))
                if low[0]!=high[0]:
                    q,l = low[1],high[1]
            data[method].append((name,[hit.sum(),hit.all(),double,double*hit.all(),q,l]))
    print('testing','Remote' if remote else 'S04')
    print('file omitted, method, N, matched, full, doubles, full doubles, nontied, quieter, louder')
    for omit in ['none']+sorted(set(f for f,_ in data['height'])):
        for method,rows in data.items():
            a = np.array([v for f,v in rows if f!=omit])
            print(omit,method,len(a),*a[:,:4].sum(0).astype(int),
                  np.isfinite(a[:,4]).sum(),*np.round(np.nanmean(a[:,4:],axis=0),6))
