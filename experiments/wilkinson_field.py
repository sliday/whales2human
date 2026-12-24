"""T-2497. Does removing the repeated-delay veto change T-1152's sample?"""

import sys
from collections import Counter
from pathlib import Path
from unittest.mock import patch
from urllib.request import urlopen

import numpy as np

HERE = Path(__file__).resolve().parent / "adeon-onsets"
sys.path.insert(0, str(HERE))
import acoustic
import fetch
import forecast
from inventory import read_rows


def load(folder, files):
    folder.mkdir(exist_ok=True, parents=True)

    def get(url):
        with urlopen(url, timeout=150) as src:
            return src.read()

    with patch.object(fetch, "get", get):
        for item in fetch.inputs("test"):
            if Path(item["path"]).name in files:
                fetch.fetch((folder, item))


def matches(a, b, width):
    delay = a[:, None] - b
    v = np.sort(delay[abs(delay) < 19200])
    if not len(v):
        return 0, None, 0, 0
    count = v.searchsorted(v + width) - np.arange(len(v))
    start = v[count.argmax()]
    support = (delay >= start) & (delay < start + width) & (delay < 19200)
    return (
        int(max(count)),
        int(start),
        int(support.any(1).sum()),
        int(support.any(0).sum()),
    )


def inspect_lags(key, tracks):
    i, j, t = key

    def ticks(k):
        times = tracks[k][:, 0]
        return np.rint(16000 * times[forecast.ready(times) <= t][-32:]).astype(int)

    a, b = ticks(i), ticks(j)
    best = matches(a, b, 400)
    gaps = np.diff(b[:-6])
    controls = []
    for shift in range(1, len(gaps)):
        altered = b.copy()
        altered[1:-6] = b[0] + np.cumsum(np.roll(gaps, shift))
        assert np.array_equal(altered[-7:], b[-7:])
        controls.append(matches(a, altered, 400)[0])
    print(
        "lags",
        key,
        len(a),
        len(b),
        best,
        "tight",
        matches(a, b, 64)[0],
        "rotations",
        len(controls),
        "veto",
        sum(c >= 5 for c in controls),
        "as large",
        sum(c >= best[0] for c in controls),
    )


def exposed(rows):
    return {
        (int(r["A"]), int(r["B"]), float(r["t"])): str(r["y"])
        for r in rows
        if int(r["cue"])
    }


def analyze_one(path, ref, log):
    x = acoustic.decode(path)
    b = forecast.select(acoustic.detect(x))
    duration = len(x) / acoustic.FS
    original, tracks, counts = forecast.analyze(b, duration)
    for key in (
        "trains",
        "starts",
        "active_pairs",
        "unstable_B",
        "old_or_locked",
        "close",
        "echo_risk",
        "leading_copy",
    ):
        assert counts[key] == int(ref[key]), (path.name, key)
    assert len(b) == int(ref["physical"]) and len(original) == int(ref["opportunities"])
    first = exposed(original)
    assert len(first) == int(ref["exposed"])
    if ref["calibrated"] == "1":
        assert first == exposed([r for r in log if r["file"] == path.name])
    # Each detector peak belongs to at most one track. This identifies calls made at cue events.
    flags = {k: forecast.states(v) for k, v in tracks.items()}
    cue = {
        t: int(flag == 2)
        for k, v in tracks.items()
        for t, flag in zip(v[:, 0], flags[k], strict=True)
    }
    assert len(cue) == sum(map(len, tracks.values()))
    lag = Counter()
    lock = forecast.copy_lock

    def count(a, b):
        rejected = lock(a, b)
        if cue[a[-1]]:
            lag["calls"] += 1
            lag["rejected"] += int(rejected)
        return rejected

    with patch.object(forecast, "copy_lock", count):
        check = forecast.eligible(tracks, flags, Counter())
        assert [(r["t"], r["A"], r["B"]) for r in original] == [
            (r["t"], r["A"], r["B"]) for r in check
        ]
    az = counts["echo_risk"] - lag["rejected"]
    assert az >= 0
    with patch.object(forecast, "copy_lock", lambda a, b: False):
        new = exposed(forecast.analyze(b, duration)[0])
    if ref["calibrated"] == "1":
        for k in sorted(new.keys() - first.keys()):
            if new[k] != "?":
                inspect_lags(k, tracks)
    assert all(first[k] == new[k] for k in first.keys() & new.keys())
    print(
        path.stem,
        "cal",
        ref["calibrated"],
        "angle",
        az,
        "checked",
        lag["calls"],
        "blocked",
        lag["rejected"],
        "before",
        first,
        "after",
        new,
        flush=True,
    )
    return first, new, az, lag["rejected"]


def main(folder):
    root = HERE / "results"
    clips = read_rows(root / "test-clips.csv")
    log = [r for r in read_rows(root / "decisions.csv") if r["split"] == "test"]
    files = {r["file"] for r in clips if int(r["echo_risk"])}
    assert len(files) == 7 and len(clips) == 72
    load(folder, files)
    change = Counter()
    summary = Counter()
    changes = Counter()
    original = Counter(r["y"] for r in log if int(r["cue"]))
    for r in clips:
        name = r["file"]
        if r["calibrated"] == "1":
            summary.update(
                {
                    k: int(r[k])
                    for k in (
                        "active_pairs",
                        "unstable_B",
                        "old_or_locked",
                        "close",
                        "leading_copy",
                        "echo_risk",
                        "exposed",
                    )
                }
            )
        if name not in files:
            assert r["calibrated"] == "1" or int(r["exposed"]) == 0
            continue
        old, new, angle, rejected = analyze_one(folder / name, r, log)
        if r["calibrated"] == "1":
            assert not old.keys() - new.keys()
            summary["azimuth"] += angle
            summary["repeated"] += rejected
            changes.update(new[k] for k in new.keys() - old.keys())
            change[r["date"]] += sum(new[k] != "?" for k in new.keys() - old.keys())
    assert summary["echo_risk"] == summary["azimuth"] + summary["repeated"]
    assert summary["exposed"] == sum(original.values())
    print(
        "calibrated",
        dict(summary),
        "upper bound",
        sum(summary[k] for k in ("exposed", "old_or_locked", "echo_risk")),
    )
    for label, y in [("before", original), ("after", original + changes)]:
        print(label, "hits other unknown", y["1"], y["0"], y["?"])
    print(
        "calibrated known additions",
        sum(change.values()),
        "by affected date",
        dict(change),
    )
    print(
        "delete one",
        sorted(
            {
                sum(change.values()) - change[r["date"]]
                for r in clips
                if r["calibrated"] == "1"
            }
        ),
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
