"""Plan 17: which target do the two programs disagree on, and why? Usage: t17.py EXPERIMENTS_FOLDER DATA"""
import os, sys
from collections import defaultdict
from pathlib import Path
e = sys.argv[1]; root = Path(sys.argv[2])
sys.path[:0] = [e + "/mark-quality", e]
import visibility as v
import recount_quiet as q
marks = v.load(root / "retagged.csv")
g = defaultdict(list)
for m in marks: g[m.tag[2:]].append(m)

def go(label):
    rows = []; flow = defaultdict(int)
    for a, b in v.DAYS:
        r, f = v.project(g[a], g[b], root / "S06", {}); rows += r
        for k, n in f.get("ext", {}).items(): flow[k] += n
    c = v.contrast(rows)
    ext = [r for r in rows if r["role"] == "ext"]
    print(f"{label:48s} queries {len(ext)} full {sum(r['full'] for r in ext)} pairs {c['pairs']} contributing {c['n']} gain {100 * c['gain']:+.4f} | left out for motion {flow['motion_coverage']}")
    return {r["line"] for r in ext}

old = go("published program")
stop, brk = dict(v.STOP), dict(v.BREAK)
for k in stop:
    v.STOP.clear(); v.STOP.update({a: b for a, b in stop.items() if a != k}); new = go("without the stop of " + k)
    if new - old: print("   added lines", sorted(new - old), [(m.tag, float(m.onset)) for m in marks if m.line in new - old])
v.STOP.clear(); v.STOP.update(stop)
for k in brk:
    v.BREAK.clear(); v.BREAK.update({a: b for a, b in brk.items() if a != k}); new = go("without the break of " + k)
    if new - old: print("   added lines", sorted(new - old))
v.BREAK.clear(); v.BREAK.update(brk)

# Two rows of 090a (lines 2266 and 2267) start at the same time. The program takes the later line as the anchor before
# a target, because it sorts by time and line and takes the last. The text says "nearest" and nothing about ties.
import inspect
src = inspect.getsource(v.project).replace("l,r = left[-1],right[0]",
    "l,r = min((x for x in left if x.onset == left[-1].onset), key=lambda x: x.line),right[0]")
exec(src, v.__dict__)
new = go("equal starts before the target: lower line")
print("   added lines", sorted(new - old))
