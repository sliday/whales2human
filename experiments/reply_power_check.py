"""Separate recount for reply_power.py. Shares no code with it or with the programs of the series.

python3 -I experiments/reply_power_check.py DIALOGUES regular|rare|tempo [WORLDS]
Rebuilds one test from its plan and the corrections on its page, then draws replies with a link of .3 to the cue.
A world passes if no one of 419 shuffles and no one of 419 rotations does as well (1/420 = .05/21).
"""
import csv
import hashlib
import io
import sys

import numpy as np

WANT = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
raw = open(sys.argv[1], "rb").read()
got = hashlib.sha256(raw).hexdigest()
if got != WANT:
    sys.exit(f"refused: input SHA-256 is {got}, expected {WANT}")
which, worlds = sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 30
TAGS = "sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split()
files = {}
for line, r in enumerate(csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))):
    if r["REC"][:6] in TAGS:
        g = np.array([float(r[f"ICI{i}"]) for i in range(1, int(r["nClicks"]))])
        files.setdefault(r["REC"], []).append((float(r["TsTo"]), line, r["Whale"], g))
used = {t: {} for t in TAGS}
for f, v in files.items():
    v.sort(key=lambda c: c[:2])
    for c in v:
        n = len(c[3]) + 1
        used[f[:6]][n] = used[f[:6]].get(n, 0) + 1
fine = lambda g, least: len(g) + 1 >= least and g.min() > 0 and g.max() <= 1
size = lambda g: int(np.digitize(len(g) + 1, [4, 5, 6, 10]))
pace = lambda g: np.log(g.mean())
base, cue, reply, day, box, line_of, nxt = [], [], [], [], [], [], []
for f in sorted(files):
    v = files[f]
    for t, _, who, g in v:
        end = t + g.sum()
        if not fine(g, 4 if which == "regular" else 3):
            continue
        rest = [(s, s + h.sum(), w, h) for s, _, w, h in v if w != who]
        # the invitation tests drop a cue if another role starts in it or calls at its end, the tempo test for any overlap
        if any((s <= end and e > t) if which == "tempo" else (t <= s <= end or s < end < e) for s, e, _, _ in rest):
            continue
        after = [x for x in rest if x[0] > end]
        at = t if which == "tempo" else end
        past = [s for s, *_ in rest if s < t]
        hist = [np.log1p(min(60., at - max(past)) if past else 60.), sum(s >= at - 30 for s in past), sum(w == who and at - 30 <= s < t for s, _, w, _ in v)]
        if which == "tempo":
            if not after or after[0][0] > end + 10:
                continue
            mine = [h for s, _, w, h in v if w == after[0][2] and t - 60 <= s < t]
            if not mine or not fine(mine[-1], 3) or not fine(after[0][3], 3):
                continue
            base.append([pace(mine[-1]), *hist, np.log(after[0][0] - end)])
            cue.append(pace(g)); reply.append(pace(after[0][3])); box.append((f[:6], size(g)))
        else:
            if end + 2 > v[-1][0]:
                continue
            base.append(hist + [np.log(g.sum())] + ([size(g) == k for k in range(5)] if which == "regular" else []))
            reply.append(bool(after) and after[0][0] <= end + 2)
            cue.append(-g.std() / g.mean() if which == "regular" else len(g) + 1)
            box.append((f[:6], size(g) if which == "regular" else 0))
        day.append(f[:6]); line_of.append((f, who)); nxt.append((f, after[0][0]) if after else (f, -len(day)))
base, reply, day, cue = np.array(base, float), np.array(reply, float), np.array(day), np.array(cue, float)
sets = lambda key: [np.flatnonzero([k == u for k in key]) for u in sorted(set(key))]
boxes, lines, shared = sets(box), sets(line_of), np.unique([str(x) for x in nxt], return_inverse=True)[1]
yes = which != "tempo"


def rare(held):                                   # share of the click count on the other dates, without the held-out one
    out = np.empty(len(day))
    for d in TAGS:
        c = [used[t] for t in TAGS if t not in (d, held)]
        total = sum(sum(x.values()) for x in c)
        m = day == d
        out[m] = [-np.log((sum(x.get(int(n), 0) for x in c) + 1) / (total + 1)) for n in cue[m]]
    return out


value = {d: rare(d) if which == "rare" else cue for d in TAGS}
plain = rare(None) if which == "rare" else cue
curve = (lambda x: 1 / (1 + np.exp(-x))) if yes else (lambda x: x)


def ridge(A, y, w=None):
    """Weighted least squares on the working reply, repeated until it settles."""
    w = np.zeros(A.shape[1]) if w is None else w
    lam = np.eye(A.shape[1]); lam[0, 0] = 0
    for _ in range(40 if yes else 1):
        eta = A @ w
        p = curve(eta)
        h = np.maximum(p * (1 - p), 1e-10) if yes else np.ones(len(y))
        new = np.linalg.solve(A.T @ (A * h[:, None]) + lam, A.T @ (h * eta + y - p))
        done = np.abs(new - w).max() < 1e-6
        w = new
        if done:
            break
    return w


def scaled(X, m):
    s = X[m].std(0)
    return np.column_stack([np.ones(len(X)), (X - X[m].mean(0)) / np.where(s > 0, s, 1)])


frames = [(d, day != d, day == d, scaled(base, day != d)) for d in TAGS]


def before(y):
    out = []
    for d, tr, te, A in frames:
        w = ridge(A[tr], y[tr])
        out.append((w, ((curve(A[te] @ w) - y[te]) ** 2).mean()))
    return out


def gain(y, order, start):
    out = []
    for (d, tr, te, A), (w, loss) in zip(frames, start):
        B = np.column_stack([A, scaled(value[d][order][:, None], tr)[:, 1]])
        v = ridge(B[tr], y[tr], np.append(w, 0.))
        out.append(loss - ((curve(B[te] @ v) - y[te]) ** 2).mean())
    return np.array(out)


def mixed(rng, turn):
    order = np.arange(len(day))
    for g in (lines if turn else boxes):
        order[g] = np.roll(g, rng.integers(len(g))) if turn else rng.permutation(g)
    return order


here = np.arange(len(day))
full = scaled(base, here >= 0)
z = (plain - plain.mean()) / plain.std()
bed = full @ ridge(full, reply)
left = np.sort(reply - bed)


def linked(y):
    r = lambda a: a - full @ np.linalg.lstsq(full, a, rcond=None)[0]
    return np.corrcoef(r(z), r(y))[0, 1]


def drawn(w, tied, rng):
    u = rng.random(len(day))
    u = u[shared] if tied else u
    if not yes:
        return bed + w * left.std() * z + left[(u * len(u)).astype(int)]
    shifts = np.linspace(-15, 15, 3001)
    if w not in level:
        level[w] = min(shifts, key=lambda c: abs(curve(bed + w * z + c).mean() - reply.mean()))
    return (u < curve(bed + w * z + level[w])) * 1.


level = {}
real = gain(reply, here, before(reply))
print(f"{which}: {len(day)} cases, gain {real.mean():+.5f}, better on {(real > 0).sum()} of 7 dates; input SHA-256 verified: {got}", flush=True)
for tied in (1, 0):
    grid = np.arange(0, 4, .05)
    seen = [np.median([linked(drawn(w, tied, np.random.default_rng(500 + k))) for k in range(11)]) for w in grid[:60]]
    w = grid[int(np.argmin(np.abs(np.array(seen) - .3)))]
    good = low = 0
    for k in range(worlds):
        rng = np.random.default_rng([77, k, tied])
        y = drawn(w, tied, rng)
        s = before(y)
        g = gain(y, here, s)
        low += g.mean() <= real.mean()
        if g.mean() > 0 and (g > 0).sum() >= 5 and ridge(np.column_stack([full, z]), y)[-1] > 0:
            good += all(gain(y, mixed(rng, turn), s).mean() < g.mean() for turn in (0, 1) for _ in range(419))
    print(f"  next start {'shared' if tied else 'ignored'}: effect {w:.2f}, SUPPORT {good} of {worlds}, gain no better than the real one {low}", flush=True)
