"""Use only crop IDs, shifts and component membership to freeze all peaks."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import csv
import sys
import wave
import numpy as np
from scipy.signal import butter,find_peaks,sosfiltfilt

here = Path(__file__).parent.resolve()
fs = 44100
sos = butter(4,(3000,20000),btype='bandpass',fs=fs,output='sos')
frozen = here/'id-namedaypool-peaks.csv'


def read(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def anchors(path):
    return read(path,'5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')


def write(path,rows):
    with path.open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def extract(root,table):
    digest = sha256()
    for i in range(1,363):
        digest.update(sha256((root/'S07'/f'{i}.wav').read_bytes()).digest())
    if digest.hexdigest()!='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3':
        raise ValueError('S07 release mismatch')
    crop = defaultdict(dict)
    for r in anchors(table):
        crop[int(r['component'])][r['clip']] = int(r['offset'])
    assert len(crop)==173
    for comp,shifts in sorted(crop.items()):
        origin = min(shifts.values())
        out = bytearray()
        for i,start in sorted(shifts.items(),key=lambda z:z[1]):
            with wave.open(str(root/'S07'/f'{i}.wav')) as f:
                assert (f.getframerate(),f.getsampwidth(),f.getnchannels())==(fs,2,1)
                pcm = f.readframes(f.getnframes())
            a = 2*(start-origin)
            assert a<=len(out)
            overlap = min(len(out)-a,len(pcm))
            assert out[a:a+overlap]==pcm[:overlap]
            out.extend(pcm[overlap:])
        x = np.frombuffer(out,dtype='<i2').astype(float)/32768
        for s in range(len(x)//fs):
            a,b = s*fs-882,(s+1)*fs+882
            lo,hi = max(a,0),min(b,len(x))
            y = np.pad(x[lo:hi],(lo-a,b-hi),mode='reflect')
            z = abs(sosfiltfilt(sos,y))
            pos = find_peaks(z)[0]
            pos = pos[(pos>=882)&(pos<882+fs)]
            picks = []
            for p in pos[np.argsort(-z[pos],kind='stable')]:
                if all(abs(p-q)>441 for q in picks):
                    picks.append(p)
                    if len(picks)==13:
                        break
            yield dict(component=comp,origin=origin,second=s,left=lo-a,right=b-hi,
                       clipped=int(abs(y[882:-882]).max()>=.999),short=int(len(picks)<13),
                       picks=' '.join(str(p-882) for p in picks),heights=' '.join(str(z[p]) for p in picks))


if __name__=='__main__':
    data = list(extract(*map(Path,sys.argv[1:])))
    assert len(data)==257
    write(frozen,data)
