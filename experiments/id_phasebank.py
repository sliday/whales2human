"""Full candidate local cross-correlation with no clock inputs in scoring."""
from contextlib import redirect_stdout
import csv
from hashlib import sha256
import io
from pathlib import Path
import runpy
import sys
import tempfile

import numpy as np

here = Path(__file__).resolve().parent
first,second,later,root = map(Path,sys.argv[1:])
fs = 48000
offsets = {9:5,11:6,15:-304}
methods = ('spectrum','wave','scrambled')


def checked(path,digest):
    raw = path.read_bytes()
    assert sha256(raw).hexdigest()==digest
    return raw


with tempfile.TemporaryDirectory() as tmp:
    for name,pin in [('id_externalpanel.py','4c90d57e43a873ec5219e597d784b074021a1e23b6667ddff6a634f8fbee39b4'),
                     ('id-externalpanel-hashes.txt','0835d51f76496aae324d880822b7a2a3ce757c7faef042a15c29245cfa6f473b')]:
        (Path(tmp)/name).write_bytes(checked(first/name,pin))
    sys.argv = ['reader',str(root)]
    with redirect_stdout(io.StringIO()):
        base = runpy.run_path(str(Path(tmp)/'id_externalpanel.py'))

checked(second/'id-hydroblind-decisions.csv','f8b7da2aa40e96ce2e6102cccedd2ff83864334c25f526334d0d82e6aab370d6')
checked(second/'id-hydroblind-hashes.txt','a3d5a95e430b96e07c935314f84c5b1f335189388252ec2f22db1c71c9a792e1')
checked(later/'id-hydrohold-hashes.txt','273b7b8aad183229e888ccefe4e080b7a9ca792ac250ec4a30445fcda98f228a')
checked(later/'id-hydrohold-timing.csv','328121c8a9f5ab49c65650c4ff7c78e25467a3ba8539c1270f2f687eabb64af6')
with (second/'id-hydroblind-decisions.csv').open() as f:
    prev = {(r['panel'],int(r['device']),int(r['query'])):r for r in csv.DictReader(f)
            if r['metric']=='spectrum'}
with (later/'id-hydrohold-timing.csv').open() as f:
    hold = {(r['stamp'],int(r['query'])):r for r in csv.DictReader(f)}


def unit(x):
    norm = np.linalg.norm(x,axis=1,keepdims=True)
    return x/np.where(norm==0,1,norm)


def spectrum(x):
    centered = x-x.mean(1,keepdims=True)
    return unit(abs(np.fft.rfft(centered*np.hanning(480),axis=1)[:,30:201]))


def distance_bank(x,y,seeds):
    # x contains only 480-sample excerpts, y 768 samples per B peak.
    # No A or B positions enter waveform or spectrum similarity.
    spec = np.maximum(0,1-spectrum(x)@spectrum(y[:,144:-144]).T)
    fft = np.fft.rfft(x,axis=1)
    for row,seed in zip(fft,seeds):
        phase = np.random.default_rng(seed).uniform(0,2*np.pi,len(row)-2)
        row[1:-1] = abs(row[1:-1])*np.exp(1j*phase)
    both = np.vstack([x,np.fft.irfft(fft,axis=1)])
    q = unit(both-both.mean(1,keepdims=True))
    corr = np.zeros((len(q),len(y)))
    for j,z in enumerate(y):
        windows = np.lib.stride_tricks.sliding_window_view(z,480)
        bank = unit(windows-windows.mean(1,keepdims=True))
        corr[:,j] = abs(q@bank.T).max(1)
    return dict(zip(methods,(spec,*np.split(np.clip(1-corr,0,1),2))))


def rank(d,ib):
    if len(ib)<3:
        return '',0.
    u,v = np.partition(d,1)[:2]
    return int(ib[np.argmin(d)]),float((v-u)/v) if v else 0.


def link(ib,q,lag):
    diff = abs(ib-q-48*lag)
    return np.argmin(diff) if len(diff) and min(diff)<=144 else None


def quota(rows,n):
    gaps = [r['gap'] for r in rows if r['gap']>0]
    target = min(n,len(gaps))
    cut = sorted(gaps,reverse=True)[target-1] if target else np.inf
    share = (target-sum(v>cut for v in gaps))/max(1,gaps.count(cut))
    for r in rows:
        r['matched'] = share if r['gap']==cut else float(r['gap']>cut)
    assert abs(sum(r['matched'] for r in rows)-target)<1e-10
    if n!=target:
        print('quota shortfall',rows[0]['stamp'],rows[0]['method'],n-target)


def panel(stage,stamp,n,paths,thresholds):
    cal = stage=='calibration'
    ca,a = base['read'](paths[n])
    cb,b = base['read'](paths[n+1])
    if cal:
        a,b = ca,cb
    ia,ib = base['detect'](a),base['detect'](b)
    end = (17 if cal else 32)*fs
    ia = ia[(ia>=3*fs)&(ia<end)]
    ib = ib[(ib>=2*fs)&(ib<end+fs)]
    x = a[ia[:,None]+np.arange(-96,384)]
    y = b[ib[:,None]+np.arange(-240,528)]
    delta = (0 if cal else 20*fs)
    ia,ib = ia+delta,ib+delta
    seeds = [[2153,int(stamp[-6:]),n,int(i)] for i in ia]
    scores = distance_bank(x,y,seeds)
    blind = {k:[rank(d,ib) for d in scores[k]] for k in methods}
    local = base['offset'](ca,cb)[0]
    rows = []
    for m in methods:
        for i,d,(winner,gap) in zip(ia,scores[m],blind[m]):
            r = dict(stage=stage,stamp=stamp,device=n,query=i,candidates=len(ib),
                     method=m,best=winner,gap=gap,issued=int(gap>thresholds[m]) if not cal else '')
            for name,lag in [('fixed',offsets[n]),('local',local)]:
                idx = link(ib,i,lag)
                ref,credit,mg,mi = '','','',''
                if idx is not None:
                    ref = ib[idx]
                    credit = float(d[idx]==d.min())/(d==d.min()).sum()
                    _,mg = rank(np.delete(d,idx),np.delete(ib,idx))
                    mi = int(mg>thresholds[m]) if not cal else ''
                r.update({name+'_ms':lag,name:ref,name+'_credit':credit,
                          name+'_masked_gap':mg,name+'_masked_issue':mi})
            if m=='spectrum' and stage=='later':
                prior = hold[stamp,i]
                assert all(str(r[v])==prior[k] for v,k in
                           [('fixed','fixed0'),('local','local0'),('best','best'),('issued','issued'),
                            ('fixed_ms','fixed_ms'),('local_ms','local_ms'),('candidates','candidates')])
            if m=='spectrum' and stage!='later' and r['fixed']!='':
                old = prev[stage,n,i]
                assert int(old['winner'])==winner and int(old['reference'])==r['fixed']
                assert float(old['credit'])==r['fixed_credit'] and int(old['candidates'])==len(ib)
                if not cal:
                    assert int(old['issued'])==r['issued'] and int(old['masked_issue'])==r['fixed_masked_issue']
            rows.append(r)
    if not cal:
        count = sum(r['issued'] for r in rows if r['method']=='spectrum')
        for m in methods:
            quota([r for r in rows if r['method']==m],count)
    return rows


def report(label,data):
    print(label)
    for clock in ('fixed','local'):
        for method in methods:
            sub = [r for r in data if r['method']==method]
            linked = [r for r in sub if r[clock]!='']
            no = [r for r in sub if r[clock]=='']
            same = [r for r in linked if r['best']==r[clock]]
            issued = sum(r['issued'] for r in sub)
            agree = sum(r['issued'] for r in same)
            outside = sum(r['issued'] for r in no)
            masked = sum(r[clock+'_masked_issue'] for r in linked)
            rates = [(a/b if b else np.nan) for a,b in
                     ((agree,issued),(agree,len(linked)),(outside,len(no)),(masked,len(linked)))]
            print(clock,method,len(sub),len(linked),sum(r[clock+'_credit'] for r in linked),
                  issued,agree,outside,masked,sum(r['matched'] for r in sub),
                  sum(r['matched'] for r in same),np.round(rates,4))


data = []
thresholds = {}
for stage,manifest in [('calibration',first/'id-externalpanel-hashes.txt'),
                       ('next',second/'id-hydroblind-hashes.txt'),
                       ('later',later/'id-hydrohold-hashes.txt')]:
    by_stamp = {}
    for line in manifest.read_text().splitlines():
        filename,digest = line.split()
        checked(root/filename,digest)
        by_stamp.setdefault(filename[6:-4],{})[int(filename[3:5])] = root/filename
    records = []
    for stamp,paths in sorted(by_stamp.items()):
        records.extend(panel(stage,stamp,min(paths),paths,thresholds))
    if stage=='calibration':
        for m in methods:
            values = [r['fixed_masked_gap'] for r in records if r['method']==m and r['fixed']!='']
            assert len(values)==32
            thresholds[m] = float(np.quantile(values,.95,method='higher'))
            print('threshold',m,round(thresholds[m],9))
        assert np.isclose(thresholds['spectrum'],.20457400070136805,atol=1e-12,rtol=0)
        thresholds['spectrum'] = .20457400070136805
        for r in records:
            r['matched'] = ''
    else:
        if stage=='later':
            assert len(records)==3*len(hold)
        else:
            assert sum(r['fixed']!='' for r in records)==3*93
        print(stage,'clock method queries linked top issued agree outside masked matched matched_agree',
              'rates(precision recovery outside masked)')
        for stamp in [*sorted(by_stamp),'20240512','20240613']:
            report(stamp,[r for r in records if r['stamp'].startswith(stamp)])
    data.extend(records)
with (here/'id-phasebank-decisions.csv').open('w') as f:
    out = csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n')
    out.writeheader()
    out.writerows(data)
