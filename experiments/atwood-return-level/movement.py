"""Focal whale's depth before/after the incoming coda; optional other instrument, NOT a named partner.

Run after inputs.py; --both-tags --fetch additionally verifies and downloads tag C outside the repository.
"""
import argparse, json
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.ndimage import median_filter

from inputs import BASE, S06, S19, mapping, retrieve


# The interval was ~2h into the deployment: both instruments are attached then.
SECOND = 'S06/sw15_061cprh10.mat'
SECOND_FILE = {
    SECOND: ('be609b63d2a8ba9a4d7e23b41a7eacd070009fd6d3e4eaf0a24536f62df9caa2',
             'https://elsevier.digitalcommonsdata.com/public-files/datasets/msvscjgtfp/'
             'files/3c1456de-323f-4367-a277-e6e1c3156c4d/file_downloaded')
}
OFFSET = 3833.84  # published March 2 shared-sound offset in #429, tag B = tag C + OFFSET
FS = 10


def pressure(path):
    m = loadmat(path, squeeze_me=True, variable_names=['p', 'fs'])
    if m['fs'] != FS or np.ndim(m['p']) != 1:
        raise ValueError('Expected the released 10 Hz scalar pressure record.')
    return m['p']


def stays(p, threshold, seconds=10):
    inside = np.isfinite(p) & (p <= threshold)
    transitions = np.diff(np.r_[False, inside, False].astype(int))
    start = np.flatnonzero(transitions == 1)
    stop = np.flatnonzero(transitions == -1)
    return [(i / FS, j / FS) for i, j in zip(start, stop) if j-i >= seconds*FS]


def run(root, both=False, fetch=False):
    refs = {r: BASE[r] for r in (S19, S06)}
    if both:
        refs.update(SECOND_FILE)
    retrieve(root, refs, fetch)
    cue = mapping(root/S19)[1415]
    t = float(cue['TsTo'])
    assert cue['REC'] == 'sw061b001_7223' and cue['Focal'] == '0.0'
    b = pressure(root/S06)
    c = pressure(root/SECOND) if both else None
    # Sample interpolations are NOT required; use the nearest single 0.1-s sample.
    offsets = [-300, -240, -180, -120, -60, -30, 0, 30, 60]
    out = {'wearer_depth_m': {k: float(b[round((t+k)*FS)]) for k in offsets}}
    if both:
        out['unidentified_other_depth_m'] = {k: float(c[round((t+k-OFFSET)*FS)]) for k in offsets}
    for w in (1, 11, 51):
        p = b if w == 1 else median_filter(b, size=w, mode='nearest')
        q = None if c is None else (c if w == 1 else median_filter(c, size=w, mode='nearest'))
        for level in (1, 2, 5, 10):
            onset, end = next((i, j) for i, j in stays(p, level) if 0 <= i-t < 180)
            v = {'wearer_ascent_to_threshold_after_s': round(onset-t, 3)}
            if q is not None:
                intervals = stays(q, level)
                for adj in (-2, 0, 2):
                    ref = onset - (OFFSET+adj)
                    hit = [(i, j) for i, j in intervals if i <= ref < j]
                    if len(hit) > 1:
                        raise ValueError('A timestamp belonged to two disjoint stays.')
                    v[f'other_already_shallow_s_offset_delta_{adj}'] = (round(ref-hit[0][0], 3) if hit else None)
                    if hit:
                        v[f'jointly_shallow_after_arrival_s_offset_delta_{adj}'] = round(min(end-onset, hit[0][1]-ref), 3)
            out[f'median_samples_{w}_level_{level}m'] = v
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('data', type=Path)
    ap.add_argument('--both-tags', action='store_true')
    ap.add_argument('--fetch', action='store_true')
    args = ap.parse_args()
    print(json.dumps(run(args.data, args.both_tags, args.fetch), indent=2, allow_nan=False))
