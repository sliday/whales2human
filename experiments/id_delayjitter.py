"""Audit signed cut shifts with original pairing, integer and hybrid controls."""
import csv
from collections import Counter
import hashlib
from pathlib import Path
from statistics import median, mean
import sys

import numpy as np
from scipy import signal
import soundfile as sf

HERE = Path(__file__).resolve().parent
first, pilot, first_root, pilot_root, code = map(Path, sys.argv[1:])
script = code / 'id_delayties.py'
if hashlib.sha256(script.read_bytes()).hexdigest() != 'a24fd4e78cf7c5936aebf2c7d4fc2551da4963d33d67b6b242eec643e4e57282':
    raise ValueError(script)
sys.path.insert(0, str(code.resolve()))
import id_delayties as source

pairs = source.checked(code / 'id-delayties-scores.csv', '1fcaaf9d32124536caaa9538446d24e301efbce88bd7f1b033d5341c4de4dd8f')


def estimate(x, t):
    if t < 72 or t+72 > len(x):
        raise ValueError(t)
    a = x[t-64:t+64, 0]
    b = np.lib.stride_tricks.sliding_window_view(x[t-72:t+72, 1], 128)
    rho = (b @ a) / np.maximum(1e-20, np.linalg.norm(a)*np.linalg.norm(b, axis=1))
    i = int(rho.argmax())
    return i-8, source.refine(rho, i)[0]


def assign(data, early, pair):
    a, b = [median(data[t] for t in train) for train in early]
    u, v = map(data.get, pair)
    if abs(a-b) <= source.EPS:
        return .5
    return source.credit((abs(u-b)-abs(u-a))+(abs(v-a)-abs(v-b)))


def category(delta, offset):
    if abs(delta) > 1:
        return 'jump'
    if delta:
        return 'one'
    return 'fraction' if abs(offset) > source.EPS else 'stable'


def report(name, rows):
    daily = sorted({r['date'] for r in rows})
    def avg(field):
        return mean(mean(r[field] for r in rows if r['date'] == d) for d in daily)
    counts = Counter(r['reason'] for r in rows)
    transitions = Counter((r['base'], r['both']) for r in rows)
    print(name, len(rows), *(f'{avg(k):.5f}' for k in ('base', 'integer', 'both', 'offset', 'coarse')),
          'gain', round(avg('both')-avg('integer'), 6), dict(counts),
          'no_peak_change_flips', sum(r['reason'] != 'same' and not r['peak_change'] for r in rows),
          'WLT_to_WLT', *('/'.join(str(transitions[(i,j)]) for j in (1, 0, .5)) for i in (1, 0, .5)))


out, marks = [], []
for panel, folder, root, digest in [
    ('channelcheck', first, first_root, '49dbaee7947871d3cac8b937578d8ec59dd616494d4ae4b8bc791c8508a3fb02'),
    ('delayreplicate', pilot, pilot_root, 'f0238a11d1d72b39e3ed0b8f8e1d5bc10789297ca85482922e2ec8bf682d8fd9')
]:
    records = source.checked(folder / f'id-{panel}-marks.csv', digest)
    hashes = dict(l.split() for l in (folder / f'id-{panel}-prefixes.sha256').read_text().splitlines())
    for name in sorted({p['file'] for p in pairs if p['panel'] == panel}):
        rows = [r for r in records if r['file'] == name]
        locked = [p for p in pairs if p['file'] == name]
        path = root / (name+'.prefix')
        frozen, _ = source.extract(path, hashes[name], rows)
        with sf.SoundFile(path) as f:
            x = signal.sosfiltfilt(source.SOS, f.read(240000)[:, 2:], axis=0)
        early = [[int(r['sample']) for r in rows if r['early']=='1' and int(r['group'])==g] for g in (0,1)]
        train = early[0]+early[1]
        late = [int(p[k]) for p in locked for k in ('sample0','sample1')]
        samples = train + late
        base = {t: frozen[t][1] for t in samples}
        old = {t: frozen[t][0] for t in samples}
        date = name[8:16]
        for shift in (-8, 8):
            shifted = {t: estimate(x, t+shift) for t in samples}
            integer = {t: shifted[t][0] for t in samples}
            offset = {t: old[t]+shifted[t][1] for t in samples}
            coarse = {t: integer[t]+(base[t]-old[t]) for t in samples}
            both = {t: sum(shifted[t]) for t in samples}
            for t in samples:
                marks.append(dict(panel=panel, date=date, shift=shift, sample=t, half='early' if t in train else 'late',
                                  old=old[t], new=integer[t], before=base[t], after=both[t],
                                  change=category(integer[t]-old[t], offset[t]-base[t])))
            for p in locked:
                pair = [int(p[k]) for k in ('sample0', 'sample1')]
                if assign(old, early, pair) != float(p['integer']) or assign(base, early, pair) != float(p['refined']):
                    raise ValueError(p)
                b, i, o, c, j = [assign(v, early, pair) for v in (base, integer, offset, coarse, both)]
                reason = 'same' if b == j else {(True, True): 'either', (True, False): 'offset',
                         (False, True): 'coarse', (False, False): 'joint'}[o == j, c == j]
                out.append(dict(panel=panel, date=date, shift=shift, sample0=pair[0], sample1=pair[1],
                                base=b, integer=i, offset=o, coarse=c, both=j, reason=reason,
                                peak_change=int(any(old[t] != integer[t] for t in train+pair))))
    for shift in (-8, 8):
        current = [r for r in out if r['panel']==panel and r['shift']==shift]
        print(panel, shift, 'n base integer both offset coarse')
        for h in ('early', 'late'):
            print(h, dict(Counter(r['change'] for r in marks if r['panel']==panel and r['shift']==shift and r['half']==h)))
        report('all', current)
        for d in sorted({r['date'] for r in current}):
            report(d, [r for r in current if r['date']==d])
            report('omit_'+d, [r for r in current if r['date']!=d])

for suffix, data in [('marks', marks), ('scores', out)]:
    with (HERE / f'id-delayjitter-{suffix}.csv').open('w') as f:
        writer = csv.DictWriter(f, fieldnames=data[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(data)
