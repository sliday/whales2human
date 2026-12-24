"""Recount T-1612 comparisons directly from the T-1600 manifest and arrays."""
from collections import Counter, defaultdict
from pathlib import Path
import csv
import sys
import numpy as np

LAGS = np.array(sorted(range(-2000, 2001), key=lambda x: (abs(x), x)))/1000


def earlier(query, tracks):
    # Test every grid point against all marks from one track at a time.
    choices = []
    for label, marks in tracks.items():
        votes = sum((abs(marks[None, :]-t-LAGS[:, None]) <= .0050000001).any(1)
                    for t in query)
        ix = votes.argmax()
        choices.append((-votes[ix], ix, label))
    if choices:
        n, ix, label = min(choices)
        if -n >= 4 and -n*10 >= len(query)*7:
            return label, LAGS[ix]


def rank(query, tracks):
    result = []
    for label, marks in tracks.items():
        votes = np.zeros(4001, int)
        for t in query:
            d = (marks-t)*1000
            idx = np.floor(d).astype(int)[:, None]+np.arange(-6, 7)
            keep = (abs(idx-d[:, None]) <= 5.0000001) & (abs(idx) <= 2000)
            # Advanced indexing gives only one vote per lag per anchor.
            votes[idx[keep]+2000] += 1
        shifts = np.arange(-2000, 2001)
        ix = np.lexsort((shifts, abs(shifts), -votes))[0]
        result.append((-votes[ix], abs(shifts[ix]), shifts[ix], label))
    return sorted(result)


def issue(rows, n, lead):
    if rows:
        h = -rows[0][0]
        runner = -rows[1][0] if len(rows) > 1 else 0
        if h >= 4 and h*10 >= 7*n and h-runner >= lead:
            return rows[0][-1]


def streams(root, name, offset):
    with np.load(root/(Path(name).stem+'.npz'), allow_pickle=False) as file:
        times = file['times']-offset
        tags = file['labels']
    for w in range(9):
        ts = times-20*w
        keep = (ts >= 0) & (ts < 20)
        yield {i: ts[(tags == i) & keep] for i in np.unique(tags[keep])}


def recount(manifest, root):
    seen = set()
    groups = defaultdict(list)
    with manifest.open() as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        day = row['first'].split('.')[1][:8]
        group = 'screen' if day not in seen else 'primary'
        seen.add(day)
        a = streams(root, row['first'], 0)
        b = streams(root, row['second'], float(row['offset'])-51)
        for u, v in zip(a, b):
            start = {j: t[t < 10] for j, t in v.items() if (t < 10).any()}
            links = {}
            for i, t in u.items():
                train = t[(2 <= t) & (t < 7)]
                if len(train) >= 5:
                    match = earlier(train, start)
                    if match:
                        links[i] = match[0]
            freq = Counter(links.values())
            candidates = {j: ts for j, t in v.items() if len(ts := t[(9.01 <= t) & (t < 19)]) >= 3}
            for i, j in links.items():
                q = u[i][(u[i] >= 11.02) & (u[i] < 16)]
                if freq[j] > 1 or len(q) < 5 or len(set(candidates)-{j}) < 1:
                    continue
                vals = []
                for z, lead in [(q, 2), (q, 1), (q[-1]+q[0]-q[::-1], 2)]:
                    scores = rank(z, candidates)
                    top = issue(scores, len(z), lead)
                    masked = issue([a for a in scores if a[-1] != j], len(z), lead)
                    vals.extend([top == j, top is not None and top != j, masked is not None])
                groups[group, j in candidates].append((day, (row['first'], i, j), vals))
    print('sample intact subset queries pairs hit wrong masked plainHit plainWrong plainMasked',
          'reverseHit reverseWrong reverseMasked')
    for (group, intact), rows in sorted(groups.items()):
        first = {}
        for rec in rows:
            first.setdefault(rec[1], rec)
        for day in sorted({r[0] for r in rows})+['all', 'first']:
            data = list(first.values()) if day == 'first' else [r for r in rows if day in ('all', r[0])]
            print(group, intact, day, len(data), len({r[1] for r in data}),
                  *np.sum([r[2] for r in data], axis=0))


if __name__ == '__main__':
    recount(*map(Path, sys.argv[1:]))
