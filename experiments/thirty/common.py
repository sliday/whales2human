"""Shared inputs and known pitfalls for the thirty checks. See experiments/thirty-plan.md.

D is the data folder: S19A/retag.csv, S06/*.mat (as in heard-call.sha256) and CUE/clall.txt (S429C).
CUE/clicks.npz, if present, is a faster copy of clall.txt (arrays t_<tag> and z_<tag>, made by convert()).
"""
import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import next_click as nc  # noqa: E402

# Seconds to add to the second tag's click time to get the first tag's clock (shared clicks, S429C).
PAIRS = dict(nc.EXACT)
# 078c skips 9 to 17 s at this click time. Its clocks with 078a/b hold before it, with 078d after it only.
# 078d with 078a or 078b has no usable clock for anything faster than about a minute.
SKIP_078C = nc.SKIP
# On 091a after this time the click file counts 11.23 s that the sensors (S06) and the codas (S19A) skip.
SKIP_091A, LOST_091A = 6432.0, 11.23
SKIPS = {"sw15_078c": SKIP_078C, "sw15_091a": SKIP_091A}      # leave out 30 s around these
WRONG = [s * k for k in range(120, 1201) for s in (1, -1)]       # 2,162 wrong clocks, 2 to 20 min off
COMPASS = ("sw14_106b", "sw14_114b", "sw14_119b", "sw16_134a")   # heading unreliable on these


def year(tag3):
    """'sw091a' (S19A, S06) -> 'sw15_091a' (S429C)."""
    n = int(tag3[2:5])
    return f"sw{14 if n >= 106 and n <= 119 and n != 115 else 16 if n in (103, 115, 133, 134) else 15}_{tag3[2:]}"


def convert(src, out):
    """Make CUE/clicks.npz from CUE/clall.txt."""
    t, z = {}, {}
    with open(src) as f:
        next(f)
        for line in f:
            _, a, k, d = line.split()
            t.setdefault(k.strip('"'), []).append(float(a))
            z.setdefault(k.strip('"'), []).append(float(d) if d != "NA" else np.nan)
    np.savez(out, **{f"t_{k}": np.array(v) for k, v in t.items()}, **{f"z_{k}": np.array(v, np.float32) for k, v in z.items()})


def clicks(root, tags=None):
    """tag -> (sorted click times in s, depth in m listed with each click), on the click file's clock."""
    root = Path(root)
    if not (root / "CUE/clicks.npz").exists():
        convert(root / "CUE/clall.txt", root / "CUE/clicks.npz")
    z = np.load(root / "CUE/clicks.npz")
    names = [k[2:] for k in z.files if k.startswith("t_") and (tags is None or k[2:] in tags)]
    out = {}
    for k in names:
        t, i = np.unique(z[f"t_{k}"], return_index=True)
        out[k] = t, z[f"z_{k}"][i].astype(float)
    return out


def codas(root):
    """S429C tag -> list of dicts: start (s, click-file clock), end, n, voice ('wearer'/'other'/''), type, row."""
    out = {}
    with (Path(root) / "S19A/retag.csv").open(newline="") as f:
        for row, r in enumerate(csv.DictReader(f), 2):
            tag, n, s = year(r["Tag"]), int(r["nClicks"]), float(r["TsTo"])
            if tag == "sw15_091a" and s > SKIP_091A:
                s += LOST_091A
            gaps = [float(r[f"ICI{k}"]) for k in range(1, min(n, 41))]
            out.setdefault(tag, []).append({
                "start": s, "end": s + sum(gaps), "n": n, "gaps": gaps, "row": row, "rec": r["REC"],
                "voice": {"1.0": "wearer", "0.0": "other"}.get(r["Focal"], ""), "type": r["guy_coda_type"],
                "whale": r["Whale"], "name": r["Name"]})
    return {k: sorted(v, key=lambda c: c["start"]) for k, v in out.items()}


def sensors(root, tag):
    """10 Hz arrays p (depth m), pitch, roll, head (rad), A (n x 3), on the sensor clock (= coda clock)."""
    from scipy.io import loadmat
    f = next(Path(root, "S06").glob(f"{tag}prh*.mat"))
    d = loadmat(f, squeeze_me=True, variable_names=["p", "pitch", "roll", "head", "A", "fs"])
    fs = float(d["fs"])
    x = {k: np.asarray(d[k], float) for k in ("p", "pitch", "roll", "head")}
    x["A"] = np.asarray(d["A"], float)
    if fs != 10:
        t0, t1 = np.arange(len(x["p"])) / fs, np.arange(int((len(x["p"]) - 1) / fs * 10) + 1) / 10
        for k in ("pitch", "roll", "head"):
            ok = np.isfinite(x[k])
            x[k][ok] = np.unwrap(x[k][ok])
        x = {k: (np.column_stack([np.interp(t1, t0, c) for c in v.T]) if v.ndim == 2 else np.interp(t1, t0, v))
             for k, v in x.items()}
    return x


def sensor_time(tag, t):
    """Click-file time -> sensor/coda clock (they differ on 091a after the skip)."""
    t = np.asarray(t, float)
    return t - LOST_091A * (t > SKIP_091A + LOST_091A) if tag == "sw15_091a" else t


def near_skip(tag, t, margin=30):
    return np.abs(np.asarray(t, float) - SKIPS[tag]) < margin if tag in SKIPS else np.zeros(np.shape(t), bool)


def shared_mask(a, b, off, margin=30):
    """Clicks of tag a within `margin` s of a click that the file lists for both a and b (b shifted by off)."""
    return nc.beside(a, a[nc.shared(a, b + off)], margin)


def p_upper(null, obs):
    """One-sided p of obs against the finite null draws (missing draws do not count)."""
    null = np.asarray(null, float)
    null = null[np.isfinite(null)]
    return (1 + np.sum(null >= obs)) / (1 + len(null))
