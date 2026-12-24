"""Download checked 16 kHz four-channel ADEON audio and detect coherent peaks."""
import csv
import hashlib
from pathlib import Path
import subprocess
import sys

import numpy as np
import soundfile as sf

ADEON = Path(__file__).resolve().parents[1] / 'adeon'
sys.path.insert(0, str(ADEON))
import lander

BASE = lander.BASE + 'adeon/audio/ble/adeon_ble_amar705.1-2-3-4.16/audio/'


def selection():
    best = {}
    with (ADEON / 'neighbours-recordings.csv').open() as stream:
        for row in csv.DictReader(stream):
            if row['deployment'] == 'ble_amar705' and int(row['ordered_pairs']) >= 6:
                name = row['recording']
                day = name[8:16]
                best[day] = max(best.get(day, ()), (int(row['ordered_pairs']), name, row['sha256']))
    return [best[day][1:] for day in sorted(best)]


def process(folder, name, digest):
    path = folder / name
    if not path.exists():
        subprocess.run(['curl', '-fsSL', '--retry', '3', BASE + name, '-o', str(path)], check=True)
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f'Unexpected SHA-256 for {name}')
    x, rate = sf.read(path, dtype='float32')
    if rate != 16000 or x.shape[1] != 4:
        raise ValueError(name)
    for suffix in ('real', 'decoy'):
        if suffix == 'decoy':
            x[:, 3] = np.roll(x[:, 3], 16000)
        d, noise = lander.detect(x.T)
        d = lander.usable(d)
        # Reject near-clipped samples in the entire cross-correlation neighbourhood.
        clipped = np.flatnonzero(np.max(abs(x), axis=1) >= .98)
        idx = np.rint(d[:, 0] * rate).astype(int)
        ok = np.searchsorted(clipped, idx - 96) == np.searchsorted(clipped, idx + 97)
        print(name, suffix, len(x), len(d), 'clipped', sum(~ok), flush=True)
        np.savez(folder / (name + '.' + suffix), d=d[ok], noise=noise, duration=len(x)/rate)


if __name__ == '__main__':
    folder = Path(sys.argv[1]).resolve()
    folder.mkdir(exist_ok=True)
    if folder.is_relative_to(ADEON.parents[1]):
        raise ValueError('Use a working directory outside the repository')
    for name, digest in selection():
        process(folder, name, digest)
