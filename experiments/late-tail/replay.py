"""Recompute the S04 late-energy check from four original FLACs."""
import hashlib
from pathlib import Path
import subprocess
import sys

import numpy as np
from scipy.ndimage import median_filter, uniform_filter1d
from scipy.signal import butter, find_peaks, sosfiltfilt
from scipy.stats import rankdata, spearmanr

FS = 60000
HASHES = {
    "a15": "577804ca0c4f31110a7b09d96b04c82d2824ce3c8c4f02a8b3ed37d246fc6048",
    "b19": "9066371a27f38d9aceedba0a9815ae30a6c04ac57f4dcf89d163ae49fe1817c1",
    "a16": "fcffb271eef54456b40434d609c2083ffacc39e36a0ff8e7050b51f1b573ad52",
    "b21": "8ce8a330d56a47679daf59c1a81f8d82de29700bc5ab2c5b61084bb8bf7d4802",
}


def measure(folder, key):
    path = folder / f"sw140{key[0]}_Coda_{key[1:]}.flac"
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != HASHES[key]:
        raise ValueError(f"Unexpected audio for {key}")
    decoded = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-xerror", "-i", "pipe:0", "-f", "f32le", "-"],
        input=raw,
    )
    x = np.frombuffer(decoded, "<f4")
    y = sosfiltfilt(butter(3, [2000, 25000], fs=FS, btype="band", output="sos"), x)
    env = np.sqrt(np.maximum(0, uniform_filter1d(y*y, 3)))
    floor = median_filter(env[:len(env)//60*60].reshape(-1, 60).max(1), 1001)
    p = find_peaks(env, distance=2400)[0]
    p = p[(p > 1700) & (p < len(env)-800)]
    contrast = env[p] / np.maximum(1/32768, floor[p//60])
    keep = contrast > 5
    p = p[keep]
    y = sosfiltfilt(butter(3, [2000, 19500], fs=FS, btype="band", output="sos"), x)
    energy = y[p[:, None] + np.arange(-60, 780)] ** 2
    share = energy.reshape(len(p), 14, 60).sum(2) / energy.sum(1)[:, None]
    return p/FS, contrast[keep], share


def diagnostics(t, a, b, left, right):
    """Exploratory checks added after review. Bouts use the A clock."""
    x, y = left[:, 11], right[:, 11]
    higher = a > b
    bouts = np.split(np.arange(len(t)), np.flatnonzero(np.diff(t) > 1) + 1)
    bins = t // 10
    print("bouts", len(bouts), "unique times", len(np.unique(t)))
    print("bins from -1 ms", [round(float(spearmanr(u, v).statistic), 8)
                               for u, v in zip(left.T, right.T)])
    ratio = np.log(a / b)
    for name, z in [("A", a), ("B", b), ("min", np.minimum(a, b)),
                    ("max", np.maximum(a, b)), ("absolute ratio", abs(ratio)), ("time", t)]:
        low = z <= np.median(z)
        print(name, "median split", [float(spearmanr(x[m], y[m]).statistic) for m in (low, ~low)])
    for z, c in [(x, a), (y, b)]:
        print("share vs time, ratio, own contrast", spearmanr(np.c_[z, t, ratio, c]).statistic[0, 1:],
              "medians", np.median(z[higher]), np.median(z[~higher]))
    ranks = rankdata(np.c_[x, y], axis=0)
    for groups in ([higher, ~higher], bouts):
        residual = ranks.copy()
        for g in groups:
            residual[g] -= ranks[g].mean(0)
        print("centred ranks", np.corrcoef(residual.T)[0, 1])
    # Exact expectation over uniform within-bout permutations of B ranks.
    expected = ranks[:, 1].copy()
    for g in bouts:
        expected[g] = expected[g].mean()
    print("shuffle mean", np.dot(ranks[:, 0] - ranks[:, 0].mean(), expected) /
          (len(t) * ranks.std(0).prod()))
    rng = np.random.default_rng(2546)
    if len(t) == 82:
        order = rng.random((20000, len(t))).argsort(axis=1)
        scores = []
        for idx in np.split(order, [higher.sum()], axis=1):
            u, v = (rankdata(z[idx], axis=1) for z in (x, y))
            scores.append(np.mean((u-u.mean()) * (v-v.mean()), axis=1) / (u.std()*v.std()))
        print("random splits", np.quantile(scores, [.025, .5, .975]),
              "either, both below", np.sum(np.min(scores, axis=0) < .3),
              np.sum(np.max(scores, axis=0) < .3))
    draws = rng.integers(len(bouts), size=(5000, len(bouts)))
    for mask in (higher, ~higher):
        loo = [spearmanr(x[m], y[m]).statistic for k in np.unique(bins)
               if (m := mask & (bins != k)).sum() >= 2]
        boot = []
        for draw in draws:
            idx = np.concatenate([bouts[k] for k in draw])
            idx = idx[mask[idx]]
            if len(np.unique(idx)) >= 2:
                boot.append(spearmanr(x[idx], y[idx]).statistic)
        print("omit bin", min(loo), max(loo), "bootstrap", len(boot), np.quantile(boot, [.025, .975]))


def replay(folder, a, b, offset):
    ta, ca, ea = measure(folder, a)
    tb, cb, eb = measure(folder, b)
    print(a, b, "detections", len(ta), len(tb))
    d = np.sort((ta[ca >= 150, None] - tb[cb >= 150]).ravel())
    widths = np.searchsorted(d, d + .020) - np.arange(len(d))
    k = widths.argmax()
    print("offset, support", np.median(d[k:k+widths[k]]), widths[k])
    for shift in (-1, 0, 1):
        i, j = np.where(abs(ta[:, None] - (tb + offset + shift)) < .012)
        valid = (np.minimum(ca[i], cb[j]) >= 30) & (np.maximum(ca[i], cb[j]) >= 300)
        i, j = i[valid], j[valid]
        print("shift", shift, "pairs", len(i))
        if shift:
            continue
        diagnostics(ta[i], ca[i], cb[j], ea[i], eb[j])
        higher = ca[i] > cb[j]
        for name, mask in [("pooled", slice(None)), ("A>B", higher), ("A<=B", ~higher)]:
            x, y = ea[i[mask], 11], eb[j[mask], 11]
            rho = spearmanr(x, y).statistic if len(x) >= 2 else np.nan
            print(name, len(x), f"{rho:.6f}")


if __name__ == "__main__":
    replay(Path(sys.argv[1]), "a15", "b19", -1.1906833333333111)
    replay(Path(sys.argv[1]), "a16", "b21", 18.274566666666665)
