"""Recompute recorded dB contrasts from audio with different block boundaries."""
import csv
from pathlib import Path
import sys

import numpy as np
import soundfile as sf
from scipy.signal import iirfilter, sosfilt

with Path(__file__).with_name('results.csv').open() as source:
    rows = list(csv.DictReader(source))
for name in sorted({r['file'] for r in rows}):
    with sf.SoundFile(Path(sys.argv[1]) / name) as stream:
        hz = stream.samplerate
        sos = iirfilter(4, [6000/hz, 36000/hz], btype='bandpass',
                        ftype='butter', output='sos')
        zi = np.zeros((4, 2))
        power = []
        for block in stream.blocks(blocksize=hz*5, frames=hz*450):
            filtered, zi = sosfilt(sos, block, zi=zi)
            power.extend(np.add.reduceat(filtered**2, np.arange(0, len(block), hz//1000)))
    for r in rows:
        if r['file'] != name:
            continue
        for k in range(6):
            ms = 4450 + k*75000
            if r['clock'] == 'samples':
                ms = round(ms*5/8)
            scores = []
            for j in range(4):
                start = ms - 300 + j*10000
                values = sorted(power[start:start+600])
                median = (values[299]**.5 + values[300]**.5)/2
                scores.append(10*np.log10(values[-1]/median**2))
            diff = scores[0] - sum(scores[1:])/3
            assert abs(diff-float(r['g'+str(k)])) < .000051
    print(name, 'OK')
