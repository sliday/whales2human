"""Independent score recount using channel-2 overlap anchors and a SciPy fit."""
import argparse
import csv
import hashlib
import math
from collections import defaultdict
from hashlib import blake2b
from pathlib import Path
import wave

import numpy as np
from scipy.ndimage import maximum_filter1d
from scipy.optimize import minimize
from scipy.signal import butter, sosfiltfilt

FS = 120000
CLIPS = tuple(i for i in range(1204, 1423) if i != 1390)
TABLE_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
MANIFEST_SHA = "1511145cda657fe198c5b96239d6ff5cba6b3770441ed182686dc362dab8f383"


def verify(root):
    manifest = Path("experiments/stereo-caller-label.sha256").read_bytes()
    if hashlib.sha256(manifest).hexdigest() != MANIFEST_SHA:
        raise ValueError("manifest hash mismatch")
    for line in manifest.decode("utf-8").splitlines():
        digest, rel = line.split(maxsplit=1)
        if hashlib.sha256((root / rel).read_bytes()).hexdigest() != digest:
            raise ValueError(f"WAV hash mismatch: {rel}")
    table = root / "S19A/dswp-2014-2016-retagged-maor-2025.csv"
    if hashlib.sha256(table.read_bytes()).hexdigest() != TABLE_SHA:
        raise ValueError("S19A hash mismatch")


def rows_from_table(path):
    raw = []
    with path.open(encoding="utf-8-sig", newline="") as f:
        for line, row in enumerate(csv.DictReader(f), 2):
            if 2 <= line <= 219 and row.get("Tag") == "sw061b":
                raw.append((line, row))
    recs = []
    for _, row in sorted(raw):
        if row["REC"] not in recs:
            recs.append(row["REC"])
    ordered = []
    for rec in recs:
        ordered.extend(sorted((x for x in raw if x[1]["REC"] == rec),
                              key=lambda x: (int(float(x[1]["Whale"])), x[0])))
    if len(ordered) != 218:
        raise ValueError("unexpected mapping size")
    out = []
    for clip, (line, row) in zip(CLIPS, ordered):
        ts, duration = float(row["TsTo"]), float(row["Duration"])
        times = [ts]
        for j in range(1, int(float(row["nClicks"]))):
            gap = float(row.get(f"ICI{j}") or 0)
            if gap <= 0:
                break
            times.append(times[-1] + gap)
        out.append((clip, line, row, ts, duration, times))
    return out


def alternate_components(root):
    # Independent from #83's channel-1 implementation: channel-2 peak hashes,
    # followed by exact extension of a matched run to 50 ms.
    audio = {}
    seen = defaultdict(list)
    anchors_by_pair = defaultdict(list)
    for clip in CLIPS:
        with wave.open(str(root / f"S07/{clip}.wav"), "rb") as f:
            assert (f.getframerate(), f.getnchannels(), f.getsampwidth()) == (FS, 2, 2)
            x = np.frombuffer(f.readframes(f.getnframes()), "<i2").reshape(-1, 2)
        audio[clip] = x
        a = np.abs(x[:, 1].astype(np.int32))
        peaks = np.flatnonzero((a == maximum_filter1d(a, 241)) & (a > 0))
        pending = []
        for i in peaks:
            if i < 120 or i + 120 >= len(x):
                continue
            digest = blake2b(x[i-120:i+121].tobytes(), digest_size=16).digest()
            for other, j in seen[digest]:
                anchors_by_pair[(other, clip)].append((j, int(i)))
            pending.append((digest, (clip, int(i))))
        for digest, value in pending:
            seen[digest].append(value)
    links = set()
    for pair, anchors in anchors_by_pair.items():
        left_audio, right_audio = audio[pair[0]], audio[pair[1]]
        for j, i in anchors:
            before = min(i, j)
            after = min(len(left_audio)-j, len(right_audio)-i)
            mismatch = np.any(left_audio[j-before:j+after] != right_audio[i-before:i+after], axis=1)
            pre = np.flatnonzero(mismatch[:before])
            post = np.flatnonzero(mismatch[before:])
            npre = before-1-pre[-1] if pre.size else before
            npost = post[0] if post.size else after
            lo = j-npre
            hi = j+npost
            if npre+npost >= 6000 and np.unique(left_audio[lo:hi, 0]).size >= 16:
                links.add(pair)
                break
    parent = {i: i for i in CLIPS}
    def find(i):
        if parent[i] != i:
            parent[i] = find(parent[i])
        return parent[i]
    for a, b in links:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[max(ra, rb)] = min(ra, rb)
    return {i: find(i) for i in CLIPS}


def ambient_features(root, clip):
    with wave.open(str(root / f"S07/{clip}.wav"), "rb") as f:
        f.setpos(6000)
        raw = np.frombuffer(f.readframes(48000), "<i2").reshape(-1, 2).astype(float)
    filt = sosfiltfilt(butter(4, [2000, 45000], fs=FS, btype="bandpass", output="sos"), raw, axis=0)
    freq = np.fft.rfftfreq(65536, 1/FS)
    power = np.abs(np.fft.rfft(filt*np.hanning(48000)[:, None], n=65536, axis=0))**2
    edges = 2000*(45000/2000)**(np.arange(9)/8)
    f = [20*np.log10(max(np.sqrt(np.mean(raw[:, c]**2))/32768, 1e-12)) for c in range(2)]
    total = power[(freq >= 2000)&(freq <= 45000)].sum(axis=0)
    for c in range(2):
        for lo, hi in zip(edges[:-1], edges[1:]):
            f.append(power[(freq >= lo)&(freq < hi), c].sum()/total[c] if total[c] else 0.)
    return np.asarray(f)


def fit_one(train_x, train_y, test_x):
    mean, sd = train_x.mean(axis=0), train_x.std(axis=0)
    sd[sd == 0] = 1
    a, b = (train_x-mean)/sd, (test_x-mean)/sd
    # liblinear's C=1 objective with its unit-scaled synthetic intercept.
    def objective(theta):
        z = a@theta[:-1] + theta[-1]
        loss = np.logaddexp(0, z).sum() - (train_y*z).sum() + .5*np.dot(theta, theta)
        residual = 1/(1+np.exp(-np.clip(z, -40, 40))) - train_y
        grad = np.r_[a.T@residual + theta[:-1], residual.sum() + theta[-1]]
        return loss, grad
    result = minimize(objective, np.zeros(a.shape[1]+1), jac=True, method="L-BFGS-B",
                      options={"ftol": 1e-14, "gtol": 1e-10, "maxiter": 10000, "maxls": 50})
    if not result.success and np.linalg.norm(result.jac) > 1e-6:
        raise ValueError(f"independent logistic fit failed: {result.message}")
    z = b@result.x[:-1]+result.x[-1]
    return 1/(1+np.exp(-np.clip(z, -40, 40)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input_root", type=Path)
    root = ap.parse_args().input_root.resolve()
    verify(root)
    rows = rows_from_table(root/"S19A/dswp-2014-2016-retagged-maor-2025.csv")
    component = alternate_components(root)
    if len(set(component.values())) != 149:
        raise ValueError("independent overlap count differs from 149")
    all_clicks = [t for _, _, _, _, _, times in rows for t in times]
    kept = []
    for clip, line, row, ts, dur, times in rows:
        with wave.open(str(root/f"S07/{clip}.wav"), "rb") as f:
            if abs(f.getnframes()/FS-1-dur) > 2/FS:
                raise ValueError(f"duration mismatch {clip}")
        try:
            y = float(row["Focal"])
        except (ValueError, TypeError):
            continue
        if y not in (0,1):
            continue
        if any(ts-.450 <= t <= ts-.050 for t in all_clicks):
            continue
        kept.append((clip, component[clip], int(y), ambient_features(root, clip)))
    groups = sorted({r[1] for r in kept})
    if len(groups) < 100:
        raise ValueError(f"coverage-inconclusive: {len(groups)} eligible components")
    y = np.asarray([r[2] for r in kept])
    g = np.asarray([r[1] for r in kept])
    x = np.vstack([r[3] for r in kept])
    p, p0 = np.zeros(len(y)), np.zeros(len(y))
    for c in groups:
        test = g == c
        train = ~test
        prev = y[train].mean()
        p0[test] = prev
        if len(np.unique(y[train])) < 2:
            p[test] = prev
        else:
            p[test] = fit_one(x[train], y[train], x[test])
    records = []
    for c in groups:
        m = g == c
        b0 = np.mean((p0[m]-y[m])**2)
        b1 = np.mean((p[m]-y[m])**2)
        records.append((c, int(m.sum()), float(b0), float(b1), float(b0-b1)))
    gain = np.mean([r[-1] for r in records])
    positive = sum(r[-1] > 0 for r in records)
    print(f"check_rows={len(kept)} eligible_components={len(records)}")
    print(f"check_equal_component_brier_gain={gain:.12f} positive_components={positive}/{len(records)}")


if __name__ == "__main__":
    main()
