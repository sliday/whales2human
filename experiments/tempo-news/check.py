"""Second program for tempo-news, written from plan.md. Standard library only, no code shared with score.py.

python3 -I experiments/tempo-news/check.py S19A.csv
"""
import csv, hashlib, sys
from collections import Counter, defaultdict
from itertools import combinations
from math import log
from random import Random

raw = open(sys.argv[1], "rb").read()
if hashlib.sha256(raw).hexdigest() != "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856":
    raise SystemExit("not the pinned S19A table")


def middle(v):
    v = sorted(v)
    return (v[(len(v) - 1) // 2] + v[len(v) // 2]) / 2


def same(p, q, tol):
    return len(p) == len(q) and max(abs(i - j) for i, j in zip(p, q)) <= tol


class Coda:
    def __init__(self, r):
        self.count = int(float(r["nClicks"] or 0))
        self.voice, self.tag, self.rec = r["Whale"].strip(), r["Tag"], r["REC"]
        self.day = "".join(c for c in self.tag if c.isdigit())
        self.start = float(r["TsTo"])
        self.wearer = r["Focal"].startswith("1")
        self.gaps = [float(r["ICI%d" % i] or 0) for i in range(1, self.count)] if 3 <= self.count <= 41 else []
        self.good = bool(self.voice and self.gaps and all(v > 0 for v in self.gaps))
        if self.good:
            self.stop = self.start + sum(self.gaps)
            self.form = str(self.count) + "".join("L" if v > 1.5 * middle(self.gaps) else "s" for v in self.gaps)
            self.tempo = log(sum(self.gaps) / len(self.gaps))


codas = [c for c in map(Coda, csv.DictReader(raw.decode("utf-8-sig").splitlines())) if c.good]
disputed = set()
for p, q in combinations([c for c in codas if c.wearer], 2):
    if p.day == q.day and p.tag != q.tag and same(p.gaps, q.gaps, .002):
        disputed |= {p, q}
codas = [c for c in codas if c not in disputed]
size, total = Counter(c.form for c in codas), defaultdict(float)
for c in codas:
    total[c.form] += c.tempo
codas = [c for c in codas if size[c.form] >= 10]
for c in codas:
    c.dev = c.tempo - total[c.form] / size[c.form]

files = defaultdict(list)
for c in codas:
    files[c.tag, c.rec].append(c)


def before(c):
    best = None
    for q in files[c.tag, c.rec]:
        if q.voice == c.voice and q.stop < c.start <= q.start + 60 and (best is None or q.start > best.start):
            best = q
    return best


cases, taken = [], defaultdict(list)
for key in sorted(files):
    for b in sorted(files[key], key=lambda c: c.start):
        a = None
        for q in files[key]:
            if q.voice != b.voice and q.start <= b.start and (a is None or q.start >= a.start):
                a = q
        if a is None or before(b) is None or before(a) is None or same(a.gaps, b.gaps, .005):
            continue
        wait = b.start - a.stop
        arm = "deaf" if b.start < a.start + a.gaps[0] else "partly" if wait < .5 else "heard" if wait <= 5 else None
        if arm is None:
            continue
        if any(t != a.tag and same(p.gaps, a.gaps, .002) and same(q.gaps, b.gaps, .002) for t, p, q in taken[a.day]):
            continue
        taken[a.day].append((a.tag, a, b))
        cases.append((arm, a.day, a.dev, before(b).dev, before(a).dev, b.dev))


def left(v, *on):
    """Residual of v after removing the mean and the given columns one by one (Gram-Schmidt)."""
    basis = []
    for col in ([1.0] * len(v), *on):
        for e in basis:
            s = sum(i * j for i, j in zip(col, e))
            col = [i - s * j for i, j in zip(col, e)]
        norm = sum(i * i for i in col) ** .5
        if norm > 1e-9:
            basis.append([i / norm for i in col])
    for e in basis:
        s = sum(i * j for i, j in zip(v, e))
        v = [i - s * j for i, j in zip(v, e)]
    return v


def share(rows):
    cue, own, old, y = (list(v) for v in zip(*[r[2:] for r in rows]))
    news = left(cue, own, old)
    return sum(i * j for i, j in zip(news, y)) / sum(i * i for i in news)


arms = {s: [r for r in cases if r[0] == s] for s in ("heard", "deaf", "partly")}
k = {s: share(v) for s, v in arms.items()}
print("codas", len(codas), "disputed", len(disputed), {s: len(v) for s, v in arms.items()})
print("share of the news", {s: round(v, 4) for s, v in k.items()}, "D", round(k["heard"] - k["deaf"], 4))
days, dice, runs = sorted({r[1] for r in cases}), Random(7), []
per = {(s, d): [r for r in arms[s] if r[1] == d] for s in arms for d in days}
for _ in range(1000):
    pick = [dice.choice(days) for _ in days]
    kh, kd = (share([r for d in pick for r in per[s, d]]) for s in ("heard", "deaf"))
    runs.append((kh, kd, kh - kd))
for i, label in enumerate(("heard", "deaf", "D")):
    v = sorted(r[i] for r in runs)
    print(label, "95% over dates", round(v[25], 3), round(v[974], 3))
