"""Timing and source-count checks on an external glider figure."""
from collections import Counter
import hashlib
from io import BytesIO
from itertools import combinations
from pathlib import Path
import random
from statistics import mean
import sys

import numpy as np
from PIL import Image
import pymupdf
from scipy import ndimage

SHA = '86f38fdd7b2184b583e3cb8eb38c6505adfd50d1085916cdada7d62a97340fed'
PALETTE = dict(red='100', green='010', blue='001', cyan='011',
               magenta='101', yellow='110', black='000')
EPS = 1e-12
SEC = 3/577  # 0..3 s frame at x=127..704


def groups(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == SHA
    with pymupdf.open(path) as paper:
        pic, = [v for v in paper[11].get_images() if v[2:4] == (1500, 577)]
        pixels = np.array(Image.open(BytesIO(paper.extract_image(pic[0])['image'])))
    image = pixels[21:436, 128:704].astype(int)
    out = {}
    for name, bits in PALETTE.items():
        rgb = 255*np.array(list(map(int, bits)))
        labels, _ = ndimage.label(np.max(abs(image-rgb), axis=2) < 90)
        positions = []
        for j, (y, x) in enumerate(ndimage.find_objects(labels), 1):
            if np.count_nonzero(labels[y, x] == j) > 20:
                positions.append(((x.start+x.stop-1)/2+1)*SEC)
        out[name] = sorted(positions)
    assert sum(map(len, out.values())) == 37 and all(out.values())
    return out


def period(seq):
    if len(seq) < 3:
        return
    a, b, c = seq[-3:]
    p = (c-a)/2
    if .30-EPS <= min(b-a, c-b) and max(b-a, c-b) <= min(1.5, 1.2*p)+EPS:
        return p


def score(tracks, show=False):
    trials, reasons = [], Counter()
    for b, marks in tracks.items():
        for i, t in enumerate(marks):
            p = period(marks[:i+1])
            if p is None:
                reasons['history'] += 1
                continue
            if t+1.2*p > 3+EPS:
                reasons['edge'] += 1
                continue
            issue = t+.03
            donors = {}
            for a, times in tracks.items():
                if a == b:
                    continue
                prev = [s for s in times if s <= issue+EPS]
                q = period(prev)
                if q is not None and issue-prev[-1] <= q+EPS:
                    donors[a] = (prev[-1], q)
            if not donors:
                reasons['no donor'] += 1
                continue

            def flag(phase):
                return any(issue+EPS < u+(n+phase)*q and abs(u+(n+phase)*q-t-p) <= .025+EPS
                           for u, q in donors.values() for n in (1, 2))

            hit, control = flag(0), flag(.5)
            miss = not any(.8*p-EPS <= u-t <= 1.2*p+EPS for u in marks[i+1:])
            base = .10 + abs(t-2*marks[i-1]+marks[i-2])/(2*p)
            trials.append((hit, miss, base, control))
            if show:
                print(b, i+1, f't {t:.4f} P {p:.4f} base {base:.4f}',
                      'A', ','.join(donors), 'flag', int(hit), 'miss', int(miss),
                      'half', int(control))
    n = len(trials)
    flags = sum(r[0] for r in trials)
    if show:
        print('excluded', dict(reasons))
        for val in (True, False):
            sub = [m for f, m, *_ in trials if f == val]
            print('flag', int(val), 'misses', sum(sub), 'of', len(sub))
    if not n:
        return (0, 0, float('nan'), float('nan'), float('nan'))
    return (n, flags, *(mean((m-p-.20*(f if mode == 1 else h if mode else 0))**2
                             for f, m, p, h in trials) for mode in range(3)))


def bound(all_marks):
    return max(sum(t <= x < t+.30 for x in all_marks) for t in all_marks)


def check(tracks):
    def fmt(row):
        n, flags, base, cue, half = row
        return f'{n} {flags} {base:.6f} {cue:.6f} {half:.6f}'

    all_marks = sorted(t for row in tracks.values() for t in row)
    print('marks', {k: len(v) for k, v in tracks.items()}, 'bound', bound(all_marks))
    for k, v in tracks.items():
        print('shortest', k, f'{min(np.diff(v)):.5f}')
    print('N flagged history cue half')
    print('primary', fmt(score(tracks, True)))
    for k in tracks:
        reduced = {j: v for j, v in tracks.items() if j != k}
        print('omit', k, fmt(score(reduced)))
    for a, b in combinations(tracks, 2):
        fewer = tracks.copy()
        fewer[a] = sorted(fewer[a]+fewer.pop(b))
        print('merge', a, b, f'min {min(np.diff(fewer[a])):.5f}', fmt(score(fewer)))
    rng = random.Random(43138)
    stats, bounds = Counter(), Counter()
    for _ in range(999):
        new = {k: sorted(t+rng.uniform(-2, 2)*SEC for t in v) for k, v in tracks.items()}
        n, flags, base, update, half = score(new)
        bounds[bound([x for r in new.values() for x in r])] += 1
        stats['scored'] += n > 0
        stats['support'] += min(flags, n-flags) >= 4
        stats['gain'] += update < base-1e-10
        stats['both'] += update <= min(base, half)-.01
    print('jitter', dict(stats), 'bounds', dict(bounds))


if __name__ == '__main__':
    check(groups(Path(sys.argv[1])))
