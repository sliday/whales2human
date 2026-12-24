"""Our answers beside those of an audit: compare.py OURS.csv AUDIT.csv [all]. Matched by program and arguments; `all` prints every pair that is not alike."""
import csv
import sys
from collections import Counter

GROUP = {"same": "same", "differs": "differs", "stops": "differs"}      # a program that only stops on corrected files does change
rows = lambda f: {(r["program"], r["arguments"]): r for r in csv.DictReader(open(f, newline=""))}
ours, theirs = rows(sys.argv[1]), rows(sys.argv[2])
both = [k for k in theirs if k in ours]
# the compass audit blames the magnetometer or the accelerometer; corrected.py mends the magnetometer
answer = lambda r: "same" if "only if the accelerometer" in r["note"] else GROUP.get(r["result"], "untested")
pairs = Counter((answer(theirs[k]), answer(ours[k])) for k in both)
print(f"{len(theirs)} commands in the audit, {len(ours)} here, {len(both)} in both")
print("audit    here     commands")
for (a, b), n in sorted(pairs.items()):
    print(f"{a:9}{b:9}{n}")
tested = sum(n for (a, b), n in pairs.items() if "untested" not in (a, b))
alike = sum(n for (a, b), n in pairs.items() if a == b != "untested")
print(f"tested by both: {tested}, alike: {alike}" + (f" ({100 * alike / tested:.1f}%)" if tested else ""))
for k in both:
    a, b = theirs[k], ours[k]
    if "untested" not in (answer(a), answer(b)) and answer(a) != answer(b) or sys.argv[3:]and answer(a) != answer(b):
        print(" ", *k, "| audit:", a["result"], a["note"][:60], "| here:", b["result"], b["note"][:80])
print("only here:", dict(Counter(ours[k]["result"] for k in ours if k not in theirs)))
print("only in the audit:", dict(Counter(theirs[k]["result"] for k in theirs if k not in ours)))
