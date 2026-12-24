"""Audit selection, time-shifted links and sensitivity to lost marks."""
from collections import Counter
import csv
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import id_relink as study


def associate(q, candidates):
    if len(q) < 5:
        return None
    ranks = {k:study.score(q, t) for k, t in candidates.items() if len(t) >= 3}
    return study.decide(ranks, len(q), 2)[0]


def loss(q, options, k, side):
    outcomes = []
    for i in range(len(q if side == 'query' else options[k])):
        if side == 'query':
            choice = associate(np.delete(q, i), options)
        else:
            choice = associate(q, {**options, k:np.delete(options[k], i)})
        outcomes.append([choice == k, choice is not None and choice != k])
    return np.mean(outcomes, axis=0)


def run(source, folder):
    rows = list(study.evaluate(source, folder))
    reference = {(r['file'],r['window'],r['a']):r for r in rows if r['state']=='intact'}
    totals, all_loss = Counter(), []
    with (source/'id-twoarrays.csv').open() as f:
        seen = set()
        for r in csv.DictReader(f):
            stamp = r['first'].split('.')[1]
            if stamp[:8] not in seen:
                seen.add(stamp[:8])
                continue
            left = list(study.series(folder, r['first'], 0))
            right = list(study.series(folder, r['second'], int(r['offset'])-51))
            pool = []
            for block in right:
                late = {k:t[(t >= 9.01) & (t < 19)] for k, t in block.items()}
                pool.append({k:t for k, t in late.items() if len(t) >= 3})
            counts = Counter()
            for j, marks in enumerate(left):
                if len(pool[j]) < 2:
                    continue
                assignments = []
                for key, times in marks.items():
                    q = times[(times >= 11.02) & (times < 16)]
                    if len(q) < 5:
                        continue
                    choice = associate(q, pool[j])
                    counts['trials'] += 1
                    if choice is not None:
                        assignments.append(choice)
                        counts['issues'] += 1
                    ref = reference.get((stamp,j,key))
                    if ref is None:
                        counts['unverified'] += int(choice is not None)
                        continue
                    counts['eligible'] += 1
                    assert (choice == ref['b']) == (ref['blind'] == 'hit')
                    for u, shifted in enumerate(pool):
                        if j == u:
                            continue
                        counts['shifted'] += 1
                        counts['nonempty'] += bool(shifted)
                        counts['false'] += associate(q, shifted) is not None
                    all_loss.append([loss(q,pool[j],ref['b'],side) for side in ('query','target')])
                counts['collisions'] += len(assignments)-len(set(assignments))
            print(stamp, dict(counts))
            totals.update(counts)
    print('all', dict(totals))
    assert len(all_loss) == totals['eligible'] == 64
    for side, results in zip(('query', 'target'), np.transpose(all_loss,(1,0,2))):
        print(side, 'mean hit and error', results.mean(axis=0),
              'always correct', (results[:,0] == 1).sum(), 'ever wrong', (results[:,1] > 0).sum())


if __name__ == '__main__':
    run(*map(Path, sys.argv[1:]))
