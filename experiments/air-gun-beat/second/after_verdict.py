#!/usr/bin/env python3
"""Post-verdict sensitivity analysis only. Run from the hourly data directory."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path

import cross_score as cross
import second


def sample(label, source):
    with gzip.open(source, 'rt') as f:
        full = [cross.convert(json.loads(line)) for line in f]
    names = {row['file'] for row in full}
    with gzip.open('opened-before.txt.gz', 'rt') as f:
        blocked = set(f.read().splitlines())
    if len(full) != 75537 or len(names) != 75537 or names & blocked or len(blocked) != 4218:
        raise ValueError('Unexpected full sample')
    selected = []
    for r in full:
        if r['shots'] and r['whale'] and (label == 'B' or 'excluded' in r):
            r.pop('excluded', None)
            selected.append(r)
    if len(selected) != {'A': 8865, 'B': 12082}[label]:
        raise ValueError('Exposure subset does not match the requested size')
    donors = [r for r in full if r['whale'] and r['shot_status'] == 'absent']
    return selected, donors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('label', choices=['A', 'B'])
    parser.add_argument('source', type=Path, help='Full-sample unscored records.jsonl.gz')
    args = parser.parse_args()
    root = Path('after') / args.label
    root.mkdir(exist_ok=True, parents=True)
    if (root / 'result.json').exists() or (root / 'output.txt').exists():
        raise FileExistsError('Refusing to overwrite an existing result')
    if hashlib.sha256(Path(second.__file__).read_bytes()).hexdigest() != cross.FROZEN:
        raise ValueError('Independent scorer has changed')
    selected, donors = sample(args.label, args.source)
    second.WORKERS = 4
    result = second.build_scores(selected + donors + cross.hourly_stages())
    note = 'Post-verdict only; no effect on the verdict. Quiet hourly stages only: no leaky stages were saved.'
    result.update(counts=second.counts(selected), label=args.label, note=note, sha256=cross.FROZEN)
    text = note + '\n' + cross.report(result)
    (root / 'result.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
    (root / 'output.txt').write_text(text)
    print(text, end='')


if __name__ == '__main__':
    main()
