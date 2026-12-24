"""The visits after 2016 by how their time is known: read from the drawing of 1.4 pixels a day, or printed on a picture.

    python3 -I drawn_only.py HOURLY_CSV WORK

After the score; @DenisSergeevitch found in review that the page counted three visits with exact times as drawn. Run read_plots.py first."""
import csv
import datetime as dt
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import visits as v  # noqa: E402

D = v.Data(sys.argv[1], sys.argv[2])
V = {k: v.visits(b) for k, b in D.bars.items()}
rows = v.measure(D.s, D.kw, V, only=[k for k in v.SITES if k != "QC"])[0]
exact = {(s, int(v.hour(dt.datetime.fromisoformat(a)))) for s, k, a, _ in csv.reader(open(os.path.join(sys.argv[2], "bars.csv"))) if k == "exact"}
late = [r for r in rows if (v.EPOCH + dt.timedelta(hours=r[2])).year > 2016]
own = [r for r in late if (r[0], int(r[2])) in exact]
drawn = [r for r in late if (r[0], int(r[2])) not in exact]
for r in own:
    if r[3]:
        print("exact time:", r[0], v.EPOCH + dt.timedelta(hours=int(r[2])))
for name, r in (("all after 2016", late), ("read from the drawing", drawn)):
    q = v.verdict(r, np.random.default_rng(1))
    print(f"{name}: visits {sum(1 for x in r if x[3])}, missing {q[1]:+.3f} ({q[2]:+.3f} to {q[3]:+.3f}), mirror {q[4]:+.3f}, {q[0]}")
