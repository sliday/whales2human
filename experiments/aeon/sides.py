"""Is the common pace shared by all whales of the hour, or only by whales on the same side of the recorder? sides-plan.md

    python3 sides.py wav screen WORK ; python3 sides.py wav detect WORK      scan.py, for a recorder whose files are WAV
    python3 sides.py score pace.csv [pace.csv ...]                           tables of pace.py

Whales, paces, pairs, weights and weeks are those of aeon.py. Near: less than 90 degrees apart. Far: 90 degrees or more."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aeon as A

P = A.P
SIDE = 90.0


def wav(args):
    """The files of one recorder are WAV, 12 bytes for each moment. scan.py reads the length of a file from a FLAC header"""
    import io

    import lander
    import scan
    import soundfile as sf

    flac = lander.load

    def load(name, seconds=None, size=None):
        if name.endswith(".flac"):
            return flac(name, seconds, size)
        with sf.SoundFile(io.BytesIO(lander.fetch(name, int(seconds * lander.FS * 12) + 4000 if seconds else None))) as f:
            if f.samplerate != lander.FS or f.channels != 4:
                raise ValueError(f"unexpected format {f.samplerate} Hz, {f.channels} channels")
            return f.read(int(seconds * lander.FS) if seconds else -1, dtype="float32").T

    lander.load = load
    sys.argv = ["scan.py", *args]
    scan.main()


def by_week(d, z, p):
    """Sums per recorder and week"""
    u, N, M = A.terms(d["station_day"][p[:, 0]], z[p[:, 0]], z[p[:, 1]])
    out = {}
    for day, w, n, m in zip(u, A.weeks(u), N, M):
        x = out.setdefault((day[:-8], w), [0.0, 0.0])
        x[0] += n
        x[1] += m
    return out


def contrast(name, d, z, p, q, reps=4000):
    """Score of the pairs p minus score of the pairs q. Whole weeks are drawn, with all their pairs of both kinds"""
    a, b = by_week(d, z, p), by_week(d, z, q)
    if len(b) < 3 or len(a) < 3:
        return print(f"  {name}: {len(p)} and {len(q)} pairs")
    w = sorted(set(a) | set(b))
    T = np.array([[*a.get(k, (0, 0)), *b.get(k, (0, 0))] for k in w])
    G = T[np.random.default_rng(0).integers(0, len(w), (reps, len(w)))].sum(1)
    with np.errstate(invalid="ignore", divide="ignore"):
        c = np.nanpercentile(G[:, 0] / G[:, 1] - G[:, 2] / G[:, 3], [2.5, 97.5])
    t = T.sum(0)
    s = t[0] / t[1] - t[2] / t[3]
    print(f"  {name:46s} {s:+.2f}  95% [{c[0]:+.2f}, {c[1]:+.2f}]  {len(p)} and {len(q)} pairs, {len(a)} and {len(b)} weeks")
    return s, c, len(b)


def score(paths):
    d = P.read(paths)
    p = P.pairs(d)
    z = P.centred(d, p)
    gap = abs(P.turn(d["bearing"][p[:, 0]] - d["bearing"][p[:, 1]]))
    near, far = p[gap < SIDE], p[gap >= SIDE]
    print(f"{', '.join(Path(x).name for x in paths)}: {len(z)} whales, {len(p)} pairs")
    s, c, w = contrast("1. near minus far", d, z, near, far)
    A.verdict(s, c, w, None)
    s, c, w = A.alike("2. near", d, z, near)
    A.verdict(s, c, w, A.strangers(d, z, near))
    s, c, w = A.alike("   far", d, z, far)
    v = A.strangers(d, z, far)
    print(f"    {'whales of other days':44s} {v.mean():+.2f}  95% below {np.percentile(v, 95):+.2f}, p {(1 + (v >= s).sum()) / (len(v) + 1):.4f}")
    print("Without a vote")
    for lo, hi in ((12, 25), (25, 45), (45, 90), (90, 135), (135, 181)):
        A.alike(f"   {lo} to {min(hi, 180)} degrees apart", d, z, p[(gap >= lo) & (gap < hi)])
    contrast("   near without the closest, 25 to 90 degrees", d, z, p[(gap >= 25) & (gap < SIDE)], far)
    both = np.intersect1d(d["recording"][near[:, 0]], d["recording"][far[:, 0]])
    contrast("   only recordings with near and far pairs", d, z, *(x[np.isin(d["recording"][x[:, 0]], both)] for x in (near, far)))
    count = np.log([(d["recording"] == r).sum() for r in d["recording"]])
    y = A.without(d, p, count, d["noise"], d["snr"], np.sin(np.pi * d["hour"] / 12), np.cos(np.pi * d["hour"] / 12))
    contrast("   number, noise, loudness, clock taken out", d, y, near, far)
    slow = (d["pace"][p] > 0.45).all(1)
    y = P.centred(d, p[slow])
    contrast("   both slower than 0.45 s", d, y, p[slow & (gap < SIDE)], p[slow & (gap >= SIDE)])
    for x in np.unique(d["season"]):
        k = d["season"][p[:, 0]] == x
        contrast(f"   {x}", d, z, p[k & (gap < SIDE)], p[k & (gap >= SIDE)])


if __name__ == "__main__":
    wav(sys.argv[2:]) if sys.argv[1] == "wav" else score(sys.argv[2:])
