"""121 quorum_descent.py, primary shallow cohort. Moment t0: the end of a non-wearer coda. The S19A rows of
the tag are cut as raw text rows and read by load_s19a (it takes the wearer's median IPI from them); the
sensor arrays are cut before load_prh filters them.
A coda with clicks on both sides of t0 keeps its known clicks and pulse intervals and has no known end.
REF=whole gives the program the whole-tag wearer IPI even in the cut tables (to see what else moves)."""
import collections, csv, hashlib, importlib.util, os, sys, tempfile
from pathlib import Path
import numpy as np

KEEP = tempfile.TemporaryDirectory(); WHOLE = os.environ.get("REF") == "whole"


def load(repo, data):
    s = importlib.util.spec_from_file_location("qd", f"{repo}/experiments/quorum_descent.py")
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    src = Path(data) / "S19A" / "retag.csv"
    with open(src, encoding="utf-8-sig", newline="") as f:
        r = csv.DictReader(f); head = r.fieldnames; rows = list(r)
    T = dict(m=m, head=head, rows=rows, mats={}, tmp=Path(KEEP.name) / "cut.csv")
    by, dates, ref, _ = m.load_s19a(src); T.update(by=by, dates=dates, ref=ref)
    real = m.loadmat
    for tag in sorted(ref):
        for c in m.mat_name_candidates(tag, dates[tag]):
            p = Path(data) / "S06" / c
            if p.exists():
                d = real(p, squeeze_me=True, variable_names=["p", "pitch", "roll", "fs"])
                T["mats"][tag] = {k: np.asarray(d[k], float) for k in ("p", "pitch", "roll", "fs")}; break
    return T


def anchors(T, tag, rows, ref, mat):
    m = T["m"]; old = m.loadmat; m.loadmat = lambda *a, **k: mat
    try: depth, pitch, roll, fs, _ = m.load_prh(Path(tag), tag)
    finally: m.loadmat = old
    return m.build_tag_anchors(tag, T["dates"][tag], rows, ref, depth, pitch, roll, fs, collections.Counter())[0]


def forecasts(T):
    out = []
    for tag in sorted(T["mats"]):
        for a in anchors(T, tag, T["by"][tag], T["ref"][tag], T["mats"][tag]):
            if a["shallow"]:
                end = next(x["t_end"] for x in T["by"][tag] if x["line"] == a["anchor_line"])
                out.append(dict(id=f"{tag}:{a['anchor_line']}", t=end, tag=tag, line=a["anchor_line"]))
    return out


def inputs(T, f):
    m, tag = T["m"], f["tag"]
    if "cut" not in T: rows, ref = T["by"][tag], T["ref"][tag]
    else:                       # read the cut rows with the program's own reader
        with open(T["tmp"], "w", encoding="utf-8", newline="") as g:
            w = csv.DictWriter(g, T["head"]); w.writeheader(); w.writerows(T["cut"].values())
        old = m.S19A_SHA; m.S19A_SHA = hashlib.sha256(T["tmp"].read_bytes()).hexdigest()
        try: by, _, refs, _ = m.load_s19a(T["tmp"])
        finally: m.S19A_SHA = old
        rows, lines = by[tag], list(T["cut"])
        rows = [dict(x, line=lines[x["line"] - 2]) for x in rows]
        ref = T["ref"][tag] if WHOLE else refs.get(tag)
        if ref is None: return None
    try: a = [a for a in anchors(T, tag, rows, ref, T.get("mat", T["mats"][tag])) if a["anchor_line"] == f["line"]]
    except SystemExit: return None
    return None if not a else {k: float(a[0][k]) for k in m.M0_COLS + ["log2_v_ipi"]}


def edit(T, f, keep_later, sensors):
    m, t0, cut = T["m"], f["t"], {}
    for i, r in enumerate(T["rows"], 2):
        if r["Tag"].strip() != f["tag"]: continue
        start = float(r["TsTo"]); r = dict(r)
        end = next(x["t_end"] for x in T["by"][f["tag"]] if x["line"] == i)
        if start > t0:
            if not keep_later: continue
            for k in range(1, 41):          # a later coda stays, its pulse intervals 3 % longer
                v = r[f"IPI{k}"].strip()
                if v and 0 < float(v) < 65535: r[f"IPI{k}"] = f"{float(v) * 1.03:.6f}"
        elif end is not None and end > t0:  # still going on: known clicks only, no end
            t, n = start, 1
            for k in range(1, int(float(r["nClicks"]))):
                t += float(r[f"ICI{k}"])
                if t > t0: break
                n += 1
            for k in range(1, 41):
                if k >= n: r[f"ICI{k}"] = "0"
                if k > n: r[f"IPI{k}"] = "0"
            r["Duration"] = ""
        cut[i] = r
    mat = T["mats"][f["tag"]]; fs = float(mat["fs"]); k = int(np.floor(fs * t0 + 1e-9)) + 1; mat = dict(mat)
    for c in ("p", "pitch", "roll"): mat[c] = sensors(c, mat[c], k)
    return dict(T, cut=cut, mat=mat)


def swap(c, v, k):          # later samples stay but change: 7 % deeper, turned a little
    v = v.copy(); v[k:] = v[k:] * 1.07 if c == "p" else v[k:] * .9; return v


def cut(T, f): return edit(T, f, False, lambda c, v, k: v[:k])


def jolt(T, f):
    J = edit(T, f, False, swap)                     # later codas gone, later samples changed
    return J if inputs(J, f) else edit(T, f, True, swap)   # else later codas stay but change


def back(T, f):             # the last coda that ended before t0 goes, wearer's or not
    J = jolt(T, f); rows = [x for x in T["by"][f["tag"]] if x["t_end"] is not None and x["t_end"] < f["t"] and x["line"] in J["cut"]]
    last = max(rows, key=lambda x: (x["t_end"], x["line"]))["line"]
    return dict(J, cut={i: r for i, r in J["cut"].items() if i != last})


def plant(T, f):
    """Depth one minute after the moment, from the program's own load_prh."""
    m, old = T["m"], T["m"].loadmat; m.loadmat = lambda *a, **k: T.get("mat", T["mats"][f["tag"]])
    try: depth, _, _, fs, _ = m.load_prh(Path(f["tag"]), f["tag"])
    finally: m.loadmat = old
    k = int(fs * (f["t"] + 60)); return float(depth[k]) if k < len(depth) else float("nan")
