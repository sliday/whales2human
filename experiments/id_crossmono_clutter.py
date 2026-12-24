"""Cross the two pre-specified post-score interventions."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import id_crossmono as raw


def summary(tag, rows):
    counts = sum(r[1] for r in rows)
    print(tag, len(rows), *counts[0], sum(r[3] for r in rows), counts[3, -1],
          sum(r[2] for r in rows), 8*len(rows))


if __name__ == '__main__':
    print('sample queries issued picks correct other target recovered available reverseHits shifted trials')
    for sparse in (False, True):
        for tol in (.005, .0025):
            print('sparse', sparse, 'tolerance', tol)
            rows = list(raw.collect(*map(Path, sys.argv[1:]), sparse=sparse, tol=tol))
            for sample in ['transfer', 'screen']:
                group = [r for r in rows if r[0]['sample']==sample]
                summary(sample, group)
                summary('first', [r for r in group if int(r[0]['first'])])
                for day in sorted({r[0]['day'] for r in group}):
                    summary(day, [r for r in group if r[0]['day'] == day])
                    rest = [r[1] for r in group if r[0]['day'] != day]
                    if rest:
                        total = sum(rest)
                        print('omit', day, (total[0,-1]-total[-1,-1])/len(rest))
