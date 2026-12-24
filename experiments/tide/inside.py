"""Each recorder inside the Gulf: size of the tide in the bearings, against random hours.    python3 inside.py INNER_TRACKS ..."""
import sys

import numpy as np

import carried as C
import reads

R, U, D, H, B, Z = reads.one_recording(sys.argv[1:])
rng = np.random.default_rng(0)
for u in np.unique(U):
    k = U == u
    if k.sum() < 60:
        continue
    day = np.unique(D[k], return_inverse=True)[1]
    got = reads.share(H[k], B[k], Z[k])
    null = [reads.share(H[k] + rng.uniform(0, 7200, day.max() + 1)[day], B[k], Z[k]) for _ in range(1000)]
    print(f"{u:18s} {k.sum():5d} whales, M2 explains {100 * got:.1f}% of the drifts, after moving the days at random {100 * np.mean(null):.1f}% (95% below {100 * np.percentile(null, 95):.1f}%), p {np.mean(np.array(null) >= got):.3f}")
