"""Repair of shallow-search/score.py for the clock of 078c: the program is unchanged, only the offset of the pair
078a/078c grows by 11.23 s once 078c's own clock has passed 16,345.6 s (T-1798, pace-before-tilt/plan.md).
    python -B repair_111.py REPO DATA"""
import importlib.util, sys
from pathlib import Path
s = importlib.util.spec_from_file_location("a", Path(__file__).resolve().parent.parent / "adapters" / "111.py")
A = importlib.util.module_from_spec(s); s.loader.exec_module(A)
T = A.load(sys.argv[1], sys.argv[2]); m = T["m"]
CUT, SKIP = A.SKIP; old, late = [], []
rows, plain = [], []
for pair in m.DEV:
    base = A.build(T, pair); plain += base
    if pair[1] != "078c": rows += base; continue
    for lag, after in ((pair[2], False), (pair[2] + round(SKIP * 100), True)):
        for r in A.build(T, (pair[0], pair[1], lag)):
            # native 078c seconds that this row reads: as A the 45 s before issue, as B the 600 s before to 190 s after
            lo, hi = (r.sec - 600, r.sec + 190) if r.b == "078c" else (r.sec - lag / 100 - 45, r.sec - lag / 100)
            if (lo >= CUT) if after else (hi < CUT): rows.append(r)
for i, r in enumerate(plain):
    if r.a == "078c" and r.sec - 2466.84 - SKIP - 5 < 16345.6: continue
    if r.a == "078c": late.append((r.b, r.sec))
rows.sort(key=lambda r: [p[:2] for p in m.DEV].index(tuple(sorted((r.a, r.b)))) * 2 + (r.a > r.b))
print("published rows", len(plain), end=" "); m.predict(plain)
print("rows of the published set that read A = 078c after the skip", late)
print("(a) corrected offset, rows", len(rows), end=" "); m.predict(rows)
keep = [r for r in plain if (r.b, r.sec) not in late]
print("(b) the late rows left out, rows", len(keep), end=" "); m.predict(keep)
