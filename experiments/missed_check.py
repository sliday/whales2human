"""Independent remeasurement at the exported decision ticks, without importing the tracker."""
from collections import Counter
from itertools import combinations
from pathlib import Path
import sys

import numpy as np
from scipy.signal import butter, lfilter
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from missed_inputs import inputs, report

RATE = 50000
B, A = butter(4, [0.04, 0.20], btype="bandpass")
ORDER = ("A1", "A2", "A3", "C", "B1", "B2", "B3")


def samples(f, i, start, end):
    f.seek(int(4*start))
    return lfilter(B, A, f.read(int(4*(end-start)))[:, i])


def rms(y):
    return np.sqrt(np.convolve(y[::4]**2, np.full(25, .04), "same"))


def probe(f, i, tick):
    base = tick-60000
    x = rms(samples(f, i, base, tick+2500))
    bg = (tick-RATE-13)//5000*5000-base
    j = tick-base
    level = x[j]/np.median(x[bg:bg+RATE])
    assert x[j] == max(x[j-150:j+151])
    k = np.argmax(x[j-1250:j+1251])-1250
    return level, k


def loose(f, channel, center):
    """Local ±200 ms search with brute-force maxima, including control windows."""
    base = center-70000
    x = rms(samples(f, channel, base, center+12000))
    medians = {}
    result = []
    for j in range(60000, 80001):
        if x[j] < x[j-1] or x[j] < x[j+1] or x[j] != np.max(x[j-150:j+151]):
            continue
        a = (base+j-RATE-13)//5000*5000-base
        if a not in medians:
            medians[a] = np.median(x[a:a+RATE])
        if x[j] >= 2.3*medians[a] > 0:
            result.append(j+base)
    return result


def validate(f, i, w):
    for t in w["anchors"]:
        ratio, jump = probe(f, i, t)
        assert ratio >= 2.8 and jump == 0
    center = w["expected"]
    ticks = loose(f, i, center)

    def hit(ms):
        def near(shift):
            return [t for t in ticks if abs(t-center-50*(ms+shift)) <= 200]
        yes = near(0)
        if len(yes) == 1 and not any(near(d) for d in [-40, -20, 20, 40]):
            return yes[0]
        return None

    assert hit(0) == w["hit"]
    assert sorted(w["false"]) == [d for d in range(-150, 151, 10) if abs(d) >= 60 and hit(d)]


def features(f, i, tick):
    # Explicit positive lags and dot products in place of a full autocorrelation.
    z = samples(f, i, tick-2200, tick+600)[-4800:]
    bins = np.sqrt(np.mean(z.reshape(240, 20)**2, axis=1))
    db = 10*np.log10(max(np.convolve(bins*bins, [.2]*5, "valid")))
    bins -= bins.mean()
    ac = np.array([bins[j:] @ bins[:-j] for j in range(10, 101)])
    return ac/np.sqrt(ac@ac), db


def alarm(items):
    a, b, c, last = items
    d = np.sum((last-(a+b+c)/3)**2)
    return int(all(d > np.sum((x-y)**2) for x, y in combinations([a, b, c], 2)))


def verify(f, trial, totals):
    order = (0, 1, 2) if trial["side"] == "A" else (6, 4, 5)
    for r in trial["rows"]:
        a = np.array(r["hist"])
        assert np.median(np.diff(a[:, 0])) == r["m"]
        if "a" in r:
            x, level = zip(*(features(f, order[0], t) for t, _, _ in r["ahist"]))
            own = [features(f, order[0], t)[0] for t, _, _ in r["hist"]]
            assert (alarm(x), alarm(level), alarm(own)) == (r["flag"], r["loud"], r["own"])
            assert r["base"] == 1+r["busy"]+r["uneven"]+r["weak"]
            totals["paired"] += 1
        if r.get("repair") != "restored":
            continue
        totals["restored"] += 1
        tri = np.array(r["new_b"])
        residual = tri-a[-1]
        assert max(abs(residual[1:]-residual[0])) <= 15
        cc = []
        for j, (ch, t, prior) in enumerate(zip(order, tri, a[-1])):
            ratio, jump = probe(f, ch, int(t))
            assert ratio >= 2.8
            if j in r["hits"][0]["missing"]:
                assert abs(ratio-r["ratio"]) < .0001 and jump == r["shift"] != 0
                if r["by_a"]:
                    assert t+jump == r["next_a"][j]
            else:
                assert jump == 0
            u = samples(f, ch, prior-1000, prior+30)[-240:]
            v = samples(f, ch, t-1000, t+50)[-400:]
            cc.append(max(abs(u @ w)/(np.linalg.norm(u)*np.linalg.norm(w))
                          for w in np.lib.stride_tricks.sliding_window_view(v, 240)))
        assert np.median(cc) >= .7 and np.allclose(cc, r["hits"][0]["cc"], atol=1e-6)
        for label, w in r["witness"].items():
            if w["n"] == 1:
                validate(f, ORDER.index(label), w)
                totals["aligned"] += 1
                totals["passes"] += int(bool(w["hit"]))
                totals["decoys"] += len(w["false"])


if __name__ == "__main__":
    root = Path(sys.argv[1])
    totals = Counter()
    if not __debug__:
        raise RuntimeError("Run without -O to enable all checks")
    for name, digest in inputs(root, sys.argv[2:]).items():
        with sf.SoundFile(root/name) as f:
            for side in "AB":
                verify(f, report(root, name, digest, side), totals)
                totals["views"] += 1
    print(dict(totals))
