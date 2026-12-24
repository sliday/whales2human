"""Paired BLE alignments without opening the correctness ledger."""
from pathlib import Path
import csv
import hashlib
import json
import sys
import numpy as np
from scipy import signal
import soundfile as sf

HERE = Path(__file__).resolve().parent
SOS = signal.butter(4,(2000,7200),fs=16000,btype='bandpass',output='sos')


def checked(path,digest):
    if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    return path


def read(folder,rec,k):
    path = checked(folder/rec[k],rec[k+'_sha256'])
    with sf.SoundFile(path) as f:
        if f.channels!=4 or f.samplerate!=16000:
            raise ValueError(path)
        return f.read()[:,1].copy()


def band(x,t):
    v = x[t-800:t+800]
    if len(v)!=1600:
        raise ValueError(t)
    return signal.sosfiltfilt(SOS,v)


def align(a,b,t,predicted,chosen,reference):
    x = band(a,t)[768:928]
    x = x-x.mean()
    w = np.lib.stride_tricks.sliding_window_view(band(b,predicted)[608:1088],160)
    w = w-w.mean(axis=1,keepdims=True)
    s = np.abs(w@x)/(np.linalg.norm(w,axis=1)*np.linalg.norm(x))
    i = int(s.argmax())
    if not np.isfinite(s).all() or abs(s[i]-reference)>1e-8 or abs(chosen-predicted)>160:
        raise ValueError((t,predicted))
    return predicted+i-160-chosen,int(i in (0,320)),int(sum(s==s[i])>1)


def load(path,h):
    with checked(path,h).open() as f:
        return list(csv.DictReader(f))


def main():
    F,R,L,root = map(Path,sys.argv[1:])
    references = {}
    for p,h in [(F/'id-weakangle-decisions.csv','7dfbdad42d642d31248e6de6113a4a3ba792813ca969614780d52fda875996bf'),
                (R/'id-weakreverse-decisions.csv','34f36146f4f9391e9168f6b06ec993a44415908dddee3fc6740c3482a9d6eb8c')]:
        for row in load(p,h):
            if row['winner']:
                references[row['file'],int(row['sample']),int(row['kind']=='mask')] = float(row['winner'])
    forward = checked(HERE/'id-lagtag-windows.jsonl','972e061035e0fc9bd910ef6cd1e7d6546caa556be00b2ca6f50d79ed67a8a6d0')
    reverse = checked(R/'id-weakreverse-windows.jsonl','632bef9684a1e4065868fe932bb146c842edad2ed652b3c99d376363a2a6734d')
    lags = {}
    for file,col,sign in [(forward,'seeds',1),(reverse,'links',-1)]:
        for w in map(json.loads,file.read_text().splitlines()):
            for k,_,ms,*_ in w[col]:
                lags[sign,w['first'],w['block'],k] = sign*w['offset']*16000+ms*16
    pairs = load(L/'id-linkcycle-blind.csv','0b3302b94774840b108b3be21fe3fd8304bddfa792aafeee73b2be9b046fa0b6')
    for panel,table,folder in [('transfer','id-twoarrays.csv','dual-audio'),('interior','id-lagtag-interior.csv','dual-interior')]:
        with (HERE/table).open() as f:
            manifest = {r['first']:r for r in csv.DictReader(f)}
        for name in sorted({p['file384'] for p in pairs if p['panel']==panel}):
            rec = manifest[name]
            a,b = [read(root/folder,rec,k) for k in ('first','second')]
            for p in pairs:
                if p['file384']!=name:
                    continue
                if p['file705']!=rec['second']:
                    raise ValueError(name)
                t,u,i = (int(p[k]) for k in ('sample384','sample705','block'))
                fcenter = t+lags[1,name,i,int(p['f384'])]
                rcenter = u+lags[-1,name,i,int(p['r705'])]
                df,ef,tf = align(a,b,t,fcenter,u,references[name,t,int(p['mask384'])])
                dr,er,tr = align(b,a,u,rcenter,t,references[p['file705'],u,int(p['mask705'])])
                close = int(max(abs(df),abs(dr))<=16)
                cycle = int(abs(df+dr)<=1)
                p.update(df=df,dr=dr,total=df+dr,edges=ef+er,ties=tf+tr,close=close,cycle=cycle,accept=close*cycle)
    with (HERE/'id-pulsecycle-residuals.csv').open('w') as f:
        writer = csv.DictWriter(f, fieldnames=pairs[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(pairs)


if __name__=='__main__':
    main()
