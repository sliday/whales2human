"""Checks on made-up tracks only.   python test.py SCRATCH_FOLDER"""
import os
import sys

import numpy as np

import job_a
import job_b
import made_up
import slow
import tracks as T

tmp = sys.argv[1]
np.seterr(all="ignore")


def close(a, b, tol=1e-9):
    return bool(np.allclose(a, b, rtol=tol, atol=1e-12, equal_nan=True))


ok = True


def say(name, good, note=""):
    global ok
    ok &= bool(good)
    print("PASS" if good else "FAIL", name, note, flush=True)


for seed, coarse in ((1, False), (2, True), (3, True)):
    f = os.path.join(tmp, f"small{seed}.txt")
    made_up.make(f, seed, (14, 16, 18), coarse, hours=0.35)
    encs, _ = T.read(f, check=False)
    ref = slow.load(f)
    moves = [-60, -31, -12, 12, 13, 40]
    a = job_a.run(encs, moves)
    b = slow.job_a(ref, moves, job_a.DELAYS)
    for ei in range(3):
        fills = [sum(tr["fill"].count(n) for tr in ref[ei]) for n in range(2, 7)]
        c = a["counts"][ei]
        irr = sum(not q for tr in ref[ei] for q in tr["reg"])
        say(f"seed {seed} enc {ei} intervals", list(c["filled"].values()) == fills and c["not_regular"] == irr, (irr, fills))
    say(f"seed {seed} job A counts", (a["sums"][:, :, 0, :2] == b[:, :, 0, :2]).all(), a["sums"][:, :, 0, 0].tolist())
    say(f"seed {seed} job A sums", close(a["sums"], b), "%.2g" % np.nanmax(np.abs(a["sums"] / b - 1)))
    for cell, i in ((4, 0), (8, 1), (23, 2), (24, 3), (5, 4)):
        x = job_b.one_set(encs, cell, i)
        y = slow.job_b(ref, cell, i, *job_b.CELLS[cell])
        say(f"seed {seed} job B cell {cell}", x[0] == y[0] and close(x[1:5], y[1:5], 1e-7), (x, y))
    # a push of zero must give the score of the recorded tracks
    mv, p0, n0, *_ = job_b.one_set(encs, 4, 7, (1.0, 0.0, False))
    rec = [T.score_encounter(en, M)[0] for en, M in zip(encs, mv)]
    say(f"seed {seed} zero push = recorded", close([p0, n0], [T.beat(np.concatenate(rec)),
        T.beat(np.concatenate([T.nearest_rows(q) for q in rec]))], 1e-7), (p0, n0))

# Even whales (0-2) differ in direction from the uneven ones (3-5), which share one direction.
# So only even whales are heard. A delay then only turns the phase, and the kept share must be 1.
f = os.path.join(tmp, "even.txt")
rng = np.random.default_rng(5)
with open(f, "w") as fh:
    for day in ("20170716", "20170918", "20171028"):
        for j in range(6):
            step = 50000 + 7001 * j
            n = int(1500e5 // step)
            xs = [step] * n if j < 3 else (step * np.exp(0.02 * rng.normal(size=n))).astype(int).tolist()
            print(day, j, 1000 + 137 * j, *xs, "|", 0, *[20000 * min(j, 3)] * 151, file=fh)
encs, _ = T.read(f, check=False)
got = job_a.run(encs, [-30])["sums"].sum(0)
rel = got[:, 1] / got[:, 1, :1]
say("even pace keeps everything", got[0, 0, 0] > 100 and close(rel, 1, 1e-9), (int(got[0, 0, 0]), rel.min(), rel.max()))

# The same whales, but A's pace swings: something must be lost, and more for a longer delay.
with open(f, "w") as fh:
    for day in ("20170716", "20170918", "20171028"):
        for j in range(6):
            step = 50000 + 7001 * j
            n = int(1500e5 // step)
            xs = step * (1 + 0.2 * np.sin(np.arange(n) / 9)) if j < 3 else step * np.exp(0.02 * rng.normal(size=n))
            print(day, j, 1000 + 137 * j, *xs.astype(int).tolist(), "|", 0, *[20000 * min(j, 3)] * 151, file=fh)
encs, _ = T.read(f, check=False)
got = job_a.run(encs, [-30])["sums"].sum(0)
rel = got[:, 1] / got[:, 1, :1]
say("uneven pace loses", (rel[:, 7] < 0.95).all(), np.round(rel[1], 4).tolist())

# The edge counter: put one rebuilt click exactly on the 15 ms cut line.
en = encs[0]
s, sx = en.t.copy(), en.x.copy()
n0 = job_b.on_edge(en.off, s, sx, en.first, en.last, en.t, -30)
k = en.off[3] + 40
s[k] = en.t[np.searchsorted(en.t[:en.off[1]], s[k] + 300)] - 300 + 0.015 + 1e-9
say("edge counter", job_b.on_edge(en.off, s, sx, en.first, en.last, en.t, -30) > n0, n0)

print("ALL PASS" if ok else "SOMETHING FAILED")
