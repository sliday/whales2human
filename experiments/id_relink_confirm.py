"""How often do unchecked associations recur or point back?"""
from collections import Counter
import csv
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import id_relink as study
from id_relink_controls import associate


def queries(block):
    q = {k:t[(t >= 11.02) & (t < 16)] for k, t in block.items()}
    return {k:t for k, t in q.items() if len(t) >= 5}


def options(block):
    p = {k:t[(t >= 9.01) & (t < 19)] for k, t in block.items()}
    return {k:t for k, t in p.items() if len(t) >= 3}


def check(i, left, right, key, expected, minimum):
    if i >= len(left):
        return 'end'
    q = queries(left[i]).get(key)
    if q is None:
        return 'short'
    pool = options(right[i])
    if expected not in pool:
        return 'missing'
    if len(pool) < minimum:
        return 'alone'
    target = associate(q, pool)
    return 'skip' if target is None else 'same' if target == expected else 'changed'


def run(source, folder):
    ref = {(r['file'],r['window'],r['a']) for r in study.evaluate(source, folder)
           if r['state'] == 'intact'}
    rows = []
    with (source/'id-twoarrays.csv').open() as f:
        seen = set()
        for r in csv.DictReader(f):
            stamp = r['first'].split('.')[1]
            if stamp[:8] not in seen:
                seen.add(stamp[:8])
                continue
            left = list(study.series(folder, r['first'], 0))
            right = list(study.series(folder, r['second'], int(r['offset'])-51))
            for j, block in enumerate(left):
                pool = options(right[j])
                if len(pool) < 2:
                    continue
                for key, q in queries(block).items():
                    k = associate(q, pool)
                    if k is None:
                        continue
                    status = 'reference' if (stamp,j,key) in ref else 'unverified'
                    later = check(j+1, left, right, key, k, 2)
                    reverse = check(j, right, left, k, key, 1)
                    print(stamp, j, key, k, status, later, reverse)
                    rows.append((status, later, reverse))
    for group in ('reference', 'unverified'):
        for index, name in [(1,'later'), (2,'reverse')]:
            print(group, name, Counter(r[index] for r in rows if r[0] == group))


if __name__ == '__main__':
    run(*map(Path, sys.argv[1:]))
