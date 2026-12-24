"""Post-score checks of retrospective grid boundaries and reuse of B."""
from collections import Counter
from itertools import permutations
from pathlib import Path
from runpy import run_path
import sys

api = run_path(str(Path(__file__).with_name('score.py')))
rows = api['read'](sys.argv[1])
Track, matches = api['Track'], api['matches']
for day in api['DAYS']:
    tested = 0
    issues = []
    for a, b in permutations([k for k in rows if k.startswith(day)], 2):
        A, B = Track(rows[a]), Track(rows[b])
        pairs = list(matches(A, B, Counter()))
        for i, (high, low, _) in enumerate(pairs):
            cutoff = max(high, low)
            u, v = (Track({t:z for t,z in rows[k].items() if t <= cutoff})
                    for k in (a, b))
            # The observation clock still reaches cutoff even if the last
            # recorded click preceded that tick. Keep this boundary fixed.
            assert list(matches(u, v, Counter(), end=cutoff)) == pairs[:i+1]
            tested += 1
            if api['outcome'](B, high) and api['outcome'](B, low):
                issues.extend([(b, high), (b, low)])
    print(day, 'prefixes', tested, 'B minutes', len(issues), 'unique', len(set(issues)))
