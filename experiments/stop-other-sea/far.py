"""Negative control, chosen after the score: whales tagged in the same sea that were kilometres apart.   far.py FOLDER_WITH_S-GOC

Day, light and tide are shared by them, company is not. Pairs, distances and dives as in T-1603 (experiments/far-depth)."""
import sys
from itertools import permutations
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "far-depth"))
import far_depth as f
import stop_other_sea as s

D, P, rng = f.load(sys.argv[1]), f.places(sys.argv[1]), np.random.default_rng(33)
dives = {w: f.dives(*D[w]) for w in f.APRIL + [f.MARCH]}
dives = {w: (v[v[:, 0] >= f.START][:, :2] - f.START) / 60 for w, v in dives.items()}


class Far(s.Group):
    def __init__(self, low, high, **how):
        super().__init__(dives, first=0, last=1e6, **how)
        self.ok = {}
        for a, b in permutations(self.start, 2):
            k = np.array([f.km(P, a, b, f.START + 60 * t) for t in self.start[a]])
            self.ok[a, b] = (k >= low) & (k < high)

    def cases(self, length):
        whole, out = self.start, []
        for (a, b), ok in self.ok.items():               # a hunt counts if the companion was that far away when it began
            i = np.flatnonzero(ok)
            gap = whole[a][i][:, None] - whole[b][None]
            u, j = np.nonzero((abs(gap) >= self.near) & (abs(gap) < self.far) & (gap * self.order >= 0))
            i = i[u]
            age, x = whole[b][j] + length[b][j] - self.back - whole[a][i], length[a][i]
            for k in np.flatnonzero((age >= s.YOUNG) & (x > age)):
                other = np.delete(length[a], i[k])
                other = other[other > age[k]]
                if len(other):
                    out.append((x[k] - other.mean(), a, b))
        return out


for name, low, high in (("3 to 20 km apart", 3, 20), ("over 20 km apart", 20, 1e9), ("over 3 km apart", 3, 1e9)):
    print(name)
    for label, how in (("3 to 15 min apart", {}), ("any start", dict(near=0, far=600)), ("listener began 3 to 15 min later", dict(order=1))):
        g = Far(low, high, **how)
        s.tell(label, g, rng)
c = Far(3, 1e9).cases(Far(3, 1e9).length)
print("pairs", {f"{a}<{b}": sum(x[1:] == (a, b) for x in c) for a, b in sorted({x[1:] for x in c})})


def near_deal(g, hours):
    shift, out = rng.uniform(0, 1), {}
    for w, v in g.length.items():
        block, out[w] = np.floor(g.start[w] / 60 / hours + shift).astype(int), v.copy()
        for b in np.unique(block):
            k = np.flatnonzero(block == b)
            out[w][k] = v[rng.permutation(k)]
    return out


print("hunts change places only within the same stretch, so slow changes of hunt length stay")
close = s.load(Path(__file__).resolve().parent.parent / "company-below" / "dives.csv")
for name, make in (("near, 3 to 15 min apart", lambda: s.Group(close)), ("near, any start", lambda: s.Group(close, near=0, far=600)),
                   ("3 to 20 km, 3 to 15 min apart", lambda: Far(3, 20)), ("3 to 20 km, any start", lambda: Far(3, 20, near=0, far=600))):
    g = make()
    for h in (12, 6, 4):
        real, null = g.score(g.length), np.array([g.score(near_deal(g, h)) for _ in range(1999)])
        print(f"  {name:32s} {h:2d} h  effect {real - np.nanmean(null):+.2f} (of {real:+.2f})  p {(1 + (null <= real + 1e-9).sum()) / 2000:.4f}", flush=True)
g = Far(3, 20, near=0, far=600)
for w in g.start:
    c = [x[0] for x in g.cases(g.length) if x[1] == w]
    if c:
        print(f"  listener {w} at 3 to 20 km: {len(c)} cases, {np.mean(c):+.1f} min; hunts {len(g.length[w])}, median {np.median(g.length[w]):.1f}")
# is near more than far? cases weigh the same, chance from dealing each set
a, b = s.Group(close), Far(3, 20)
diff = a.score(a.length) - b.score(b.length)
null = np.array([a.score(a.dealt(rng)) - b.score(b.dealt(rng)) for _ in range(1999)])
print(f"near less 3 to 20 km, 3 to 15 min apart: {diff:+.2f} min, chance spread {null.std():.2f}, one-sided p {(1 + (null <= diff).sum()) / 2000:.3f}")

print("the same whales when under 3 or 5 km apart: a second group, but few cases")
for high in (3, 5):
    g = Far(0, high, near=0, far=600)
    real, null = g.score(g.length), np.array([g.score(near_deal(g, 6)) for _ in range(1999)])
    print(f"  under {high} km, any start, {len(g.cases(g.length))} cases: effect {real - np.nanmean(null):+.2f}, chance spread {np.nanstd(null):.2f}, p {(1 + (null <= real + 1e-9).sum()) / 2000:.4f}")
