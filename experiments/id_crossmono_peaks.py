"""Initial #1060 peak rule applied to each hydrophone separately."""
from pathlib import Path
import csv
import sys
import hashlib
import numpy as np
from scipy.signal import find_peaks
import soundfile as sf

FS = 16000


def extract(raw, listener):
    _, env = listener.preprocess_bandpass_env(raw)
    score = np.zeros_like(env)
    ratio = 10**(8/20)
    for begin in range(0, len(raw), 2*FS):
        block = env[begin:begin+2*FS]
        med = np.float32(np.median(block))
        mad = np.float32(float(np.median(abs(block-float(med))))*1.4826+1e-12)
        keep = (block > med+ratio*mad) & (block/(med+1e-12) >= ratio)
        score[begin:begin+len(block)] = np.where(keep, block, 0)
    peaks = find_peaks(score, distance=round(FS*.012))[0]
    peaks = peaks[(peaks >= 80) & (peaks+80 < len(raw))]
    seconds = peaks//FS
    selected = []
    for second in np.unique(seconds):
        ids = peaks[seconds == second]
        selected.extend(ids[np.argsort(-env[ids], kind='stable')[:8]])
    return peaks/FS, np.sort(selected)/FS


def run(src, study, audio, folder):
    sys.path.insert(0, str(src.resolve()))
    import adeon_listener
    with (study/'id-relink.csv').open() as f:
        selected = {r['file'] for r in csv.DictReader(f) if r['state']=='intact'}
    folder.mkdir(exist_ok=True, parents=True)
    with (src/'id-twoarrays.csv').open() as f:
        for r in csv.DictReader(f):
            stamp = r['first'].split('.')[1]
            if stamp not in selected:
                continue
            path = audio/r['second']
            assert hashlib.sha256(path.read_bytes()).hexdigest() == r['second_sha256']
            x, fs = sf.read(path, dtype='float32')
            assert fs == FS and x.shape[1] == 4
            (a, _), (b, sparse) = [extract(x[:, i].copy(), adeon_listener) for i in [0, 1]]
            np.savez(folder/(stamp+'.npz'), ch1=a, ch2=b, sparse=sparse)
            print(stamp, len(a), len(b), flush=True)


if __name__ == '__main__':
    run(*map(Path, sys.argv[1:]))
