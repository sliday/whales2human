"""Refine supplied query marks on the same component signal without a rank cutoff."""
from collections import Counter, defaultdict
from pathlib import Path
from hashlib import sha256
import csv
import sys
import wave
import numpy as np
from scipy.signal import butter,find_peaks,sosfiltfilt

here = Path(__file__).parent
fs = 44100
sos = butter(4,(3000,20000),btype='bandpass',fs=fs,output='sos')


def read(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def key(r):
    return r['component'],r['second']


def index(path,digest):
    return {key(r):r for r in read(path,digest)}


def write(name,rows):
    with (here/f'id-namecenter-{name}.csv').open('w',newline='') as f:
        w = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def signal(audio,shifts,sec):
    origin = min(shifts.values())
    length = max(o-origin+len(audio[i]) for i,o in shifts.items())
    y = np.full(length,np.nan)
    for i,offset in shifts.items():
        a = offset-origin
        view = y[a:a+len(audio[i])]
        assert np.all(np.isnan(view)|(view==audio[i]))
        view[:] = audio[i]
    assert np.isfinite(y).all()
    begin = sec*fs
    x = np.pad(y/32768,882,mode='reflect')[begin:begin+fs+1764]
    z = abs(sosfiltfilt(sos,x))
    pos = find_peaks(z)[0]
    pos = pos[(pos>=882)&(pos<fs+882)]
    ranks = []
    for _ in range(13):
        b = pos[np.argmax(z[pos])]
        ranks.append(b-882)
        pos = pos[abs(pos-b)>441]
    return z[882:-882],ranks


def features(y,centers):
    seq,level = [],[]
    for t in centers:
        x = y[t-88:t+353].astype(float)/32768
        if len(x)!=441 or np.ptp(x)==0:
            raise ValueError('invalid cut')
        level.append(np.std(x))
        x -= x.mean()
        ac = np.correlate(x,x,'full')[440:]
        seq.append(abs(ac[89:221])/ac[0])
    return int(np.mean(seq,axis=0).argmax())+89,float(np.median(level))


def compare(q,b,pair):
    (l0,r0),(l1,r1) = pair
    g0,g1 = float(q['median0']),float(q['median1'])
    delta = abs(l0-g1)+abs(l1-g0)-abs(l0-g0)-abs(l1-g1)
    higher = (r0-r1)*(float(b['prior_rms0'])-float(b['prior_rms1']))
    return float((1+np.sign(delta))/2),float((1+np.sign(higher))/2)


def run(root,anchor_path,prior,bias_path):
    anchors = read(anchor_path,'5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
    q = index(prior/'id-nameref-decisions.csv','963dc7fd02467c636059507b8857ab71ee39ebb05ba58a36a381142fe4063f96')
    pool = index(prior/'id-namedaypool-peaks.csv','3e1b14af030838a13058e92a39cfff4b5d5f66213be26a1fa893cacc1b283180')
    chain = index(prior/'id-namechain-decisions.csv','b450d112eb5aba435a7f08fffe717db222d12fd5534cd2fe92973d66f648ec64')
    trace = {(key(r),r['clip'],int(r['anchor'])):r for r in read(prior/'id-namechain-marks.csv',
        'd96d9af99bf617154809636403115addf5c22988efcc9ec13e5b03c745ea8964')}
    levels = index(bias_path,'faa66cd34c527e59abaa7f6adf8fb4a1e05ec3e3e7a753bdc452613f115ed70d')
    shifts = defaultdict(dict)
    for r in anchors:
        shifts[r['component']][r['clip']] = int(r['offset'])
    audio = {}
    digest = sha256()
    for j in range(1,363):
        path = root/'S07'/f'{j}.wav'
        digest.update(sha256(path.read_bytes()).digest())
        with wave.open(str(path)) as f:
            assert (f.getframerate(),f.getsampwidth(),f.getnchannels())==(44100,2,1)
            audio[str(j)] = np.frombuffer(f.readframes(f.getnframes()),'<i2')
    if digest.hexdigest()!='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3':
        raise ValueError('S07 release mismatch')
    rows,marks = [],[]
    for k,r in q.items():
        c,s = k
        b = levels[k]
        complete = int(chain[k]['complete'])
        origin = min(shifts[c].values())
        start = origin+int(s)*fs
        z,ranks = signal(audio,shifts[c],int(s))
        assert origin==int(pool[k]['origin']) and ranks==list(map(int,pool[k]['picks'].split()))
        original,previous,local = [],[],[]
        for j in '01':
            i = r['clip'+j]
            assert i==b['clip'+j]==chain[k]['clip'+j]
            times = list(map(int,r['anchors'+j].split()))
            old = features(audio[i],times)
            assert old[0]==int(r['query'+j]) and old[1]==float(b['query_rms'+j])
            original.append(old)
            if complete:
                previous.append(features(audio[i],[int(trace[k,i,t]['center']) for t in times]))
                assert previous[-1][0]==int(chain[k]['moved'+j])
            centers = []
            for t in times:
                ref = t+shifts[c][i]-start
                assert 0<=ref<fs
                lo,hi = max(0,ref-88),min(fs-1,ref+88)
                piece = z[lo:hi+1]
                pos = int(piece.argmax())+lo
                a = t+pos-ref
                cut = audio[i][a-88:a+353]
                valid = len(cut)==441 and np.ptp(cut.astype(float))>0
                if valid:
                    centers.append(a)
                prior_center = trace[k,i,t]['center']
                marks.append(dict(component=c,second=s,clip=i,group=j,anchor=t,ref=ref,center=a,
                                  delta=pos-ref,boundary=int(lo!=ref-88 or hi!=ref+88),
                                  edge=int(pos in (lo,hi)),tie=int(sum(piece==z[pos])>1),
                                  valid=int(valid),previous=prior_center,
                                  same=int(a==int(prior_center)) if prior_center else ''))
            if len(centers)==2:
                local.append(features(audio[i],centers))
        lag,higher = compare(r,b,original)
        assert lag==float(b['lag']) and higher==float(b['higher'])
        if complete:
            assert compare(r,b,previous)[0]==float(chain[k]['moved'])
        row = dict(component=c,second=s,day=r['day'],names=r['names'],complete=complete,
                   original_lag=lag,original_higher=higher,valid=int(len(local)==2),
                   refined_lag='',refined_higher='',lag0='',lag1='',rms0='',rms1='')
        if len(local)==2:
            row['refined_lag'],row['refined_higher'] = compare(r,b,local)
            for j,(v,h) in enumerate(local):
                row[f'lag{j}'],row[f'rms{j}'] = v,h
        rows.append(row)
    assert len(rows)==20 and len(marks)==80
    write('marks',marks)
    write('decisions',rows)
    print('marks',*(f'{field}={sum(int(r[field] or 0) for r in marks)}' for field in
                    ('boundary','edge','tie','valid','same')))
    print('offset range and median absolute',min(r['delta'] for r in marks),max(r['delta'] for r in marks),
          np.median([abs(r['delta']) for r in marks]))
    for method in ('lag','higher'):
        print(method,Counter((r['original_'+method],r['refined_'+method]) for r in rows))
    for label in ['all',0,1,*sorted({r['day'] for r in rows}),*sorted({r['names'] for r in rows})]:
        sub = [r for r in rows if label in ('all',r['complete'],r['day'],r['names'])]
        paired = [r for r in sub if r['valid']]
        comp = Counter(r['component'] for r in paired)
        print(label,len(sub),len(paired),len(comp))
        for field in ('original_lag','refined_lag','original_higher','refined_higher'):
            print(field,*(sum(r[field]==v for r in paired) for v in (1,.5,0)),
                  sum(r[field] for r in paired)/len(paired) if paired else None,
                  sum(r[field]/comp[r['component']] for r in paired)/len(comp) if paired else None)


if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))
