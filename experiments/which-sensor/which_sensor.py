"""Which sensor of sw14_106b, sw14_114b and sw14_119b has the wrong sign? The side of rolling over as a clue. See plan.md.

Usage: python3 -B experiments/which-sensor/which_sensor.py S06_PY S06_DIR --sound | --score [--shift DEGREES]
S06_PY is tools/s06.py of #2428. --sound never opens the three tags.      (NumPy, SciPy)
"""
import importlib.util
import itertools
import re
import sys
from pathlib import Path

import numpy as np
import scipy.signal as sg
from scipy.stats import t as student

spec = importlib.util.spec_from_file_location("s06", sys.argv[1])
s06 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s06)
THREE = ("14_106b", "14_114b", "14_119b")
WHALE = {"14_106a": "FRUIT", "14_106b": "SOURSOP", "14_114a": "SOPH", "14_114b": "JOCASTA", "14_119a": "SALLY", "14_119b": "TBB", "15_061b": "ATWOOD",
         "15_078a": "FORK", "15_078b": "NALGENE", "15_078c": "TWEAK", "15_085a": "FORK", "15_090a": "PINCHY", "15_090b": "FORK", "15_091a": "TBB",
         "15_091b": "SAM", "15_097a": "TBB", "15_100a": "LAIUS", "15_100b": "SOPH", "16_103a": "UNID", "16_133a": "JOCASTA", "16_134a": "LAIUS"}  # S19A, as in T-1838
LIMIT = 20


def runs(path, shift=0.0):
    """Stretches of hunting, below 100 m and within 60 degrees of level: roll in degrees twice a second, unwrapped"""
    m = s06.loadmat(path, repair=("faults", "end"))  # the roll as published, no compass repair
    fs = float(np.squeeze(m["fs"]))
    roll, pitch, depth = (np.nan_to_num(np.ravel(m[k]).astype(float)) for k in ("roll", "pitch", "p"))
    n = min(map(len, (roll, pitch, depth)))
    b = sg.butter(2, .5, fs=fs, output="sos")
    z = sg.sosfiltfilt(b, np.cos(roll[:n])) + 1j * sg.sosfiltfilt(b, np.sin(roll[:n]))
    step = max(1, round(fs / 2))
    z, ok = z[::step] * np.exp(1j * np.radians(shift)), (depth[:n:step] > 100) & (np.abs(np.degrees(pitch[:n:step])) <= 60)
    edge = np.flatnonzero(np.diff(np.r_[0, ok.astype(int), 0]))
    return [np.degrees(np.unwrap(np.angle(z[a:c]))) for a, c in zip(edge[::2], edge[1::2]) if c - a > 2]


def over(parts):
    """Side of each roll from upright (within 45 degrees) to upside down (over 135), +1 for the positive side"""
    out = []
    for r in parts:
        w = (r + 180) % 360 - 180
        side = 0  # 0: not upright since the last roll over; 9: upright; +1 or -1: on that side, having been upright
        for x in w:
            a = abs(x)
            if a < 45:
                side = 9
            elif a <= 135 and side:
                side = 1 if x > 0 else -1
            elif a > 135:
                if side in (1, -1) and side == (1 if x > 0 else -1):
                    out.append(side)
                side = 0
    return np.array(out)


def full(parts, size=300):
    """Direction of each turn about the long axis of 300 degrees or more without a turn back of 45. It needs no zero"""
    out = []
    for r in parts:
        low = high = start = r[0]
        way = 0
        for x in r:
            if way >= 0 and x > high:
                high = x
            if way <= 0 and x < low:
                low = x
            if way >= 0 and high - x > 45:
                out += [1] * int((high - start) // size) if way else []
                way, start, low = -1, high, x
            elif way <= 0 and x - low > 45:
                out += [-1] * int((start - low) // size) if way else []
                way, start, high = 1, low, x
        out += [1] * int((high - start) // size) if way > 0 else [-1] * int((start - low) // size) if way < 0 else []
    return np.array(out)


def ratio(x, sound, whales):
    """How much better does the tag fit the sound tags as published than mirrored? Student's t for a new tag, one whale less as freedom"""
    m, s, n = np.mean(sound), np.std(sound, ddof=1), len(sound)
    f = student(len(set(whales)) - 1, m, s * np.sqrt(1 + 1 / n)).logpdf
    return f(x) - f(100 - x)


def table(folder, clue, wanted, shift=0.0, least=10):
    out = {}
    for f in sorted(Path(folder).glob("sw*prh*.mat")):
        tag = re.match(r"sw(\d\d_\d+[a-d])", f.name)[1]
        if wanted(tag):
            e = clue(runs(f, shift))
            if len(e) >= least:
                out[tag] = (50 + 50 * e.mean(), len(e))
    return out


def calibrate(sound):
    """Every three sound tags of three whales, judged by the other whales. All of them are right as published"""
    tags = list(sound)
    name = [WHALE.get(t, t) for t in tags]
    single, joint = [], []
    for w in sorted(set(name)):
        rest = [i for i, v in enumerate(name) if v != w]
        single += [ratio(sound[tags[i]][0], [sound[tags[j]][0] for j in rest], [name[j] for j in rest]) for i, v in enumerate(name) if v == w]
    for three in itertools.combinations(range(len(tags)), 3):
        out = {name[i] for i in three}
        if len(out) == 3:
            rest = [j for j, v in enumerate(name) if v not in out]
            joint.append(sum(ratio(sound[tags[i]][0], [sound[tags[j]][0] for j in rest], [name[j] for j in rest]) for i in three))
    say = lambda v: f"right {np.mean(np.array(v) >= np.log(LIMIT)):.1%}, wrong {np.mean(np.array(v) <= -np.log(LIMIT)):.1%}, undecided {np.mean(np.abs(v) < np.log(LIMIT)):.1%} of {len(v)}"
    print(f"   one tag alone: {say(single)}; right side of even {np.mean(np.array(single) > 0):.0%}")
    print(f"   three together: {say(joint)}; right side of even {np.mean(np.array(joint) > 0):.1%}")


if __name__ == "__main__":
    folder = sys.argv[2]
    shift = float(sys.argv[sys.argv.index("--shift") + 1]) if "--shift" in sys.argv else 0.0  # moves the zero of the roll of every tag as published
    sound_tag = lambda t: t not in THREE and t != "16_133b"
    for label, clue in (("rolls over, share by the positive side", over), ("full turns, share the positive way", full)):
        sound = table(folder, clue, sound_tag, shift)
        v = np.array([x for x, _ in sound.values()])
        print(f"{label}: {len(sound)} sound tags of {len({WHALE.get(t, t) for t in sound})} whales, mean {v.mean():.1f}, spread {v.std(ddof=1):.1f}, over half {np.sum(v > 50)}")
        print("   " + ", ".join(f"{t} {x:.0f} ({n})" for t, (x, n) in sound.items()))
        calibrate(sound)
        if "--score" in sys.argv:
            names = [WHALE.get(t, t) for t in sound]
            three = table(folder, clue, lambda t: t in THREE, shift)
            each = {t: ratio(100 - x, v, names) for t, (x, _) in three.items()}  # accelerometer blamed: the roll is mirrored
            for t, (x, n) in three.items():
                print(f"   {t}: as published {x:.1f}, mirrored {100 - x:.1f} ({n}); accelerometer against magnetometer {np.exp(each[t]):.3g} to 1")
            means = np.array([np.mean([v[i] for i in c]) for c in itertools.combinations(range(len(v)), 3) if len({names[i] for i in c}) == 3])
            for word, m in (("as published", np.mean([x for x, _ in three.values()])), ("mirrored", 100 - np.mean([x for x, _ in three.values()]))):
                print(f"   the three {word}: mean {m:.1f}. As low in {np.sum(means <= m)} of {len(means)} threes of sound tags, as high in {np.sum(means >= m)}")
            total = sum(each.values())
            print(f"   together {np.exp(total):.3g} to 1: {'accelerometer' if total >= np.log(LIMIT) else 'magnetometer' if total <= -np.log(LIMIT) else 'undecided'}")
