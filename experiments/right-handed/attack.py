"""After the score: is the side made by the tag? Usage: attack.py S06_DIR S06_NEW_DIR

1. Limits: how far over must the whale go. 2. Zero of the roll at the surface, and the count with the zero moved by 10 to 30
degrees. 3. Full turns, which no shift of zero can touch. 4. Right or left: does the whale lean into its turns.
"""
import importlib.util
import pathlib
import re
import sys

import numpy as np
import scipy.io
import scipy.signal as sg

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
T = {}
for d in sys.argv[1:3]:
    for f in sorted(pathlib.Path(d).glob("sw*prh*.mat")):
        tag = re.match(r"sw(\d\d_\d+[a-d])", f.name)[1]
        if tag in ("16_115b", "16_133b"):
            continue
        m = scipy.io.loadmat(f, variable_names=["pitch", "roll", "head", "p", "fs"])
        fs = float(m["fs"].squeeze())
        k = max(1, int(round(fs / 2)))
        r, h = (sg.sosfiltfilt(sg.butter(2, .5, fs=fs, output="sos"), np.exp(1j * np.nan_to_num(m[x].ravel())).view(float).reshape(-1, 2), axis=0)[::k] @ [1, 1j] for x in ("roll", "head"))
        T[tag] = np.degrees(np.angle(r)), np.degrees(np.nan_to_num(m["pitch"].ravel()[::k])), np.nan_to_num(m["p"].ravel()[::k]), np.angle(h), fs / k


def count(shift=0., low=45, high=135, full=False, depth=(100, 9999)):
    """Share of the positive side by whale and the number of rolls. full: the roll must go on by 300 degrees one way"""
    out, n = {}, 0
    for tag, (r, q, z, _, f) in T.items():
        r = (r + (shift.get(tag, 0) if isinstance(shift, dict) else shift) + 180) % 360 - 180
        ok = (z > depth[0]) & (z < depth[1]) & (np.abs(q) < 60)
        e = []
        if full:
            d = (np.diff(r) + 180) % 360 - 180
            total, last = 0., 0
            for i in range(len(d)):
                if not ok[i]:
                    total = 0.
                    continue
                total += d[i]
                if abs(d[i]) > .5 and np.sign(d[i]) != np.sign(total):
                    # a turn back of more than 40 degrees starts the count afresh
                    last += abs(d[i])
                    if last > 40:
                        total, last = 0., 0
                else:
                    last = max(0, last - abs(d[i]))
                if abs(total) > 300:
                    e.append(np.sign(total))
                    total, last = 0., 0
        else:
            state, side = None, 0
            a = np.abs(r)
            for i in range(len(r)):
                if not ok[i]:
                    state = None
                elif a[i] < low:
                    state, side = "up", 0
                elif state == "up" and a[i] <= high:
                    side = np.sign(r[i])
                elif state == "up":
                    if side and np.sign(r[i]) == side:
                        e.append(side)
                    state = "over"
        if len(e) >= (3 if full else 8):
            out.setdefault(s.WHALE.get(tag, tag), []).append(np.mean(e))
            n += len(e)
    return {k: np.mean(v) for k, v in out.items()}, n


def show(word, **kw):
    w, n = count(**kw)
    v, p = s.crowd(w)
    print(f"{word}: {n} rolls, {50 + 50 * v:.1f}% positive, {sum(x > 0 for x in w.values())} of {len(w)} whales, p {p:.4f}", flush=True)


for low, high in ((45, 135), (45, 90), (45, 120), (45, 150), (45, 170), (30, 150)):
    show(f"from within {low} to beyond {high} degrees", low=low, high=high)
zero = {}
for tag, (r, q, z, _, f) in T.items():
    k = (z < 1.5) & (np.abs(q) < 30)
    zero[tag] = np.degrees(np.angle(np.exp(1j * np.radians(r[k])).mean()))
v = np.array(list(zero.values()))
print(f"zero of the roll at the surface: median {np.median(v):+.1f} degrees, from {v.min():+.0f} to {v.max():+.0f}")
show("zero set by the surface", shift={t: -x for t, x in zero.items()})
for x in (-30, -20, -10, 10, 20, 30):
    show(f"zero moved by {x:+d} degrees", shift=x)
show("full turns of 300 degrees one way", full=True)
show("deeper than 400 m", depth=(400, 9999))
show("100 to 400 m", depth=(100, 400))
# leaning into turns: roll against the change of heading over 10 s, while the body is near level and upright, below 20 m
c = {}
for tag, (r, q, z, h, f) in T.items():
    n = int(10 * f)
    turn = np.degrees(np.angle(np.exp(1j * (h[n:] - h[:-n]))))
    mid = slice(n // 2, n // 2 + len(turn))
    k = (np.abs(q[mid]) < 30) & (np.abs(r[mid]) < 60) & (z[mid] > 20)
    c[tag] = np.corrcoef(r[mid][k], turn[k])[0, 1]
v = np.array(list(c.values()))
print(f"roll against turning (heading grows clockwise, to the right): correlation {np.mean(v):+.2f}, positive in {(v > 0).sum()} of {len(v)} tags")
