"""Audit whether the released heading is in the tilted magnetometer's frame."""
import csv
import hashlib
from pathlib import Path
import sys
import numpy as np
from scipy.io import loadmat

def audit(path):
    d = loadmat(path, squeeze_me=True, variable_names=['head', 'Aw', 'Mw'])
    a, m, h = (np.array(d[k], dtype=float) for k in ('Aw', 'Mw', 'head'))
    up = a / np.linalg.norm(a, axis=1)[:, None]
    north = m - up * (m * up).sum(axis=1)[:, None]
    reconstructed = np.arctan2(np.cross(up, north)[:, 0], north[:, 0])
    errors = abs(np.degrees(np.angle(np.exp(1j * (reconstructed - h)))))
    valid = np.isfinite(errors)
    dip = np.degrees(np.arcsin((m * up).sum(axis=1) / np.linalg.norm(m, axis=1)))
    q = np.nanquantile(dip, [.25, .50, .75])
    return [path.name, len(h), valid.sum(), '%.8g' % errors[valid].max(),
            '%.3f' % q[1], '%.3f' % (q[2] - q[0]), hashlib.sha256(path.read_bytes()).hexdigest()]

if __name__ == '__main__':
    data_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('data')
    out = csv.writer(sys.stdout, lineterminator='\n')
    out.writerow(['filename','rows','valid','max_error_deg','median_dip_deg','dip_iqr_deg','sha256'])
    with Path(__file__).with_name('inputs19.csv').open(encoding='utf-8') as f:
        for row in csv.DictReader(f):
            if row['filename'].endswith('.mat'):
                result = audit(data_dir / row['filename'])
                if result[-1] != row['sha256']:
                    raise ValueError(f'Unexpected file {result[0]}')
                out.writerow(result)
