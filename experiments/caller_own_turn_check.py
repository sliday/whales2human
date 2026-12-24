"""Independent recount for caller-own-turn (written separately from caller_own_turn.py).

Rebuilds every development and held-out point from the S19A table (pandas) and the
S06 prh files, refits the frozen C1 models on development points, rescores the
held-out dates, reruns the rotation null (own differently seeded generator) and the
future placebo, and recomputes the plan verdict.

    python3 -I experiments/caller_own_turn_check.py RETAG.csv S06_DIR
"""
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.io import loadmat
from scipy.ndimage import median_filter

DEV_DATES = {"2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02", "2015-03-19", "2015-03-26", "2015-03-31"}
TAGDATE = {"061b": "2015-03-02", "078a": "2015-03-19", "078b": "2015-03-19", "078c": "2015-03-19",
           "085a": "2015-03-26", "090a": "2015-03-31", "090b": "2015-03-31", "091a": "2015-04-01",
           "091b": "2015-04-01", "097a": "2015-04-07", "100a": "2015-04-10", "100b": "2015-04-10",
           "103a": "2016-04-12", "106a": "2014-04-16", "106b": "2014-04-16", "114a": "2014-04-24",
           "114b": "2014-04-24", "115b": "2016-04-24", "119a": "2014-04-29", "119b": "2014-04-29",
           "133a": "2016-05-12", "133b": "2016-05-12", "134a": "2016-05-13"}
CUTS = {"078a": 35570, "106a": 30625, "106b": 32145, "119a": 33440, "119b": 31590}  # release - 30 s
COLS = ["turn0", "turn1", "depth", "vspeed", "pitch", "absroll", "rollsd", "activity", "ownhist", "elapsed"]


def known_hashes():
    """Post hoc after review: S06 hashes from experiments/inputs.sha256 (+ 134a from S06 v2)."""
    out = {"sw16_134aprh13.mat": "c325460e2ad22bbdc32c7c736cf769d5f2fdedbf7959d04efdc71ea652349ed6"}
    for line in (Path(__file__).resolve().parent / "inputs.sha256").read_text().splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[1].startswith("S06/"):
            out[parts[1][4:]] = parts[0]
    return out


HASHES = known_hashes()


def prh(folder, code):
    f = list(Path(folder).glob(f"sw1?_{code}prh*.mat"))
    assert len(f) == 1, code
    assert hashlib.sha256(f[0].read_bytes()).hexdigest() == HASHES[f[0].name], f[0].name
    m = loadmat(f[0], squeeze_me=True)
    fs = float(m["fs"])
    p, pit, rol, hd = (np.asarray(m[k], float).ravel() for k in ("p", "pitch", "roll", "head"))
    if code in CUTS:
        k = int(fs * CUTS[code])
        p, pit, rol, hd = p[:k], pit[:k], rol[:k], hd[:k]
    p = p.copy()
    p[0] = p[1]
    dep = np.roll(median_filter(p, 5, mode="nearest"), 2)
    dep[:4] = np.nan
    pit = np.degrees(pit)
    w = int(60 * fs)
    i = int(np.nanargmax(np.where(np.isnan(dep[w:] - dep[:-w]), -np.inf, dep[w:] - dep[:-w])))
    if np.nanmean(pit[i:i + w]) >= 0:
        pit = -pit
    return fs, dep, pit, rol, hd


def win(fs, a, b):
    return np.arange(int(np.floor(fs * a)) + 1, int(np.floor(fs * b)) + 1)


def circ(x):
    return np.degrees(np.arctan2(np.sin(x).mean(), np.cos(x).mean()))


def dang(a, b):
    return abs((a - b + 180) % 360 - 180)


def n_in(x, lo, hi):
    return int(((x > lo) & (x <= hi)).sum())


def points(fs, dep, pit, rol, hd, allt, own):
    allt = np.sort(allt)
    gaps = np.diff(allt) > 60
    starts = np.r_[allt[0], allt[1:][gaps]]
    ends = np.r_[allt[:-1][gaps], allt[-1]]
    grid = sorted({t for a, b in zip(starts, ends) for t in range(int(a // 5) * 5 + 5, int(b + 60) + 1, 5)
                   if t <= b + 60})
    rows = []
    for t in grid:
        if n_in(allt, t - 60, t) == 0:
            continue
        idx = win(fs, t - 21, t + 10)
        if idx[0] < 4 or idx[-1] >= len(dep):
            continue
        seg = [arr[idx] for arr in (pit, hd, rol, dep)]
        if any(not np.isfinite(s).all() for s in seg) or np.abs(seg[0]).max() > 60:
            continue
        h = {u: circ(hd[win(fs, u - 1, u)]) for u in (t - 20, t - 10, t, t + 10)}
        r = rol[win(fs, t - 10, t)]
        R = np.hypot(np.sin(r).mean(), np.cos(r).mean())
        i0, i5 = int(np.floor(fs * t)), int(np.floor(fs * (t - 5)))
        b0 = starts[starts <= t].max()
        rows.append(dict(t=t, y=dang(h[t + 10], h[t]), turn0=dang(h[t], h[t - 10]), turn1=dang(h[t - 10], h[t - 20]),
                         depth=dep[i0], vspeed=(dep[i0] - dep[i5]) / 5, pitch=pit[win(fs, t - 2, t)].mean(),
                         absroll=abs(circ(rol[win(fs, t - 2, t)])), rollsd=np.degrees(np.sqrt(max(0, -2 * np.log(max(R, 1e-12))))),
                         activity=n_in(allt, t - 60, t), ownhist=n_in(own, t - 60, t - 5), elapsed=np.log1p(t - b0),
                         cue=int(n_in(own, t - 5, t) > 0), fut=int(n_in(own, t + 10, t + 15) > 0)))
    cover = list(zip(starts, ends + 60))
    return pd.DataFrame(rows), cover


def ridge_fit(X, y):
    mu, sd = X.mean(0), X.std(0)
    sd[sd == 0] = 1
    A = np.c_[np.ones(len(X)), (X - mu) / sd]
    P = np.eye(A.shape[1]) * 1e-3
    P[0, 0] = 0
    return mu, sd, np.linalg.solve(A.T @ A + P, A.T @ y)


def ridge_pred(m, X):
    return np.c_[np.ones(len(X)), (X - m[0]) / m[1]] @ m[2]


def shift(times, cover, s):
    lens = np.array([b - a for a, b in cover])
    off = np.r_[0, np.cumsum(lens)]
    L = off[-1]
    out = []
    for t in times:
        k = [j for j, (a, b) in enumerate(cover) if a <= t <= b][0]
        x = (off[k] + t - cover[k][0] + s) % L
        j = min(np.searchsorted(off, x, side="right") - 1, len(cover) - 1)
        out.append(cover[j][0] + x - off[j])
    return np.sort(np.array(out))


def main(retag, folder):
    raw = Path(retag).read_bytes()
    assert hashlib.sha256(raw).hexdigest().startswith("17b37605e56a21fb"), "retag checksum"
    df = pd.read_csv(retag, usecols=["Tag", "TsTo", "Focal"])
    frames, covers, codas = [], {}, {}
    for code, date in sorted(TAGDATE.items()):
        sub = df[df.Tag == "sw" + code]
        own = np.sort(sub.loc[sub.Focal == 1, "TsTo"].to_numpy(float))
        if len(own) == 0:
            continue
        fs, dep, pit, rol, hd = prh(folder, code)
        pts, cov = points(fs, dep, pit, rol, hd, sub.TsTo.to_numpy(float), own)
        pts["tag"], pts["date"] = code, date
        frames.append(pts)
        covers[code] = cov
        codas[code] = (own, np.sort(sub.loc[sub.Focal != 1, "TsTo"].to_numpy(float)))
    P = pd.concat(frames, ignore_index=True)
    dev, held = P[P.date.isin(DEV_DATES)], P[~P.date.isin(DEV_DATES)].copy()
    print(f"dev points {len(dev)} cue+ {dev.cue.sum()}; held points {len(held)} cue+ {held.cue.sum()}")
    yd = dev.y.to_numpy()
    mr = ridge_fit(dev[COLS].to_numpy(float), yd)
    mc = ridge_fit(dev[COLS + ["cue"]].to_numpy(float), yd)
    mf = ridge_fit(dev[COLS + ["fut"]].to_numpy(float), yd)

    def gains(H, extra="cue", model=mc, minimum=5):
        g = {}
        for d, q in H.groupby("date"):
            if q[extra].sum() < minimum:
                continue
            e0 = ((ridge_pred(mr, q[COLS].to_numpy(float)) - q.y) ** 2).mean()
            e1 = ((ridge_pred(model, q[COLS + [extra]].to_numpy(float)) - q.y) ** 2).mean()
            g[d] = e0 - e1
        return g

    g = gains(held)
    G = np.mean(list(g.values()))
    print("held gains " + " ".join(f"{d}:{v:+.4f}" for d, v in g.items()) + f"  mean {G:+.4f}")
    gf_all = gains(held, "fut", mf, minimum=0)  # placebo scored on the cue-scored dates
    gf = np.mean([gf_all.get(d, np.nan) for d in g])
    print(f"placebo mean on the same dates {gf:+.4f}")
    rng = np.random.default_rng(7)
    null = []
    for _ in range(999):
        H = held.copy()
        for code, q in H.groupby("tag"):
            cov = covers[code]
            L = sum(b - a for a, b in cov)
            own, oth = codas[code]
            o = shift(own, cov, rng.uniform(60, L - 60)) if L > 120 else own
            t = q.t.to_numpy()
            H.loc[q.index, "cue"] = [int(n_in(o, x - 5, x) > 0) for x in t]
            H.loc[q.index, "ownhist"] = [n_in(o, x - 60, x - 5) for x in t]
            H.loc[q.index, "activity"] = [n_in(o, x - 60, x) + n_in(oth, x - 60, x) for x in t]
        r = []
        for d in g:
            q = H[H.date == d]
            r.append(((ridge_pred(mr, q[COLS].to_numpy(float)) - q.y) ** 2).mean()
                     - ((ridge_pred(mc, q[COLS + ["cue"]].to_numpy(float)) - q.y) ** 2).mean())
        null.append(np.mean(r))
    p = (1 + sum(x >= G for x in null)) / 1000
    pos = sum(v > 0 for v in g.values())
    print(f"rotation p {p:.3f}; positive {pos}/{len(g)}")
    if len(g) < 3:
        v = "INCONCLUSIVE (too few dates)"
    elif G > 0 and pos >= np.ceil(2 * len(g) / 3) and p <= 0.05 and gf < G / 2:
        v = "HELD"
    elif G <= 0 or p > 0.20:
        v = "NOT HELD"
    else:
        v = "INCONCLUSIVE"
    print("RECOUNT VERDICT:", v)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
