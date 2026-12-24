"""Enumerate cue orders with the same start, length, click count and multiset of gaps."""

from collections import Counter
from itertools import permutations
import json
from pathlib import Path
import argparse
import sys
import numpy as np
from scipy.signal import butter, sosfiltfilt
from scipy.ndimage import minimum_filter1d

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cohorts import sheets, checked, manifest
from acoustics import decode

CLOCK = 1.19045


def features(audio, frame_offset, rms):
    layers = []
    for band in audio:
        x = band[frame_offset:]
        a = x[: len(x) // 60 * 60].reshape(-1, 60)
        f = np.sqrt(np.mean(a * a, axis=1)) if rms else np.max(np.abs(a), axis=1)
        s = np.lib.stride_tricks.sliding_window_view(f, 201)
        rank = np.mean(s >= f[100:-100, None], axis=1)
        layers.append(np.pad(rank, 100, constant_values=1))
    return np.maximum(*layers)


def coefficients(q, secondary_times, subsample):
    arm = q.copy()
    for s in secondary_times:
        ct = (s * 60000 - subsample) / 60
        arm[int(np.ceil(ct - 10)) : int(np.floor(ct + 10)) + 1] = 1
    return -np.log(minimum_filter1d(arm, size=3))


def brute(u, score):
    origin = u[0]
    rel = np.rint((u - origin) * 1e9).astype(np.int64)
    gaps = np.diff(rel)
    perm = np.array(list(permutations(gaps)), dtype=np.int64)
    pos = np.column_stack([np.zeros(len(perm), dtype=np.int64), perm.cumsum(axis=1)])
    assert np.all(pos[:, -1] == rel[-1]) and np.array_equal(pos[0], rel)
    k = np.rint((origin + CLOCK + pos * 1e-9) * 1000).astype(int)
    assert np.array_equal(k[0], np.rint((u + CLOCK) * 1000).astype(int))
    v = np.stack([score[k + j] for j in range(-10, 11)], axis=1)

    def detail(z):
        eff = (z.sum(axis=2) - z.max(axis=2)).max(1)
        return dict(
            actual=eff[0],
            reversed=eff[-1],
            at_least=int(sum(eff >= eff[0] - 1e-10)),
            above=int(sum(eff > eff[0] + 1e-10)),
            orders=len(eff),
        )

    return dict(primary=detail(v), interior=detail(v[:, :, 1:-1]))


def loo(u, score, subsample, radius):
    bins = np.rint((u + CLOCK) * 1000 - subsample / 60).astype(int)
    offsets = np.array(sorted(range(-radius, radius + 1), key=lambda q: (abs(q), q)))
    m = score[bins[:, None] + offsets[None, :]]
    # Independently sum the others; do not use the target value.
    chosen = [int(np.argmax(np.delete(m, j, axis=0).sum(0))) for j in range(len(u))]
    quality = np.exp(-m[np.arange(len(u)), chosen])
    return dict(
        hits=int((quality <= 0.1 + 1e-12).sum()),
        ranks=quality.tolist(),
        offsets=offsets[chosen].tolist(),
    )


def main(root, out):
    book = {
        s["stem"]: {
            r["line"]: np.array(sorted(map(float, r["times"]))) for r in s["rows"]
        }
        for s in sheets(root, True)
    }
    primary = book["sw140a_Coda_15"]
    other = np.concatenate(list(book["sw140b_Coda_19"].values()))
    name = "S04/sw140b_Coda_19.flac"
    fs, sound = decode(checked(root / name, manifest("third-pulse-views.sha256")[name]))
    assert fs == 60000
    wav = [
        sosfiltfilt(butter(4, band, btype="bandpass", fs=fs, output="sos"), sound)
        for band in [(2000, 20000), (4000, 18000)]
    ]
    trials = {n: dict(sensitivity={}) for n in [8, 9, 16]}
    for sub in (0, 15, 30, 45):
        for rms in (False, True):
            score = coefficients(features(wav, sub, rms), other, sub)
            for n in trials:
                if not sub and not rms:
                    trials[n]["permutation"] = brute(primary[n], score)
                    trials[n]["outside10"] = int(
                        sum(np.min(abs(other - t - CLOCK)) > 0.01 for t in primary[n])
                    )
                for w in (5, 10, 15):
                    trials[n]["sensitivity"][
                        f"{sub}_{'rms' if rms else 'peak'}_{w}"
                    ] = loo(primary[n], score, sub, w)
    for n, r in trials.items():
        print(
            n,
            r["permutation"],
            "outside",
            r["outside10"],
            "held hits",
            Counter(v["hits"] for v in r["sensitivity"].values()),
        )
    (out / "permutation.json").write_text(
        json.dumps(trials, indent=2, sort_keys=True, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("out", type=Path)
    args = cli.parse_args()
    main(args.root, args.out)
