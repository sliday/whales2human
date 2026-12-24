"""Full turns of which_sensor.py counted without the published posture, which drifts in ten files (#2647). Written after the score.

Usage: python3 -B experiments/which-sensor/nose.py S06_PY S06_DIR
Only the accelerometer as it sat on the tag (A) and the pressure. In each dive the nose is the direction on the tag along which gravity explains the
vertical speed best (the idea of @sergey-nechaev in #2647, own code). A full turn is gravity going once round this line."""
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import which_sensor as w


def runs(path):
    """as which_sensor.runs, with the angle of gravity round the nose in place of the roll"""
    m = w.s06.loadmat(path, repair=("faults", "end"), variable_names=["A", "p", "fs"])
    fs = float(np.squeeze(m["fs"]))
    z, a = np.ravel(m["p"]).astype(float), np.nan_to_num(np.asarray(m["A"], float))
    b = w.sg.butter(2, .5, fs=fs, output="sos")
    step = max(1, round(fs / 2))
    a, z = w.sg.sosfiltfilt(b, a, axis=0)[::step], z[::step]
    a /= np.linalg.norm(a, axis=1)[:, None]
    out, shares = [], []
    edge = np.flatnonzero(np.diff(np.r_[0, (z > 20).astype(int), 0]))
    for s, e in zip(edge[::2], edge[1::2]):
        if e - s < 600 or z[s:e].max() < 100:
            continue
        k = (e - s - 1) // 20
        rise, tilt = -np.diff(z[s:s + 20 * k + 1:20]) / 10, a[s:s + 20 * k].reshape(k, 20, 3).mean(1)
        nose = np.linalg.lstsq(tilt, rise, rcond=None)[0]
        shares.append(1 - np.sum((rise - tilt @ nose) ** 2) / np.sum(rise ** 2))
        if shares[-1] < .5:
            continue
        nose /= np.linalg.norm(nose)
        one = np.cross(nose, np.eye(3)[np.argmin(np.abs(nose))])
        one /= np.linalg.norm(one)
        two = np.cross(nose, one)
        angle = np.arctan2(a[s:e] @ one, a[s:e] @ two)  # in this order a turn by the left side counts as in the published roll
        ok = (z[s:e] > 100) & (np.abs(a[s:e] @ nose) <= np.sin(np.radians(60)))
        cut = np.flatnonzero(np.diff(np.r_[0, ok.astype(int), 0]))
        out += [np.degrees(np.unwrap(angle[x:y])) for x, y in zip(cut[::2], cut[1::2]) if y - x > 2]
    return out, shares


share, used = {}, []
for f in sorted(Path(sys.argv[2]).glob("sw*prh*.mat")):
    tag = re.match(r"sw(\d\d_\d+[a-d])", f.name)[1]
    if tag == "16_133b":
        continue
    parts, shares = runs(f)
    used += shares
    if len(e := w.full(parts)) >= 10:
        share[tag] = (50 + 50 * e.mean(), len(e))
print(f"{len(used)} dives, the nose explains at least half of the vertical speed in {np.sum(np.array(used) >= .5)}, median share {np.median(used):.2f}")
sound = {t: x for t, (x, _) in share.items() if t not in w.THREE}
print("full turns, share the positive way: " + ", ".join(f"{t} {x:.0f} ({n})" for t, (x, n) in share.items()))
v = list(sound.values())
print(f"{len(v)} sound tags: mean {np.mean(v):.1f}, from {min(v):.0f} to {max(v):.0f}")
each = [w.ratio(100 - share[t][0], v, [w.WHALE.get(x, x) for x in sound]) for t in w.THREE]
print("accelerometer against magnetometer: " + ", ".join(f"{t} {np.exp(x):.3g}" for t, x in zip(w.THREE, each)) + f" to 1, together {np.exp(sum(each)):.3g} to 1")
