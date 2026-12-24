"""T03. The sound of 16 endings that W01 forecasts. Are all clicks of the caller marked, and whose are the last ones?

A click keeps its shape from one click of a whale to the next. We compare the sound of both microphones around the marked clicks of a call
with every moment of the clip. All rules: README.md in this folder.
Usage: python3 -I experiments/ending-sound/ending_sound.py sperm-whale-dialogues.csv CLIPS     (needs NumPy)
"""
import csv
import sys
import wave
from pathlib import Path

import numpy as np

# Clip: row of S01, the header is row 1. All forecasts of W01 among the labelled stereo clips 1204 to 1422.
WEARER = {1204: 2, 1205: 3, 1223: 38, 1224: 39, 1225: 42, 1226: 45, 1227: 46, 1228: 48, 1229: 50, 1230: 51,
          1305: 119, 1306: 121, 1307: 123, 1308: 124}
OTHERS = {1257: 52, 1335: 129}
SILENT = {1258: 56, 1357: 155}   # calls that pass the opening rule of W01 and get no forecast
MOVED = {1219: 28}               # the call whose marks also fitted at +25 ms in #1450
ALIKE_TOO = {1399: 212}          # another whale from almost the same side is as much alike as the limit allows
RATE, LEAD = 120000, .5          # a clip runs from half a second before the first mark to half a second after the last
LOW, HIGH = 4000., 30000.        # Hz, zero phase, the gain of a fourth-order Butterworth filter at both ends
A, B = 72, 108                   # samples before and after the loudest point of a click: 0.6 and 0.9 ms
ALIKE, QUIETER = .8, 20.         # a place counts if its likeness is at least .8 and it is less than 20 dB below the call
PULSES, MARK, EDGE = .012, .001, .003     # s: a click's own later pulses, a click this close to a mark is the marked one, the cut end of a clip


def table(path):
    """Row: recording, caller, click times on the clock of the recording."""
    out = {}
    for row, r in enumerate(csv.DictReader(open(path, encoding="utf-8-sig")), 2):
        gaps = [float(r[f"ICI{i}"]) for i in range(1, int(r["nClicks"]))]
        out[row] = r["REC"], r["Whale"], float(r["TsTo"]) + np.r_[0, np.cumsum(gaps)]
    return out


def sound(path):
    w = wave.open(str(path))
    assert (w.getframerate(), w.getnchannels(), w.getsampwidth()) == (RATE, 2, 2), path
    x = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, 2).T.astype(float)
    n, size = x.shape[1], 1 << int(np.ceil(np.log2(x.shape[1] + 2400)))
    f = np.fft.rfftfreq(size, 1 / RATE)
    gain = 1 / np.sqrt(1 + (LOW / np.maximum(f, 1e-6)) ** 8) / np.sqrt(1 + (f / HIGH) ** 8)
    return np.fft.irfft(np.fft.rfft(x, size) * gain, size)[:, :n]


def loudest(y, t):
    """Sample of the loudest point within 1 ms of a mark."""
    i = int(round(t * RATE))
    return i - 120 + int(np.argmax((y[:, i - 120:i + 120] ** 2).sum(0)))


def compare(y, pieces):
    """Likeness of every moment to each piece, over both microphones at once: 1 is the same shape. And the energy there in dB."""
    n, size = y.shape[1], 1 << int(np.ceil(np.log2(y.shape[1] + A + B)))
    spec = np.fft.rfft(y, size)
    s = np.cumsum(np.pad((y * y).sum(0), (1, 0)))
    energy = np.maximum(s[A + B:] - s[:-(A + B)], 1e-9)
    like = [np.fft.irfft((spec * np.conj(np.fft.rfft(p, size))).sum(0), size)[:n - A - B + 1] / np.sqrt(energy * (p * p).sum()) for p in pieces]
    pad = ((0, 0), (A, B - 1))                             # position k is a click whose loudest point is sample k
    return np.pad(like, pad), np.pad(10 * np.log10(energy), pad[1])


def delay(y, i):
    """Delay of the second microphone in microseconds for the click whose loudest point is sample i."""
    u, v, s = y[0, i - A:i + B], y[1, i - A:i + B], 8
    r = [float(np.dot(u[s:-s], v[s + j:len(v) - s + j])) for j in range(-s, s + 1)]
    j = int(np.argmax(r))
    top = .5 * (r[j - 1] - r[j + 1]) / (r[j - 1] - 2 * r[j] + r[j + 1]) if 0 < j < 2 * s else 0
    return (j - s + top) * 1e6 / RATE


def around(v, t, reach=MARK):
    i, r = int(round(t * RATE)), int(reach * RATE)
    return v[..., max(0, i - r):i + r + 1].max(-1)


def study(clip, row, calls, clips):
    rec, whale, t = calls[row]
    zero = t[0] - LEAD
    y = sound(clips / f"{clip}.wav")
    n = y.shape[1]
    foreign = [(q - zero, k) for k, (r, w, c) in calls.items() if r == rec and w != whale for q in c if .01 < q - zero < n / RATE - .01]
    t = t - zero
    at = np.array([loudest(y, q) for q in t])
    pieces = [y[:, i - A:i + B] for i in at]
    like, energy = compare(y, pieces)
    call = np.median([10 * np.log10((p * p).sum()) for p in pieces])
    top = like.max(0)
    loud = energy > call - QUIETER

    gaps = np.diff(t)
    k = next((i for i in range(7, len(gaps)) if gaps[i] >= .1), len(gaps)) + 1          # the click that ends the long gap
    out = dict(marks=len(t), after=len(t) - k, t=t, k=k, gaps=gaps,
               own=[np.delete(around(like, q), i).max() for i, q in enumerate(t)],      # each mark against the other clicks of its call
               tail=[around(like[:k], q).max() for q in t[k:]],                         # clicks after the gap against those before
               foreign=[around(top, q) for q, _ in foreign])

    # Places like the call that nobody marked.
    v = np.where(loud, top, 0)
    v[:at[0]] = 0
    v[n - int(EDGE * RATE):] = 0
    for i in at:
        v[max(0, i - int(PULSES * RATE)):i + int(PULSES * RATE)] = 0
    out["unmarked"] = []
    while v.max() >= ALIKE:
        i = int(v.argmax())
        near = min(foreign, key=lambda q: abs(q[0] - i / RATE), default=(np.inf, 0))
        before = at[at < i][-1]
        behind = at[at > i][:1]
        out["unmarked"].append(dict(at=i / RATE, like=v[i], level=energy[i] - call, near=1000 * (near[0] - i / RATE), row=near[1], delay=delay(y, i),
                                    around=[delay(y, before)] + [delay(y, j) for j in behind], loud=[delay(y, loudest(y, q)) for q, k_ in foreign if k_ == near[1]]))
        v[max(0, i - int(PULSES * RATE)):i + int(PULSES * RATE)] = 0

    # The marks moved, and with the gaps in reverse order: how many meet a place like the call?
    v = np.where(loud, top, 0)
    out["moved"] = [int(sum(around(v, q) >= ALIKE for q in s if MARK < q < n / RATE - MARK))
                    for s in (t, t - .025, t + .025, t - .05, t + .05, t[0] + np.r_[0, np.cumsum(gaps[::-1])])]

    # Copies of the last click with its pulses, added one at a time. That click itself is left out of the comparison.
    copy = y[:, at[-1] - A:at[-1] + int(PULSES * RATE)]

    def seen(i):
        a, b = i - 480, min(n, i + 480 + copy.shape[1])
        z = y[:, a:b].copy()
        z[:, i - a - A:i - a - A + copy.shape[1]] += copy
        q, level = compare(z, pieces[:-1])
        return ((q.max(0) >= ALIKE) & (level > call - QUIETER))[i - a - 40:i - a + 41].any()
    late = np.linspace(at[-1] + int(.0125 * RATE) + A, n - int(.004 * RATE) - copy.shape[1], 120).astype(int)
    free = int((PULSES + .0006) * RATE)
    between = [i for i in range(at[0] + free, at[-1] - free, 240) if np.abs(at - i).min() >= free]          # every 2 ms
    out["copies"] = sum(seen(i) for i in late)
    out["between"] = sum(seen(i) for i in between), len(between)

    # How loud is anything more than 20 ms after the last mark, apart from marked clicks of other whales and the 35 ms after them?
    m = np.ones(n, bool)
    m[:at[-1] + int(.020 * RATE)] = False
    m[n - int(EDGE * RATE):] = False
    for q, _ in foreign:
        m[max(0, int((q - .003) * RATE)):max(0, int((q + .035) * RATE))] = False
    out["quiet"] = energy[m].max() - call
    return out


def steady(t):
    """Each of the last four gaps is longer than the one before."""
    return bool((np.diff(np.diff(t)[-5:]) > 0).all())


def main(rows, clips):
    calls = table(rows)
    everything = []
    for name, lines in (("14 calls of the whale with the tag", WEARER), ("2 calls of other whales", OTHERS), ("2 calls without a forecast", SILENT)):
        print(f"\n{name}\nclip  row | marks, least like the call | after the gap, least like the clicks before | marks of others, most like the call | "
              "copies found of 120 after the end, between the marks | loudest later than 20 ms, dB | unmarked")
        group = [study(clip, row, calls, clips) for clip, row in lines.items()]
        for (clip, row), r in zip(lines.items(), group):
            print(f"{clip} {row:4d} | {r['marks']:3d} {min(r['own']):.2f} | " + (f"{r['after']} {min(r['tail']):.2f}" if r["tail"] else "none  ") + " | "
                  + (f"{len(r['foreign'])} {max(r['foreign']):.2f}" if r["foreign"] else "0     ") + f" | {r['copies']:3d}, {r['between'][0]} of {r['between'][1]} | {r['quiet']:.0f} | " + (f"{len(r['unmarked'])}" if r["unmarked"] else "none"))
        everything += group
        own, tail, foreign = (np.concatenate([r[w] for r in group]) for w in ("own", "tail", "foreign"))
        print(f"{len(own)} marks, likeness {own.min():.2f} or more" + (f" | {len(tail)} clicks after the gap, {tail.min():.2f} or more" if len(tail) else "") + (f" | {len(foreign)} marks of others, {foreign.max():.2f} or less" if len(foreign) else "")
              + f" | copies between the marks {sum(r['between'][0] for r in group)} of {sum(r['between'][1] for r in group)}")
        print("marks that meet a click of the caller: in place {}, 25 ms earlier {}, 25 ms later {}, 50 ms earlier {}, 50 ms later {}, gaps reversed {}".format(*np.sum([r["moved"] for r in group], 0)))
    print("\nThe unmarked clicks")
    sixteen = {**WEARER, **OTHERS}
    for (clip, row), r in zip(sixteen.items(), everything):
        for u in r["unmarked"]:
            print(f"clip {clip}, row {row}: at {u['at']:.4f} s, {1000 * (u['at'] - r['t'][-1]):+.1f} ms from the last mark, likeness {u['like']:.2f}, {u['level']:+.1f} dB, delay {u['delay']:.1f} us, "
                  f"the marks before and after it {', '.join(f'{d:.1f}' for d in u['around'])}, the clicks of row {u['row']} {min(u['loud']):.1f} to {max(u['loud']):.1f}, the nearest of them {u['near']:+.1f} ms away")
            t = np.sort(np.r_[r["t"], u["at"]])
            g = np.diff(t)
            k = next(i for i in range(7, len(g)) if g[i] >= .1) + 1
            print("  last gaps " + ", ".join(f"{1000 * q:.0f}" for q in g[-6:]) + f" ms. The forecast stays at the same click: {abs(t[k] - r['t'][r['k']]) < MARK}. Clicks left {len(t) - 1 - k}, by the marks {len(r['t']) - 1 - r['k']}")
            r["all"] = t
    print(f"last four gaps each longer than the one before: by the marks {sum(steady(r['t']) for r in everything[:16])} of 16, with the unmarked clicks {sum(steady(r.get('all', r['t'])) for r in everything[:16])}")
    r = study(1219, MOVED[1219], calls, clips)
    print("\nclip 1219, row 28, the control of #1450: {} marks, in place {}, 25 ms earlier {}, 25 ms later {}, 50 ms earlier {}, 50 ms later {}, gaps reversed {}".format(r["marks"], *r["moved"]))
    r = study(1399, ALIKE_TOO[1399], calls, clips)
    print(f"clip 1399, row 212, where the likeness does not tell two whales apart: marks {min(r['own']):.2f} or more, marks of others " + ", ".join(f"{v:.2f}" for v in r["foreign"]))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
