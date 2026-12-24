#!/usr/bin/env python3
"""Merge remote OUTDIRs only, in frozen manifest order; do not score or mix in local records."""
import argparse
import errno
import hashlib
import json
import os
import shutil
from pathlib import Path

from run_slice import candidates
import numpy as np


def merge(dest, sources):
    ordered = candidates()
    expected = {name: (st, day) for name, st, day in ordered}
    if (dest / 'records.jsonl').exists():
        raise FileExistsError('Refusing to overwrite a table. Use a fresh output directory.')
    records, stages = {}, {}
    for src in sources:
        with (src / 'records.jsonl').open('rb') as f:
            for line in f:
                row = json.loads(line)
                name = row['file']
                if expected.get(name) != (row['station'], row['day']):
                    raise ValueError(f'Ineligible recording or incorrect station/day: {name}')
                if name in records:
                    raise ValueError(f'Duplicate recording: {name}')
                needs_stage = row['shots'] and 'excluded' not in row and not row['whale'] and 'contrast_db' not in row
                if needs_stage != ('stage' in row):
                    raise ValueError(f'Inconsistent stage status: {name}')
                if needs_stage:
                    path = 'stage-power/' + hashlib.sha256(name.encode()).hexdigest() + '.npy'
                    if row['stage'] != path:
                        raise ValueError(f'Unexpected stage path: {name}')
                    power = np.load(src / path, mmap_mode='r', allow_pickle=False)
                    if power.dtype != np.float32 or power.ndim != 1 or len(power) < 58000:
                        raise ValueError(f'Bad stage power: {name}')
                    del power
                    stages[path] = src / path
                records[name] = line.rstrip(b'\r\n') + b'\n'
    missing = expected.keys() - records.keys()
    if missing:
        raise ValueError(f'Missing {len(missing)} recordings; first: {min(missing)}')
    (dest / 'stage-power').mkdir(exist_ok=True, parents=True)
    for path, source in stages.items():
        target = dest / path
        if target.exists() and target.samefile(source):
            continue
        try:
            os.link(source, target)
        except OSError as exc:
            if exc.errno not in (errno.EXDEV, errno.ENOTSUP, errno.EPERM):
                raise
            shutil.copyfile(source, target)
    tmp = dest / 'records.tmp'
    with tmp.open('wb') as f:
        f.writelines(records[name] for name, _, _ in ordered)
    tmp.replace(dest / 'records.jsonl')
    print(f'Merged all {len(records)} remote recordings; no scores computed.')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('OUTDIR', type=Path)
    p.add_argument('SLICES', nargs='+', type=Path)
    a = p.parse_args()
    merge(a.OUTDIR, a.SLICES)
