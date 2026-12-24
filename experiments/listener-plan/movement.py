"""Movement of tagged sperm whales, one value a second. Reads no call file. Step 1 of plan.md.

python3 -s movement.py s06 V2.ZIP OUTDIR             27 tags of S06 v2 (Jacobs et al. 2024, CC BY 4.0)
python3 -s movement.py movebank ACCESSORY.ZIP OUTDIR depth of 10 whales, Irvine et al. 2019, CC0
"""
import csv
import datetime
import io
import pathlib
import re
import sys
import zipfile

import numpy as np
import scipy.io


def read(mat):
    """The sensor rows of one tag as published: pressure depth, three angles, acceleration in g with missing values 0."""
    m = scipy.io.loadmat(mat)
    a = np.nan_to_num((m["Aw"] if "Aw" in m else m["A"]).astype(float))
    if np.median(np.linalg.norm(a, axis=1)) > 5:
        a = a / 9.81
    return dict({k: m[k].astype(float).ravel() for k in ("p", "pitch", "roll", "head")}, a=a, fs=float(m["fs"].squeeze()))


def seconds(m):
    """The seven series of one tag, and the last second deeper than 5 m. No value of second s reads a row after second s."""
    fs = float(m["fs"])
    # ten samples a second, the nearest ones (numpy rounds a half to the even neighbour)
    near = np.round(np.arange(int(len(m["p"]) / fs * 10)) * fs / 10).astype(int)
    near = near[near < len(m["p"])]
    near = near[:len(near) // 10 * 10]
    n = len(near) // 10
    p, pitch, roll, head = (m[k][near] for k in ("p", "pitch", "roll", "head"))
    bad = ~np.isfinite(p + pitch + roll + head)
    p, pitch, roll, head = (np.where(bad, 0, a) for a in (p, pitch, roll, head))
    cp, sp, cr, sr, ch, sh = (f(a) for a in (pitch, roll, head) for f in (np.cos, np.sin))
    axes = np.stack([np.stack([cp * ch, cp * sh, sp], -1),
                     np.stack([sr * sp * ch - cr * sh, sr * sp * sh + cr * ch, -sr * cp], -1),
                     np.stack([-cr * sp * ch - sr * sh, -cr * sp * sh + sr * ch, cr * cp], -1)], -2)
    cos = (np.einsum("nij,nij->n", axes[:-10], axes[10:]) - 1) / 2
    rate = np.r_[np.zeros(10), np.degrees(np.arccos(np.clip(cos, -1, 1)))]         # against the posture one second before
    mean = lambda v: v.reshape(-1, 10).mean(1)
    holes = np.r_[0, np.cumsum(bad.reshape(-1, 10).any(1))]
    t = np.arange(10, n - 11)
    fine = np.zeros(n, bool)
    fine[t] = holes[t + 11] == holes[t - 10]

    a, w = m["a"], int(10 * fs)
    c = np.concatenate([np.zeros((1, 3)), np.cumsum(a, 0)])
    hi = np.arange(len(a)) + 1                              # mean of this row and the ones before it, 10 s in all
    lo = np.maximum(hi - w, 0)
    dynamic = np.abs(a - (c[hi] - c[lo]) / (hi - lo)[:, None]).sum(1)
    jerk = np.r_[0, np.linalg.norm(np.diff(a, axis=0), axis=1) * fs]
    sec = np.minimum((np.arange(len(a)) / fs).astype(int), n)
    count = np.maximum(np.bincount(sec, minlength=n + 1)[:n], 1)
    per = lambda v: np.bincount(sec, v, n + 1)[:n] / count
    deep = np.flatnonzero(p[::10] > 5)
    return dict(p=p[::10], level=mean(axes[:, 0, 0]) + 1j * mean(axes[:, 0, 1]), up=mean(axes[:, 0, 2]), rate=mean(rate),
                fine=fine, odba=per(dynamic), jerk=per(jerk),
                roll=per(np.cos(np.nan_to_num(m["roll"]))), until=deep[-1] if len(deep) else 0)


def s06(path, out):
    (out / "raw").mkdir(exist_ok=True)
    z = zipfile.ZipFile(path)
    for name in z.namelist():
        g = re.search(r"sw(\d\d_\d{3}[a-z])prh\d+\.mat$", name)
        if g:
            raw = read(io.BytesIO(z.read(name)))
            r = seconds(raw)
            np.savez(out / "raw" / f"{g[1]}.npz", **raw)    # power.py plants reactions here, before any filter
            np.savez_compressed(out / f"{g[1]}.npz", **r)
            print(g[1], len(r["p"]), "seconds, last below 5 m", r["until"], flush=True)


def movebank(path, out):
    z = zipfile.ZipFile(path)
    name = [i for i in z.namelist() if i.endswith("accessory.csv") and "MACOSX" not in i][0]
    base, whales = datetime.datetime(2007, 1, 1), {}
    for r in csv.reader(io.TextIOWrapper(z.open(name), "utf-8")):
        if r[0] != "event-id" and r[3] != "":
            t = int((datetime.datetime.fromisoformat(r[2][:19]) - base).total_seconds())
            whales.setdefault(r[7], []).append((t, -float(r[3])))
    for whale, rows in whales.items():
        t, d = map(np.array, zip(*rows))
        t, first = np.unique(t, return_index=True)          # a second listed twice keeps its first row
        p = np.full(t[-1] - t[0] + 1, np.nan, np.float32)
        p[t - t[0]] = d[first]
        np.savez_compressed(out / f"adb_{whale}.npz", p=p)
        print(whale, len(p), "seconds, listed", round(np.isfinite(p).mean(), 3), flush=True)


if __name__ == "__main__":
    folder = pathlib.Path(sys.argv[3])
    folder.mkdir(parents=True, exist_ok=True)
    {"s06": s06, "movebank": movebank}[sys.argv[1]](sys.argv[2], folder)
