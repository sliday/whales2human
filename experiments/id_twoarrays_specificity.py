"""Descriptive diagnostics of aligned track competition."""
from collections import Counter
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import id_twoarrays as study


def diagnostic(folder, start):
    competition = np.zeros((2, 4), int)
    changes, lags = [], []
    for r, offset in study.selection('--transfer' in sys.argv):
        a = study.windows(folder, r['first'], 0)
        b = study.windows(folder, r['second'], offset)
        previous = {}
        file_lags = []
        for u, v in zip(a, b):
            links = {}
            for key, marks in u.items():
                train = marks[(marks >= 2) & (marks < 7)]
                if len(train) >= 5:
                    match = study.best_match(train, v)
                    if match:
                        links[key, match[-1]] = int(match[2])
            freq = Counter(label for _, label in links)
            for pair, lag in links.items():
                file_lags.append(lag)
                if pair in previous:
                    changes.append(abs(lag-previous[pair]))
                if len(v) < 2:
                    continue
                key, label = pair
                marks = u[key]
                test = marks[(marks >= start) & (marks < 13)] + lag/1000
                other = np.concatenate([t for i, t in v.items() if i != label])
                for t in test:
                    hit = study.count(np.array([t]), v[label])
                    alt = study.count(np.array([t]), other)
                    cell = {(1, 0):0, (0, 1):1, (1, 1):2, (0, 0):3}[hit, alt]
                    competition[0, cell] += 1
                    if freq[label] == 1:
                        competition[1, cell] += 1
            previous = links
        print(r['first'], len(file_lags), sorted(file_lags))
        lags.extend(file_lags)
    print('chosen-only other-only both neither')
    print('multiple', *competition[0])
    print('unique', *competition[1])
    print('boundary', sum(abs(x) >= 1995 for x in lags), 'links', len(lags))
    print('adjacent absolute changes in ms', len(changes), sorted(changes))


if __name__ == '__main__':
    diagnostic(Path(sys.argv[1]), 11.02 if '--guard' in sys.argv else 8)
