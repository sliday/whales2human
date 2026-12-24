"""Second count for score.py and posthoc.py: own reader (text patterns), own loops, all calls at once.

python3 -I experiments/nod-control/check.py ZIP
"""
import re, sys, zipfile
from collections import defaultdict

z = zipfile.ZipFile(sys.argv[1])
attr = lambda tag: dict(re.findall(r'(\S+?)="([^"]*)"', tag))
names = z.namelist()
seen = sorted({n[12:].split(".")[0] for n in names if n.startswith("headGesture/") and n.endswith(".xml")})
runs, head = {}, {}
for n in names:
    m = re.match(r"words/(\w+)\.(\w)\.words\.xml$", n)
    if m and m[1] in seen:
        w = [attr(t) for t in re.findall(r"<w [^>]*>", z.read(n).decode("latin-1"))]
        w = sorted((float(a["starttime"]), float(a["endtime"])) for a in w if a.get("punc") != "true" and a.get("starttime") and a.get("endtime"))
        r = []
        for a, b in w:
            if r and a < r[-1][1] + .5:
                r[-1] = (r[-1][0], max(b, r[-1][1]))
            else:
                r.append((a, b))
        runs[m[1], m[2]] = r
    if n.startswith("headGesture/") and n.endswith(".xml"):
        k = tuple(n[12:].split(".")[:2])
        head[k] = [attr(t) for t in re.findall(r"<head [^>]*>", z.read(n).decode("latin-1"))]
tot = defaultdict(int)
for (m, who), h in head.items():
    h = [(float(a["starttime"]), float(a["endtime"]), a["type"]) for a in h if a.get("starttime") and a.get("endtime")]
    if not h or (m, who) not in runs:
        continue
    first, last = min(a for a, _, _ in h), max(b for _, b, _ in h)
    off = [(a, b) for a, b, t in h if t == "off_camera"]
    kinds = {"any": [a for a, _, t in h if t not in ("off_camera", "no_comm_head")], "agree": [a for a, _, t in h if t == "concord_signal"]}
    prev = -1e9
    for s, e in sorted(c for (n, p), r in runs.items() if n == m and p != who for c in r):
        if s - 4.1 < prev or s - 12.1 < first or e + 2 > last or any(a < e + 2 and b > s - 12.1 for a, b in off):
            continue
        prev = e
        tot["calls"] += 1
        for k, x in kinds.items():
            tot[k, "before"] += any(s - 2.1 < t <= s - .1 for t in x)
            tot[k, "after"] += any(e < t <= e + 2 for t in x)
n = tot["calls"]
print(f"{n} calls of all 15 groups")
for k in ("any", "agree"):
    print(f"{k}: before {tot[k, 'before'] / n:.3f}, after {tot[k, 'after'] / n:.3f}, D {(tot[k, 'after'] - tot[k, 'before']) / n:+.3f}")
