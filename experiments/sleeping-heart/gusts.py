"""WITHDRAWN as a test, see shape_off.py: these copies lose the ringing of the tag, and any tag off the whale passes.

Test 3 with a fairer chance level. Usage: gusts.py S06_DIR [TAG ...]

Copies with random phases are smoother than a real record (T-1856), and a gusty record might look fixed in shape for that alone.
Here each copy gets the gusts of the real record back: its own envelope is divided out and the real one put in. So the bursts of
a copy come at the same times and are as strong as the real ones. Only the shape within a burst is left to chance.
"""
import importlib.util
import pathlib
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
rng = np.random.default_rng(7)


def size(h, fs):
    return np.exp(s.sg.sosfiltfilt(s.sg.butter(2, .8, fs=fs, output="sos"), np.log(np.sqrt((h ** 2).sum(1)) + 1e-5)))


def gusty(hp, fs, n=8):
    """a few rounds, since filtering back to the band blurs the envelope a little"""
    h, want = s.phases(hp, rng), size(hp, fs)
    for _ in range(n):
        h = s.band(h * (want / size(h, fs))[:, None], fs)
    return h


if __name__ == "__main__":
    n = good = old = 0
    for tag, rests in s.HELD.items():
        if len(sys.argv) > 2 and tag not in sys.argv[2:]:
            continue
        fs, A, _ = s.load(sys.argv[1], tag)
        for a, d in rests:
            hp = s.band(A[int((a + 60) * fs):int((a + d - 60) * fs)], fs)
            e = s.envelope(hp, fs)
            period = s.beat(e, fs)[1]
            w = s.shape(hp, e, fs, period)
            real = w[1] if w else 0
            null, like = [], []
            for _ in range(100):
                h = gusty(hp, fs)
                v = s.envelope(h, fs)
                like.append(np.corrcoef(v, e)[0, 1])
                x = s.shape(h, v, fs, period)
                null.append(x[1] if x else 0)
            n, good = n + 1, good + (real > max(null))
            print(f"{tag} rest at {a}: {60 / period:.1f} a minute, a push is like the mean of the others r {real:.2f}, copies with the same gusts {np.mean(null):.2f}, best of 100 {max(null):.2f} (their envelope like the real one r {np.mean(like):.2f}), {'above all' if real > max(null) else 'NOT above, p %.2f' % ((1 + sum(x >= real for x in null)) / 101)}", flush=True)
    print(f"above the best of 100 in {good} of {n} rests")
