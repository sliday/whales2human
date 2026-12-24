"""How deep is a tag in each state, in the depth bands of #1487? Written after the review of #1666.

    python3 state_depth.py                                  prints state_depth.txt from state_depth.csv
    python3 state_depth.py S06_FOLDER BEHAVIOUR_LABELS_FOLDER    makes state_depth.csv first, from the S06 v2 files

Valid seconds only. "corrected" is the depth the labels rest on, "raw" the depth in the file, which #1487 used."""
import csv, pathlib, sys
from collections import defaultdict
import numpy as np

HERE = pathlib.Path(__file__).parent
EDGE = [.5, 1, 2, 5, 50, 200]
BANDS = ["to 0.5", "0.5-1", "1-2", "2-5", "5-50", "50-200", "over 200"]
STATES = ["upright rest", "level at surface", "surface, no label", "shallow, no label", "descent", "bottom", "ascent"]


def make(folder, code):
    sys.path.insert(0, code)
    import labels as L
    bouts = defaultdict(list)
    for r in csv.DictReader(open(pathlib.Path(code) / "bouts.csv")):
        if r["tag_position"] == "ok":
            bouts[r["tag"]].append(r)
    with open(HERE / "state_depth.csv", "w") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["tag", "state", "depth", "median_m", *BANDS])
        for tag, rows in bouts.items():
            raw, fs = L.read(folder, tag)
            a, b = (int(L.TAGS[tag][k]) for k in ("on_whale_s", "off_whale_s"))
            own = dict(p=raw["p"][int(round(a * fs)):int(round(b * fs))], fs=fs)
            for name, P in (("corrected", L.persec(L.clean(tag, raw, fs)["p"], own)), ("raw", L.persec(own["p"], own))):
                of = defaultdict(list)
                for r in rows:
                    k = 0 if r["behaviour"] == "drift_rest" else 1 if r["behaviour"] == "level_at_surface" else \
                        ["surface", "shallow", "descent", "bottom", "ascent"].index(r["phase"]) + 2
                    of[k].append(P[int(r["start_s"]) - a:int(r["end_s"]) - a])
                for k, v in sorted(of.items()):
                    v = np.concatenate(v)
                    v = v[np.isfinite(v)]
                    out.writerow([tag, STATES[k], name, f"{np.median(v):.2f}", *np.bincount(np.searchsorted(EDGE, v, "right"), minlength=7)])


if len(sys.argv) > 2:
    make(*sys.argv[1:])
whale = {r["tag"]: r["whale"] or r["tag"] for r in csv.DictReader(open(HERE / "clock.csv"))}
for name in ("corrected", "raw"):
    print(f"{name} depth, share of a state's valid time in each band of m, % | all seconds, then mean of whales with 10 min or more")
    print(" " * 19 + "hours" + "".join(f"{b:>10}" for b in BANDS) + "   median of tag medians, m")
    for s in STATES:
        rows = [r for r in csv.DictReader(open(HERE / "state_depth.csv")) if (r["state"], r["depth"]) == (s, name)]
        of = defaultdict(lambda: np.zeros(7))
        for r in rows:
            of[whale[r["tag"]]] += [int(r[b]) for b in BANDS]
        x, w = sum(of.values()), [100 * v / v.sum() for v in of.values() if v.sum() >= 600]
        print(f"{s:18s}{x.sum() / 3600:6.1f}" + "".join(f"{v:10.1f}" for v in 100 * x / x.sum()) + f"   {np.median([float(r['median_m']) for r in rows]):.1f}")
        print(f"  {len(w):2d} whales" + " " * 14 + "".join(f"{v:10.1f}" for v in np.mean(w, 0)))
