"""Does the test of a fixed shape stay silent on a tag without a whale? Usage: shape_off.py S06_DIR [TAG ...]

Asked by @siriusfreak after gusts.py was merged. Three kinds of copies, 60 of each. "phases": random phases, as in the plan.
"gusts": as in gusts.py. "both": spectra on and between the axes exactly as in the record and, as far as that allows, its gusts too.
Windows of 240 s, of tags rising by themselves after they came off and of the same tags' rests.
"""
import importlib.util
import pathlib
import sys

import numpy as np

here = pathlib.Path(__file__)


def load(name):
    spec = importlib.util.spec_from_file_location(name, here.with_name(name + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


g, o = load("gusts"), load("offwhale")
s, N = g.s, 60
rng = np.random.default_rng(21)


def both(hp, fs, rounds=30):
    F, want = np.fft.rfft(hp, axis=0), g.size(hp, fs)
    turn = lambda f: f / np.maximum(np.abs(f), 1e-12)
    h = np.fft.irfft(F * np.exp(2j * np.pi * rng.random(len(F)))[:, None], len(hp), axis=0)
    for _ in range(rounds):
        H = np.fft.rfft(h * (want / g.size(h, fs))[:, None], axis=0)
        h = np.fft.irfft(F * turn((np.conj(F) * H).sum(1))[:, None], len(hp), axis=0)  # one common phase for the three axes
    return h


def look(hp, fs):
    e = s.envelope(hp, fs)
    period = s.beat(e, fs)[1]
    w = s.shape(hp, e, fs, period)
    if not w:
        return None
    out, fit = [w[1]], []
    for how in (lambda: s.phases(hp, rng), lambda: g.gusty(hp, fs), lambda: both(hp, fs)):
        v = []
        for _ in range(N):
            h = how()
            c = s.envelope(h, fs)
            x = s.shape(h, c, fs, period)
            v.append(x[1] if x else 0)
        out += [np.mean(v), max(v)]
        fit.append(np.corrcoef(c, e)[0, 1])
    return out + [fit[2]]


if __name__ == "__main__":
    for f in sorted(pathlib.Path(sys.argv[1]).glob("sw*prh*.mat")):
        tag = f.name[:9]
        if len(sys.argv) > 2 and tag not in sys.argv[2:]:
            continue
        fs, A, p = s.load(sys.argv[1], tag)
        n, jobs = int(240 * fs), []
        rise = o.final_rise(p, A, fs)
        if rise:
            jobs += [("off", int(a * fs)) for a in np.arange(rise[0] + 120, rise[1] - 240, 240)]
        jobs += [("rest", int(i * fs)) for a, d in o.SLEEP.get(tag, []) for i in range(a + 60, a + d - 300, 240)]
        for kind, i in jobs:
            r = look(s.band(A[i:i + n], fs), fs)
            if r:
                print(kind, tag, int(i / fs), " ".join(f"{x:.3f}" for x in r), flush=True)
