#!/usr/bin/env python3
"""Run zero-based slice K::N, resumably, without scoring or changing the frozen detector."""
import argparse
import hashlib
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HASHES = {
    'second.py': 'f188a0a9b265efa1f5f115c103f321193267b5d812e3bbe0ac8af4d42157fa43',
    'test-manifest.json': '86c8b91e9dc4f1e7eb37123d28f15da6781f6d5461fef5893758109d507eda85',
    'opened-before.txt.gz': '478fb93174e4576d79acedd75cdc942f4c573dd829af61e38c98e35907374f37',
}
for name, expected in HASHES.items():
    if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != expected:
        raise RuntimeError(f'Unexpected runner input: {name}')
os.environ['OPENBLAS_NUM_THREADS'] = os.environ['OMP_NUM_THREADS'] = '1'
import second


def candidates():
    cwd = Path.cwd()
    try:
        os.chdir(ROOT)
        return second.manifest('test')
    finally:
        os.chdir(cwd)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('K', type=int)
    parser.add_argument('N', type=int)
    parser.add_argument('OUTDIR', type=Path)
    args = parser.parse_args()
    if not 0 <= args.K < args.N:
        parser.error('require 0 <= K < N')
    tasks = candidates()[args.K::args.N]
    if not tasks:
        parser.error('this slice is empty')
    args.OUTDIR.mkdir(parents=True, exist_ok=True)
    os.chdir(args.OUTDIR)
    second.manifest = lambda mode: tasks
    second.WORKERS = 4
    second.scan('test')


if __name__ == '__main__':
    main()
