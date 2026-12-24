"""Off Norway, does a whale fall silent and stay deep? silent_at_depth.py CLALL.TXT Supplementary_data.Rdata   a count, after the scores, without a plan

Depth is one value a minute, a straight line between them. Clocks of the tags as in the table (time of day)."""
import sys

import numpy as np
import rdata

import norway as n

A = n.load(*sys.argv[1:3])
m = rdata.read_rda(sys.argv[2])["mtab"].rename(columns=str)
START = m.groupby(m.ind.astype(str)).datetime.min().to_dict()
whale = lambda k: n.ONE.get(k, k)
for deep in (100, 250):
    print(f"silences that begin at {deep} m or deeper, {len(A)} tags; still within 30 m of that depth or below it when their length is known; with another tagged whale clicking in the minute before that")
    for lo in (120, 240, 480):
        total, stay, pair = 0, [], []
        for k, (u, z, t, *_) in A.items():
            for a, b in zip(t, t[1:]):
                if b - a < lo or a < u[0] or a + lo > u[-1] or (za := np.interp(a, u, z)) < deep:
                    continue
                total += 1
                i = (u >= a) & (u <= a + lo)
                if za - min(np.interp(a + lo, u, z), z[i].min() if i.any() else za) <= 30:
                    stay.append(k)
                    now = START[k] + a + lo
                    pair += [q for q, (_, _, s, *_) in A.items() if whale(q) != whale(k) and ((s > now - START[q] - 60) & (s <= now - START[q])).any()]
        print(f"  {lo} s: {total} silences, {len(stay)} stayed deep ({', '.join(f'{k} {stay.count(k)}' for k in sorted(set(stay)))}), another whale clicking: {len(pair)}")
