"""Attempts to break which_sensor.py, listed in plan.md. Usage: python3 -B experiments/which-sensor/attack.py S06_PY S06_DIR --score"""
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import which_sensor as w

files = {re.match(r"sw(\d\d_\d+[a-d])", f.name)[1]: f for f in sorted(Path(sys.argv[2]).glob("sw*prh*.mat"))}
files.pop("16_133b")
rng = np.random.default_rng(1)
base = {t: w.runs(f) for t, f in files.items()}


def judge(label, share, only=None):
    """share: {tag: (percent, events)}"""
    sound = {t: x for t, (x, n) in share.items() if t not in w.THREE and n >= 10 and (only is None or t.startswith(only))}
    names = [w.WHALE.get(t, t) for t in sound]
    each = [w.ratio(100 - share[t][0], list(sound.values()), names) for t in w.THREE]
    print(f"{label}: sound {np.mean(list(sound.values())):.1f} (spread {np.std(list(sound.values()), ddof=1):.1f}, {len(sound)} tags); as published "
          + ", ".join(f"{t[3:]} {share[t][0]:.0f} ({share[t][1]})" for t in w.THREE) + "; accelerometer " + ", ".join(f"{np.exp(e):.3g}" for e in each) + f" to 1, together {np.exp(sum(each)):.3g} to 1", flush=True)


per = lambda clue, data: {t: (50 + 50 * e.mean(), len(e)) for t, r in data.items() if len(e := clue(r))}
for shift in (-30, -15, 15, 30):
    judge(f"side of rolls, zero moved by {shift:+d} degrees", per(w.over, {t: w.runs(f, shift) for t, f in files.items()}))
for size in (200, 300, 400):
    judge(f"turns of {size} degrees", per(lambda r: w.full(r, size), base))
judge("full turns, sound tags of April 2014 only", per(w.full, base), "14_")
for k, word in ((0, "first"), (1, "second")):
    part = {t: r[: len(r) // 2] if k == 0 else r[len(r) // 2:] for t, r in base.items()}
    judge(f"full turns, {word} half of the stretches", per(w.full, part))
one = {}
for t in files:
    one.setdefault(w.WHALE.get(t, t), []).append(t)
share = per(w.full, base)
print("the same whales on sound tags, full turns: " + "; ".join(f"{t} is {w.WHALE[t]}, " + (", ".join(f"{x} {share[x][0]:.0f} ({share[x][1]})" for x in one[w.WHALE[t]] if x != t) or "no other tag") for t in w.THREE))
# chance within a tag: stretches of hunting drawn anew
for t in w.THREE:
    e = [w.full([r]) for r in base[t]]
    e = [x for x in e if len(x)]
    v = [100 * np.mean(np.concatenate([e[i] for i in rng.integers(len(e), size=len(e))]) > 0) for _ in range(5000)]
    print(f"{t}: full turns the positive way as published, 95% from {np.percentile(v, 2.5):.0f} to {np.percentile(v, 97.5):.0f}% ({len(e)} stretches drawn anew), below half in {np.mean(np.array(v) < 50):.1%}")
