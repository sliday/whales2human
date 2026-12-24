"""Reproduce sub-sample marks and audit support before exchanging offsets."""
import hashlib
import math
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PANEL = {
    'channelcheck': '49dbaee7947871d3cac8b937578d8ec59dd616494d4ae4b8bc791c8508a3fb02',
    'delayreplicate': 'f0238a11d1d72b39e3ed0b8f8e1d5bc10789297ca85482922e2ec8bf682d8fd9',
}


def inputs():
    first, pilot, first_root, pilot_root, code = map(Path, sys.argv[1:])
    script = code / 'id_delayties.py'
    if hashlib.sha256(script.read_bytes()).hexdigest() != 'a24fd4e78cf7c5936aebf2c7d4fc2551da4963d33d67b6b242eec643e4e57282':
        raise ValueError(script)
    sys.path.insert(0, str(code.resolve()))
    import id_delayties as source
    pairs = source.checked(code / 'id-delayties-scores.csv', '1fcaaf9d32124536caaa9538446d24e301efbce88bd7f1b033d5341c4de4dd8f')
    for (panel, digest), folder, root in zip(PANEL.items(), (first, pilot), (first_root, pilot_root)):
        rows = source.checked(folder / f'id-{panel}-marks.csv', digest)
        hashes = dict(l.split() for l in (folder / f'id-{panel}-prefixes.sha256').read_text().splitlines())
        for name in sorted({p['file'] for p in pairs if p['panel'] == panel}):
            matches = [p for p in pairs if p['file'] == name]
            marks = sorted((r for r in rows if r['file'] == name), key=lambda r: int(r['sample']))
            values, _ = source.extract(root / (name+'.prefix'), hashes[name], marks)
            samples = [int(r['sample']) for r in marks]
            keys = np.array([[samples.index(int(p[k])) for k in ('sample0', 'sample1')] for p in matches])
            lag = np.array([values[t][0] for t in samples])
            offsets = np.array([values[t][1] for t in samples]) - lag
            half = np.array([int(r['early']) for r in marks])
            labels = np.array([int(r['group']) for r in marks])
            strata = [np.flatnonzero((half == h) & (lag == l)) for h, l in sorted(set(zip(half, lag)))]
            yield panel, name, matches, keys, lag, offsets, half, labels, strata


def support():
    print('panel date pairs ties movable_matched movable_ties relevant_offset_assignments')
    for panel, name, matches, keys, lag, offsets, half, labels, strata in inputs():
        count = 1
        moves = np.zeros(len(lag), dtype=bool)
        for ix in strata:
            if half[ix[0]] or np.isin(ix, keys).any():
                counts = Counter(offsets[ix])
                count *= math.factorial(len(ix)) // math.prod(math.factorial(n) for n in counts.values())
                moves[ix] = len(counts) > 1
        tied = np.array([float(p['integer']) == .5 for p in matches])
        print(panel, name[8:16], len(matches), tied.sum(), moves[keys].sum(),
              (tied & moves[keys].any(axis=1)).sum(), count)


if __name__ == '__main__':
    support()
