"""Scores the grouping plan. Usage: slow_groups_score.py TABLES LIST.csv [--dev]
TABLES holds what slow_groups_sound.py wrote. LIST has file and part; held-out rows are scored, or with --dev the development rows.
Stops unless LIST is slow-groups-files.csv and every listed file has a table made from the recording with its SHA-256. One date is one encounter; runs of neighbouring dates are the check."""
import csv, datetime, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
import slow_groups as G, slow_groups_sound as S

part = "dev" if "--dev" in sys.argv else "held"; folder = Path(sys.argv[1]); files = S.listed(sys.argv[2], part)
if files != S.listed(Path(__file__).with_name("slow-groups-files.csv"), part): sys.exit("the list differs from slow-groups-files.csv: not scored")
S.scanned(files, folder); names = [n for n, _ in files]; place = S.places()
V = []
for n in names:
    z = np.load(folder / (n[:-5] + ".npz")); end = float(z["seconds"])
    for c, q in S.find(z, place).items():
        for v in np.unique(q[:, 5]): V.append((n[:10], c, q[q[:, 5] == v, 0], float(np.median(q[q[:, 5] == v, 3])), end))


def score(cut=G.BREAK, sure=False, keep=lambda v: True, unit=lambda d: d, stat=G.same):
    E = defaultdict(list)
    for v in V:
        if keep(v) and (r := G.voice(v[2], v[4], cut, sure)): E[unit(v[0])].append(r)
    return G.test([E[k] for k in sorted(E)], score=stat), E


def show(name, r): print(f"{name:42s} n {r['n']:3d}  D {r.get('mean', 0):+.2f}  p {r['p']:.4f}  above 0: {r.get('positive', 0)}  without the best {r.get('without_best', 0):+.2f}"
                         + (f"  90% range over dates {r['mean'] - 1.645 * se:+.2f} to {r['mean'] + 1.645 * se:+.2f}" if r["n"] > 2 and (se := r["d"].std(ddof=1) / r["n"] ** .5) else ""))


dates = sorted({n[:10] for n in names}); block = {}
for a, b in zip([None] + dates, dates): block[b] = block[a] if a and (datetime.date.fromisoformat(b) - datetime.date.fromisoformat(a)).days == 1 else b
main, E = score(); sure, _ = score(sure=True)
print(part, "files", len(names), "dates", len(dates), "| voices that vary", sum(map(len, E.values())), "on", len(E), "dates")
print("group sizes from two clicks up:", sorted(Counter(x for v in E.values() for r in v for g in r for x in g).items()))
show("MAIN, all breaks, by date", main); show("SURE, no break that could hide a click", sure); print("VERDICT:", G.verdict(main, sure))
show("runs of neighbouring dates", score(unit=block.get)[0]); show("groups of three only", score(stat=G.threes)[0])
show("voices of 12 dB or more", score(keep=lambda v: v[3] >= 12)[0])
for c in "AB": show("recorders " + c, score(keep=lambda v: v[1] == c)[0])
for cut in (1.1, 1.3, 1.5): show(f"break over {cut} beats", score(cut)[0])
