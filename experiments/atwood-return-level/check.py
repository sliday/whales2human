"""Independent score with native int16 differences, no Hilbert transform and no replay.py imports."""
import argparse,csv,json,wave
from pathlib import Path
import numpy as np
from scipy.ndimage import uniform_filter1d, maximum_filter1d
from scipy.io import loadmat
from inputs import S01,S06,S19,inventory,retrieve
KEY={**dict(zip(range(1392,1397),range(5119,5124))),
     **dict(zip(range(1408,1416),range(5135,5143)))}

def samples(p):
    with wave.open(str(p)) as f:
        if (f.getframerate(),f.getnchannels(),f.getsampwidth())!=(120000,2,2):raise ValueError('WAV format')
        return np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').reshape(-1,2)

def energy(y):
    x=y.astype(float);d=np.diff(x,axis=0,prepend=x[[0]])
    return np.sqrt(np.maximum(0.,uniform_filter1d(d*d,24,axis=0,mode='nearest')))

def check(data):
    retrieve(data,inventory(data));by={}
    with (data/S19).open(newline='') as f:
        for v in csv.DictReader(f):
            if v['Tag']=='sw061b' and v['REC']=='sw061b001_7223':
                by[int(v['codaNUM2018'])]=v
    which={c:by[k] for c,k in KEY.items()}
    first=which[1395];last=which[1396]
    assert first['IDN']==last['IDN']=='5586' and first['Name']==last['Name']=='ATWOOD'
    # Recover all original marked roles in time order, not just the proposed pick from the reannotation.
    with (data/S01).open(newline='') as f:
        original=[r for r in csv.DictReader(f) if r['REC']==first['REC']]
    bound=sorted([(float(v['TsTo']),v['Whale']) for v in original if
                  float(first['TsTo'])-.0001<=float(v['TsTo'])<=float(last['TsTo'])+.0001])
    assert [w for _,w in bound]==['1']+['2']*8+['1']
    per={}
    for c in KEY:
        a=samples(data/f'S07/{c}.wav');en=energy(a)
        per[c]=dict(n=len(a),start=en[59760:60241].max(axis=0))
    ref=np.vstack([per[k]['start'] for k in (1392,1393,1394,1395)]).min(axis=0)
    inside={};unmasked={}
    for c in range(1408,1416):
        r=which[c];pulses=.5+np.cumsum([0]+[float(r[f'ICI{k}']) for k in range(1,int(r['nClicks']))])
        y=samples(data/f'S07/{c}.wav');q=np.min(maximum_filter1d(energy(y),13,axis=0)/ref,axis=1)
        i=int(np.floor((pulses[0]-.002)*120000));j=int(np.ceil((pulses[-1]+.002)*120000))
        inside[c]=float(max(q[i:j]));ds=np.arange(i,j)/120000
        keep=np.min(abs(ds[:,None]-pulses[None,:]),axis=1)>.008;unmasked[c]=float(max(q[i:j][keep]))
    # The two source streams share a contiguous block bit-for-bit on the correct clock.
    v=np.ascontiguousarray(samples(data/'S07/1415.wav')).view('V4').ravel()
    w=np.ascontiguousarray(samples(data/'S07/1396.wav')).view('V4').ravel()
    # Match a 4-ms interior sequence; find an offset first, then verify *every* common sample.
    substart=10000;fragment=w[substart:substart+480].tobytes();n=v.tobytes().find(fragment)
    if n<0 or n%4:raise ValueError('No sample-aligned shared raw fragment')
    delta=n//4-substart;ex=min(len(v)-delta,len(w))
    if not np.array_equal(v[delta:delta+ex],w[:ex]):raise ValueError('Different PCM at joining offset')
    t=float(which[1415]['TsTo']);pressure=loadmat(data/S06,squeeze_me=True,variable_names=['p','fs'])
    z=pressure['p'];fs=int(pressure['fs']);assert fs==10
    surf=np.flatnonzero(z[round(t*fs):]<10)[0]/fs
    assert 56<surf<58 and all(x<.5 for k,x in inside.items() if k!=1415) and inside[1415]>1
    return dict(seconds_between_wearer_starts=bound[-1][0]-bound[0][0],roles='1 '+('2 '*8)+'1',
                checked_seven=7,derivative_whole=inside,away_from_marks=unmasked,
                sample_lag=delta,identical_samples=ex,seconds_to_10m=surf)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('data',type=Path);a=p.parse_args()
    print(json.dumps(check(a.data),indent=2))
