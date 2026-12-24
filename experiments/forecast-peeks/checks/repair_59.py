"""59: the head-up sign of pitch from (a) nothing but the samples up to t of the row's own recording, (b) the other dates.
Everything else is the program's own main(). Usage: repair_59.py REPO DATA past|others|ended
'ended' is no repair of a rule: it keeps the published sign and counts only codas that are over at t (a doubt, see 59.json)."""
import csv, importlib.util, math, sys
from collections import Counter
import numpy as np
from scipy.ndimage import median_filter

repo, data, how = sys.argv[1:4]
s = importlib.util.spec_from_file_location("hcs", f"{repo}/experiments/heard_coda_surfacing.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
table = f"{data}/S19A/dswp-2014-2016-retagged-maor-2025.csv"
build0, load0, recs = m.build_points, m.load_prh, {}


def steep(depth, pitch, fs):           # lines 67-70 of the program, on whatever part of the record it is given
    w = int(60 * fs); v = np.nan_to_num(depth[w:] - depth[:-w], nan=-1e9); i = int(np.argmax(v))
    return 1 if np.nanmean(pitch[i:i + w]) < 0 else -1


def build(tag, codas, rec, extend=0.0):
    out = build0(tag, codas, rec, extend); fs = rec["fs"]; whole = steep(rec["depth"], rec["pitch"], fs); assert whole == 1
    for p in out[0]:
        k = math.floor(fs * p["t"])
        if how == "past": p["pitch"] *= steep(rec["depth"][:k + 1], rec["pitch"][:k + 1], fs); changed[p["tag"]] += steep(rec["depth"][:k + 1], rec["pitch"][:k + 1], fs) < 0
        if how == "others": p["pitch"] *= others[p["date"]]
        if how == "ended":
            e = ends[tag]; old = (p["H"], p["own"], p["activity"]); t = p["t"]
            live = [c for c in e if c[0] <= t and c[1] <= t]
            p["H"] = int(any(c[2] == 0 and c[0] > t - 10 for c in live)); p["own"] = int(any(c[2] == 1 and c[0] > t - 10 for c in live)); p["activity"] = sum(c[0] > t - 60 for c in live)
            changed["rows"] += (p["H"], p["own"], p["activity"]) != old; changed["H"] += p["H"] != old[0]
    return out


changed = Counter()
if how == "others":                    # majority of the steepest-descent signs of the tags of all other dates
    sg = {}
    # load_prh returns pitch already multiplied by its sign; the raw sign is read back from the file
    from scipy.io import loadmat; from pathlib import Path
    for t in m.DATE:
        r = load0(f"{data}/S06", t); raw = np.degrees(np.asarray(loadmat(Path(data, "S06", r["file"]), squeeze_me=True, variable_names=["pitch"])["pitch"], float))[:len(r["pitch"])]
        sg[t] = int(np.sign(np.nansum(raw * r["pitch"])))
    others = {d: (1 if sum(g for t, g in sg.items() if m.DATE[t] != d) > 0 else -1) for d in set(m.DATE.values())}
    print("signs by tag", sg, "\nsign from the other dates", others)
if how == "ended":
    ends = {}
    for r in csv.DictReader(open(table, encoding="utf-8-sig", newline="")):
        f = r["Focal"]; ends.setdefault(r["Tag"], []).append((float(r["TsTo"]), float(r["TsTo"]) + float(r["Duration"]), int(float(f)) if f not in ("", "NaN", "nan") else -1))
m.build_points = build
sys.argv = ["x", "--retag", table, "--tags", f"{data}/S06"]
m.main()
print("rows changed:", dict(changed))
