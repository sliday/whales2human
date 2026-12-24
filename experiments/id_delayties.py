"""Refine BLE cross-correlation with locked matching and early templates."""
import csv
from collections import Counter
from hashlib import sha256
from pathlib import Path
from statistics import median, mean
import sys

import numpy as np
from scipy import signal
import soundfile as sf

HERE = Path(__file__).resolve().parent
SOS = signal.butter(4, (2000, 7500), btype='bandpass', fs=16000, output='sos')
EPS = 1e-12
METHODS = ('integer', 'refined', 'reverse', 'level')


def checked(path, expected):
    if sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def refine(rho, i):
    if i in (0, 16):
        return 0., 'edge'
    l, p, r = rho[i-1:i+2]
    curvature = l - 2*p + r
    if np.count_nonzero(rho == p) > 1 or p <= max(l, r) or curvature >= -EPS:
        return 0., 'flat'
    offset = .5*(l-r)/curvature
    if not abs(offset) <= .5:
        raise ValueError(offset)
    return float(offset), 'interior'


def extract(path, expected, rows):
    if sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(path)
    with sf.SoundFile(path) as f:
        x = f.read(240000)
        if x.shape != (240000, 4) or f.samplerate != 16000:
            raise ValueError(path)
    x = signal.sosfiltfilt(SOS, x[:, 2:], axis=0)
    by_sample, kinds = {}, Counter()
    for row in rows:
        t = int(row['sample'])
        a = x[t-64:t+64, 0]
        b = np.lib.stride_tricks.sliding_window_view(x[t-72:t+72, 1], 128)
        rho = (b @ a) / np.maximum(1e-20, np.linalg.norm(a)*np.linalg.norm(b, axis=1))
        i = int(rho.argmax())
        lag = i-8
        level = float(np.log(max(1e-20, np.sqrt(np.mean(a*a)))))
        if (lag != int(row['lag34']) or abs(rho[i]-float(row['rho34'])) > EPS or
                abs(level-float(row['log_rms3'])) > EPS):
            raise ValueError((path, t))
        delta, kind = refine(rho, i)
        kinds[kind] += 1
        by_sample[t] = (lag, lag+delta, lag-delta, level)
    return by_sample, kinds


def credit(d):
    return .5 if abs(d) <= EPS else float(d > 0)


def score(p, refs, by_sample):
    output = {}
    for i, method in enumerate(METHODS):
        a, b = refs[0][i], refs[1][i]
        x, y = [by_sample[int(p[f'sample{g}'])][i] for g in (0, 1)]
        dx, dy = abs(x-b)-abs(x-a), abs(y-a)-abs(y-b)
        if abs(a-b) <= EPS:
            dx = dy = 0.
        output[method] = credit(dx+dy)
        output['ind_'+method] = (credit(dx)+credit(dy))/2
    for new, old in [('integer', 'delay'), ('level', 'level'),
                     ('ind_integer', 'individual_delay'), ('ind_level', 'individual_level')]:
        if output[new] != float(p[old]):
            raise ValueError((p, new))
    return output


def averages(rows):
    return {k: mean(r[k] for r in rows) for k in rows[0]}


def line(row):
    return ' '.join(f'{row[p+m]:.5f}' for p in ('', 'ind_') for m in METHODS)


def transitions(rows, start):
    return '/'.join(str(sum(r['integer'] == start and r['refined'] == v for r in rows))
                    for v in (1, 0, .5))


def main():
    first, pilot, first_root, pilot_root, pair_path = map(Path, sys.argv[1:])
    pairs = checked(pair_path, '05b1ebbb57eefc83a6ce61c09bb6b059f17c1afc1c048a3bf98576b10e4d4dc9')
    out = []
    for panel, folder, root, digest in [
        ('channelcheck', first, first_root, '49dbaee7947871d3cac8b937578d8ec59dd616494d4ae4b8bc791c8508a3fb02'),
        ('delayreplicate', pilot, pilot_root, 'f0238a11d1d72b39e3ed0b8f8e1d5bc10789297ca85482922e2ec8bf682d8fd9')
    ]:
        source = checked(folder / f'id-{panel}-marks.csv', digest)
        hashes = dict(l.split() for l in (folder / f'id-{panel}-prefixes.sha256').read_text().splitlines())
        print(panel, 'pairs tie_to_WLT win_to_WLT integer refined reverse level ind_integer ind_refined ind_reverse ind_level')
        daily, all_scores = {}, []
        for name in sorted({r['file'] for r in source}):
            rows = [r for r in source if r['file'] == name]
            values, kinds = extract(root / (name+'.prefix'), hashes[name], rows)
            refs = [list(map(median, zip(*(values[int(r['sample'])] for r in rows
                                           if r['early'] == '1' and int(r['group']) == g))))
                    for g in (0, 1)]
            date = name.split('.')[1][:8]
            print('input', date, dict(kinds), 'early integer refined medians', refs[0][:2], refs[1][:2])
            selected = []
            for p in pairs:
                if p['file'] == name and p['panel'] == panel:
                    scores = score(p, refs, values)
                    selected.append(scores)
                    out.append({**{k: p[k] for k in ('panel', 'file', 'sample0', 'sample1')},
                                **{f'lag_{g}': values[int(p[f'sample{g}'])][1] for g in (0, 1)}, **scores})
            if selected:
                daily[date] = averages(selected)
                all_scores.extend(selected)
                print(date, len(selected), transitions(selected, .5), transitions(selected, 1), line(daily[date]))
        print('all', len(all_scores), transitions(all_scores, .5), transitions(all_scores, 1), line(averages(list(daily.values()))))
        for omit in daily:
            print('omit', omit, line(averages([v for d, v in daily.items() if d != omit])))
    if len(out) != len(pairs):
        raise ValueError('lost pairs')
    with (HERE / 'id-delayties-scores.csv').open('w') as f:
        writer = csv.DictWriter(f, fieldnames=out[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(out)


if __name__ == '__main__':
    main()
