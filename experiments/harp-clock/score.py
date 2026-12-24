"""T-2101. Fetch and score the frozen HARP files outside the tree."""
import base64
import hashlib
import math
from pathlib import Path
import statistics
import subprocess
import sys

import numpy as np
from scipy.signal import butter, sosfilt
import soundfile as sf

BASE = 'https://storage.googleapis.com/noaa-passive-bioacoustic/'


def audio(key, size, digest, folder):
    path = folder / Path(key).name
    if not path.exists():
        subprocess.run(['curl', '-fsSL', '--retry', '3', BASE+key, '-o', path], check=True)
    with path.open('rb') as stream:
        checksum = base64.b64encode(hashlib.file_digest(stream, 'md5').digest()).decode()
    if path.stat().st_size != int(size) or checksum != digest:
        raise ValueError(f'Check download of {key}')
    return path


def measure(path):
    with sf.SoundFile(path) as f:
        rate = f.samplerate
        assert rate in (200000, 320000) and f.channels == 1
        sos = butter(4, [3000, 18000], btype='bandpass', fs=rate, output='sos')
        state = np.zeros((len(sos), 2))
        rms = []
        for _ in range(450):
            x = f.read(rate)
            assert len(x) == rate
            y, state = sosfilt(sos, x, zi=state)
            rms.append(np.sqrt(np.mean(y.reshape(1000, -1)**2, axis=1)))
    return rate, np.concatenate(rms)


def score(rms, clock):
    centers = np.rint((4450+75000*np.arange(6))*200000/clock).astype(int)
    windows = rms[centers[:, None, None] + np.arange(4)[None, :, None]*10000
                  + np.arange(-300, 300)]
    med = np.median(windows, axis=2)
    db = 20*np.log10(windows.max(axis=2)/np.maximum(med, 1e-12))
    counts = (windows > 10*med[:, :, None]).sum(axis=2)
    gains = db[:, 0]-db[:, 1:].mean(axis=1)
    # Separate scalar window lookup and calculation from the same RMS series.
    for k, gain in enumerate(gains):
        center = round((890000000+15000000000*k)/clock)
        values = []
        for lag in (0, 10000, 20000, 30000):
            w = rms[center+lag-300:center+lag+300].tolist()
            values.append(20*math.log10(max(w)/max(statistics.median(w), 1e-12)))
        assert abs(values[0]-statistics.mean(values[1:])-gain) < 1e-9
    return (db[:, 0].mean(), db[:, 1:].mean(), gains.mean(),
            (gains.sum()-gains.max())/5, counts[:, 0].sum(), counts[:, 1:].sum(),
            *gains)


if __name__ == '__main__':
    folder = Path(sys.argv[1])
    folder.mkdir(exist_ok=True, parents=True)
    print('file,rate,clock,observed,decoy,gain,omit_max,high,high_decoys,g0,g1,g2,g3,g4,g5')
    for line in Path(__file__).with_name('files.tsv').read_text().splitlines():
        path = audio(*line.split(), folder)
        rate, rms = measure(path)
        for clock in sorted({rate, 200000}):
            result = score(rms, clock)
            print(path.name, rate, 'seconds' if clock == 200000 else 'samples',
                  *(round(float(x), 4) for x in result), sep=',', flush=True)
