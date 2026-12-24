"""Length and pieces of the whole call through the strict test, and all tests with neighbouring runs kept different.

    python3 -I shape.py DATA_DIR young.csv young.npz [deals]      shape.txt

Asked for by @DenisSergeevitch in review, after the score. He found that four numbers of FileInfo.csv, which the study had not used,
tell the partners apart in calls less than two minutes apart. Folds, weights and penalty are those of bat_names.py, unchanged."""
import csv
import os
import sys
from functools import lru_cache

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bat_names as bn  # noqa: E402

DATA, SEL, NPZ = sys.argv[1:4]
B = int(sys.argv[4]) if len(sys.argv) > 4 else 999
d = bn.load(SEL, NPZ)
lab = d["partner"]
info = {}
want = set(map(int, d["file_id"]))
for r in csv.reader(open(DATA + "/FileInfo.csv")):
    if r[0].isdigit() and int(r[0]) in want:
        info[int(r[0])] = [int(x) for x in r[6:] if x.strip()]
NAMES = ["voice in all", "number of pieces", "first piece", "time before it"]
Q = []
for i in d["file_id"]:
    v = np.array(info[int(i)][:len(info[int(i)]) // 2 * 2]).reshape(-1, 2)
    Q.append([(v[:, 1] - v[:, 0]).sum() / 250000, len(v), (v[0, 1] - v[0, 0]) / 250000, v[0, 0] / 250000])
Q = np.array(Q, float)


@lru_cache(None)
def ways(left, last):
    """orders of the remaining runs in which no partner follows itself"""
    if not sum(left):
        return 1
    return sum(ways(left[:x] + (left[x] - 1,) + left[x + 1:], x) for x in range(len(left)) if left[x] and x != last)


base = bn.Strict(d, bn.whiten(d["X"], d["b"]))
RL = lab[base.first]


def apart(rng):
    """partners of the runs dealt again in every block, neighbouring runs to different partners, as in the real table"""
    new = RL.copy()
    for v in BLOCKS:
        u, c = np.unique(RL[v], return_counts=True)
        left, last = tuple(map(int, c)), -1
        for g in v:
            w = np.array([ways(left[:x] + (left[x] - 1,) + left[x + 1:], x) if left[x] and x != last else 0 for x in range(len(u))], float)
            last = int(rng.choice(len(u), p=w / w.sum()))
            left = left[:last] + (left[last] - 1,) + left[last + 1:]
            new[g] = u[last]
    return new[base.r]


BLOCKS = [np.flatnonzero(base.rb == k) for k in range(len(base.nr))]
BLOCKS = [v[np.argsort([d["run"][base.first[g]] for g in v])] for v in BLOCKS]
rng = np.random.default_rng(2675)
FREE = [base.shuffle(lab, rng) for _ in range(B)]
APART = [apart(rng) for _ in range(B)]


def test(name, T, use=None, S=None, known=None, by=False):
    i, j = T.i, T.j
    if use is not None:
        T.i, T.j = i[use], j[use]
    o = T.scores(lab, S, known)[0]
    out = []
    for deals in (FREE, APART):
        N = np.array([T.scores(x, S, known)[0] for x in deals])
        t, m, s, p = bn.pval(o, N)
        top = np.argmax(np.nan_to_num(o - N.mean(0), nan=-1))
        out.append(f"chance {m:.3f}, p {p:.3f}, without {T.callers[top]} p {bn.pval(o, N, np.arange(len(o)) != top)[3]:.3f}")
    T.i, T.j = i, j
    print(f"{name:52s} {t:.3f} | free: {out[0]} | neighbours different: {out[1]}", flush=True)
    if by:
        print("     by caller", " ".join(f"{q}:{x:.3f}" for q, x in zip(T.callers, o)))


sec = np.abs(d["time"][base.i] - d["time"][base.j])
near, far, minute = sec < 120, sec >= 120, sec < 60
print(d["n"], "calls,", near.sum(), "pairs under two minutes, before same partners are dropped;", B, "deals")
print("1. The four numbers of the whole call")
F = bn.Strict(d, bn.whiten(Q, d["b"]))
test("all four, all pairs", F, by=True)
test("all four, under 2 minutes", F, near, by=True)
test("all four, 2 minutes or more", F, far)
test("all four, under 1 minute", F, minute)
for k, n in enumerate(NAMES):
    test(n + " alone, under 2 minutes", bn.Strict(d, bn.whiten(Q[:, [k]], d["b"])), near)
print("2. Is it the place in the run or in the block?")
second = np.array([(d["r"][:k] == d["r"][k]).any() for k in range(d["n"])], float)
start = np.array([d["time"][d["b"] == b].min() for b in range(d["b"].max() + 1)])[d["b"]]
P = bn.centre(np.c_[second, d["time"] - start, (d["time"] - start) ** 2, d["run"]], d["b"])
C = bn.centre(Q, d["b"])
R = C - P @ np.linalg.lstsq(P, C, rcond=None)[0]
test("all four, place taken out, under 2 minutes", bn.Strict(d, bn.whiten(R, d["b"])), near)
print("3. The 80 sound measures of the first 200 ms, with and without the four numbers")
test("80 measures, all pairs (test 1)", base)
test("80 measures, under 2 minutes", base, near)
test("80 and 4 together, under 2 minutes", bn.Strict(d, np.c_[bn.whiten(d["X"], d["b"]), bn.whiten(Q, d["b"])]), near)
print("4. Tests 2 to 4 of the plan")
Z = bn.whiten(d["X"], d["b"])
sl = d["context"] == 12
test("2 learned from other callers", bn.Strict(d, Z, "others"))
test("3 learned in the sleeping cluster, tested elsewhere", bn.Strict(d, Z, "own", sl, ~sl))
X0 = np.where(np.isfinite(d["X"]), d["X"], np.nanmean(d["X"], 0))
V = bn.listener_voice(d, (X0 - X0.mean(0)) / X0.std(0))
test("4 nearer to the partner's own voice", base, None, V, np.isin(base.cls, base.callers))
