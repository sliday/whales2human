"""Independently check the two May time-order examples against densely moved templates."""

import argparse
import json
from pathlib import Path
import sys
import numpy as np
from scipy.signal import sosfiltfilt, butter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cohorts import manifest, sheets, checked
from acoustics import decode


def ranks(x, fs, band):
    y = sosfiltfilt(butter(4, band, btype="bandpass", fs=fs, output="sos"), x)
    top = np.abs(y[: len(y) // 60 * 60].reshape(-1, 60)).max(axis=1)
    # Deliberately use a loop over offsets, not a rolling view as in other_mic.
    region = top[100:-100]
    c = np.ones(len(region), int)
    for u in range(1, 101):
        c += top[100 + u : len(top) - 100 + u] >= region
        c += top[100 - u : len(top) - 100 - u] >= region
    return np.pad(c / 201, 100, constant_values=1)


def fit(template, n, ref, q, moves):
    centers = np.rint((template + ref) * 1000).astype(int)
    offs = np.array(sorted(range(-20, 21), key=lambda x: (abs(x), x)))
    choices = moves[:, None] + offs
    costs = np.zeros(choices.shape)
    for a in centers[n:]:
        costs += np.log(q[choices + a])
    best = moves + offs[np.argmin(costs, axis=1)]
    test = best[:, None, None] + centers[:n][None, :, None] + np.arange(-2, 3)
    return q[test].min(axis=2), np.take_along_axis(
        test, np.argmin(q[test], axis=2)[:, :, None], axis=2
    )[:, :, 0]


def main(root, out):
    book = {
        s["stem"]: {
            r["line"]: np.array(list(map(float, sorted(r["times"])))) for r in s["rows"]
        }
        for s in sheets(root, True)
    }
    source = book["sw140a_Coda_15"]
    labels = np.concatenate(list(book["sw140b_Coda_19"].values()))
    name = "S04/sw140b_Coda_19.flac"
    fs, x = decode(checked(root / name, manifest("third-pulse-views.sha256")[name]))
    moves = np.r_[0, -np.arange(50, 5001), np.arange(50, 5001)]
    res = {}
    for band in [(2000, 20000), (4000, 18000)]:
        q = ranks(x, fs, band)
        for ai, bi in [(11, 9), (17, 16)]:
            for bump in [-0.005, 0, 0.005]:
                clock = 1.19045 + bump
                a, ax = fit(source[ai], 3, clock, q, moves)
                b, bx = fit(source[bi], 1, clock, q, moves)
                aa = a[:, :2].max(1)
                bb = b[:, 0]
                weak = np.maximum(aa, bb)
                solo = np.maximum(aa[0], bb)
                base = weak[0]
                r = dict(
                    quantiles=[a[0, 0], a[0, 1], bb[0]],
                    frames=[ax[0, 0], ax[0, 1], bx[0, 0]],
                    B_before_A2=int(ax[0, 1] - bx[0, 0]),
                    moved=len(moves) - 1,
                    as_good=int((weak[1:] <= base).sum()),
                    B_only_as_good=int((solo[1:] <= base).sum()),
                    A_only_as_good=int((aa[1:] <= aa[0]).sum()),
                    coarser_as_good=int(
                        ((weak[1:] <= base) & (moves[1:] % 50 == 0)).sum()
                    ),
                )
                if bump == 0:
                    pulse = []
                    for i in range(len(source[bi])):
                        t = source[bi]
                        v, at = fit(np.r_[t[i], np.delete(t, i)], 1, clock, q, moves)
                        pulse.append(
                            dict(
                                rank=float(v[0, 0]),
                                lag_ms=float(at[0, 0] - 1000 * t[i]),
                                near_mark=bool(
                                    abs(labels * 1000 - at[0, 0]).min() <= 10
                                ),
                            )
                        )
                    r["hidden_one_at_a_time"] = pulse
                    r["strong"] = sum(x["rank"] <= 0.05 for x in pulse)
                    r["marked"] = sum(x["near_mark"] for x in pulse)
                res[f"{ai}_{band[0]}_{int(1000 * bump)}"] = r
                print(
                    ai,
                    band[0],
                    bump,
                    r["B_before_A2"],
                    r["as_good"],
                    r["B_only_as_good"],
                    r.get("strong"),
                    r.get("marked"),
                )
    (out / "dense.json").write_text(
        json.dumps(res, sort_keys=True, indent=2, default=lambda x: x.item()) + "\n"
    )


if __name__ == "__main__":
    c = argparse.ArgumentParser()
    c.add_argument("root", type=Path)
    c.add_argument("out", type=Path)
    d = c.parse_args()
    main(d.root, d.out)
