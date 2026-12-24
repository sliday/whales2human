"""Made after the scores. Starts and stops that are likely to be the ends of a hunt: two minutes without a single click, two minutes with clicks

    python3 hunts.py events NAME WORK [NAME WORK ...]     from the clicks of every recorder to hunts.csv
    python3 hunts.py score                                pairs within a minute beyond chance, by the angle between the whales"""
import csv
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import others as O
import start_stop as T

LONG = 24                                                                   # steps of 5 s
BANDS = ((13, 181), (20, 181), (20, 40), (40, 90), (90, 181))


def recording(a):
    path, cal = a
    z = np.load(path)
    d, steps, out, hours = z["d"], len(z["noise"]) // T.BIN, [], 0
    if len(d):
        d, u = T.lander.directions(d, cal, 11.8)
    if len(d) < 40 or steps < 2 * LONG + 1:
        return path.stem, steps, 0, 0, []
    az, el = T.lander.azel(u, cal["up"])
    t = d[:, 0].astype(float)
    W = T.whales(t, az)
    for i, (c, x) in enumerate(W):
        n = np.histogram(x, np.arange(steps + 1) * T.BIN)[0]
        hours += (np.convolve(n >= 2, np.ones(3), "same") > 0)[LONG:steps - LONG].sum() * T.BIN / 3600
        for k in range(LONG, steps - LONG):
            a, b = slice(k - LONG, k), slice(k, k + LONG)
            own = (abs(T.turn(az - c)) < 6) & (abs(t - k * T.BIN) < 60)
            if not own.any():
                continue
            h = (np.median(el[own]), np.median(d[own, 1]))                    # height above the horizon, level in dB
            if n[k] >= 2 and not n[a].any() and (n[b] >= 2).sum() >= 10:
                out.append((i, c, "start", k, *h))
            if n[k - 1] >= 2 and not n[b].any() and (n[a] >= 2).sum() >= 10:
                out.append((i, c, "stop", k, *h))
    return path.stem, steps, len(W), hours, out


def events(args):
    arrays = {**json.loads((T.HERE / "array.json").read_text()), **json.loads((T.HERE / "others-array.json").read_text())}
    with open(T.HERE / "hunts.csv", "w") as f, Pool(4) as p:
        f.write("recorder,recording,steps_of_5s,whales,events\n")
        for name, work in zip(args[::2], args[1::2]):
            cal = {k: np.array(v) for k, v in arrays[name].items()}
            total = np.zeros(2)
            for rec, steps, n, hours, out in p.map(recording, [(q, cal) for q in sorted(Path(work).glob("clicks/*.npz"))], chunksize=20):
                total += hours, sum(x[2] == "start" for x in out)
                if n > 1 and out:
                    f.write(f"{name},{rec},{steps},{n},{' '.join(f'{i}:{c:.0f}:{kind}:{k}:{h:.0f}:{v:.1f}' for i, c, kind, k, h, v in out)}\n")
            print(f"{name}: {total[1]:.0f} starts in {total[0]:.0f} h of clicking", flush=True)


def read():
    """Recordings of one length, the Northeast Channel apart from the others"""
    R = {}
    for r in csv.DictReader(open(T.HERE / "hunts.csv")):
        day, nec = r["recording"].split(".")[1][:8], len(r["recorder"]) == 4
        week = ("NEC" if nec else r["recorder"][:3]) + str(int(np.datetime64(f"{day[:4]}-{day[4:6]}-{day[6:]}").astype(int)) // 7)
        e = [(int(i), k, int(s), float(c), float(v)) for i, c, k, s, h, v in (x.split(":") for x in r["events"].split()) if float(h) < O.STEEP]
        R.setdefault((nec, round(int(r["steps_of_5s"]) / 10)), []).append((week, e))
    return R


def rows(R, a, b, lo, hi, window=12):
    """Pairs within a minute. By chance the second event lies where those of other recordings of the same length lie"""
    out, names = [], []
    for Q in R.values():
        P = np.sort([p for _, e in Q for _, k, p, _, _ in e if k == b])
        if len(P) < 100:
            continue
        for week, e in Q:
            n = seen = chance = 0
            for i, k, p, g, _ in e:
                if k == a:
                    n += 1
                    for j, l, q, h, _ in e:
                        if l == b and i != j and lo <= abs(T.turn(g - h)) < hi:
                            z = np.searchsorted(P, [p, p + 1, p + window])
                            seen += (0 < q - p < window) + (0.5 if a == b else 1) * (q == p)
                            chance += (z[2] - z[0] - 0.5 * (a == b) * (z[1] - z[0])) / len(P)
            out.append((seen, chance, n))
            names.append(week)
    return np.array(out), np.array(names)


def score():
    R = read()
    print("Pairs within a minute beyond chance")
    for a, b in (("start", "start"), ("stop", "stop"), ("stop", "start"), ("start", "stop")):
        for lo, hi in BANDS:
            x, names = rows(R, a, b, lo, hi)
            s, c, seen, chance, n, _ = O.line(x, names)
            print(f"  {a:5s} then {b:5s} {lo:3d} to {min(hi, 180):3d} degrees  {s:+.2f} in 100 [{c[0]:+.2f}, {c[1]:+.2f}]  {seen:.0f} pairs, {chance:.0f} by chance, {n} {a}s")
    print("One whale that swims from one direction to another? Share of pairs with the same level within 1 dB")
    X = np.array([(q - p, abs(T.turn(g - h)), abs(v - w) < 1) for Q in R.values() for _, e in Q for i, k, p, g, v in e for j, l, q, h, w in e if i != j and k == "stop" and l == "start"], float)
    for lo, hi in BANDS[2:]:
        m = (X[:, 1] >= lo) & (X[:, 1] < hi)
        f, g = m & (X[:, 0] >= 0) & (X[:, 0] < 48), m & (X[:, 0] < 0) & (X[:, 0] > -48)
        print(f"  {lo:3d} to {min(hi, 180):3d} degrees: {X[f, 2].mean():.0%} of {f.sum()} when the start comes up to 4 minutes after the stop, {X[g, 2].mean():.0%} of {g.sum()} when it comes before")


if __name__ == "__main__":
    events(sys.argv[2:]) if sys.argv[1] == "events" else score()
