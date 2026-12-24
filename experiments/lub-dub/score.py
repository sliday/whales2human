"""Is the push of a resting sperm whale a ballistocardiogram: two parts at a fixed time, and the same way round along the body? See plan.md.

Usage: python3 -I experiments/lub-dub/score.py S06_DIR --developed | --bare | --real      (NumPy, SciPy)
"""
import importlib.util
import itertools
import pathlib
import re
import sys

import numpy as np
import scipy.signal as sg

here = pathlib.Path(__file__).resolve().parents[1] / "sleeping-heart"
spec = importlib.util.spec_from_file_location("heart", here / "score.py")
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
UP = 4  # interpolated steps for each sample of 10 Hz
RATE = 10 * UP
SIDE = int(2.4 * RATE)  # what is kept on each side of a beat
T = np.arange(-SIDE, SIDE + 1) / RATE
box = np.ones(int(.3 * RATE)) / int(.3 * RATE)
smooth = lambda v: np.convolve(v, box, "same")


def beats(a, fs):
    """beats (beat, time, axis) in thousandths of g, 1 to 4.6 Hz, each aligned on the mean of the others within +-1 s"""
    hp = s.band(a, fs)
    e = s.envelope(hp, fs)
    period = s.beat(e, fs)[1]
    at = sg.find_peaks(e, distance=int(.6 * period * fs), prominence=.5)[0] * UP
    x = sg.resample_poly(hp, UP, 1, axis=0) * 1000
    half, move = RATE, np.arange(-RATE // 2, RATE // 2 + 1)
    at = at[(at > SIDE + 2 * RATE) & (at < len(x) - SIDE - 2 * RATE)]
    if len(at) < 20:
        return None
    for _ in range(10):
        cut = np.array([x[i - half:i + half] for i in at])
        total = cut.sum(0)
        new = np.array([i + move[np.argmax([(x[i + h - half:i + h + half] * (total - c)).sum() for h in move])] for i, c in zip(at, cut)])
        new = np.clip(new, SIDE + RATE, len(x) - SIDE - RATE - 1)
        if (new == at).all():
            break
        at = new
    at = np.unique(at)
    at = at[np.r_[True, np.diff(at) > .5 * period * RATE]]
    # time 0 is the middle of the main part: the highest point of the median power, smoothed over .3 s
    w = np.array([(x[i - SIDE - RATE:i + SIDE + RATE + 1] ** 2).sum(1) for i in at])
    m = smooth(np.median(w, 0))
    mid = slice(SIDE, SIDE + 2 * RATE + 1)
    at = at + int(np.argmax(m[mid])) - RATE
    at = at[(at > SIDE) & (at < len(x) - SIDE - 1)]
    return np.array([x[i - SIDE:i + SIDE + 1] for i in at]), period


def window(v, lo, hi):
    return v[..., (T >= lo - 1e-9) & (T <= hi + 1e-9)].mean(-1)


def parts(W):
    """1. log of the median power 1.2 to 1.6 s after the main part over that .65 to .95 s after it. 2. the same after against before, 1.1 to 1.8 s"""
    p = np.array([smooth(v) for v in (W ** 2).sum(2)])
    m = np.median(p, 0)
    return np.log(window(m, 1.2, 1.6) / window(m, .65, .95)), np.log(window(m, 1.1, 1.8) / window(m, -1.8, -1.1)), m


def length(m):
    """seconds from the rise to the end of a push: the smoothed median power above 15% of its height, ended by half a second below that"""
    k = len(box)
    floor = np.median(m[k:SIDE - int(1.2 * RATE)])
    a = SIDE - RATE // 2 + int(np.argmax(m[SIDE - RATE // 2:SIDE + RATE // 2 + 1]))
    line = floor + .15 * (m[a] - floor)
    i = j = a
    while i > k and m[i] > line:
        i -= 1
    while j < len(m) - k - RATE // 2 and not (m[j:j + RATE // 2] < line).all():
        j += 1
    return (j - i) / RATE


def way(mean, model):
    """best likeness along the body to the model as it is, less the best to the model turned over, shifts up to .3 s"""
    k = int(.3 * RATE)
    r = [np.corrcoef(mean[k + h:len(mean) - k + h], model[k:-k])[0, 1] for h in range(-k, k + 1)]
    return max(r), -min(r)


def flips(v):
    v = np.array(v)
    f = np.array(list(itertools.product((1, -1), repeat=len(v)))) @ v
    return np.mean(f >= v.sum() - 1e-12)


def rests(folder, tags):
    for tag, r in tags.items():
        fs, A, _ = s.load(folder, tag)
        out = [beats(A[int((a + 60) * fs):int((a + d - 60) * fs)], fs) for a, d in r]
        yield tag, [(a, *b) for (a, _), b in zip(r, out) if b]


def say(tag, a, W, period):
    two, after, m = parts(W)
    print(f"{tag} {a:6}: beats {len(W):3}, period {period:4.1f} s, push {length(m):.2f} s | second part over trough x{np.exp(two):.2f} | after over before x{np.exp(after):.2f} | median power at 0, .4, .8, 1.2, 1.4, 1.6, 2 s: "
          + " ".join(f"{m[np.argmin(abs(T - t))]:.2f}" for t in (0, .4, .8, 1.2, 1.4, 1.6, 2)), flush=True)
    return two, after


if __name__ == "__main__":
    folder = sys.argv[1]
    dev = [w for _, r in rests(folder, s.SEEN) for w in r]
    model = np.mean([np.median(W, 0)[:, 0] for _, W, _ in dev], 0)
    if "--developed" in sys.argv:
        for a, W, period in dev:
            say("sw15_078a", a, W, period)
            print("     likeness along the body to the other two rests, as it is and turned over: %.2f %.2f" % way(np.median(W, 0)[:, 0], np.mean([np.median(V, 0)[:, 0] for b, V, _ in dev if b != a], 0)))
    if "--bare" in sys.argv:  # tags that float up alone
        off = importlib.util.spec_from_file_location("off", here / "offwhale.py")
        o = importlib.util.module_from_spec(off)
        off.loader.exec_module(o)
        v = []
        for f in sorted(pathlib.Path(folder).glob("sw*prh*.mat")):
            tag = re.match(r"(sw\d\d_\d+[a-d])", f.name)[1]
            fs, A, p = s.load(folder, tag)
            rise = o.final_rise(p, A, fs)
            if rise and (b := beats(A[int((rise[0] + 120) * fs):int((rise[1] - 120) * fs)], fs)):
                two, after = say(tag, rise[0], *b)
                r = way(np.median(b[0], 0)[:, 0], model)
                v.append((two, after, r[0] - r[1]))
        v = np.array(v)
        print(f"{len(v)} bare tags: second part over trough x{np.exp(v[:, 0].mean()):.2f}, above one on {(v[:, 0] > 0).sum()}; after over before x{np.exp(v[:, 1].mean()):.2f}, above one on {(v[:, 1] > 0).sum()}; the right way round on {(v[:, 2] > 0).sum()}")
    if "--real" in sys.argv:
        tab, size = [], []
        for tag, r in rests(folder, s.HELD):
            v = [say(tag, *x) for x in r]
            w = way(np.mean([np.median(W, 0)[:, 0] for _, W, _ in r], 0), model)
            P = np.concatenate([W for _, W, _ in r])
            size.append((np.median([q for *_, q in r]), length(smooth(np.median((P ** 2).sum(2), 0)))))
            tab.append((*np.mean(v, 0), w[0] - w[1]))
            print(f"   {tag}: likeness along the body to sw15_078a, as it is {w[0]:.2f}, turned over {w[1]:.2f}")
        tab = np.array(tab)
        for i, word in enumerate(("SECOND VOTE, second part over trough", "MAIN VOTE, after over before", "THIRD VOTE, the same way round")):
            print(f"{word}: mean {tab[:, i].mean():+.2f}, above zero on {(tab[:, i] > 0).sum()} of {len(tab)} tags, one-sided p {flips(tab[:, i]):.4f}")
        size = np.array(size)
        k = np.polyfit(np.log(size[:, 0]), np.log(size[:, 1]), 1)[0]
        print(f"after over before above ln 1.20, the highest of the bare tags, on {(tab[:, 1] > np.log(1.2)).sum()} of {len(tab)}")
        print(f"length of the push by tag {' '.join(f'{x:.2f}' for x in size[:, 1])} s at periods {' '.join(f'{x:.1f}' for x in size[:, 0])} s; slope of the logarithms {k:+.2f} (a wave that keeps its share of the beat: +1)")
