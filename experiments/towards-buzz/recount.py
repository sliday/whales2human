"""Second count of the score, written from plan.md. It shares no code with towards_buzz.py.

python -I recount.py D           the four dates of plan.md
python -I recount.py D --other   the three of other-dates-plan.md, with the clocks printed there
python -I recount.py D --heard   sw19_241 and sw18_140 in the heard minutes of heard-plan.md
D holds clall.txt, Manuscript_mtab_etab.Rd and Supplementary_data.Rdata
"""
import bisect
import random
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import rdata

warnings.filterwarnings("ignore")
ADD = {"sw03_253a": 0, "sw03_253b": 582.55, "sw03_253c": 2363.91, "sw18_140a": 0, "sw18_140b": 2093.46,
       "sw19_241a": 1567067565.2, "sw19_241b": 1567071795.2, "sw21_215a": 0, "sw21_215b": 13570.05}

OTHER = {"sw05_199a": 1121684746.4, "sw05_199b": 1121690594.4, "sw05_199c": 1121698627.9, "sw19_255b": 1568272302.4, "sw19_255c": 1568275394.4,
         "sw19_259a": 1568625922.4, "sw19_259b": 1568629726.4}
ADD = OTHER if "--other" in sys.argv else ADD


class Tag:
    def __init__(self, frame, add):
        self.t, self.z = (frame["s"] + add).tolist(), frame["z"].tolist()
        t, z = self.t, self.z
        runs, i = [], 0                                  # buzzes
        while i < len(t) - 1:
            j = i
            while j < len(t) - 1 and t[j + 1] - t[j] < .1:
                j += 1
            if j - i >= 10:
                if runs and t[i] - runs[-1][1] <= 1:
                    runs[-1][1] = t[j]
                else:
                    runs.append([t[i], t[j]])
            i = max(j, i + 1)
        self.buzz = runs
        self.hunts, first = [], 0
        for k in range(1, len(t) + 1):
            if k == len(t) or t[k] - t[k - 1] >= 480:
                if t[k - 1] - t[first] >= 600 and np.median(z[first:k]) >= 200:
                    self.hunts.append((t[first], t[k - 1]))
                first = k
        self.mid = float(np.median([d for d in z if d >= 200]))
        self.minutes = None

    def depth(self, when):
        i = min(max(bisect.bisect_left(self.t, when), 1), len(self.t) - 1)
        a, b = self.t[i - 1], self.t[i]
        if min(abs(when - a), abs(b - when)) > 10:
            return None
        if when <= a or when >= b:
            return self.z[i - 1] if when <= a else self.z[i]
        return self.z[i - 1] + (self.z[i] - self.z[i - 1]) * (when - a) / (b - a)

    def hunt(self, when, baseline=True):
        if baseline and self.minutes is not None:
            m, good = self.minutes
            j = bisect.bisect_right(m, when) - 1
            if j < 0 or not good[j] or when - m[j] >= 60:
                return None
        return next((h for h in self.hunts if h[0] <= when <= h[1]), None)

    def row(self, when):
        now, old, half, h = self.depth(when), self.depth(when - 60), self.depth(when - 20), self.hunt(when)
        if None in (now, old, half, h) or when <= h[0]:
            return None
        d, age = (now - self.mid) / 100, np.log((when - h[0]) / 60)
        return [1, now - old, now - half, d, d * d, age, age * age]

    def fit(self):
        X, y = [], []
        for a, b in self.hunts:
            for when in np.arange(a + 60, b - 60, 5):
                r, now, then = self.row(when), self.depth(when), self.depth(when + 60)
                if r and then is not None and now >= 200:
                    X.append(r)
                    y.append(then - now)
        X, y = np.array(X), np.array(y)
        self.w = np.linalg.solve(X.T @ X, X.T @ y)


def scores(a, b):
    long, out = float(np.median([y - x for x, y in a.buzz])), []
    for when in np.arange(max(a.t[0], b.t[0]) + 70, min(a.t[-1], b.t[-1]) - 130, 5):
        h, there, now, then = b.hunt(when), a.depth(when - 5), b.depth(when), b.depth(when + 60)
        if h is None or a.hunt(when - 5) is None or None in (there, now, then) or b.hunt(when + 60) != h or when - h[0] < 60:
            continue
        r = b.row(when)
        if r is None or there < 200 or now < 200 or abs(there - now) < 30:
            continue
        s = np.sign(there - now) * (then - now - np.dot(r, b.w))
        e = when - 5 - long - 60
        r, x, y, there = b.row(e), b.depth(e), b.depth(e + 60), a.depth(e + 60)
        early = np.nan if r is None or None in (x, y, there) else np.sign(there - x) * (y - x - np.dot(r, b.w))
        out.append((when, s, early))
    if not out:
        return None
    out = np.array(out)
    at = []
    for _, end in a.buzz:
        i = np.searchsorted(out[:, 0], end + 5)
        if i < len(out) and out[i, 0] - end - 5 < 5:
            at.append(i)
    return out[:, 1], out[:, 2], np.array(at), out[:, 0]


def usual(tag):
    t = tag.t
    return np.array([x for i, x in enumerate(t) if (i == 0 or x - t[i - 1] > .2) and (i == len(t) - 1 or t[i + 1] - x > .2)])


def on_both(a, b):
    """Times of usual clicks of a in five in a row whose gaps b repeats to 2 ms within 2.5 s."""
    x, y, hit = usual(a), usual(b), set()
    gx, gy = np.diff(x), np.diff(y)
    for i in range(len(x) - 4):
        for j in range(np.searchsorted(y, x[i] - 2.5), min(np.searchsorted(y, x[i] + 2.5), len(y) - 4)):
            if abs(gx[i] - gy[j]) < .002 and (abs(gx[i:i + 4] - gy[j:j + 4]) < .002).all():
                hit.update(x[i:i + 5])
    return hit


def heard(tags):
    parts = [], []
    for a, b in (("sw19_241a", "sw19_241b"), ("sw18_140a", "sw18_140b")):
        clicks = np.array(sorted(on_both(tags[a], tags[b]) | on_both(tags[b], tags[a])))
        for x, y in ((a, b), (b, a)):
            s, _, at, when = scores(tags[x], tags[y])
            close = np.array([len(clicks) > 0 and np.min(abs(clicks - t)) <= 300 for t in when])
            for part, keep in zip(parts, (close, ~close)):
                place = {i: n for n, i in enumerate(np.flatnonzero(keep))}
                part.append((s[keep], np.array([place[i] for i in at if i in place])))
    rng, out = random.Random(11), []
    for part in parts:
        seen = np.concatenate([s[at] for s, at in part]).mean()
        luck = []
        for _ in range(4999):
            luck.append(np.concatenate([s[(at + rng.randrange(24, len(s) - 24)) % len(s)] for s, at in part]).mean())
        out.append((seen, np.array(luck)))
        print(f"{sum(len(at) for _, at in part)} buzzes {seen - np.mean(luck):+.2f} m, p {(1 + (np.array(luck) >= seen).sum()) / 5000:.4f}")
    d, luck = out[0][0] - out[1][0], out[0][1] - out[1][1]
    print(f"heard less the rest {d - luck.mean():+.2f} m, p {(1 + (luck >= d).sum()) / 5000:.4f}")


def main():
    folder = Path(sys.argv[1])
    d = pd.read_csv(folder / "clall.txt", sep=" ", skiprows=1, names=["n", "s", "tag", "z"])
    tags = {k: Tag(d[d.tag == k].sort_values("s"), v) for k, v in ADD.items()}
    new = rdata.read_rda(folder / "Supplementary_data.Rdata")
    good, new = np.asarray(new["fitBool_baseline"], bool), new["mtab"]
    for k in [k for k in ADD if k.startswith("sw19")]:
        i = (new["ind"].astype(str) == k).to_numpy()
        tags[k].minutes = new["datetime"].to_numpy(float)[i].tolist(), good[i].tolist()
    if "--other" in sys.argv:
        old = rdata.read_rda(folder / "Manuscript_mtab_etab.Rd")["mtab"]
        for k in ("sw05_199a", "sw05_199b", "sw05_199c"):
            r = old[old["Tag_ID"].astype(str) == k]
            tags[k].minutes = r["Start_UTC"].tolist(), (r["Session"].astype(str) == "Baseline").tolist()
    for t in tags.values():
        t.fit()
    if "--heard" in sys.argv:
        return heard(tags)
    sets = [scores(tags[a], tags[b]) for a in ADD for b in ADD if a != b and a[:8] == b[:8] and tags[a].buzz]
    sets = [x for x in sets if x and len(x[0]) > 96 and len(x[2])]
    rng = random.Random(7)

    def mean(steps):
        s = np.concatenate([x[(at + k) % len(x)] for (x, _, at, *_), k in zip(sets, steps)])
        e = np.concatenate([y[(at + k) % len(y)] for (_, y, at, *_), k in zip(sets, steps)])
        return s.mean(), np.nanmean(e)

    seen = np.array(mean([0] * len(sets)))
    luck = np.array([mean([rng.randrange(24, len(x) - 24) for x, *_ in sets]) for _ in range(4999)])
    gap = seen[0] - seen[1], luck[:, 0] - luck[:, 1]
    print(f"{sum(len(x) for x, *_ in sets)} moments, {sum(len(at) for _, _, at, *_ in sets)} buzzes")
    print(f"raw score {seen[0]:+.4f} m, by chance {luck[:, 0].mean():+.4f}, difference {seen[0] - luck[:, 0].mean():+.2f}, p {(1 + (luck[:, 0] >= seen[0]).sum()) / 5000:.4f}")
    print(f"minute before {seen[1] - luck[:, 1].mean():+.2f} m, p {(1 + (luck[:, 1] >= seen[1]).sum()) / 5000:.4f}; after beyond before p {(1 + (gap[1] >= gap[0]).sum()) / 5000:.4f}")


main()
