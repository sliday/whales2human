"""How well does sound.py measure a pace? Real clicks of clear whales, put into real quiet sea at known intervals.

    python3 -I plant.py files.json        about 45 MB are read and not kept, 6 minutes"""
import csv
import datetime as dt
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sound as S                                                               # noqa: E402
from scipy.signal import sosfiltfilt                                            # noqa: E402

S.SHAPED, S.SITES = set(), ("laddsm", "saipan", "wake")
R = S.recorders(sys.argv[1])
rng = np.random.default_rng(5)
bank, sea = [], {"day": [], "evening": []}
for r in csv.DictReader(open(Path(__file__).resolve().parent / "shaping.csv")):
    p = R[r["deployment"]].place(dt.datetime.fromisoformat(r["utc"]) + dt.timedelta(seconds=int(r["second"]) - 5))
    if p is None:
        continue
    h, at, b = p
    x = S.decode(h, S.get(h["name"], b[0], b[2]))[:20 * S.SR]
    f = sosfiltfilt(S.SOS, x)
    if r["kind"] != "whale":
        if len(S.events(x)[0]) <= 6 and len(x) == 20 * S.SR:
            sea[r["kind"]].append(f)
        continue
    q = S.pace(x)[0]
    if q and q[3] >= 15:
        w = [f[int(t * S.SR) - 150:int(t * S.SR) + 550] for t in q[4]]
        bank.append([v / np.sqrt(np.convolve(v ** 2, np.ones(30) / 30, "same").max()) for v in w if len(v) == 700])
print("clear whales that give the clicks", len(bank), "| quiet pieces by day", len(sea["day"]), "in the evening", len(sea["evening"]), "|", round(S.used[0] / 1e6), "MB")


def plant(half, whales):
    """whales: (interval, dB over the noise). Gaps wander by 5%, 8% of the clicks are not heard, levels vary by 2.5 dB"""
    f = sea[half][rng.integers(len(sea[half]))]
    s = np.sqrt(np.median(np.convolve(f ** 2, np.ones(30) / 30, "same")[::10]))
    y = f.copy()
    for ici, db in whales:
        B, t, w = bank[rng.integers(len(bank))], rng.random() * ici, 0
        while t < 19.9:
            if rng.random() > .08:
                a = int(t * S.SR)
                y[a:a + 700] += s * 10 ** ((db + rng.normal() * 2.5) / 20) * B[rng.integers(len(B))][:len(y) - a]
            w = .7 * w + rng.normal() * .035
            t += ici * np.exp(w)
    return S.pace(y)[0], S.starts(y[:6 * S.SR])


both = lambda: ("day", "evening")[rng.integers(2)]
usual = lambda: np.exp(rng.normal(np.log(.57), .12))
print("\none whale, by loudness: pace found, seen by a peek of 6 s, error of the interval (5 to 95%)")
for db in (10, 12, 14, 17, 22):
    r = []
    for _ in range(200):
        i = usual()
        p, go = plant(both(), [(i, db)])
        r.append((np.nan if p is None else np.log(p[0] / i), go))
    r = np.array(r, float)
    e = r[np.isfinite(r[:, 0]), 0]
    print(f"  {db} dB  {len(e) / 200:.2f}  {r[:, 1].mean():.2f}  {100 * np.mean(e):+.1f}% ({100 * np.percentile(e, 5):+.1f} to {100 * np.percentile(e, 95):+.1f})")
print("\none whale of 10 to 20 dB, by interval: pace found by day, in the evening, mean error")
for i in (.42, .5, .6, .7, .79, 1.0, 1.2):
    o = {h: [plant(h, [(i, rng.uniform(10, 20))])[0] for _ in range(150)] for h in sea}
    print(f"  {i:.2f} s  {np.mean([p is not None for p in o['day']]):.2f}  {np.mean([p is not None for p in o['evening']]):.2f}  " + "  ".join(f"{100 * np.mean([np.log(p[0] / i) for p in v if p]):+.1f}%" for v in o.values()))
print("\na whale of 12 to 22 dB with others of 8 to 20 dB: pace found, mean error against the nearest planted interval, off by more than 8%")
for k in (0, 1, 2, 4):
    r = []
    for _ in range(300):
        W = [(usual(), rng.uniform(12, 22))] + [(usual(), rng.uniform(8, 20)) for _ in range(k)]
        p = plant(both(), W)[0]
        if p:
            r.append(min((np.log(p[0] / w[0]) for w in W), key=abs))
    print(f"  {k} others  {len(r) / 300:.2f}  {100 * np.mean(r):+.1f}%  {np.mean(np.abs(r) > .08):.2f}")
print("\nplanted fault: nobody changes pace, but by day one whale is heard and in the evening three to five")
a = {h: [] for h in sea}
for h, n in (("day", 700), ("evening", 5000)):
    for _ in range(n):
        p = plant(h, [(usual(), rng.uniform(10, 22)) for _ in range(1 if h == "day" else rng.integers(3, 6))])[0]
        if p and p[0] < .8:
            a[h].append(np.log(p[0]))
d = np.mean(a["day"]) - np.mean(a["evening"])
s = np.sqrt(np.var(a["day"]) / len(a["day"]) + np.var(a["evening"]) / len(a["evening"]))
print(f"  day less evening {100 * d:+.1f}% ({100 * (d - 1.96 * s):+.1f} to {100 * (d + 1.96 * s):+.1f}), {len(a['day'])} and {len(a['evening'])} paces")
