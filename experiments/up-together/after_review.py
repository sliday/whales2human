"""Checks made after a review of T-2405, all chosen after the score. Shares no code with check.py, the reviewer's program.
    python3 -I after_review.py > after-review.txt        needs numpy

1. How often do unlinked whales pass the planned rule, by the kind of made-up world?
2. How much does chance rise when impossible dives are left out: in the real records, and in made-up whales that do meet?
3. Dives begun more than 5 minutes apart: was the later whale between deep dives, so perhaps with its companion, when the first one left?"""
import sys
from itertools import combinations, permutations
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import up_together as u  # noqa: E402

text = Path(__file__).with_name("after_chance.py").read_text()          # its whales that meet, without running that program
space = dict(np=np)
exec(text[text.index("def meet_on("):text.index("d, lo, hi =")], space)
meet_on = space["meet_on"]
rng = np.random.default_rng(2405)
d, lo, hi = u.load(u.MARCH)
ORDER = {n: np.array(list(permutations(range(n)))) for n in range(1, u.BLOCK + 1)}


def strict(d):
    """A function that draws a dealing in which no dive ends later than a minute before the whale's own next start (or later than it really
    did). For each of the six places where the runs can begin, every allowed order of every run is listed once."""
    listed = {}
    for w, v in d.items():
        t, n = v[:, 1] - v[:, 0], len(v)
        room = np.maximum(np.r_[np.diff(v[:, 0]) - 1, np.inf], t) + 1e-9
        listed[w] = []
        for shift in range(u.BLOCK):
            run = (np.arange(n) + shift) // u.BLOCK
            rows = [np.flatnonzero(run == k) for k in np.unique(run)]
            listed[w].append([(lambda x: x[(x <= room[r]).all(1)])(t[r][ORDER[len(r)]]) for r in rows])

    def draw():
        return {w: np.c_[v[:, 0], v[:, 0] + np.concatenate([x[rng.integers(len(x))] for x in listed[w][rng.integers(u.BLOCK)]])] for w, v in d.items()}
    return draw


def apart(w):
    return u.joint(w, lo, hi)[1]


def both(w, deals):
    s = strict(w)
    return np.array([apart(u.deal(w, rng)) for _ in range(deals)]), np.array([apart(s()) for _ in range(deals)])


a, b = both(d, 4999)
rise = b.mean() - a.mean()
print(f"real records: {apart(d)} begun apart, planned chance {a.mean():.1f} p {u.tail(apart(d), a):.4f}, stricter chance {b.mean():.1f} p {u.tail(apart(d), b):.4f}, rise {rise:.1f}\n")

print("made-up worlds, 200 each                                begun apart  planned  passes  stricter  passes   rise (sd)   rise as large as the real one")
draw = strict(d)
for name, world in (("no link, real starts, no dive past the next start", draw),
                    ("no link, whole records slid", lambda: u.slid(d, rng)),
                    ("no link below, wait at the surface, 0.9", lambda: u.leave(d, rng, .9)),
                    ("meet in 16%, later dives move along", lambda: meet_on(u.slid(d, rng), rng, .16)),
                    ("meet in 30%, later dives move along", lambda: meet_on(u.slid(d, rng), rng, .30))):
    g = []
    for _ in range(200):
        w = world()
        x, (p, s) = apart(w), both(w, 200)
        g.append((x, p.mean(), u.tail(x, p) <= u.LEVEL, s.mean(), u.tail(x, s) <= u.LEVEL))
    g = np.array(g); up = g[:, 3] - g[:, 1]
    print(f"{name:52s} {g[:, 0].mean():10.1f} {g[:, 1].mean():8.1f} {g[:, 2].mean():7.1%} {g[:, 3].mean():9.1f} {g[:, 4].mean():7.1%} {up.mean():6.1f} ({up.std():.1f})   {(up >= rise).mean():.0%}", flush=True)

print("\ndives begun more than 5 min apart: where was the later whale when the first one left?")
was = {w: np.r_[-np.inf, v[:-1, 1]] for w, v in d.items()}           # when each dive's whale really came up before it


def where(x):
    n = [0, 0]
    for p, q in combinations(sorted(x), 2):
        for i in np.flatnonzero((x[p][:, 1] >= lo) & (x[p][:, 1] < hi)):
            j = abs(x[q][:, 1] - x[p][i, 1]).argmin()
            s, t = x[p][i, 0], x[q][j, 0]
            if abs(x[q][j, 1] - x[p][i, 1]) <= u.NEAR and abs(s - t) > u.APART:
                n[int((was[q][j] if t > s else was[p][i]) > min(s, t))] += 1
    return n


r = where(d)
for name, f in (("planned", lambda: u.deal(d, rng)), ("stricter", draw)):
    n = np.array([where(f()) for _ in range(2999)])
    print(f"  {name:9s} chance: between deep dives {r[0]} against {n[:, 0].mean():.1f}, p {u.tail(r[0], n[:, 0]):.3f}; still below {r[1]} against {n[:, 1].mean():.1f}, p {u.tail(r[1], n[:, 1]):.3f}")

print("\nall comparisons: comings up of one whale set beside the nearest one of another")
n = near = 0
for p, q in combinations(sorted(d), 2):
    x = d[p][(d[p][:, 1] >= lo) & (d[p][:, 1] < hi)]
    k = (x[:, 1] >= d[q][0, 1] - 60) & (x[:, 1] <= d[q][-1, 1] + 60)
    n += len(x); near += k.sum()
print(f"  {n}, of which {near} while both records run, {sum(u.joint(d, lo, hi))} joint")
