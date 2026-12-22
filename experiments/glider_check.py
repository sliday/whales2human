"""Check the panel using exact timing inequalities and another marker estimator."""
from collections import Counter
from fractions import Fraction as F
import io
from pathlib import Path
import sys

import numpy as np
from PIL import Image
import pymupdf
from scipy import ndimage

from .glider import groups, PALETTE, score

UNIT = F(3, 577)
MINIMUM = F(3, 10)


def centroids(path):
    with pymupdf.open(path) as book:
        data = book.extract_image(268)['image']
    x = np.asarray(Image.open(io.BytesIO(data)), dtype=float)[22:432, 130:700]
    centres = {}
    for key, bits in PALETTE.items():
        rgb = 255*np.asarray(list(map(int, bits)))
        mask = np.linalg.norm(x-rgb, axis=2) < 70
        regions, n = ndimage.label(mask, np.ones((3, 3)))
        keep = np.flatnonzero(np.bincount(regions.ravel())[1:] > 20)+1
        points = ndimage.center_of_mass(mask, regions, keep)
        centres[key] = sorted((3+j)*float(UNIT) for i, j in points)
    return centres


def verify(labels):
    def projected(seq):
        if len(seq) < 3:
            return
        a, b, t = seq[-3:]
        p = (t-a)/2
        if min(t-b, b-a) >= MINIMUM and max(t-b, b-a) <= min(3*F(1, 2), 6*p/5):
            return t+p

    results = []
    for k, times in labels.items():
        for i, t in enumerate(times):
            b = projected(times[:i+1])
            if not b or t+6*(b-t)/5 > 3:
                continue
            issued = t+F(3, 100)
            differences = []
            for other, seq in labels.items():
                if k == other:
                    continue
                prev = [v for v in seq if v <= issued]
                next_time = projected(prev)
                if next_time and next_time >= issued:
                    for u in (next_time, next_time*2-prev[-1]):
                        if u > issued:
                            differences.append((abs(u-b), other))
            if not differences:
                continue
            miss = all(5*abs(s-b) > b-t for s in times[i+1:])
            distance, other = min(differences)
            flag = distance <= F(1, 40)
            results.append((int(flag), int(miss)))
            if flag:
                print(k, i+1, other, 'distance ms', f'{float(distance*1000):.3f}',
                      'early by pixels', (t+4*(b-t)/5-times[i+1])/UNIT)
    print('exact flags and misses', dict(Counter(results)))


def six(times):
    # Sorted times remain sorted after an optimal perturbation. Every
    # seventh mark must be at least .30 s later than the first.
    required, i, m = max((m*MINIMUM-(times[i+6*m]-v), i, m)
                         for i, v in enumerate(times)
                         for m in range(1, (len(times)-i-1)//6+1))
    radius = max(F(), required/2)
    witness = []
    for j, t in enumerate(times):
        u = max(t-radius, witness[j-6]+MINIMUM if j >= 6 else F(),
                witness[-1] if j else F())
        assert u <= t+radius and u <= 3
        witness.append(u)
    print('six-track radius pixels', radius/UNIT, 'ms', f'{float(1000*radius):.3f}',
          'binding sorted ranks', i+1, i+6*m+1)
    print('maximum marks in 300 ms',
          max(j-i+1 for i, t in enumerate(times) for j, u in enumerate(times)
              if u-t < MINIMUM))


def run(path):
    tracks = groups(path)
    exact = {k: [round(2*t/UNIT)*UNIT/2 for t in v] for k, v in tracks.items()}
    verify(exact)
    right = {k: v.copy() for k, v in exact.items()}
    right['black'][4] += UNIT
    print('black 5 right one pixel')
    verify(right)
    six(sorted(x for s in exact.values() for x in s))
    second = centroids(path)
    print('centroid counts', {k: len(v) for k, v in second.items()})
    if all(len(second[k]) == len(tracks[k]) for k in tracks):
        print('centroid N flags and scores', *(round(v, 6) for v in score(second)))
        print('largest change in pixels', round(max(abs(x-y)/float(UNIT) for k in tracks
              for x, y in zip(tracks[k], second[k])), 3))
    status = Counter()
    for k, seq in tracks.items():
        for i in range(len(seq)):
            for step in (-1, 1):
                change = {name: v.copy() for name, v in tracks.items()}
                change[k][i] = float(exact[k][i]+step*UNIT)
                n, flags, old, updated, control = score(change)
                label = 'tie' if abs(old-updated) < 1e-10 else 'gain' if old > updated else 'loss'
                status[label] += 1
                if label != 'gain':
                    print('shift', k, i+1, step, n, flags, label, f'{old:.6f} {updated:.6f}')
    print('single-pixel outcomes', dict(status))


if __name__ == '__main__':
    run(Path(sys.argv[1]))
