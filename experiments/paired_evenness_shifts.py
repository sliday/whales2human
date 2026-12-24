"""Post hoc check of all cyclic label shifts on each replay scenario."""
from collections import Counter, defaultdict
from itertools import product
from math import fsum
import sys


def compare(groups, sizes):
    assert sum(sizes.values()) == 81 and len(groups) == 6
    options = []
    for tag, rows in sorted(groups.items()):
        ticks, flags, gains = zip(*sorted(rows))
        n = len(rows)
        weight = 1/(len(sizes)*sizes[tag[:3]])
        options.append([weight*fsum(g*flags[(i-k) % n] for i, g in enumerate(gains))
                        for k in range(n)])
    values = [fsum(x) for x in product(*options)]
    print('observed', values[0], 'at least as large', sum(x >= values[0]-1e-12 for x in values),
          'of', len(values), 'mean', fsum(values)/len(values))


with open(sys.argv[1]) as stream:
    for line in stream:
        r = line.split()
        if r[0] == 'scenario':
            print(*r)
            groups, sizes = defaultdict(list), Counter()
        elif r[0] == 'case' and r[1] != 'A':
            tag = r[3]
            sizes[tag[:3]] += 1
            # Slow flag and potential gain if the forecast moved toward five.
            groups[tag].append((int(r[6]), int(r[7]), float(r[17])-float(r[20])))
        elif r[0] == 'overall':
            compare(groups, sizes)
