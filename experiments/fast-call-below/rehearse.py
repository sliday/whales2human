"""The reader on the recordings opened before the plan. python3 rehearse.py FOLDER"""
import sys

from below import PULSE, recording, state

for name in ["CETI23-157", "CETI23-164", "CETI23-203", "CETI23-203b", "CETI23-203c", "CETI22-027"]:
    calls, read, cases = recording(sys.argv[1], name)
    seen = [state(r[0], r[1])[0] for r in read if r and r[2] >= PULSE]
    print(name, "calls", {s: seen.count(s) for s in ("under", "not under", "unclear")})
    for start in ("fast", "slower"):
        c = [j["stays"] for j in cases if j["start"] == start]
        print(f"   {start}: {sum(c)} of {len(c)} go or stay below")
    if cases:
        j = cases[0]
        print(f"   first: {j['start']} at {j['at']:.1f} s, now {j['now']} {j['now_ms']}, "
              f"later {j['later']} {j['later_ms']}, below {j['stays']}")
