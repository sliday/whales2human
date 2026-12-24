"""After a comment by @siriusfreak on #2003, not planned: can a wrong clock make a link? clock_shift.py CLALL TAGS

The clock of the second (and third) tag of every day is moved by the same 5 to 120 minutes, either way.
"""
import importlib.util, sys
from pathlib import Path
import numpy as np
spec = importlib.util.spec_from_file_location("confirm", Path(__file__).with_name("confirm.py")); c = importlib.util.module_from_spec(spec); spec.loader.exec_module(c)

if __name__ == "__main__":
    H = c.hunts(c.d.minutes(*sys.argv[1:3])[0]); base = c.overlaps(H, c.NEW); total = sum(len(v) - 1 for *_, v in base)
    print("the vote:", len({x for a, b, _ in base for x in (a, b)}), "whales; weight of each day:", ", ".join(f"{q} {sum(len(v) - 1 for a, _, v in base if a[:-1] == q)}/{total}" for q in sorted({a[:-1] for a, *_ in base})))
    for name, groups in (("new pairs", c.NEW), ("first set", c.h.CLOCK)):
        right = c.together(c.overlaps(H, groups)); r = []
        for s in [*range(-7200, -299, 300), *range(300, 7201, 300)]:
            P = c.overlaps(H, [{k: v + (s if i else 0) for i, (k, v) in enumerate(g.items())} for g in groups])
            if P:
                r.append(c.together(P))
        r = np.array(r); print(f"{name}: r {right:+.3f} with the clocks as given; moved {len(r)} ways: mean {r.mean():+.2f}, {r.min():+.2f} to {r.max():+.2f}, above the given clocks in {np.mean(r > right):.0%}")
