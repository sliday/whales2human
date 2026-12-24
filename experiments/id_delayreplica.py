"""Fix disjoint late peak pairs from two pinned BLE tables before scoring."""
import csv
import hashlib
import math
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching

HERE = Path(__file__).resolve().parent
INPUTS = {
    'channelcheck': '49dbaee7947871d3cac8b937578d8ec59dd616494d4ae4b8bc791c8508a3fb02',
    'delayreplicate': 'f0238a11d1d72b39e3ed0b8f8e1d5bc10789297ca85482922e2ec8bf682d8fd9',
}


def load(panel, path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != INPUTS[panel]:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def select(rows):
    groups = [sorted((int(r['sample']), float(r['log_rms3'])) for r in rows
                     if r['early'] == '0' and int(r['group']) == g) for g in (0, 1)]
    a, b = map(np.array, groups)
    dt = np.abs(a[:, 0, None] - b[None, :, 0]).astype(int)
    db = np.abs(a[:, 1, None] - b[None, :, 1]) * 20 / math.log(10)
    legal = (dt >= 480) & (dt <= 16000) & (db <= 3)
    penalty = (len(a) + 1) * 16000
    cost = np.column_stack((np.where(legal, dt, 2 * penalty),
                            np.full((len(a), len(a)), penalty)))
    pairs = [(int(a[i, 0]), int(b[j, 0]), dt[i, j], round(db[i, j], 8))
             for i, j in zip(*linear_sum_assignment(cost)) if j < len(b)]
    check = maximum_bipartite_matching(csr_matrix(legal))
    if len(pairs) != sum(check >= 0):
        raise ValueError('cardinality')
    return len(a), len(b), legal.sum(), pairs


def main():
    print('panel file late0 late1 eligible_edges nonreused_pairs')
    with (HERE / 'id-delayreplica-pairs.csv').open('w') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['panel', 'file', 'sample0', 'sample1', 'delta_samples', 'delta_db'])
        for panel, path in zip(INPUTS, sys.argv[1:], strict=True):
            rows = load(panel, Path(path))
            counts = []
            for name in sorted({r['file'] for r in rows}):
                a, b, edges, pairs = select([r for r in rows if r['file'] == name])
                print(panel, name, a, b, edges, len(pairs))
                counts.append(len(pairs))
                writer.writerows((panel, name, *p) for p in pairs)
            print(panel, 'pairs', sum(counts), 'dates>=2', sum(n >= 2 for n in counts))


if __name__ == '__main__':
    main()
