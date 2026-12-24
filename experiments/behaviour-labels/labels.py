"""Behaviour labels, one per second, from depth and posture (method A) for the S06 v2 tag files.

    python3 labels.py S06_FOLDER --seconds OUT      per-second numbers, too large for the repository
    python3 labels.py S06_FOLDER --at sw15_091a 9000   labels as they could be known at second 9000

Every published label uses later samples. For history call known_at(), which drops them before anything is computed."""
import argparse, csv, hashlib, pathlib
import numpy as np
from scipy.io import loadmat
from scipy.ndimage import binary_closing, median_filter, percentile_filter, uniform_filter1d as mean
from scipy.signal import butter, sosfiltfilt

HERE = pathlib.Path(__file__).parent
PHASE = ["surface", "shallow", "descent", "bottom", "ascent"]
BEHAVIOUR = ["unlabelled", "level_at_surface", "drift_rest"]
POSITION = ["ok", "moved", "unknown"]
STROKE_DEG = 2.5        # smallest stroke, degrees peak to peak
TILT_DEG = 15           # a whale level at the surface reads near 0. More than this, or such a step, marks a moved tag
TAGS = {r["tag"]: r for r in csv.DictReader(open(HERE / "deployments.csv"))}
date = lambda tag: tag[2:4] + "_" + tag[5:8]        # year and day of year


def encounters(days=3):
    """{date: its encounter}, named by the first date. Dates at most `days` apart are one encounter, the independent unit."""
    out, last = {}, None
    for x in sorted({date(t) for t in TAGS}):
        out[x] = out[last] if last and x[:2] == last[:2] and int(x[3:]) - int(last[3:]) <= days else x
        last = x
    return out


def read(folder, tag):
    """Raw columns of one file, after its SHA-256 matched."""
    want = {line.split()[1]: line.split()[0] for line in open(HERE / "inputs.sha256")}
    name = next(n for n in want if n.startswith(tag))
    path = pathlib.Path(folder) / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != want[name]:
        raise ValueError(f"{name}: not the S06 v2 file")
    d = loadmat(path)
    raw = {k: d[k].astype(float) for k in ("Aw", "Mw")}
    raw.update({k: d[k].ravel().astype(float) for k in ("p", "pitch", "roll", "head")})
    return raw, float(d["fs"].item())


def fill(x, bad):
    x, i = x.copy(), np.arange(len(x))
    for v in (x.T if x.ndim > 1 else [x]):
        v[bad] = np.interp(i[bad], i[~bad], v[~bad])
    return x


def clean(tag, raw, fs, until=None):
    """Repair glitches and the pressure zero, then keep the time on the whale. `until` (s) is cut off first."""
    n = len(raw["p"]) if until is None else int(round(until * fs))
    raw = {k: v[:n] for k, v in raw.items()}
    p = raw["p"]
    ref = median_filter(np.where(np.isfinite(p), p, 0), int(5 * fs) | 1)
    bad = ~np.isfinite(p) | (np.abs(p - ref) > 8) | (p < -5) | (p > 1300)
    bad[:int(2 * fs)] = True
    p = fill(p, bad)
    ang = np.c_[raw["pitch"], raw["roll"], raw["head"]]
    gap = ~np.isfinite(np.c_[raw["Aw"], raw["Mw"], ang]).all(1)
    A, M, ang = (fill(v, gap) for v in (raw["Aw"], raw["Mw"], ang))
    s = int(fs * 5)         # zero drift: 2nd percentile of depth within 15 min on either side
    low = p[:len(p) // s * s].reshape(-1, s).min(1)
    zero = np.clip(percentile_filter(low, 2, size=361, mode="nearest"), -3, 1.5)
    p = p - np.interp(np.arange(len(p)), np.arange(len(low)) * s + s / 2, zero)
    a, b = (int(round(int(TAGS[tag][k]) * fs)) for k in ("on_whale_s", "off_whale_s"))
    d = dict(p=p, pitch=ang[:, 0], roll=ang[:, 1], head=ang[:, 2], A=A, M=M)
    return dict({k: v[a:b] for k, v in d.items()}, fs=fs, tag=tag)


def persec(x, d, f=np.add):
    """Mean (or f) of the samples in each whole second."""
    n = int(len(d["p"]) // d["fs"])
    e = np.round(np.arange(n + 1) * d["fs"]).astype(int)
    r = f.reduceat(x[:e[-1]], e[:-1], axis=0)
    if f is not np.add:
        return r
    w = np.diff(e)
    return r / (w[:, None] if x.ndim > 1 else w)


def runs(m):
    m = np.r_[False, m, False]
    return np.flatnonzero(m[1:] != m[:-1]).reshape(-1, 2)


def keep_long(m, n):
    o = np.zeros_like(m)
    for a, b in runs(m):
        o[a:b] = b - a >= n
    return o


def phases(P, pitch):
    """Descent to the first upward pitch, ascent from the last downward pitch, in excursions of 200 m or more."""
    ph, sm = np.zeros(len(P), int), mean(pitch, 10)
    for a, b in runs(P > 5):
        top = P[a:b].max()
        if top < 10:
            continue
        if top < 200:
            ph[a:b] = 1
            continue
        deep = np.arange(a, b)[P[a:b] > 50]
        up, down = deep[sm[deep] > 0], deep[sm[deep] < 0]
        s, e = up[0] if len(up) else b, down[-1] + 1 if len(down) else a
        if a == 0 and P[0] > 200:               # the record starts or ends inside a dive
            s = a
        if b == len(P) and P[-1] > 200:
            e = b
        ph[a:b] = 3
        ph[a:s] = 2
        ph[max(e, s):b] = 4
    return ph


def strokes(d):
    """Cycles of body pitching seen by gravity in the whale's own frame: time, and how well gravity can see them (0-1)."""
    fs = d["fs"]
    low = sosfiltfilt(butter(2, .08, fs=fs, output="sos"), d["A"], axis=0)
    q, D = low[:, 0] ** 2 + low[:, 2] ** 2, d["A"] - low
    x = np.degrees((D[:, 0] * low[:, 2] - D[:, 2] * low[:, 0]) / np.maximum(q, .05))
    x = sosfiltfilt(butter(2, (.1, .6), "band", fs=fs, output="sos"), x)
    z = np.flatnonzero((x[:-1] < 0) & (x[1:] >= 0)) + 1
    see = np.sqrt(np.clip(q, 0, 1))
    if len(z) < 2:
        return np.zeros(0), see
    hi, lo, T = np.maximum.reduceat(x, z)[:-1], np.minimum.reduceat(x, z)[:-1], np.diff(z) / fs
    size = hi - lo
    ok = (size >= STROKE_DEG) & (T > 1.7) & (T < 10) & (hi > .25 * size) & (-lo > .25 * size)
    return np.array([a + x[a:b].argmax() for a, b in zip(z[:-1], z[1:])])[ok] / fs, see


def angle(u, v):
    return np.degrees(np.arccos(np.clip((u * v).sum(-1) / np.linalg.norm(u, axis=-1) / np.linalg.norm(v, axis=-1), -1, 1)))


def turning(u, w):
    """Angle between the mean direction in the w s before and the w s after each second."""
    c, n, i = np.cumsum(np.r_[np.zeros((1, 3)), u], 0), len(u), np.arange(len(u))
    o = angle(c[np.maximum(i, 1)] - c[np.maximum(i - w, 0)], c[np.minimum(i + w, n)] - c[i])
    o[0] = 0
    return np.nan_to_num(o)


def method_a(d):
    P = persec(d["p"], d)
    n = len(P)
    u = persec(np.c_[np.cos(d["pitch"]) * np.cos(d["head"]), np.cos(d["pitch"]) * np.sin(d["head"]), np.sin(d["pitch"])], d)
    pitch = np.arcsin(u[:, 2] / np.linalg.norm(u, axis=1))
    up = persec(d["A"], d)
    up /= np.linalg.norm(up, axis=1)[:, None]
    ph, vz, deg = phases(P, pitch), np.gradient(mean(P, 5)), np.degrees(pitch)
    st, see = strokes(d)
    count = np.bincount(st.astype(int), minlength=n)[:n]
    s30 = mean(count.astype(float), 30) * 30
    slow = mean(up, 5, axis=0)                  # posture with the strokes averaged out
    spin = mean(np.r_[np.zeros(5), angle(slow[5:], slow[:-5])] / 5, 30) * 30
    level = (ph == 0) & (turning(u, 30) < 20) & (np.abs(deg) < 45)
    drift = (ph < 2) & (mean(np.abs(deg), 30) > 60) & (np.abs(mean(vz, 30)) < .5) & (s30 <= 2)
    rest = keep_long(binary_closing(drift, np.ones(15)), 60)
    tipping = (ph < 2) & (spin > 90)            # rolling or tipping over, not rest
    level = keep_long(binary_closing(level, np.ones(9)) & ~tipping & ~rest, 30)     # its 30 s are counted last
    b = np.where(rest, 2, level.astype(int))
    jerk = np.r_[np.linalg.norm(np.diff(d["A"], axis=0), axis=1) * d["fs"], 0]
    return dict(depth=P, phase=ph, behaviour=b, stroke=count, see=persec(see, d), turn=turning(u, 5),
                jerk=persec(jerk, d, np.maximum), stroke_s=st)


def tag_position(d, r):
    """Did the tag move on the whale? Median gravity near the surface (drift rest left out) before and after each deep dive.
    A dive is ok only if both sides are level and agree. Under 60 s near the surface leaves that side unknown."""
    P, up = r["depth"], persec(d["A"], d)
    dives = [(a, b) for a, b in runs(P > 5) if P[a:b].max() >= 200]
    edge = [0] + [x for ab in dives for x in ab] + [len(P)]
    out, side = np.zeros(len(P), int), []
    for a, b in zip(edge[::2], edge[1::2]):
        q = up[a:b][(P[a:b] < 1.5) & (r["behaviour"][a:b] != 2)]
        g = np.median(q, axis=0) if len(q) >= 60 else None
        side.append(None if g is None else g / np.linalg.norm(g))
        out[a:b] = 2 if g is None else angle(side[-1], np.array([0, 0, 1.])) > TILT_DEG
    for (a, b), x, y in zip(dives, side, side[1:]):
        tilted = any(g is not None and angle(g, np.array([0, 0, 1.])) > TILT_DEG for g in (x, y))
        lost = x is None or y is None
        out[a:b] = 1 if tilted or (not lost and angle(x, y) > TILT_DEG) else 2 if lost else 0
    return out


def known_at(folder, tag, t):
    """Method A at second t of the file, from samples before t only. Index 0 is on_whale_s of the tag."""
    return method_a(clean(tag, *read(folder, tag), until=t))


def main():
    q = argparse.ArgumentParser()
    q.add_argument("folder")
    q.add_argument("--seconds")
    q.add_argument("--at", nargs=2, metavar=("TAG", "SECOND"))
    q = q.parse_args()
    if q.at:
        r = known_at(q.folder, q.at[0], int(q.at[1]))
        print(q.at[0], "last second known:", PHASE[r["phase"][-1]], BEHAVIOUR[r["behaviour"][-1]], "%.1f m" % r["depth"][-1])
    if q.seconds:
        for tag in TAGS:
            r, on = method_a(clean(tag, *read(q.folder, tag))), int(TAGS[tag]["on_whale_s"])
            with open(pathlib.Path(q.seconds) / f"{tag}.csv", "w") as f:
                f.write("second,depth_m,phase,behaviour,strokes,stroke_visibility,turn_deg,jerk_g_per_s\n")
                for i in range(len(r["depth"])):
                    f.write(f"{on + i},{r['depth'][i]:.1f},{PHASE[r['phase'][i]]},{BEHAVIOUR[r['behaviour'][i]]},{r['stroke'][i]},"
                            f"{r['see'][i]:.2f},{r['turn'][i]:.1f},{r['jerk'][i]:.3f}\n")


if __name__ == "__main__":
    main()
