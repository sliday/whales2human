"""T-1229's lead on dates it did not score. Added after the partner silence score.

  partner_silence.py clall.txt --details | partner_silence_starts.py
Splits the scored cues by how far apart the two bouts began, with the borders T-1229 reported.
"""
import re
import statistics
import sys

USED = {"sw14_119", "sw15_061", "sw15_078", "sw15_091", "sw18_140", "sw21_215"}  # scored in T-1229
rows = []
for line in sys.stdin:
    m = re.match(r"(\w+) \w \w t=\S+ age=\S+ lag=([-+.\d]+)min ended=(\d) matched=([.\d]+)/(\d+)", line)
    if m:
        k = int(m[5])
        rows.append((m[1], abs(float(m[2])), int(m[3]), round(float(m[4]) * k) / k))
for name, pick in (("dates T-1229 did not score", lambda d: d not in USED), ("dates it scored", lambda d: d in USED)):
    print(name)
    for label, low, high in (("under 3 min", 0, 3), ("3 to 15 min", 3, 15), ("15 min or more", 15, 1e9)):
        s = [r for r in rows if pick(r[0]) and low <= r[1] < high]
        days = {r[0] for r in s}
        mean = statistics.fmean(statistics.fmean(r[2] - r[3] for r in s if r[0] == d) for d in days)
        print(f"  {label:15s} {sum(r[2] for r in s)}/{len(s)} ended vs {sum(r[3] for r in s):.2f}, "
              f"{len(days)} dates, equal-date excess {mean:+.3f}")
