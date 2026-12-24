"""Blind second-interval re-identification of anonymous temporal associations."""
from collections import Counter
import csv
from pathlib import Path
import sys
import numpy as np

LAG = np.arange(-2000, 2001)


def score(query, candidate):
    target = np.sort(candidate)
    # Closest mark on either side of every grid prediction.
    pred = query[:, None]+LAG/1000
    j = np.searchsorted(target, pred)
    left = target[np.maximum(0, j-1)]
    right = target[np.minimum(j, len(target)-1)]
    hits = (np.minimum(abs(pred-left), abs(pred-right)) <= .0050000001).sum(0)
    top = LAG[hits == hits.max()]
    return int(hits.max()), int(top[np.argmin(abs(top))])


def decide(scores, n, lead):
    if not scores:
        return None, None
    ranked = sorted(scores, key=lambda i: -scores[i][0])
    k = ranked[0]
    best, lag = scores[k]
    runner = scores[ranked[1]][0] if len(scores) > 1 else 0
    if best < 4 or 10*best < 7*n or best-runner < lead:
        return None, None
    return k, lag


def series(folder, name, offset):
    with np.load(folder/(Path(name).stem+'.npz')) as z:
        t, labels = z['times']-offset, z['labels']
    for i in range(9):
        ok = (t >= i*20) & (t < i*20+20)
        yield {int(k):t[ok & (labels == k)]-20*i for k in np.unique(labels[ok])}


def evaluate(source, folder):
    sys.path.insert(0, str(source.resolve()))
    import id_twoarrays as old
    seen, pairs = set(), set()
    with (source/'id-twoarrays.csv').open() as f:
        for r in csv.DictReader(f):
            stamp = r['first'].split('.')[1]
            day = stamp[:8]
            group = 'transfer' if day in seen else 'screen'
            seen.add(day)
            assert float(r['seconds'])+51 >= 180
            x = series(folder, r['first'], 0)
            y = series(folder, r['second'], int(r['offset'])-51)
            for i, (a, b) in enumerate(zip(x, y)):
                early = {k:t[t < 10] for k, t in b.items() if (t < 10).any()}
                late = {k:t[(t >= 9.01) & (t < 19)] for k, t in b.items()}
                late = {k:t for k, t in late.items() if len(t) >= 3}
                hidden = {}
                for key, t in a.items():
                    anchor = t[(t >= 2) & (t < 7)]
                    if len(anchor) >= 5:
                        match = old.best_match(anchor, early)
                        if match:
                            hidden[key] = match[-1], int(match[2])
                freq = Counter(k for k, _ in hidden.values())
                for key, (label, lag) in hidden.items():
                    if freq[label] > 1:
                        continue
                    q = a[key]
                    q = q[(q >= 11.02) & (q < 16)]
                    identity = (stamp, key, label)
                    state = ('short' if len(q) < 5 else 'empty' if not late else
                             'missing' if label not in late else 'alone' if len(late) == 1
                             else 'intact')
                    first = state == 'intact' and identity not in pairs
                    if first:
                        pairs.add(identity)
                    row = dict(sample=group, day=day, file=stamp, window=i, a=key, b=label,
                               state=state, first=int(first), n=len(q), size=len(late), lag=lag)
                    if state in ('intact', 'missing'):
                        forward = {k:score(q, t) for k, t in late.items()}
                        rev = q[0]+q[-1]-q[::-1]
                        backward = {k:score(rev, t) for k, t in late.items()}
                        for method, ranks, lead in [('blind', forward, 2), ('plain', forward, 1),
                                                     ('reverse', backward, 2)]:
                            k, predicted = decide(ranks, len(q), lead)
                            remaining = {j:s for j, s in ranks.items() if j != label}
                            masked, _ = decide(remaining, len(q), lead)
                            row[method] = 'skip' if k is None else 'hit' if k == label else 'error'
                            row[method+'_masked'] = int(masked is not None)
                            if method == 'blind' and k == label:
                                row['lag_delta_ms'] = abs(predicted-lag)
                    yield row


def summary(tag, rows):
    print(tag, 'n', len(rows), 'files', len({r['file'] for r in rows}))
    for method in ('blind', 'plain', 'reverse'):
        counts = Counter(r[method] for r in rows)
        print(method, counts['hit'], counts['error'], counts['skip'],
              sum(r[method+'_masked'] for r in rows))
    print('absolute lag differences ms', sorted(r['lag_delta_ms'] for r in rows if 'lag_delta_ms' in r))


if __name__ == '__main__':
    rows = list(evaluate(Path(sys.argv[1]), Path(sys.argv[2])))
    with Path(sys.argv[3]).open('w') as f:
        writer = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for r in rows for k in r)),
                                lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    print('method correct wrong withheld maskedIssues')
    for group in ('transfer', 'screen'):
        original = [r for r in rows if r['sample'] == group]
        print(group, Counter(r['state'] for r in original))
        intact = [r for r in original if r['state'] == 'intact']
        summary(group, intact)
        summary('distinct', [r for r in intact if r['first']])
        summary('missing', [r for r in original if r['state'] == 'missing'])
        for day in sorted({r['day'] for r in intact}):
            summary(day, [r for r in intact if r['day'] == day])
            rest = [r for r in intact if r['day'] != day]
            if rest:
                print('omit', day, sum(int(r['blind']=='hit')-int(r['reverse']=='hit')
                                      for r in rest)/len(rest))
