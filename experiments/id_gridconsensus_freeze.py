"""T-2271. Select all peak samples and file-matched controls before reading any labels."""
import csv
from hashlib import file_digest
from pathlib import Path
import sys
import numpy as np
from scipy.signal import butter,find_peaks,sosfiltfilt
import soundfile as sf

here = Path(__file__).parent.resolve()
manifest = {}
for k in ('paired-opening','inputs','may-audio'):
    for line in (here/(k+'.sha256')).read_text().splitlines():
        if line.strip():
            digest,name = line.split(maxsplit=1)
            if name.startswith(('S04/','Remote/')):
                manifest[name] = digest


def checked(path,digest):
    with path.open('rb') as f:
        if file_digest(f,'sha256').hexdigest()!=digest:
            raise ValueError(path)
    return path


def write(key,rows):
    with (here/f'id-gridconsensus-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def choose(f,start,sos):
    fs = f.samplerate
    pad = fs//50
    f.seek(start-pad)
    x = f.read(fs+2*pad,always_2d=True)[:,0]
    assert len(x)==fs+2*pad
    z = abs(sosfiltfilt(sos,x))
    peaks = find_peaks(z)[0]
    peaks = peaks[(peaks>=pad)&(peaks<fs+pad)]
    picks = []
    for p in peaks[np.argsort(-z[peaks],kind='stable')]:
        if all(abs(p-q)>fs//100 for q in picks):
            picks.append(p)
            if len(picks)==13:
                break
    h = z[np.array(picks,int)]
    gaps = np.zeros(12)
    ix = np.flatnonzero(h[1:]>0)
    gaps[ix] = np.log(h[ix]/h[ix+1])
    k = int(gaps.argmax()+1)
    return {int(i)-pad+start:z[i] for i in picks[:k]},int(len(picks)<13)


def freeze(root):
    for name in sorted(manifest):
        if not name.lower().endswith(('.wav','.flac')):
            continue
        with sf.SoundFile(checked(root/name,manifest[name])) as f:
            panel = name.split('/')[0]
            fs = f.samplerate
            assert fs==(96000 if panel=='Remote' else 60000) and f.subtype=='PCM_16'
            pad = fs//50
            grids = [range(i,len(f)-fs-pad+1,fs) for i in (fs,fs//2)]
            lo = max(r[0] for r in grids)
            hi = min(r[-1]+fs for r in grids)
            assert hi>lo
            row = dict(panel=panel,file=Path(name).stem,fs=fs,frames=len(f),lo=lo,hi=hi)
            sos = butter(4,(3000,20000),btype='bandpass',fs=fs,output='sos')
            selections = {}
            for side,starts in zip(('original','shifted'),grids):
                picks = {}
                shorts = 0
                for t in starts:
                    batch,short = choose(f,t,sos)
                    picks.update(batch)
                    shorts += short
                row[side+'_seconds'] = len(starts)
                row[side+'_short'] = shorts
                row[side+'_outside'] = sum(t<lo or t>=hi for t in picks)
                selections[side] = {t:h for t,h in picks.items() if lo<=t<hi}
            quota = len(selections['original'].keys() & selections['shifted'].keys())
            row['quota'] = quota
            for side,selected in selections.items():
                # Height order encodes both choices. The first quota are the control.
                order = sorted(selected,key=lambda p:(-selected[p],p))
                row[side] = ' '.join(map(str,order))
            yield row


if __name__=='__main__':
    data = list(freeze(Path(sys.argv[1])))
    assert len(data)==60
    write('frozen',data)
    for panel in ('Remote','S04'):
        group = [r for r in data if r['panel']==panel]
        print(panel,'files',len(group),'agreed',sum(r['quota'] for r in group))
        for side in ('original','shifted'):
            print(side,'seconds short outside selected',
                  *(sum(r[side+'_'+k] for r in group) for k in ('seconds','short','outside')),
                  sum(len(r[side].split()) for r in group))
