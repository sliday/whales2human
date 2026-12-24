"""Would a beat as strong as at rest have been seen off the whale? Made while drafting the paper, not planned.

For every tag that recorded rests and has a time off the whale, 240 s of the filtered record of a rest are added to
240 s of the filtered record off the whale of the same tag. The sum holds the real pushes of the rest under the
real noise off the whale. The rule of offwhale.py is then applied: higher than all 100 shuffled copies.
Controls: the rest alone, the time off the whale alone. Two bands: 1 to 4.6 Hz as in the paper, 2 to 4.5 Hz as in
the independent check.
Usage: python3 -I masking.py S06_DIR
"""
import importlib.util
import pathlib
import re
import sys

import numpy as np
import scipy.signal as sg

spec = importlib.util.spec_from_file_location("offwhale", pathlib.Path(__file__).resolve().parents[1] / "offwhale.py")
o = importlib.util.module_from_spec(spec)
spec.loader.exec_module(o)
s, rng = o.s, np.random.default_rng(12)
strength = lambda hp: 1000 * np.median(np.linalg.norm(hp, axis=1))


def found(x, fs, period):
    e = s.envelope(x, fs)
    h, t = s.beat(e, fs)
    ok = h > max(s.beat(s.shuffled(e, fs, rng), fs)[0] for _ in range(100))
    return np.array([ok, ok and abs(period / t - 1) < .1])


for lo, hi in ((1, 4.6), (2, 4.5)):
    print(f"band {lo} to {hi} Hz")
    total = np.zeros((3, 2), int)
    n, plain = 0, []
    for path in sorted(pathlib.Path(sys.argv[1]).glob("sw*prh*.mat")):
        tag = re.match(r"(sw\d\d_\d+[a-d])", path.name)[1]
        fs, A, p = s.load(sys.argv[1], tag)
        rise = o.final_rise(p, A, fs)
        if not rise:
            continue
        band = lambda a: sg.sosfiltfilt(sg.butter(3, [lo, hi], "band", fs=fs, output="sos"), a, axis=0)
        cut = lambda a: band(A[int(a * fs):int((a + 240) * fs)])[:int(240 * fs)]
        off = [cut(a) for a in np.arange(rise[0] + 120, rise[1] - 240, 240)]
        plain += [found(x, fs, 5)[0] for x in off]
        if tag not in o.SLEEP:
            print(f"   {tag}: off the whale {np.median([strength(x) for x in off]):.2f} mg")
            continue
        rests = [cut(a) for x, d in o.SLEEP[tag] for a in np.arange(x + 60, x + d - 60 - 240 + 1, 240)]
        period = np.median([s.beat(s.envelope(s.band(A[int((x + 60) * fs):int((x + d - 60) * fs)], fs), fs), fs)[1] for x, d in o.SLEEP[tag]])
        pairs = [(x, rests[(i + k) % len(rests)]) for i, x in enumerate(off) for k in range(3)]
        got = [sum(found(x, fs, period) for x in v) for v in ([b for _, b in pairs], [a for a, _ in pairs], [a + b for a, b in pairs])]
        total += np.array(got)
        n += len(pairs)
        print(f"   {tag}: strength at rest {np.median([strength(x) for x in rests]):.2f} mg, off the whale {np.median([strength(x) for x in off]):.2f} mg | pairs {len(pairs)}: beat (at the usual rate) in the rest alone {got[0][0]} ({got[0][1]}), off the whale alone {got[1][0]} ({got[1][1]}), rest added to off the whale {got[2][0]} ({got[2][1]})", flush=True)
    print(f"   windows off the whale, all 13 tags: with a beat {sum(plain)} of {len(plain)}")
    print(f"   all pairs {n}: rest alone {total[0][0]} ({total[0][1]}), off alone {total[1][0]} ({total[1][1]}), sum {total[2][0]} ({total[2][1]})")
