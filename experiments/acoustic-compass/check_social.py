"""Cross-check onset prediction. Run with retagged.csv retag_context.csv PRH_folder."""
import csv
import hashlib
from pathlib import Path
import sys
import numpy as np
from scipy.io import loadmat
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler

raw, link, folder = map(Path, sys.argv[1:])
assert hashlib.sha256(raw.read_bytes()).hexdigest() == '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
assert hashlib.sha256(link.read_bytes()).hexdigest() == 'dbd6385981db117d575a95a392780383fd48b57b8f88bed53fe865ec57a45eda'
with raw.open(newline='') as f:
    codas = list(csv.DictReader(f))
with link.open(newline='') as f:
    ctx = {int(r['row']):r for r in csv.DictReader(f)}
accepted, checks = [], []
excluded = {'sw106b','sw114b','sw119b','sw133b'}
for tag in sorted(set(r['Tag'] for r in codas)-excluded):
    records = []
    filename, = folder.glob(f'sw??_{tag[2:]}prh*.mat')
    m = loadmat(filename, squeeze_me=True, variable_names=['head','p','pitch','fs'])
    fs = float(m['fs'])
    for line,r in enumerate(codas,2):
        if r['Tag']!=tag or float(r['Focal'])!=1 or int(r['nClicks'])<3:
            continue
        c = ctx[line]
        assert c['tag']==tag
        if c['motion']!='ok' or c['view_risk']!='0' or c['dual_credit']!='0':
            continue
        n = int(r['nClicks'])
        gaps = [float(r['ICI'+str(k)]) for k in range(1,n)]
        if min(gaps)<=0 or abs(sum(gaps)-float(r['Duration']))>.005:
            continue
        t = float(r['TsTo'])
        a, b, d = (int(np.floor((t+dt)*fs)) for dt in [-6,-1,1])
        if a<0 or d>len(m['head']):
            continue
        # T-686 turn measurement is on the reduced 10 Hz grid. The
        # orientation target above instead uses each tag's native grid.
        left, right = (int(np.floor((t+dt)*10)*fs/10) for dt in (-6,-1))
        turn = np.rad2deg(m['head'][right]-m['head'][left])
        checks.append(abs((turn-float(c['heading_change_deg'])+180)%360-180))
        h,p,z = (m[k][b:d] for k in ['head','pitch','p'])
        if not np.all(np.isfinite([h,p,z])) or np.median(abs(p))>=np.pi/4 or np.median(z)<1:
            continue
        az = np.exp(1j*h).mean()
        if abs(az)<.8:
            continue
        x,y = np.log([gaps[0],np.median(gaps)])
        var = [float(c['depth_m'])/100,float(c['vertical_ms']),float(c['pitch_deg']),
               float(c['roll_abs_deg']),np.log(n),x,y,x*x,y*y,x*y]
        records.append((tag, r['IDN'], az/abs(az),var))
    if len(records)>=5:
        accepted.extend(records)
print('Index checks and largest turn discrepancy (degrees):',len(checks),max(checks))

def score(records, rotations):
    names, ids, z, features = zip(*records)
    groups,index = np.unique([k[:-1] for k in names],return_inverse=True)
    truth, x = np.array(z), np.array(features)
    print(len(names),'codas',len(set(names)),'tags',len(groups),'days',len(set(ids)),'wearer labels')
    w = np.array([1/names.count(k)/sum(t[:-1]==k[:-1] for t in set(names)) for k in names])
    y = truth[:,None]*np.eye(len(groups))[index]
    responses = np.column_stack([y.real,y.imag])
    offsets = np.random.default_rng(191224).uniform(0,2*np.pi,(rotations,len(groups)))
    offsets = np.vstack([np.zeros(len(groups)),offsets])
    results = np.empty((len(groups),3,len(offsets)))
    for j,key in enumerate(groups):
        hold = index==j
        train = ~np.isin(ids,np.array(ids)[hold])
        assert not np.any(train&hold)
        for k,cols in enumerate((slice(None,5),slice(None),slice(4,None))):
            scaled = StandardScaler().fit(x[train,cols]).transform(x[:,cols])
            model = Ridge(alpha=10,solver='svd').fit(scaled[train],responses[train])
            real,imag = np.split(model.predict(scaled[hold]),2,axis=1)
            pred = (real+1j*imag)@np.exp(1j*(offsets-offsets[:,[j]])).T
            results[j,k] = w[hold]@abs(np.angle(pred*truth[hold,None].conj(),deg=True))
        print(key,hold.sum(),train.sum(),results[j,:,0])
    mean = results.mean(axis=0)
    gain = mean[0]-mean[1]
    print('base, full, acoustic:',mean[:,0],'win dates:',sum(results[:,0,0]>results[:,1,0]))
    print('gain',gain[0])
    if rotations:
        print('p',np.mean(gain>=gain[0]))
score(accepted,4999)
score([r for r in accepted if r[0] not in {'sw103a','sw133a'}],0)
