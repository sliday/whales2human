"""T01 #2607. Does timing inside a completed buzz minute help on another tag?"""
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

import numpy as np

from .pace_transfer import S, SHA, ridge, shared
from .repeated_buzz import load

PAIRS = (("241a", "241b"), ("255b", "255c"), ("259a", "259b"))
OFFSETS = dict(zip(sum(PAIRS, ()), (-66, -1, -1, -46, -1, -1)))


def inputs(folder, path):
    tags = load(folder, True)
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != SHA:
            raise ValueError("Wrong clall.txt")
    names = {f'"sw19_{a}"'.encode(): a for a in OFFSETS}
    data = defaultdict(list)
    with path.open("rb") as f:
        next(f)
        for line in f:
            _, time, tag, _ = line.split()
            if tag in names:
                data[names[tag]].append(round(Decimal(time.decode()) * S))
    for a, offset in OFFSETS.items():
        tag = tags[a]
        tag.time = np.rint(tag.time * 10).astype(np.int64) * (S // 10)
        data[a] = np.unique(data[a]) + tag.time[0] + offset * S
    return tags, data


def window(x, t):
    return x[x.searchsorted(t - 60*S):x.searchsorted(t)]


def activity(x, t):
    """C6, truncated before t. Count and time starts inside the last minute."""
    v = x[x.searchsorted(t - 120*S):x.searchsorted(t)]
    short = np.diff(v) < S // 5
    counts = [len(window(v, t)), int(short[v[:-1] >= t - 60*S].sum()), 0]
    d = np.diff(np.r_[0, short.astype(np.int8), 0])
    i, j = np.flatnonzero(d == 1), np.flatnonzero(d == -1)
    i, j = i[j-i >= 3], j[j-i >= 3]
    if len(i):
        split = v[i[1:]] - v[j[:-1]] >= S // 2
        i, j = i[np.r_[True, split]], j[np.r_[split, True]]
        n = np.r_[0, short.cumsum()]
        starts = v[i[(n[j]-n[i] >= 10) & (v[i] >= t - 60*S)]]
        if len(starts):
            counts[-1] = len(starts)
            return counts, int(starts[0] >= t - 30*S)
    return counts, 0


def boundaries(A, B, buffer):
    for i, t in enumerate(B.time):
        k = A.time.searchsorted(t - buffer*S, side="right") - 1
        if (B.covered(i) and A.covered(k) and t-A.time[k] < (60+buffer)*S
                and min(A.depth[k], B.depth[i]) >= 100):
            yield i, k


def audit(tags, data):
    for pair in PAIRS:
        table = np.zeros((2, 2, 2), int)
        for a, b in (pair, pair[::-1]):
            A, B = tags[a], tags[b]
            for i, _ in boundaries(B, A, 0):
                u = A.time[i]
                x, y = (int(activity(data[s], u)[0][-1] > 0) for s in (a, b))
                table[x, y, int(A.buzz[i-1])] += 1
        print(pair[0][:3], "own x other x flag", table.tolist())


def decisions(tags, data, shift=0, strict=False):
    for pair in PAIRS:
        for a, b in (pair, pair[::-1]):
            A, B = tags[a], tags[b]
            x, y = data[a] + shift*S, data[b]
            c = Counter()
            for i, k in boundaries(A, B, 10):
                c["deep"] += 1
                if B.buzz[i-1] or not A.buzz[k-1]:
                    c["flag"] += 1
                    continue
                t, u = B.time[i], A.time[k]
                ax, late = activity(x, u)
                bx, own_late = activity(y, t)
                if not ax[-1] or bx[0] < 5:
                    c["list"] += 1
                    continue
                n, m = shared(window(x, u), window(y, u))
                if n >= (3 if strict else 4) and n*(10 if strict else 5) >= m:
                    c["copy"] += 1
                    continue
                if not np.isfinite(B.buzz[i]):
                    c["missing"] += 1
                    continue
                own = B.history(i) + bx + [own_late, y.searchsorted(t)-y.searchsorted(t-10*S)]
                ctx = A.history(k) + ax + [abs(B.depth[i]-A.depth[k]), (t-u)/S]
                c["scored"] += 1
                yield a, i, own, ctx, late, int(B.buzz[i])
            c["period_or_depth"] = len(B.time) - c["deep"]
            print(a, dict(c))


def score(rows, explain=False):
    # One direction per caller. Rotate only within that ordered stream.
    a, _, own, ctx, late, y = map(np.array, zip(*rows))
    rotated = late.copy()
    for name in OFFSETS:
        mask = a == name
        rotated[mask] = np.roll(late[mask], 1)
        print(name, "starts/decisions early, late", [
            (int(y[s].sum()), int(s.sum())) for s in (mask & (late == 0), mask & (late == 1))])
    losses = []
    null = []
    for pair in PAIRS:
        test = np.isin(a, pair)
        if not test.any():
            print(pair, "no support")
            return
        b = ridge(own, y, ~test).clip(.01, .99)
        base = ridge(np.c_[own, ctx], y, ~test).clip(.01, .99)
        pred = np.stack([b, base, base + .04*(2*late[test]-1),
                         base + .04*(2*rotated[test]-1)]).clip(.01, .99)
        losses.append(np.mean((pred-y[test])**2, axis=1))
        print(pair[0][:3], test.sum(), "B, context, half, rotated", losses[-1])
        if explain:
            # Each position sees every label once over all circular shifts.
            rate = {k: late[a == k].mean() for k in pair if np.any(a == k)}
            q = np.array([rate[k] for k in a[test]])
            early = (np.clip(base-.04, .01, .99)-y[test])**2
            last = (np.clip(base+.04, .01, .99)-y[test])**2
            null.append(np.mean((1-q)*early + q*last))
            print("all rotations", round(null[-1], 8), "context and observed by half",
                  np.array([[base[m].mean(), y[test][m].mean()]
                            for m in (late[test] == 0, late[test] == 1)]))
    print("mean", np.mean(losses, axis=0))
    if explain:
        print("all rotations mean", round(np.mean(null), 8))
    print("context gain omitting 241, 255, 259", [
        round(float(np.mean([v[1]-v[2] for v in losses if v is not omitted])), 8)
        for omitted in losses])


def check():
    x = 30*S + np.arange(11)*(S//10)
    assert activity(x, 60*S) == ([11, 10, 1], 1)
    assert activity(x, x[-1]) == ([10, 9, 0], 0)
    assert activity(x, 60*S+1) == ([11, 10, 1], 0)
    two = np.r_[x[:6], x[5:]+S//2]
    assert activity(two, 60*S)[0][-1] == 0
    two[6:] -= 1
    assert activity(two, 60*S)[0][-1] == 1


if __name__ == "__main__":
    check()
    tags, data = inputs(*map(Path, sys.argv[1:]))
    audit(tags, data)
    for shift, strict in [(0, False), (-2, False), (2, False), (0, True)]:
        print("shift", shift, "strict", strict)
        score(list(decisions(tags, data, shift, strict)), shift == 0 and not strict)
