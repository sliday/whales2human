"""The adult female with exactly two partners of 20 calls or more and the fewest calls (205),
picked from the counts of the outside re-test. Same columns as select_calls.py, no blocks.

usage: python3 -I select_adults.py DATA_DIR ZIPDIR.json OUT.csv
"""
import collections, csv, json, sys
from datetime import datetime, timedelta

data, zipdir, out = sys.argv[1:]
z = json.load(open(zipdir))
entry = {(k, e[0]): e for k, v in z.items() for e in v["entries"]}
info = {r[0]: r for r in csv.reader(open(data + "/FileInfo.csv"))}
ann = list(csv.DictReader(open(data + "/Annotations.csv")))
per = collections.Counter(a["FileID"] for a in ann)
rows = []
for a in ann:
    e, d, c = int(a["Emitter"]), int(a["Addressee"]), int(a["Context"]); r = info[a["FileID"]]
    if e == 205 and d > 0 and d != e and r[1] in ("9", "10") and c in (3, 4, 10, 11, 12) and per[a["FileID"]] == 1:
        rows.append((e, d, c, r))
n = collections.Counter((e, d) for e, d, c, r in rows)
w = csv.writer(open(out, "w")); tot = 0
w.writerow("file_id caller partner treatment context night channel time block run folder name bytes need voice".split())
for e, d, c, r in rows:
    if n[e, d] < 20:
        continue
    v = [int(x) for x in r[6:] if x.strip()]; s = 0
    for q in range(0, len(v) - 1, 2):
        g = min(v[q + 1] - v[q], 50000 - s); s += g; end = v[q] + g
        if s >= 50000:
            break
    en = entry[(r[3], r[2])]; need = min(en[3], 64 + 2 * end); by = min(en[2], int(en[2] * need / en[3] * 1.1) + 2000); tot += by
    t = datetime.fromisoformat(r[5])
    w.writerow([r[0], e, d, r[1], c, t.date().isoformat(), r[4], t.isoformat(), -1, -1, r[3], r[2], by, need, " ".join(map(str, v))])
print({k: v for k, v in n.items() if v >= 20}, "MB", tot / 1e6)
