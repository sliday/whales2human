"""Third-range support only. No channel 4 scoring."""
import csv
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from scipy import signal
from scipy.optimize import linear_sum_assignment
import soundfile as sf

SOS = signal.butter(4, (2000,7500), btype='bandpass', fs=16000, output='sos')
HALF = 120000


def find(x):
    first = signal.sosfiltfilt(SOS, x[:, :2], axis=0)
    env = abs(signal.hilbert(first[:, 0]))
    threshold = 10**.6*np.repeat(np.median(env.reshape(-1,16000), axis=1), 16000)
    marks = {}
    for t in signal.find_peaks(env, height=threshold, distance=480)[0]:
        if not 72 <= t <= len(x)-72:
            continue
        a = first[t-64:t+64, 0]
        b = np.lib.stride_tricks.sliding_window_view(first[t-72:t+72, 1], 128)
        rho = (b@a)/np.maximum(1e-20, np.linalg.norm(a)*np.linalg.norm(b, axis=1))
        if max(rho) >= .6:
            marks[int(t)] = int(rho.argmax()) - 8
    return marks


def matched(x, left, right):
    if not left or not right:
        return 0
    ch3 = signal.sosfiltfilt(SOS, x[:, 2])
    def level(times):
        return np.array([20*np.log10(max(1e-20, np.sqrt(np.mean(ch3[t-64:t+64]**2)))) for t in times])
    dist = np.abs(np.subtract.outer(left, right))
    legal = (dist >= 480) & (dist <= 16000) & (abs(np.subtract.outer(level(left), level(right))) <= 3)
    penalty = 16000*(len(left)+1)
    cost = np.column_stack((np.where(legal, dist, 2*penalty), np.full((len(left),len(left)), penalty)))
    return int(sum(linear_sum_assignment(cost)[1] < len(right)))


def audit(panel, folder, root, digest):
    prefix = folder / ('id-'+panel+'-marks.csv')
    if sha256(prefix.read_bytes()).hexdigest() != digest:
        raise ValueError(prefix)
    with prefix.open() as f:
        marks = list(csv.DictReader(f))
    hashes = dict(l.split() for l in (folder / f'id-{panel}-prefixes.sha256').read_text().splitlines())
    ranges = {l[:8]: list(map(int, l.split()[1:3])) for l in
              (folder / f'id-{panel}-results.txt').read_text().splitlines() if l[:8].isdigit() and len(l.split()) >= 15}
    for name in sorted({m['file'] for m in marks}):
        path = root / (name+'.prefix')
        if sha256(path.read_bytes()).hexdigest() != hashes[name]:
            raise ValueError(path)
        with sf.SoundFile(path) as f:
            x = f.read(240000)
            if f.samplerate != 16000 or x.shape != (240000, 4):
                raise ValueError(path)
        date = name[8:16]
        start = ranges[date]
        allmarks = find(x)
        selected = {t: (k,g) for t,k in allmarks.items() for g,b in enumerate(start) if b <= k <= b+1}
        if selected != {int(m['sample']):(int(m['lag12']),int(m['group'])) for m in marks if m['file']==name}:
            raise ValueError('original group mismatch')
        known = [t for t in selected if t >= HALF]
        other = [t for t in allmarks if t >= HALF and t not in selected]
        far = {k for k in range(-8,9) if all(abs(k-b) >= 2 for s in start for b in (s,s+1))}
        remote = [t for t in other if allmarks[t] in far]
        interior = [t for t in remote if abs(allmarks[t]) != 8]
        candidates = []
        eligible = set()
        for b in range(-7,7):
            if {b,b+1} <= far:
                times = [t for t,k in allmarks.items() if b <= k <= b+1]
                late = [t for t in times if t >= HALF]
                n = len(times)-len(late)
                if times:
                    candidates.append(f'{b}:{n}/{len(late)}')
                if min(n,len(late)) >= 2:
                    eligible.update(late)
        print(date, *start, len(known), len(other), len(remote), len(interior),
              len(eligible), matched(x,sorted(eligible),known), ','.join(candidates) or '-')


a, b, x, y = map(Path, sys.argv[1:])
print('date bin0 bin1 late_inside outside separated interior supported matched populated_bins_start:early/late')
audit('channelcheck', a, x, '49dbaee7947871d3cac8b937578d8ec59dd616494d4ae4b8bc791c8508a3fb02')
audit('delayreplicate', b, y, 'f0238a11d1d72b39e3ed0b8f8e1d5bc10789297ca85482922e2ec8bf682d8fd9')
