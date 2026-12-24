"""Exploratory second-recorder check. Suffix alignment never sees test pulses."""

import argparse
import json
from pathlib import Path
import sys
import numpy as np
from scipy.signal import butter, sosfiltfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cohorts import sheets, checked, manifest
from acoustics import decode

RECORD = "sw140a_Coda_15"
CLOCK = 1.19045
PAIRS = [(11, 9), (17, 16)]


def stimulus(times, raw, fs, bands):
    filtered = np.abs(
        sosfiltfilt(butter(4, bands, fs=fs, btype="bandpass", output="sos"), raw)
    )
    f = fs // 1000
    assert f * 1000 == fs
    x = filtered[: len(raw) // f * f].reshape(-1, f).max(1)
    window = np.lib.stride_tricks.sliding_window_view(
        np.pad(x, (100, 100), constant_values=np.nan), 201
    )
    count = np.sum(window >= x[:, None], axis=1)
    activity = -np.log(
        count
        / np.minimum(201, 101 + np.minimum(np.arange(len(x)), np.arange(len(x))[::-1]))
    )
    grid = np.arange(-100, 101) * 50

    def matches(i, hold):
        offsets = sorted(range(-20, 21), key=lambda d: (abs(d), d))
        arr = np.rint((times[i] + CLOCK) * 1000).astype(int)[None, :] + grid[:, None]
        pos = arr[:, hold:, None] + offsets
        assert pos.min() >= 0 and pos.max() < len(x)
        score = np.sum(activity[pos], axis=1)
        best = np.array(offsets)[score.argmax(1)]
        pick = arr[:, :hold, None] + best[:, None, None] + np.arange(-2, 3)
        assert pick.min() >= 0 and pick.max() < len(x)
        hits = activity[pick]
        return (
            best,
            hits.max(2),
            np.take_along_axis(pick, hits.argmax(2)[:, :, None], 2)[:, :, 0],
        )

    results = []
    for a, b in PAIRS:
        u, p, h = matches(a, 3)
        v, q, k = matches(b, 1)
        val = np.min(np.c_[p[:, :2], q[:, 0]], axis=1)
        good = val >= np.log(20)
        passes = np.sum(val < val[100])
        margin = h[:, 1] - k[:, 0]
        results.append(
            dict(
                a=a,
                b=b,
                A_offset=int(u[100]),
                B_offset=int(v[100]),
                A1_A2_B1=list(np.exp(-np.r_[p[100, :2], q[100, 0]])),
                real_above=int(passes),
                margin_ms=int(margin[100]),
                moved_passes=int(good.sum() - good[100]),
                supports=bool(
                    good[100]
                    and passes >= 190
                    and abs(u[100] - v[100]) <= 20
                    and margin[100] > 20
                ),
            )
        )
    return results, matches


def main(root, out):
    book = {
        s["stem"]: {
            r["line"]: np.array(sorted(map(float, r["times"]))) for r in s["rows"]
        }
        for s in sheets(root, True)
    }
    b = "sw140b_Coda_19"
    path = "S04/" + b + ".flac"
    f = checked(root / path, manifest("third-pulse-views.sha256")[path])
    fs, raw = decode(f)
    t = book[RECORD]
    ctrl = [
        n
        for n, k in t.items()
        if n not in (11, 9, 17, 16)
        and len(k) >= 4
        and sum(
            len(y) == len(k)
            and abs(abs(y[0] - k[0]) - 1.19) <= 0.1
            and np.max(abs(np.diff(y - k))) <= 0.002
            for y in book[b].values()
        )
        == 1
    ]

    def inside(i):
        return t[i][0] + CLOCK >= 5.123 and t[i][-1] + CLOCK < len(raw) / fs - 5.123

    assert all(inside(i) for pair in PAIRS for i in pair)
    dropped = [i for i in ctrl if not inside(i)]
    ctrl = [i for i in ctrl if inside(i)]
    result = {}
    for band in [(2000, 20000), (4000, 18000)]:
        cases, fit = stimulus(t, raw, fs, band)
        tips = []
        for i in ctrl:
            _, v, _ = fit(i, 2)
            minimum = v.min(1)
            tips.append((minimum[100] >= np.log(20), int(sum(minimum < minimum[100]))))
        result[str(band[0])] = dict(
            examples=cases,
            dropped=len(dropped),
            reference_rows=len(ctrl),
            reference_above=sum(int(a and b >= 190) for a, b in tips),
        )
    (out / "other-mic.json").write_text(
        json.dumps(
            result,
            indent=2,
            sort_keys=True,
            default=lambda v: v.item(),
            allow_nan=False,
        )
        + "\n"
    )
    print(result)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    main(a.root, a.output)
