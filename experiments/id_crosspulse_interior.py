"""Interior panel replay using the original paired-peak and control code."""
import csv
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import id_crosspulse as primary
import id_crosspulse_local as local
import adeon_listener
import id_crossmono_peaks as peaks
import id_peakquality_data as quality
quality.listener = adeon_listener


def prepare(folder,cache):
    ids,dates = [],[]
    for name in ('id-twoarrays.csv','id-lagtag-interior.csv'):
        with (HERE/name).open() as f:
            entries = [(r[k],r[k+'_sha256']) for r in csv.DictReader(f)
                       for k in ('first','second')]
        dates.append({n.split('.')[1][:8] for n,_ in entries})
        ids.extend(entries)
    if (dates[0]&dates[1] or len(entries)!=92 or len({h for _,h in ids})!=132
            or len({n for n,_ in ids})!=132):
        raise ValueError('Check manifests')
    cache.mkdir(parents=True,exist_ok=True)
    for name,digest in entries:
        out = cache/(digest+'.npz')
        if out.exists():
            continue
        path = folder/name
        if sha256(path.read_bytes()).hexdigest()!=digest:
            raise ValueError(name)
        data,fs = sf.read(path,dtype='float32')
        if fs!=16000 or data.shape[1]!=4:
            raise ValueError(name)
        raw = data[:,1].copy()
        del data
        dense,_ = peaks.extract(raw,adeon_listener)
        v = np.concatenate(list(quality.features(raw,dense)))
        parts = np.split(np.arange(len(dense)),np.flatnonzero(np.diff(np.floor(dense)))+1)
        keep = np.sort(np.concatenate([g[np.argsort(-v[g,0],kind='stable')[:8]] for g in parts]))
        np.savez(out,t=dense[keep],v=v[keep][:,[0,*range(5,17)]])


def interior(cache,r,k):
    with np.load(cache/(r[k+'_sha256']+'.npz')) as z:
        return z['t'],z['v']


if __name__=='__main__':
    folder,cache = map(Path,sys.argv[1:])
    prepare(folder,cache)
    primary.run(cache,interior)
    rows = list(local.compare(cache,interior))
    primary.save('interior-local-results',list(local.summaries(rows)))
