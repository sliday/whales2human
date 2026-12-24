"""Recount the five-minute result through T-1667's own row-wise scorer."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "listener-map"))
import gap  # activate the published correction
import data as d
import listener_map as m


def add_columns(path):
    events = {}
    for tag, clicks in d.clicks(path).items():
        events[tag] = []
        w = m.G["W"][tag]
        s = np.arange(len(w.z)) + w.t0
        # Directly integrate each restart's descent over every overlapping
        # minute, including those that began before the cue.
        ramp = np.zeros(len(s))
        post = np.zeros(len(s))
        slow = np.zeros(len(s))
        previous = -np.inf
        for start in clicks:
            if start - previous >= 120:
                events[tag].append(start)
                window = slice(*s.searchsorted([start - 60, start + 300]))
                t = s[window]
                for duration, out in [(60, ramp), (300, slow)]:
                    sec = np.minimum(t + 60, start + duration) - np.maximum(t, start)
                    out[window] += 10 * np.maximum(sec, 0) / duration
                post[window] += np.where(t >= start, np.maximum(0, start + 60 - t) / 6, 0)
            previous = start
        # Keep parent flags unchanged, append three outcome offsets.
        m.G["cue"][tag] = np.column_stack((m.G["cue"][tag], ramp, post, slow))

    return events


def common_recipient(by, events):
    """Post hoc. Sum responses to every other list once per B before pairing."""
    original = {}
    rows = m.G["L"][2]
    try:
        for b, q in rows.items():
            t = q["t"] + m.G["W"][b].t0
            offset = np.zeros(len(t))
            for a, times in events.items():
                if a != b and a[:8] == b[:8]:
                    for start in times:
                        offset += np.maximum(0, 60 - abs(t + by[a] - start)) / 6
            original[b] = q["r"]
            q["r"] = q["r"] + q["w"] * offset
        return statistic(by)
    finally:
        for tag, residual in original.items():
            rows[tag]["r"] = residual


def statistic(slide, column=None):
    def adjust(r, w, x):
        return r + w * x[:, column] * (10 if column == 2 else 1)

    u, v, _ = m.cells(2, slide, extra=adjust if column is not None else None)
    return u[2] / np.sqrt(v[2] + 1e-9)


def main(root, trials):
    if not __debug__:
        raise RuntimeError("run with assertions enabled")
    path = root / "clall.txt"
    m.load(root / "S06", path, root / "retag.csv")
    events = add_columns(path)
    ref = np.array([statistic(m.slide(np.random.default_rng([1, i]))) for i in range(999)])
    scores = []
    for i in range(200):
        by = m.slide(np.random.default_rng([2, i]))
        row = [statistic(by, c) for c in (None, 2, 9, 10, 11)]
        scores.append(row + [common_recipient(by, events)])
    z = (np.array(scores) - ref.mean()) / ref.std()
    rows = [s for s in trials.read_text().splitlines() if s.split()[0].isdigit()]
    expected = np.array([line.split()[:4] for line in rows], dtype=float)
    np.testing.assert_array_equal(expected[:, 0], np.arange(200))
    np.testing.assert_allclose(z[:, :3], expected[:, 1:], atol=1e-7, rtol=0)
    print("zero, repeated, once, post only, slow, shared B:", (abs(z) > 1.96).sum(0))
    zero, once = abs(z[:, 0]) > 1.96, abs(z[:, 2]) > 1.96
    print("both, zero only, once only:", (zero & once).sum(),
          (zero & ~once).sum(), (~zero & once).sum())
    print("max difference from printed scores", abs(z[:, :3] - expected[:, 1:]).max())


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
