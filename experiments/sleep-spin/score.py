"""Do sleeping sperm whales turn round their own axis by one side? See plan.md. Usage: python3 -I score.py S06_DIR --real      (NumPy, SciPy)"""
import itertools
import pathlib
import sys

import numpy as np
import scipy.io
import scipy.signal as sg

RESTS = {"sw14_114a": [(6263, 1028)], "sw15_078a": [(4039, 1040), (5667, 986), (7292, 903)], "sw15_078b": [(4506, 1168), (6366, 1013), (8561, 603)],
         "sw15_085a": [(5839, 929), (7282, 694), (15190, 579), (16251, 543)], "sw15_090a": [(13494, 1130), (15104, 987), (16542, 964), (18086, 1127), (19728, 809)],
         "sw15_090b": [(12053, 1104), (13652, 884), (15099, 959), (16636, 1126), (18272, 796)],
         "sw15_100a": [(4065, 1176), (5741, 782), (13440, 1459), (15487, 1114), (17188, 1166), (19070, 1102)], "sw15_100b": [(10683, 1472), (12748, 1170), (14429, 1131), (16324, 1084)]}
WHALE = {"sw14_114a": "SOPH", "sw15_078a": "FORK", "sw15_078b": "NALGENE", "sw15_085a": "FORK", "sw15_090a": "PINCHY", "sw15_090b": "FORK", "sw15_100a": "LAIUS", "sw15_100b": "SOPH"}  # names by S19A


def turns(folder):
    """for each rest and posture: seconds, turn round the own axis in degrees, vertical speed, +1 head up or -1 head down"""
    out = {}
    for tag, rests in RESTS.items():
        m = scipy.io.loadmat(next(pathlib.Path(folder).glob(f"{tag}prh*.mat")), variable_names=["Aw", "Mw", "p", "fs"])
        fs = float(m["fs"].squeeze())
        lo = sg.butter(2, .05, fs=fs, output="sos")
        a, b = (sg.sosfiltfilt(lo, np.nan_to_num(m[k].astype(float)), axis=0) for k in ("Aw", "Mw"))
        p = np.nan_to_num(m["p"].ravel())
        for s, d in rests:
            i = (np.arange(s + 60, s + d - 60) * fs).astype(int)
            up = a[i] / np.linalg.norm(a[i], axis=1, keepdims=True)
            # the field without its part along the body, seen in the plane of the side and the back: turns against the body as the body turns
            field = -np.unwrap(np.arctan2(b[i, 1], b[i, 2]))
            # the field does not lie flat, so a tilt of the body moves it too; the pull across the body is not used, it is weak when upright
            steep = np.degrees(np.arcsin(np.clip(up[:, 0], -1, 1)))
            way = np.where(steep > 60, 1, np.where(steep < -60, -1, 0))
            edge = np.flatnonzero(np.diff(np.sign(steep)) != 0)
            for e in edge:
                way[max(0, e - 30):e + 31] = 0
            cut = np.flatnonzero(np.diff(way) != 0) + 1
            for k in np.split(np.arange(len(i)), cut):
                if len(k) >= 60 and way[k[0]]:
                    # plus: the right side goes to where the belly was. Then the field, which stays, moves from the back to the left side
                    out.setdefault(tag, []).append((len(k), np.degrees(field[k[-1]] - field[k[0]]), (p[i[k[-1]]] - p[i[k[0]]]) / len(k), way[k[0]], s))
    return {t: np.array(v) for t, v in out.items()}


def flips(x):
    x = np.array(x)
    z = np.array(list(itertools.product((1, -1), repeat=len(x)))) @ x
    return np.mean(np.abs(z) >= abs(x.sum()) - 1e-9)


if __name__ == "__main__":
    T = turns(sys.argv[1])
    print(f"{len(T)} tags, {sum(len({r[4] for r in v}) for v in T.values())} rests, {sum(len(v) for v in T.values())} stretches in one posture, {sum(v[:, 0].sum() for v in T.values()) / 60:.0f} min; size of the turn {np.median(np.concatenate([np.abs(v[:, 1]) / v[:, 0] * 60 for v in T.values()])):.1f} degrees a minute")
    if "--real" in sys.argv:
        rate = lambda v: 60 * v[:, 1].sum() / v[:, 0].sum()
        x = {t: rate(v) for t, v in T.items()}
        print(f"THE VOTE: mean turn round the own axis {np.mean(list(x.values())):+.1f} degrees a minute, plus on {sum(e > 0 for e in x.values())} of {len(x)} tags, exact two-sided p {flips(list(x.values())):.3f}; " + ", ".join(f"{t[2:]} {WHALE[t]} {e:+.1f}" for t, e in x.items()))
        w = {}
        for t, e in x.items():
            w.setdefault(WHALE[t], []).append(e)
        w = {k: np.mean(v) for k, v in w.items()}
        print(f"   whales {sum(e > 0 for e in w.values())} of {len(w)} plus, p {flips(list(w.values())):.3f}")
        for name, j in (("head up", 1), ("head down", -1)):
            y = {t: rate(v[v[:, 3] == j]) for t, v in T.items() if (v[:, 3] == j).any()}
            print(f"   {name}: own axis {np.mean(list(y.values())):+.1f}, plus on {sum(e > 0 for e in y.values())} of {len(y)}, p {flips(list(y.values())):.3f}")
        y = {t: 60 * (v[:, 1] * v[:, 3]).sum() / v[:, 0].sum() for t, v in T.items()}
        print(f"   as seen in the world: {np.mean(list(y.values())):+.1f}, plus on {sum(e > 0 for e in y.values())} of {len(y)}, p {flips(list(y.values())):.3f}")
        s = np.concatenate([np.c_[v[:, 1] / v[:, 0] * 60, 60 * v[:, 2]] for v in T.values()])
        print(f"   single stretches: plus in {(s[:, 0] > 0).sum()} of {len(s)}; turn against sinking r {np.corrcoef(s.T)[0, 1]:+.2f}")
