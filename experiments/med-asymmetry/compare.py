"""Compares the two programs with each other and a replay with the files kept here.
usage: compare.py OUTPUT_FOLDER      (standard library only)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1]
read = lambda p: open(p, encoding="utf-8").read()
table = lambda p: dict(l.split("\t", 1) for l in read(p).splitlines())
a, b = table(os.path.join(OUT, "first-compare.tsv")), table(os.path.join(OUT, "second-compare.tsv"))
shared = [k for k in b if k in a]; bad = []; worst = 0.0
for k in shared:
    if k.endswith((".D", ".p")):
        gap = abs(float(a[k]) - float(b[k])); worst = max(worst, gap); ok = gap <= 1e-9
    else:
        ok = a[k] == b[k]
    if not ok:
        bad.append(k)
print(f"first program {len(a)} keys, second {len(b)}, shared {len(shared)}, only in the second {len(b) - len(shared)}")
print(f"differences: {len(bad)} {bad}; largest gap in D or p {worst:.1e}")
for n in ("first-compare.tsv", "second-compare.tsv", "clusters.tsv", "cluster_table.tsv", "checks.tsv", "controls.tsv", "after.tsv"):
    p = os.path.join(OUT, n); q = os.path.join(HERE, n)
    same = os.path.exists(p) and os.path.exists(q) and read(p) == read(q)
    print(f"{n:20s} {'identical to the file kept here' if same else 'DIFFERENT OR MISSING'}"); bad += [] if same else [n]
sys.exit(1 if bad else 0)
