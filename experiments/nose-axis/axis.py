"""Where the long axis of the whale lies in the posture published for S06, dive by dive. Rules: plan.md.

axis.py S06            every tag: writes dives.csv beside this file and prints the checks of the plan
axis.py S06 --seen     only the four tags looked at before the plan, writes nothing
Needs NumPy and SciPy. S06 is the folder with the 27 prh files. About half a minute.
"""
import csv
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.signal import butter, sosfiltfilt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "pressure-faults"))
from faults import mend, runs  # noqa: E402  the depth spikes of T-1927

SEEN = "sw15_061b sw15_061c sw16_115b sw16_134a".split()
SIGN = "sw14_106b sw14_114b sw14_119b".split()  # one sensor axis has the wrong sign, T-1613
COLUMNS = ("tag start_s end_s blocks angle left_right up_down speed r2 halves step beats_field beats_field_ratio beats_field_roll "
           "beats_acc beats_acc_ratio beats_acc_roll square_published square_found moved seen valid off").split()
NOSE = np.array([1.0, 0, 0])


def table(name):
    with open(HERE.parent / "behaviour-labels" / name, newline="") as f:
        return list(csv.DictReader(f))


def between(a, b):
    return float(np.degrees(np.arccos(np.clip(a @ b, -1, 1))))


def blocks(x, s):
    k = len(x) // s
    return x[:k * s].reshape(k, s, *x.shape[1:]).mean(axis=1)


def axis(G, u):
    """Direction in which gravity explains the speed of ascent, the swimming speed, and the share explained."""
    X, keep = np.c_[G, np.ones(len(G))], np.ones(len(G), bool)
    for _ in range(20):
        c = np.linalg.lstsq(X[keep], u[keep], rcond=None)[0]
        r = np.abs(u - X @ c)
        now = r <= 3 * max(1.4826 * np.median(r[keep]), 0.05)
        if (now == keep).all():
            break
        keep = now
    speed = np.linalg.norm(c[:3])
    return c[:3] / speed, float(speed), float(1 - ((u - X @ c) ** 2).sum() / ((u - u.mean()) ** 2).sum())


def beats(X):
    """The direction in which the tail beats move the sensor least: the side axis. With its left-right angle, roll and clearness."""
    size = np.linalg.norm(X, axis=1)
    w, v = np.linalg.eigh(np.cov(X[size <= np.percentile(size, 95)].T))
    y = v[:, 0] * (1 if v[1, 0] > 0 else -1)
    return y, float(np.degrees(np.arctan2(-y[0], y[1]))), float(np.degrees(np.arctan2(y[2], y[1]))), float(w[1] / w[0])


def record(path):
    d = loadmat(path, variable_names=["p", "fs", "Aw", "Mw"])
    fs = float(d["fs"].item())
    return mend(d["p"], fs), fs, d["Aw"].astype(float), d["Mw"].astype(float)


def parts(p, fs, tag):
    """First and last sample of every deep dive while the tag was on the whale, and the size of a block."""
    on = next(r for r in table("deployments.csv") if r["tag"] == tag)
    first, last = float(on["on_whale_s"]) * fs, float(on["off_whale_s"]) * fs
    return [(int(max(a, first)), int(min(b, last))) for a, b in runs(p > 10)
            if p[a:b].max() > 200 and b - a > 300 * fs and min(b, last) > max(a, first)]


def dives(path):
    tag = Path(path).name[:9]
    p, fs, Aw, Mw = record(path)
    s = round(5 * fs)
    dt, P, A = s / fs, blocks(p, s), blocks(Aw, s)
    u, G = -np.gradient(P) / dt, A / np.linalg.norm(A, axis=1)[:, None]
    band = butter(4, [0.12, 0.35], "band", fs=fs, output="sos")
    swing = [sosfiltfilt(band, np.nan_to_num(X / np.nanmedian(np.linalg.norm(X, axis=1))), axis=0) for X in (Mw, Aw)]
    moved = [(int(r["start_s"]), int(r["end_s"])) for r in table("bouts.csv") if r["tag"] == tag and r["tag_position"] == "moved"]
    out = []
    for a, b in parts(p, fs, tag):
        k = np.arange(-(-a // s), b // s)
        k = k[np.isfinite(G[k]).all(axis=1)]
        if len(k) < 100:
            continue
        v, speed, r2 = axis(G[k], u[k])
        odd = ((k - k[0]) * dt // 120).astype(int) % 2 == 1
        late = np.arange(len(k)) >= len(k) / 2
        halves, step = (between(axis(G[k[m]], u[k[m]])[0], axis(G[k[~m]], u[k[~m]])[0]) for m in (odd, late))
        deep = np.arange(a, b)[p[a:b] > 20]
        (y, f, froll, fr), (_, g, groll, gr) = (beats(X[deep]) for X in swing)
        t0, t1 = a / fs, b / fs
        row = dict(tag=tag, start_s=round(t0), end_s=round(t1), blocks=len(k), angle=between(v, NOSE), speed=speed, r2=r2,
                   left_right=np.degrees(np.arctan2(v[1], v[0])), up_down=np.degrees(np.arctan2(v[2], v[0])), halves=halves, step=step,
                   beats_field=f, beats_field_ratio=fr, beats_field_roll=froll, beats_acc=g, beats_acc_ratio=gr, beats_acc_roll=groll,
                   square_published=abs(90 - between(y, NOSE)), square_found=abs(90 - between(y, v)),
                   moved=sum(max(0, min(e, t1) - max(c, t0)) for c, e in moved) / (t1 - t0), seen=int(tag in SEEN))
        row["valid"] = int(r2 >= 0.8 and halves <= 10)
        row["off"] = int(row["valid"] and row["angle"] >= 15)
        # planted: turn a good dive by 20 degrees about ten axes across the nose
        row["planted"] = []
        if row["valid"] and row["angle"] < 10:
            for q in np.random.default_rng([20261224, len(out), int(tag[2:4] + tag[5:8])]).uniform(0, 2 * np.pi, 10):
                n, c, z = np.array([0, np.cos(q), np.sin(q)]), np.cos(np.radians(20)), np.sin(np.radians(20))
                H = G[k] * c + np.cross(n, G[k]) * z + np.outer(G[k] @ n, n) * (1 - c)
                w, _, e = axis(H, u[k])
                two = between(axis(H[odd], u[k[odd]])[0], axis(H[~odd], u[k[~odd]])[0])
                row["planted"].append(e >= 0.8 and two <= 10 and between(w, NOSE) >= 15)
        out.append(row)
    return out


def clear(rows):
    """Dives where both the pressure and the beats of the field can be read, without the three tags with a wrong sign."""
    return [x for x in rows if x["valid"] and x["beats_field_ratio"] >= 1.3 and x["tag"] not in SIGN]


def pairs(rows):
    """Left-right angle from pressure and from the beats, where the nose is not far off up or down as well."""
    r = [x for x in clear(rows) if abs(x["up_down"]) < 30]
    return np.array([x["left_right"] for x in r]), np.array([x["beats_field"] for x in r]), np.array([x["tag"] for x in r])


def agree(rows, label):
    x, y, g = pairs(rows)
    if len(x) < 5:
        return print(f"  {label}: only {len(x)} dives")
    r, rng = np.corrcoef(x, y)[0, 1], np.random.default_rng(1)
    free = np.array([np.corrcoef(x, rng.permutation(y))[0, 1] for _ in range(10000)])
    own = []
    for _ in range(10000):
        z = y.copy()
        for t in sorted(set(g)):
            z[g == t] = rng.permutation(z[g == t])
        own.append(np.corrcoef(x, z)[0, 1])
    drop = [np.corrcoef(x[g != t], y[g != t])[0, 1] for t in sorted(set(g))]
    big = np.abs(x) >= 15
    print(f"  {label}: {len(x)} dives of {len(set(g))} tags, r = {r:.2f}, p = {(1 + (free >= r).sum()) / 10001:.4f} over all dives, "
          f"p = {(1 + (np.array(own) >= r).sum()) / 10001:.4f} inside tags, without any one tag {min(drop):.2f} to {max(drop):.2f}; "
          f"turned 15 degrees or more to a side: {big.sum()}, beats on the same side {(np.sign(x[big]) == np.sign(y[big])).sum()}")


def report(rows, label):
    good, off = [r for r in rows if r["valid"]], [r for r in rows if r["off"]]
    print(f"\n{label}: {len(rows)} dives of {len({r['tag'] for r in rows})} tags")
    print(f"  readable (r2 at least .8, halves within 10 degrees): {len(good)}; "
          f"halves differ by {np.median([r['halves'] for r in good]):.1f} degrees in the middle, r2 {np.median([r['r2'] for r in good]):.2f}")
    print("  angle to the published nose:", " ".join(f"{q}%: {np.percentile([r['angle'] for r in good], q):.0f}" for q in (10, 25, 50, 75, 90, 100)))
    new = [r for r in off if r["moved"] < 0.5]
    hours = lambda s: sum(r["end_s"] - r["start_s"] for r in s) / 3600
    print(f"  off by 15 degrees or more: {len(off)} dives of {len({r['tag'] for r in off})} tags, {hours(off):.1f} h; "
          f"not marked in T-1632: {len(new)} dives of {len({r['tag'] for r in new})} tags, {hours(new):.1f} h; "
          f"30 degrees or more: {sum(r['angle'] >= 30 for r in off)}")
    planted = [x for r in rows for x in r["planted"]]
    if planted:
        print(f"  planted turns of 20 degrees found: {sum(planted)} of {len(planted)}")
    agree(rows, "pressure against tail beats, left or right")
    side = [r for r in clear(rows) if r["off"] and abs(r["left_right"]) >= 15 or r["valid"] and r["angle"] >= 30 and r in clear(rows)]
    if side:
        print(f"  the beats should be square to the nose. In {len(side)} dives turned to a side or by 30 degrees they miss that by "
              f"{np.median([r['square_published'] for r in side]):.0f} degrees with the published nose and by {np.median([r['square_found'] for r in side]):.0f} "
              f"with ours; ours is nearer in {sum(r['square_found'] < r['square_published'] for r in side)}")


def show(rows):
    print("tag        start_s  min  angle  left-right  up-down  speed   r2  halves  step | beats: field (clear)  acceleration (clear) | moved in T-1632")
    for r in rows:
        print(f"{r['tag']} {r['start_s']:8d} {(r['end_s'] - r['start_s']) / 60:4.0f} {r['angle']:6.0f}{'*' if r['off'] else ' ' if r['valid'] else '?'}"
              f"{r['left_right']:+11.0f} {r['up_down']:+8.0f} {r['speed']:6.2f} {r['r2']:4.2f} {r['halves']:7.0f} {r['step']:5.0f} |"
              f" {r['beats_field']:+5.0f} ({r['beats_field_ratio']:.1f}) {r['beats_acc']:+13.0f} ({r['beats_acc_ratio']:.1f}) | {r['moved']:.0%}")


if __name__ == "__main__":
    seen = "--seen" in sys.argv
    files = [f for f in sorted(Path(sys.argv[1]).glob("sw*prh*.mat")) if not seen or f.name[:9] in SEEN]
    with ProcessPoolExecutor(3) as pool:
        rows = [r for part in pool.map(dives, files) for r in part]
    show(rows)
    report([r for r in rows if r["seen"]], "The four tags seen before the plan")
    if not seen:
        report([r for r in rows if not r["seen"]], "The 23 other tags")
        with open(HERE / "dives.csv", "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(COLUMNS)
            w.writerows([f"{r[c]:.2f}" if isinstance(r[c], float) else r[c] for c in COLUMNS] for r in rows)
