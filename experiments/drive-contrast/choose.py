"""Choose between two intervals by voltage alone; never open a receiver file."""

import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "drive-catalog"))
import cuts
import scan
import verify


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def rivals(scores):
    require(scores.shape == (len(scores), len(scores)), "not square")
    require(
        np.isfinite(scores).all()
        and np.allclose(np.diag(scores), 1, rtol=0, atol=1e-9),
        "self match",
    )
    return (np.count_nonzero(scores >= 0.15, axis=1) - 1).tolist()


def pick(a, b):
    diff = a.count(0) - b.count(0)
    return 7 if diff > 0 else 12 if diff < 0 else None


def combine(x, need):
    require(
        x.ndim == 3 and x.shape[:2] in ((2, 1), (2, 4)) and np.isfinite(x).all(),
        "invalid peaks",
    )
    return np.sort(x, axis=1)[:, -need, :].min(axis=0)


def wave(path):
    x = scan.pressure_or_drive(path)
    require(np.allclose(x, verify.filtered(path), rtol=1e-12, atol=1e-12), "filter")
    return x


def bank(waves):
    spans = [waves[:, a : a + scan.N] for a in scan.START]
    return [(v, scan.templates(v)) for v in spans]


def match(lib, ys, delay):
    need = {1: 1, 4: 3}[len(ys)]
    out = []
    checked = []
    for a, (v, ref) in zip(scan.START, lib, strict=True):
        offset = a + delay - scan.R
        sensors = []
        check = []
        for y in ys:
            z = y[offset : offset + scan.N + 2 * scan.R]
            fast = scan.peaks(ref, z)
            dots = np.concatenate(
                [verify.linear(v[b : b + 18], z) for b in range(0, len(v), 18)]
            )
            require(
                np.allclose(fast, dots, atol=1e-9, rtol=0), "independent peak check"
            )
            sensors.append(fast)
            check.append(dots)
        out.append(sensors)
        checked.append(np.count_nonzero(np.array(check) >= 0.15, axis=0) >= need)
    scores = combine(np.array(out), need)
    require(
        np.array_equal(scores >= 0.15, checked[0] & checked[1]),
        "different candidate sets",
    )
    return scores


def catalog(root):
    cuts.verify(root / "data", "library")
    require(
        cuts.manifest(root / "seven", "library") == (HERE / "seven.sha256").read_text(),
        "second 7 digest",
    )
    utc = (root / "data/utc.txt").read_text().splitlines()
    require(
        len(utc) == 180
        and utc
        == sorted(set(utc))
        == (root / "seven/utc.txt").read_text().splitlines(),
        "key order",
    )
    return utc


def waves(root, second):
    src = root / {7: "seven", 12: "data"}[second]
    return np.stack([wave(src / f"v{j:03}.f32") for j in range(180)])


def choose(root):
    catalog(root)
    counts = []
    for second in (7, 12):
        x = waves(root, second)
        lib = bank(x)
        mat = np.stack([match(lib, [y], 0) for y in x])
        row = rivals(mat)
        counts.append(row)
        print(
            second,
            "self",
            len(row),
            "isolated",
            row.count(0),
            "directed rivals",
            sum(row),
            "of",
            len(row) * (len(row) - 1),
            flush=True,
        )
        del mat, lib, x
    print("receiver key | rivals at 7 | rivals at 12")
    for j, (a, b) in enumerate(zip(*counts, strict=True)):
        print(j, a, b)
    print("choice", pick(*counts))


if __name__ == "__main__":
    choose(Path(sys.argv[1]))
