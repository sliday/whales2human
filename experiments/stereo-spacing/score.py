"""T02. Pass PAMGuard v1 ZIP or the exact SpermSurvey.wav."""
import hashlib
import io
import sys
import wave
import zipfile
from bisect import bisect_right
from collections import Counter
from pathlib import Path

import numpy as np

FS = 48000
DIGEST = "3b10094ad7d7c6a5a2656f8bf2f04026882e8e147b92892e1994880b814286e5"
BANDS = {"L": (-73, -54), "H": (-36, -12)}


def read(path):
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as archive:
            data = archive.read("webTutorialDataset/SpermSurvey.wav")
    else:
        data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError("Check PAMGuard v1 member digest")
    with wave.open(io.BytesIO(data)) as w:
        assert w.getparams()[:4] == (2, 2, FS, 17216000)
        return np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, 2)


def detect(raw, cutoff):
    j = np.arange(-24, 25)
    lo, hi = 3000/FS, 13000/FS
    fir = np.hamming(49)*(2*hi*np.sinc(2*hi*j) - 2*lo*np.sinc(2*lo*j))
    x, y = [np.convolve(np.diff(ch.astype(float), prepend=float(ch[0])), fir, "same")
            for ch in raw.T]
    energy = (x.reshape(-1, 40, 12)**2).mean(axis=2)
    peak = energy.max(axis=1)
    tracks = {key: [] for key in BANDS}
    stats = Counter()
    for i in range(100, len(peak)-1):
        if not (peak[i-1] < peak[i] > peak[i+1]):
            continue
        if peak[i] <= 12*np.median(energy[i-100:i]):
            continue
        stats["loud"] += 1
        t = int(i*480 + 12*energy[i].argmax() + 6)
        if np.max(np.abs(raw[t-160:t+160].astype(int))) >= 32767:
            stats["clipped"] += 1
            continue
        a, b = x[t-36:t+36], y[t-136:t+136]
        norm = np.sqrt((a@a)*np.convolve(b*b, np.ones(72), "valid"))
        cc = np.divide(np.correlate(b, a), norm, out=np.zeros_like(norm), where=norm > 0)
        best = cc.argmax()
        if cc[best] < cutoff:
            stats["weak"] += 1
            continue
        if cc[best] - cc[np.abs(np.arange(201)-best) > 4].max() < .05:
            stats["ambiguous"] += 1
            continue
        d = int(best-100)
        for key, (low, high) in BANDS.items():
            if low <= d <= high:
                tr = tracks[key]
                if tr and t-tr[-1][0] < FS//5:
                    stats["near"] += 1
                else:
                    tr.append((t, d))
                    stats[key] += 1
                break
        else:
            stats["outside"] += 1
    print("detector", sorted(stats.items()))
    return tracks


def regular(seq):
    if len(seq) != 3:
        return False
    (u, v, w), delays = zip(*seq)
    a, b = sorted([v-u, w-v])
    return 19200 <= a and b <= 57600 and 4*b <= 5*a and max(delays)-min(delays) <= 6


def events(tracks, start, stop):
    counts = Counter()
    rows = []
    for key in BANDS:
        b = tracks[key]
        a = tracks["L" if key == "H" else "H"]
        for i, (t, _) in enumerate(b):
            if (stop-start)*FS - t < 74400:
                counts["edge"] += 1
                continue
            bh = b[max(0, i-2):i+1]
            if not regular(bh):
                counts["B"] += 1
                continue
            j = bisect_right(a, (t, 101))
            ah = a[max(0, j-3):j]
            if not ah or not 2400 <= t-ah[-1][0] <= 57600:
                counts["A_age"] += 1
                continue
            if not regular(ah):
                counts["A"] += 1
                continue
            dif = [v[0]-u[0] for u, v in zip(ah, bh)]
            if max(dif)-min(dif) <= 384:
                counts["copy"] += 1
                continue
            a0, a1 = ah[1][0]-ah[0][0], ah[2][0]-ah[1][0]
            b0, b1 = bh[1][0]-bh[0][0], t-bh[1][0]
            direction = "longer" if a1 > a0 else "shorter" if a1 < a0 else "same"
            counts["issued_"+direction] += 1
            target = b[i+1][0]-t if i+1 < len(b) else 0
            if not 0 < target <= 72000:
                counts["missing_"+direction] += 1
                target = 0
            rows.append((key, t+start*FS, t//(30*FS), dif[-1], a0, a1, b0, b1, target))
    print("histories", sorted(counts.items()), "issued", len(rows))
    return rows


def results(rows, details=False):
    if details:
        print("B frame block age a0 a b0 b target(0=missing) [frames]")
        for row in rows:
            print(*row)
    scored = [r for r in rows if r[-1]]
    if not scored:
        print("no score")
        return
    band = np.array([r[0] for r in scored])
    _, block, age, a0, a, b0, b, target = np.array([r[1:] for r in scored]).T
    p = b + np.clip(.25*(b-b0), -960, 960)
    f = np.clip(.1*(a/a0-1), -.02, .02)
    rotated = f.copy()
    for key in BANDS:
        m = band == key
        rotated[m] = np.roll(f[m], m.sum()//2)
    estimates = np.column_stack((b, p, p+b*f, p-b*f, p+b*rotated))
    err = np.abs(estimates-target[:, None])/48
    gain = err[:, 1]-err[:, 2]

    def report(label, m):
        if m.any():
            print(label, m.sum(), *("%.6f" % e for e in err[m].mean(axis=0)),
                  "%+.6f" % gain[m].mean(), sum(gain[m]>0), sum(gain[m]==0), sum(gain[m]<0))
        else:
            print(label, "no score")

    print("group n last P follow opposite rotate gain wins ties losses")
    report("all", b > 0)
    for k in BANDS:
        report(k, band == k)
    report("age>=200ms", age >= 9600)
    for k in sorted(set(block)):
        report("block%d" % k, block == k)
    omitted = [gain[block != k].mean() for k in set(block) if (block != k).any()]
    if omitted:
        print("omit range %.6f %.6f" % (min(omitted), max(omitted)))


def main():
    data = read(Path(sys.argv[1]))
    for start, stop in [(0, 150), (150, 358)]:
        raw = data[start*FS:stop*FS]
        for mode, threshold in [("primary", .70), ("strict", .80), ("offset", .70)]:
            print(start, stop, mode)
            segment = raw
            if mode == "offset":
                segment = raw.copy()
                segment[1440:, 1] = raw[:-1440, 1]
                segment[:1440, 1] = 0
            rows = events(detect(segment, threshold), start, stop)
            if mode != "offset":
                results(rows, mode == "primary")


if __name__ == "__main__":
    main()
