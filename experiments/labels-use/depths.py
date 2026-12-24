"""Make dives.csv (depth of every dive) and off_whale.csv (labels a file gets while it is not on a whale) from the S06 v2 files.

    python3 depths.py S06_FOLDER BEHAVIOUR_LABELS_FOLDER OUT_FOLDER [TAG ...]

BEHAVIOUR_LABELS_FOLDER is experiments/behaviour-labels of #1632, whose labels.py is used unchanged."""
import csv, pathlib, sys
import numpy as np

folder, code, out, *some = sys.argv[1:]
sys.path.insert(0, code)
import labels as L

out = pathlib.Path(out)
dives, off = csv.writer(open(out / "dives.csv", "w"), lineterminator="\n"), csv.writer(open(out / "off_whale.csv", "w"), lineterminator="\n")
dives.writerow("tag start_s end_s max_depth_m".split())
off.writerow("tag part phase behaviour seconds".split())
for tag, row in L.TAGS.items():
    if some and tag not in some:
        continue
    raw, fs = L.read(folder, tag)
    a, b = int(row["on_whale_s"]), int(row["off_whale_s"])
    P = L.persec(L.clean(tag, raw, fs)["p"], dict(p=raw["p"][int(round(a * fs)):int(round(b * fs))], fs=fs))
    for x, y in L.runs(P > 5):
        if P[x:y].max() >= 10:
            dives.writerow([tag, a + x, a + y, f"{P[x:y].max():.0f}"])
    L.TAGS[tag] = dict(row, on_whale_s=0, off_whale_s=10 ** 6)      # the whole file, as someone without the card would label it
    r = L.method_a(L.clean(tag, raw, fs))
    n = len(r["phase"])
    for part, s in (("before", slice(0, a)), ("after", slice(min(b, n), n))):
        for i, k in enumerate(L.PHASE):
            for j, h in enumerate(L.BEHAVIOUR):
                m = int(((r["phase"][s] == i) & (r["behaviour"][s] == j)).sum())
                if m:
                    off.writerow([tag, part, k, h, m])
    print(tag, n, flush=True)
