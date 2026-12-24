"""Standalone validation of plan 19 acoustic prediction and axis preference.
Use python check.py Supplement_data.csv with pygeomag, NumPy and scikit-learn.
"""
import csv
import hashlib
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
from pygeomag import GeoMag
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler

source = Path(sys.argv[1])
assert hashlib.sha256(source.read_bytes()).hexdigest() == '6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d'
with source.open(newline='') as f:
    rows = sorted(csv.DictReader(f), key=lambda r: (r['ind'], float(r['sfromtot'])))
use = []
for k in sorted({r['ind'] for r in rows if r['ind'].startswith('sw17')}):
    h = [float(r['heading_whale']) for r in rows if r['ind'] == k and r['heading_whale'] != 'NA']
    if (abs((np.diff(h)+180)%360-180) < .01).mean() <= .5:
        use.append(k)
mag = GeoMag(coefficients_file='wmm/WMM_2015v2.COF')
tags, angle, decl, features = [], [], [], []
for r in rows:
    if r['ind'] not in use or r['label'] != 'RC' or r['ExposureType'] != 'BP':
        continue
    cols = ('state duration ClickN ICI_first ICI_med pitch_first depth_first '
            'vspeed_mean heading_whale Lat_whale Lon_whale')
    vals = [float(r[name]) if r[name] not in ('NA', '') else np.nan for name in cols.split()]
    s, t, n, x, y, p, d, v, h, lat, lon = vals
    if not (np.isfinite(vals).all() and s in (2,3,4) and t>0 and n>5 and n/t<=5
            and min(x,y)>0 and abs(p)<np.pi/4):
        continue
    year = 2017 + (datetime.fromisoformat(r['GMTtime'])-datetime(2017,1,1)).total_seconds()/31536000
    decl.append(mag.calculate(lat, lon, 0, year).d)
    angle.append(h)
    tags.append(r['ind'])
    a, b = np.log([x,y])
    features.append([d/1000,(d/1000)**2,p,s==2,s==4,v,np.log(t),a,a*a,b,b*b,a*b])
X = np.array(features)
grp, ix = np.unique([k[:-1] for k in tags], return_inverse=True)
assert len(X)==2186 and len(grp)==5 and len(use)==7
weights = np.array([1/tags.count(t)/sum(k[:-1]==t[:-1] for k in use) for t in tags])
print(len(X), 'trains. Declination range and mean:', min(decl),max(decl),np.mean(decl))
rot = np.vstack([np.zeros(5),np.random.default_rng(191223).uniform(0,2*np.pi,(4999,5))])
specs = [list(range(7)),list(range(12)),list(range(7,12)),list(range(5)),[0,1,2,3,4,7,8]]
for label, course in [('magnetic',np.subtract(angle,decl)),('geographic',angle)]:
    # Fit each group's contribution to the linear predictor separately.
    # A rotated group simply multiplies its complex contribution by exp(i*rotation).
    r = rot if label=='magnetic' else rot[:1]
    truth = np.exp(1j*np.deg2rad(course))
    targets = np.eye(5)[ix]*truth[:,None]
    Y = np.column_stack([targets.real, targets.imag])
    scores = np.empty((len(r),len(grp),6))
    for j in range(len(grp)):
        hold = ix==j
        relative = np.exp(1j*(r-r[:,[j]]))
        for i,cols in enumerate(specs):
            x = StandardScaler().fit(X[~hold][:,cols]).transform(X[:,cols])
            pred = Ridge(alpha=10,solver='svd').fit(x[~hold],Y[~hold]).predict(x[hold])
            z = (pred[:,:5]+1j*pred[:,5:])@relative.T
            scores[:,j,i] = weights[hold]@abs(np.angle(z*truth[hold,None].conj(),deg=True))
        axial = (truth[hold,None]*np.exp(1j*r[:,j]))**2
        scores[:,j,5] = weights[hold]@abs(np.angle(axial,deg=True))/2
    print(label,'base, full, rhythm, sensitivity base/full, axial')
    for k,row in zip(grp,scores[0]):
        print(k,row)
    means = scores.mean(axis=1)
    print('overall',means[0])
    if len(r)>1:
        gain = means[:,0]-means[:,1]
        print('gain',gain[0],'p_gain',np.mean(gain>=gain[0]),'p_axis',np.mean(means[:,5]<=means[0,5]))
