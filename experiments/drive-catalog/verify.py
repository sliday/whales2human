"""Full linear convolution, local power, direct products, and event audit."""

import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.signal import butter, fftconvolve, sosfiltfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cuts


def linear(v, z):
    if z.shape != (25800,) or v.shape[1] != 25000:
        raise ValueError("bad span")
    # Reverse pressure and keep only the 801 complete alignments, then reverse lags.
    cc = fftconvolve(v, z[None, ::-1], axes=1, mode="valid")[:, ::-1]
    power = np.r_[z[:25000] @ z[:25000], z[25000:] ** 2 - z[:800] ** 2].cumsum()
    scaled = np.abs(cc) / np.sqrt(np.sum(v**2, axis=1)[:, None] * power)
    idx = scaled.argmax(axis=1)
    y = np.lib.stride_tricks.sliding_window_view(z, 25000)[idx]
    dots = np.abs(np.einsum("ij,ij->i", v, y)) / (
        np.linalg.norm(v, axis=1) * np.linalg.norm(y, axis=1)
    )
    if not np.allclose(dots, scaled.max(axis=1), atol=1e-10, rtol=0):
        raise ValueError("direct mismatch")
    return dots


def vote(scores):
    ok = scores >= 0.15
    if not len(ok) or not np.all(ok.sum(axis=1) == 1):
        return None
    wins = np.where(ok.all(axis=0))[0]
    return int(wins[0]) if len(wins) == 1 else None


def filtered(p):
    x = np.fromfile(p, dtype="<f4").astype(float)
    return sosfiltfilt(butter(4, [0.06, 0.44], btype="bandpass", output="sos"), x)


def audit(root, paths):
    cuts.verify(root, "library")
    utc = (root / "utc.txt").read_text().splitlines()
    assert len(utc) == len(set(utc)) == 180 and utc == sorted(utc)
    waves = np.stack([filtered(root / f"v{i:03}.f32") for i in range(180)])
    allrows = defaultdict(dict)
    count = 0
    for stage, file in zip(("search", "check"), paths, strict=True):
        cuts.verify(root, stage)
        expected = np.fromfile(file, "<f8").reshape(13, 2, 180)
        for (j, r), row in zip(cuts.pairs(stage), expected, strict=True):
            assert r not in allrows[j] and utc[j] == cuts.clock(j)
            (m,) = np.fromfile(root / f"{j}{r}.f64", "<f8")
            delay = round(m * 100000 / 1450)
            y = [filtered(root / f"{j}{r}-{k}.f32") for k in range(4)]
            for shift, scores in zip((0, 13700), row, strict=True):
                low = np.ones(180)
                for a in (5000, 50000):
                    p = a + shift + delay - 400
                    vv = waves[:, a : a + 25000]
                    chunks = []
                    for part in np.array_split(vv, 10):
                        channels = [linear(part, x[p : p + 25800]) for x in y]
                        chunks.append(np.partition(channels, 1, axis=0)[1])
                    low = np.minimum(low, np.concatenate(chunks))
                if not np.allclose(
                    low, scores, rtol=0, atol=1e-9
                ) or not np.array_equal(low >= 0.15, scores >= 0.15):
                    raise ValueError(f"check {j} {r} {shift}")
                count += len(scores)
            allrows[j][r] = row
    print("verified receiver-key scores incl shams", count)
    assert sorted(allrows) == list(range(67, 72)) + list(range(78, 82))
    print(
        "event | key | omit each receiver | largest sham | 76..83 intersection (27th)"
    )
    confirmed = {}
    alarms = 0
    for j, rows in sorted(allrows.items()):
        labels = sorted(rows)
        assert "".join(labels) == ("CD" if j < 78 else "ABCD")
        real, sham = np.stack([rows[k] for k in labels], axis=1)
        confirmed[j] = vote(real)
        alarms += int(np.count_nonzero(sham >= 0.15))
        other = [
            f"{k}:{vote(np.delete(real, i, axis=0))}" for i, k in enumerate(labels)
        ]
        inside = (
            (np.flatnonzero((real[:, 76:84] >= 0.15).all(axis=0)) + 76).tolist()
            if j >= 78
            else "-"
        )
        print(j, confirmed[j], *other, f"{sham.max():.6f}", inside)
    controls = sum(confirmed[i] == i for i in range(67, 72))
    ww = [confirmed[i] for i in range(78, 82)]
    print("sham hits", alarms, "positive controls", controls, "/5")
    for name, seq in [("listed", range(78, 82)), ("plus two", range(80, 84))]:
        print(name, sum(a == b for a, b in zip(ww, seq, strict=True)), "/4")
    print("unique", sum(i is not None for i in ww), "/4")
    for i, k in enumerate(ww, 78):
        print(utc[i], "=>", utc[k] if k is not None else "unresolved")
    import scan

    ok = scan.recovered(ww)
    print(
        "prediction",
        "inconclusive" if alarms or controls != 5 else "pass" if ok else "fail",
    )


if __name__ == "__main__":
    audit(Path(sys.argv[1]), sys.argv[2:])
