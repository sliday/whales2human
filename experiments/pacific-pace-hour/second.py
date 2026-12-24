"""A second way to measure the pace, chosen after the score: how strongly the loudness of a piece repeats itself after each lag.
It needs no rows and also works on pieces in which no whale stood out.

    python3 -I second.py read files.json      reads all 3,155 pieces again (0.5 GB, not kept, 12 minutes), writes second.csv
    python3 -I second.py count                the comparison"""
import csv
import datetime as dt
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter1d

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import score as C                                                               # noqa: E402
import sound as S                                                               # noqa: E402


def repeat(x):
    """lag of the strongest repeat between 0.35 and 1.6 s, and its height over the other lags"""
    e = S.sosfiltfilt(S.SOS, x) ** 2
    n = len(e) // 50
    s = e[:n * 50].reshape(n, 50).max(1)                                        # steps of 5 ms
    s = 10 * np.log10(s / np.array([np.median(s[max(0, i - 200):i + 200]) for i in range(n)]))
    s = np.clip(s - 8, 0, 12)
    if (s > 0).sum() < 8:
        return np.nan, 0.
    s -= s.mean()
    f = np.fft.rfft(s, 2 * n)
    a = np.fft.irfft(abs(f) ** 2)[:700] / np.arange(n, n - 700, -1)
    a = gaussian_filter1d(a / a[0], 3)
    lo, hi = 70, 320
    z = (a - np.median(a[lo:hi])) / (1.48 * np.median(abs(a[lo:hi] - np.median(a[lo:hi]))) + 1e-9)
    k = lo + int(np.argmax(z[lo:hi]))
    for m in (2, 3):                                                            # a whole number of gaps repeats too
        j = round(k / m)
        if j >= lo:
            q = j - 4 + int(np.argmax(z[j - 4:j + 5]))
            if z[q] > .5 * z[k]:
                k = q
                break
    return k * .005, float(z[k])


def read(path):
    R = S.recorders(path)
    Q = list(csv.DictReader(open(HERE / "pieces.csv")))

    def one(q):
        h, at, b = R[q["deployment"]].place(dt.datetime.fromisoformat(q["utc"]) - dt.timedelta(seconds=1))
        lag, z = repeat(S.decode(h, S.get(h["name"], b[0], b[2]))[:20 * S.SR])
        return q["deployment"], q["day"], q["solar_hour"], q["utc"], q["pace"], f"{lag:.3f}", f"{z:.1f}", int(abs((at - dt.datetime.fromisoformat(q["utc"])).total_seconds()) < 1.5)
    with ThreadPoolExecutor(16) as ex:
        rows = list(ex.map(one, Q))
    w = csv.writer(open(HERE / "second.csv", "w", newline=""), lineterminator="\n")
    w.writerow("deployment day solar_hour utc pace repeat height same_place".split())
    w.writerows(rows)
    print(len(rows), "pieces,", sum(r[-1] for r in rows), "at the same place,", round(S.used[0] / 1e6), "MB")


def count():
    Q = [q for q in csv.DictReader(open(HERE / "second.csv")) if q["repeat"] != "nan"]
    has = [q for q in Q if q["pace"]]
    for z in (4, 6, 8, 10):
        k = [abs(np.log(float(q["repeat"]) / float(q["pace"]))) < .08 for q in has if float(q["height"]) >= z]
        print(f"height {z:2d} or more: {len(k)} of {len(has)} pieces with a pace, the two agree within 8% in {np.mean(k):.2f}; {sum(float(q['height']) >= z and not q['pace'] for q in Q)} pieces without a pace")
    row = lambda q: (q["deployment"][6:], q["deployment"].split("_")[1], np.datetime64(q["day"]), float(q["solar_hour"]), float(q["repeat"]), 0, 0, 0, q["utc"])
    for z in (6, 8, 10):
        for name, keep in (("all pieces", lambda q: True), ("pieces with a pace", lambda q: q["pace"]), ("pieces without", lambda q: not q["pace"])):
            C.say(f"height {z} or more, {name}", C.units([row(q) for q in Q if float(q["height"]) >= z and keep(q)]))


if __name__ == "__main__":
    read(sys.argv[2]) if sys.argv[1] == "read" else count()
