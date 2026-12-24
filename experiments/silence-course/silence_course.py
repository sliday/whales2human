"""Does a whale leave its companion's course when the companion falls silent? One cell of our course map (T-1931), on three dates it did not use.

silence_course.py S06 clall.txt --old    the five old dates, to show that this program gives the old number again
silence_course.py S06 clall.txt --plan   the new dates: moments, events and power. Records slid against each other only
silence_course.py S06 clall.txt          the score

Prints totals only. Rules: plan.md. The cue, the measure and the correction for the caller's own movement are those of course-map."""
import hashlib
import os
import sys
from itertools import permutations

import numpy as np
from scipy.io import loadmat

OLD = {"sw15_061b": 0, "sw15_061c": 3833.84, "sw15_078a": 0, "sw15_078b": 1224.22, "sw15_078c": 2466.84, "sw15_090a": 0, "sw15_090b": 1449.72,
       "sw15_091a": 0, "sw15_091b": 2011.47}
NEW = {"sw14_106a": 0, "sw14_106b": 12898., "sw14_114a": 0, "sw14_114b": 4286., "sw15_100a": 0, "sw15_100b": 2751.}     # tag-on times, #2023
SKIP = {"sw15_091a": (6432, 11.23)}
END = {"sw15_078c": 16346, "sw14_106a": 30625, "sw14_106b": 32120, "sw14_114b": 23360, "sw15_061b": 26800, "sw15_061c": 21860,
       "sw15_078a": 35570, "sw15_090b": 32480, "sw15_091a": 31520, "sw15_091b": 29540, "sw15_100b": 33920}     # clock lost, or the tag came off (#1953)
MIRROR = ("sw14_106b", "sw14_114b")                                    # one sign wrong in the accelerometer (#1613, #2118)
FAULTS = {"sw14_114a": [(11973.3, 11975.4)], "sw15_078a": [(3999.1, 3999.1)], "sw15_078b": [(3524., 3527.6)]}     # of the depth, #1927; the others lie in the first seconds
CLICKS = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
STEP, DRAWS, CUES = 10, 4999, ["stopped clicking, 1 min", "clicking now"]


def unit(x):
    return x / np.linalg.norm(x, axis=1, keepdims=True)


def heading(m, blame):
    """Pitch and heading of a record with a wrong sign on one axis, by the repair of #1613 (compass-repair/repair.py)"""
    frame = lambda a, b: np.stack([x := unit(a), y := unit(np.cross(x, unit(b))), np.cross(x, y)], -1)
    turn = np.einsum("nij,nkj->nik", frame(m["Aw"], m["Mw"]), frame(m["A"], m["M"]))
    Aw, Mw = m["Aw"], np.einsum("nij,nj->ni", turn, m["M"] * [-1, 1, 1])
    if blame == "acc":
        Aw, Mw = Aw * [1, -1, 1], Mw * [1, -1, 1]
    pitch, roll = np.arcsin(np.clip(unit(Aw)[:, 0], -1, 1)), np.arctan2(Aw[:, 1], Aw[:, 2])
    x = Mw[:, 0] * np.cos(pitch) - Mw[:, 1] * np.sin(roll) * np.sin(pitch) - Mw[:, 2] * np.cos(roll) * np.sin(pitch)
    return pitch, np.arctan2(-(Mw[:, 1] * np.cos(roll) - Mw[:, 2] * np.sin(roll)), x)


def shared(ta, tb):
    """times of clicks listed on both tags: runs of four gaps equal to 2 ms at a delay under 3 s"""
    ga, gb = np.diff(ta), np.diff(tb)
    low, high, x, y = np.searchsorted(tb, ta - 3), np.searchsorted(tb, ta + 3), [], []
    for i in range(len(ga) - 3):
        if ga[i:i + 4].min() > .2:
            j = np.arange(low[i], min(high[i], len(gb) - 3))
            if len(j):
                ok = np.abs(gb[j[:, None] + np.arange(4)] - ga[i:i + 4]).max(1) < .002
                x += [ta[i]] * int(ok.any())
                y += tb[j[ok]].tolist()
    return np.unique(x), np.unique(y)


def last(times, s):
    i = np.searchsorted(times, s, "right")
    return np.where(i > 0, s - np.r_[-np.inf, times][i], np.inf) if len(times) else np.full(len(s), np.inf)


def angle(x, y):
    return np.degrees(np.abs(np.angle(x * np.conj(y))))


def load(folder, path, add, blame="acc", move=None):
    """tag -> first second on the common clock, depth, running sum of the course, cues, moments free of doubtful clicks"""
    with open(path, "rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == CLICKS, "a different clall.txt"
    add = {t: a + (move or {}).get(t, 0) for t, a in add.items()}
    clock = lambda t, s: s + np.where(s > SKIP.get(t, (np.inf, 0))[0], SKIP.get(t, (0, 0))[1], 0) + add[t]
    K = {t: [] for t in add}
    with open(path) as f:
        next(f)
        for line in f:
            _, s, t, _ = line.split()
            if (t := t[1:-1]) in K:
                K[t].append(float(s))
    K = {t: np.sort(clock(t, np.unique(v))) for t, v in K.items()}
    both = {t: [np.zeros(0)] for t in add}
    for x, y in permutations(sorted(add), 2):
        if x < y and x[:8] == y[:8]:
            u, v = shared(K[x], K[y])
            both[x].append(u), both[y].append(v)
    out = {}
    for t in add:
        m = loadmat(os.path.join(folder, t + "prh10.mat"), variable_names=["p", "pitch", "head", "fs"] + (["A", "M", "Aw", "Mw"] if t in MIRROR else []))
        fs, p = float(np.ravel(m["fs"])[0]), np.ravel(m["p"]).astype(float)
        i, good = np.arange(len(p)), np.arange(len(p)) > 6 * fs
        for a, b in FAULTS.get(t, []):
            good[int((a - 1) * fs):int((b + 1) * fs) + 1] = False
        p = np.interp(i, i[good], p[good])                             # a straight line in their place
        pitch, head = heading(m, blame) if t in MIRROR else (np.ravel(m["pitch"]), np.ravel(m["head"]))
        s = np.arange(int((min(len(p), END.get(t, np.inf) * fs) - 1) / fs))
        i, sec = np.round(s * fs).astype(int), np.round(clock(t, s)).astype(int)
        first = sec[0]
        z, v = np.full(sec[-1] - first + 1, np.nan), np.zeros(sec[-1] - first + 1, complex)
        z[sec - first], v[sec - first] = p[i], np.nan_to_num(np.cos(pitch[i]) * np.exp(1j * head[i]))
        C, n, q = np.r_[0, np.cumsum(v)], np.arange(len(z)), first + np.arange(len(z))
        gone = last(K[t], q)
        many = np.searchsorted(K[t], q - np.minimum(gone, 1e6), "right") - np.searchsorted(K[t], q - np.minimum(gone, 1e6) - 300, "right") >= 100
        cue = np.stack([many & (gone > 30) & (gone <= 90), gone <= 10], 1).astype(float)
        speed = np.full(len(z), np.nan)
        speed[10:] = (z[10:] - z[:-10]) / 10
        up, now, old = n - np.maximum.accumulate(np.where(np.nan_to_num(z) < 10, n, -10**9)), np.zeros(len(z), complex), np.zeros(len(z), complex)
        now[60:] = C[60:-1] - C[:-61]
        old[120:] = now[60:-60]
        did = np.stack([z / 500, speed, z < 10, (z >= 10) & (up <= 120) & (speed > .3), z >= 200, np.r_[np.zeros(120), angle(now, old)[120:]] / 90], 1)
        k = np.arange(400, len(z) - 181, STEP)
        keep = ~np.isnan(z[k]) & ~np.isnan(speed[k])
        out[t] = dict(first=first, cue=cue, fine=last(np.unique(np.concatenate(both[t])), q) > 330, did=did, now=now, k=k[keep], next=(C[k + 180] - C[k])[keep], silent=gone > 10)
    return out


def rows(W, by=None, days=None, own=None):
    """how much nearer to the caller's course the listener comes in three minutes, beyond the caller's own movement: (cue'r, cue'cue), events"""
    R, X, D, ev = [], [], [], 0
    names = sorted(W)
    for x, c in permutations(names, 2):
        if x[:8] != c[:8] or (days and x[:8] not in days):
            continue
        L, S = W[x], W[c]
        k = L["k"] + L["first"] - S["first"] + (by[c] if by else 0)
        ok = (k >= 330) & (k < len(S["now"]))
        k = np.where(ok, k, 0)
        ok &= S["fine"][k] & ~np.isnan(S["did"][k]).any(1)
        if own is not None:                                            # only moments when the listener itself clicks (or is silent)
            ok &= L["silent"][L["k"]] != own
        a = angle(L["now"][L["k"]], S["now"][k])
        r = a - angle(L["next"], S["now"][k])                          # positive: nearer to the course the caller had in the last minute
        N = np.stack([np.full(len(k), x == t) for t in names] + [a / 90, (a / 90) ** 2], 1)
        R.append(r[ok]), X.append(S["cue"][k[ok]]), D.append(np.c_[N, S["did"][k]][ok])
        q = S["cue"][k[ok]][:, 0]
        ev += int((np.diff(np.r_[0, q]) > 0).sum())
    r, X, D = np.concatenate(R), np.concatenate(X), np.concatenate(D).astype(float)
    e = X - D @ np.linalg.solve(D.T @ D + np.eye(D.shape[1]) * 1e-6, D.T @ X)
    return np.array([e.T @ r, (e * e).sum(0)]), len(r), ev


def slid(W, rng, n, **kw):
    return np.array([rows(W, {t: int(rng.choice([-1, 1]) * rng.integers(600, 2401)) for t in W}, **kw)[0] for _ in range(n)])


def result(real, null):
    f = lambda q: q[..., 0, :] / (q[..., 1, :] + 1e-9)
    b = f(null)
    m, s = b.mean(0), b.std(0)
    z, zn = (f(real) - m) / s, (b - m) / s
    low, high = (1 + (zn <= z).sum(0)) / (len(b) + 1), (1 + (zn >= z).sum(0)) / (len(b) + 1)
    return f(real) - m, s, [low[0], high[1]]                           # the first is foretold below zero, the second above


def show(W, rng, draws, label, **kw):
    real, n, ev = rows(W, **kw)
    d, s, p = result(real, slid(W, rng, draws, **kw))
    print(f"{label}: {n} moments, the companion falls silent {ev} times. " + "; ".join(f"{c} {a:+.1f} degrees ({a - 1.96 * b:+.1f} to {a + 1.96 * b:+.1f}), one-sided p {q:.4f}" for c, a, b, q in zip(CUES, d, s, p)))
    return p


if __name__ == "__main__":
    folder, path, rng = sys.argv[1], sys.argv[2], np.random.default_rng(20261224)
    if "--old" in sys.argv:
        show(load(folder, path, OLD), rng, 999, "old dates")
    elif "--plan" in sys.argv:
        for blame in ("acc", "mag"):
            W = load(folder, path, NEW, blame)
            null = slid(W, rng, 1999)
            b = null[:, 0] / null[:, 1]
            s, cut = b.std(0), np.quantile((b - b.mean(0)) / b.std(0), .05, axis=0)
            _, n, ev = rows(W, {t: 900 for t in W})
            z = (b - b.mean(0)) / s
            print(f"{blame}: about {n} moments, {ev} silences, records slid; error {s[0]:.1f} and {s[1]:.1f} degrees")
            for e in (4, 8, 12, 16):
                print(f"   a change of {-e} degrees after the companion falls silent is found in {(z[:, 0] - e / s[0] <= cut[0]).mean():.0%}, of +{e * .65:.1f} while it clicks in {(z[:, 1] + e * .65 / s[1] >= np.quantile(z[:, 1], .95)).mean():.0%}")
    else:
        W = load(folder, path, NEW)
        p = show(W, rng, DRAWS, "three new dates")
        print("-> " + ("repeated" if p[0] <= .05 else "not repeated"))
        for day in ("sw14_106", "sw14_114", "sw15_100"):
            show(W, rng, 1999, f"  {day} alone", days=[day])
        show(W, rng, 1999, "  while the listener itself clicks", own=True)
        show(load(folder, path, NEW, "mag"), rng, 1999, "  the magnetometer blamed for 106b and 114b")
