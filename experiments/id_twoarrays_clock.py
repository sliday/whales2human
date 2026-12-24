"""Exploratory lag diagnostic restricted to the first file pair per date."""
import csv
from pathlib import Path
import sys
import numpy as np


def scan(a, b):
    # Union of qualifying integer lags separately for each anchor.
    delta = np.zeros(180002, int)
    for t in a:
        d = (b-t)*1000
        d = d[abs(d) <= 90005.0000001]
        if not len(d):
            continue
        lo = np.maximum(0, 90000+np.ceil(d-5.0000001).astype(int))
        hi = np.minimum(180000, 90000+np.floor(d+5.0000001).astype(int))
        np.add.at(delta, lo[np.r_[True, lo[1:] > hi[:-1]]], 1)
        np.add.at(delta, hi[np.r_[lo[1:] > hi[:-1], True]]+1, -1)
    score = np.cumsum(delta)[:-1]
    tied = np.flatnonzero(score == score.max())-90000
    return tied[np.argmin(abs(tied))], score.max(), score[88000:92001].max()


if __name__ == '__main__':
    folder = Path(sys.argv[1])
    seen = set()
    with Path(__file__).with_name('id-twoarrays.csv').open() as f:
        for r in csv.DictReader(f):
            day = r['first'].split('.')[1][:8]
            if day in seen:
                continue
            seen.add(day)
            with np.load(folder/(Path(r['first']).stem+'.npz')) as x:
                a = x['times']
            with np.load(folder/(Path(r['second']).stem+'.npz')) as y:
                b = y['times']-int(r['offset'])
            a = a[a < 60]
            print(day, len(a), *scan(a, b))
