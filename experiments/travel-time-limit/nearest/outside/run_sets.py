"""After the freeze: all six cells with the unchanged outside.py, written at full precision.

  python run_sets.py DATA SETS.csv [CHECK]
With CHECK, set 0 of every cell is also worked out by reference.py and compared.
"""
import csv
import math
import sys
import time

import outside as o

TEN = ["minutes", "minutes_below_tenth", "minutes_none", "changes", "changes_reached",
       "kept", "kept_reached_by_A", "w", "w_share1", "w_share2"]
WHOLE = set(TEN[:7])

began = time.time()
E = o.read(sys.argv[1])
with open(sys.argv[2], "w", newline="") as fh:
    out = csv.writer(fh, lineterminator="\n")
    out.writerow(["cell", "set", "move_1", "move_2", "move_3", "pooled", "nearest"] + TEN)
    for cell, (size, rule, L) in o.CELLS.items():
        rows = []
        for i in range(100):
            moves, r, _ = o.one_set(E, cell, i, size, rule, L)
            rows.append(r)
            out.writerow([cell, i, *moves, repr(float(r["pooled"])), repr(float(r["nearest"]))]
                         + [int(r[n]) if n in WHOLE else repr(float(r[n])) for n in TEN])
        fh.flush()
        print(f"cell {cell}: {size} ms, rule {rule}, {time.time() - began:.0f} s")
        for k, v in o.summary(rows).items():
            print(f"   {k}: {v}")
        print("   closest to a line: %.5f %.5f" % (min(abs(r["pooled"] - o.POOLED_LINE) for r in rows),
                                                  min(abs(r["nearest"] - o.NEAREST_LINE) for r in rows)))
        sys.stdout.flush()

if len(sys.argv) > 3:
    import reference
    R = reference.read(sys.argv[1])
    for cell, (size, rule, L) in o.CELLS.items():
        m1, a, _ = o.one_set(E, cell, 0, size, rule, L)
        m2, b, _ = reference.one_set(R, cell, 0, size, rule, L)
        ok = m1 == m2 and all(math.isclose(float(a[n]), float(b[n]), rel_tol=1e-7)
                              for n in TEN + ["pooled", "nearest", "pair_minutes"])
        print("reference.py, cell", cell, "set 0:", "agrees" if ok else "DIFFERS")
print("finished", time.strftime("%Y-%m-%d %H:%M:%S %Z"))
