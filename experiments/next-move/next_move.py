"""Does a companion forecast when a whale leaves the surface or turns up from depth, by its movement and by sound?

next_move.py GOC --train              fits on the Gulf of California and writes model.json; never opens Dominica
next_move.py S06 retag.csv --plan     power on Dominica with made-up events
next_move.py S06 retag.csv            the frozen model on Dominica, then what a coda adds

Every feature is known at the moment of the forecast. Rules: plan.md
"""
import csv
import hashlib
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import permutations
from pathlib import Path

import numpy as np

import goc

STEP, DEEP, SURFACE = 10, 200.0, 10.0
NEAR = ["4400837", "4405841", "4405843", "4405963"]                    # close together, tagged 27 March 2007
FROM, TO = 1175021400 + 3 * 3600, 1175212800                           # hour 3 after the last tagging, to 30 March 00:00 UTC
ADD = {"sw14_119a": 0, "sw14_119b": 1870.17, "sw15_061b": 0, "sw15_061c": 3833.84, "sw15_078a": 0, "sw15_078b": 1224.22, "sw15_078c": 2466.84,
       "sw15_090a": 0, "sw15_090b": 1449.72, "sw15_091a": 0, "sw15_091b": 2011.47, "sw16_133a": 0, "sw16_133b": 109.28}
SKIP, END = {"sw15_091a": (6432, 11.23)}, {"sw15_078c": 16346}
KNOT = {"leave": np.log([120, 240, 360, 480, 600, 900]), "turn": np.log([600, 1200, 1800, 2400, 3000])}
LIMIT = {"leave": (60, 2400), "turn": (300, 5400)}                     # seconds from the start of the state in which we forecast
LEFT, HEARD = 120, 60                                                  # seconds: the companion went under, a coda was listed
RETAG = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


class Whale:
    """Depth once a second on a common clock, NaN where unknown."""

    def __init__(self, t, z):
        s = np.round(t).astype(int)
        self.t0, self.z = s[0], np.full(s[-1] - s[0] + 1, np.nan)
        self.z[s - s[0]] = z
        z = np.where(np.isnan(self.z), 0, self.z)
        e = np.flatnonzero(np.diff(np.r_[0, (z >= SURFACE).astype(int), 0]))
        self.dive = [(a, b) for a, b in zip(e[::2], e[1::2]) if a > 60 and b < len(z) and z[a:b].max() >= DEEP]
        self.turn = [a + np.flatnonzero(z[a:b] >= .8 * z[a:b].max())[-1] for a, b in self.dive]
        self.state = self.companion_state()

    def companion_state(self):
        """1 = went under within the last two minutes and is on its way down, 0 = anything else, -1 = unknown. Present and past only."""
        z, n = self.z, np.arange(len(self.z))
        v = np.full(len(z), np.nan)
        v[5:] = (z[5:] - z[:-5]) / 5
        since_up = n - np.maximum.accumulate(np.where(z < SURFACE, n, -10**9))
        out = ((z >= SURFACE) & (since_up <= LEFT) & (v > .3)).astype(int)
        out[np.isnan(v)] = -1
        return out


def spells(w, kind):
    """(start of the state, event), seconds of the record, and the whale's own past: the last and the mean earlier log length"""
    if kind == "leave":
        s = [(b, a2) for (a, b), (a2, _) in zip(w.dive, w.dive[1:])]
    else:
        s = [(a, t) for (a, _), t in zip(w.dive, w.turn)]
    lo, hi = LIMIT[kind]
    out, past = [], []
    for a, e in s:
        length = np.log(max(e - a, 30))
        out.append((a, e, past[-1] if past else np.nan, np.mean(past) if past else np.nan))
        past.append(np.clip(length, *np.log(LIMIT[kind])))
    return [x for x in out if x[1] - x[0] > lo]


def rows(w, kind, first=-np.inf, last=np.inf):
    """One row for each 10 s in which the whale could act: own features, event, time, number of the spell"""
    lo, hi = LIMIT[kind]
    X, y, T, N = [], [], [], []
    for n, (a, e, prev, mean) in enumerate(spells(w, kind)):
        t = np.arange(a + lo, min(e, a + hi) + 1, STEP)
        if len(t) == 0 or not first <= w.t0 + t[0] or not w.t0 + t[-1] <= last:
            continue
        X.append(own(w, kind, a, t, prev, mean))
        y.append((t + STEP > e).astype(float))
        T.append(w.t0 + t)
        N.append(np.full(len(t), n))
    return np.concatenate(X), np.concatenate(y), np.concatenate(T), np.concatenate(N)


def own(w, kind, a, t, prev, mean):
    age = np.log(t - a)
    z, z0 = np.nan_to_num(w.z[t]), np.nan_to_num(w.z[t - 30])
    new = float(np.isnan(prev))
    return np.c_[np.ones(len(t)), age, np.maximum(age[:, None] - KNOT[kind], 0), np.full(len(t), 0 if new else prev - KNOT[kind].mean()),
                 np.full(len(t), 0 if new else mean - KNOT[kind].mean()), np.full(len(t), new), np.log1p(np.maximum(z, 0)), (z - z0) / 30]


def logistic(X, y, offset=0, ridge=1.0, weight=None):
    b, w0 = np.zeros(X.shape[1]), np.ones(len(y)) if weight is None else weight
    R = np.eye(X.shape[1]) * ridge
    R[0, 0] = 1e-6
    for _ in range(60):
        p = 1 / (1 + np.exp(-np.clip(offset + X @ b, -30, 30)))
        d = np.linalg.solve((X * (w0 * p * (1 - p))[:, None]).T @ X + R, X.T @ (w0 * (y - p)) - R @ b)
        b += np.clip(d, -2, 2)
        if abs(d).max() < 1e-8:
            break
    return b


def bits(eta, y):
    return (y * eta - np.logaddexp(0, eta)) / np.log(2)


def states(w, t):
    """the companion's state at common times t; unknown outside its record"""
    k = t - w.t0
    ok = (k >= 0) & (k < len(w.state))
    return np.where(ok, w.state[np.clip(k, 0, len(w.state) - 1)], -1)


def add(state, beta):
    """the companion's part of the forecast; nothing where its state is unknown"""
    return beta * (state == 1)


def dominica(folder):
    from scipy.io import loadmat
    out = {}
    for line in Path(__file__).with_name("inputs.sha256").read_text().splitlines():
        known, name = line.split()
        if not name.startswith("S06/"):
            continue
        f, tag = Path(folder) / name[4:], name[4:13]
        with open(f, "rb") as h:
            assert hashlib.file_digest(h, "sha256").hexdigest() == known, name
        m = loadmat(f, variable_names=["p", "fs"])
        fs, p = float(m["fs"].ravel()[0]), m["p"].ravel().astype(float)
        if tag in END:
            p = p[:int(END[tag] * fs)]
        s = np.arange(0, int((len(p) - 1) / fs))
        at, n = SKIP.get(tag, (np.inf, 0))
        out[tag] = Whale(s + np.where(s > at, n, 0) + ADD[tag], p[np.round(s * fs).astype(int)])
    return out


def train(folder):
    W = {k: Whale(*v) for k, v in goc.load(folder).items()}
    model, rng = {}, np.random.default_rng(1)
    for kind in ("leave", "turn"):
        R = {k: rows(w, kind) for k, w in W.items() if len(w.dive) > 5}
        whale = np.concatenate([np.full(len(r[1]), 1 / len(set(r[3]))) for r in R.values()])
        X, y = np.concatenate([r[0] for r in R.values()]), np.concatenate([r[1] for r in R.values()])
        base = logistic(X, y, weight=whale / whale.mean() * .5 + .5)
        L = [(k, *rows(W[k], kind, FROM, TO)) for k in NEAR]
        P = [(x, X @ base, y, t, W[c]) for k, X, y, t, _ in L for c in NEAR if c != k for x in [(k, c)]]
        off, yy = np.concatenate([p[1] for p in P]), np.concatenate([p[2] for p in P])

        def fit(move):
            s = np.concatenate([states(p[4], p[3] + (move[p[0][1]] - move[p[0][0]] if move else 0)) for p in P])
            H = np.c_[np.ones(len(s)), s == 1]
            one = logistic(H[:, :1], yy, off)
            b = logistic(H, yy, off)
            return b, (bits(off + H @ b, yy) - bits(off + one[0], yy)).sum() / yy.sum(), (s == 1).sum()
        b, gain, n = fit(None)
        null = np.array([fit(dict(zip(NEAR, rng.integers(-2400, 2401, 4))))[1] for _ in range(399)])
        print(f"{kind}: {int(yy.sum() / 3)} events of the listeners, {len(yy)} rows of pairs; fitted gain {gain:.3f} bits per event, on slid records {null.mean():.3f}, p {(1 + (null >= gain).sum()) / 400:.4f}")
        print(f"   companion went under within two minutes: hazard x{np.exp(b[1]):.2f}   ({n} rows)")
        model[kind] = {"own": base.round(5).tolist(), "companion": round(float(b[1]), 5)}
    Path(__file__).with_name("model.json").write_text(json.dumps(model, indent=1) + "\n")


def table(S, model, kind):
    """rows of every ordered pair of one date, with the own forecast as offset"""
    out = []
    for x, c in permutations(sorted(S), 2):
        if x[:8] == c[:8]:
            X, y, t, n = rows(S[x], kind)
            ok = states(S[c], t) >= 0
            if y[ok].sum():
                out.append({"date": x[:8], "pair": (x, c), "off": (X @ np.array(model[kind]["own"]))[ok], "y": y[ok], "t": t[ok], "n": n[ok], "c": S[c]})
    return out


def shift(off, y):
    """one number for the level of the hazard, by Newton's method"""
    a = 0.
    for _ in range(8):
        p = 1 / (1 + np.exp(-(off + a)))
        a += np.clip((y - p).sum() / (p * (1 - p)).sum(), -2, 2)
    return a


def gain(T, beta, move=None, ys=None):
    """Bits that the companion adds and number of events, by date. The level of both forecasts comes from the other dates."""
    ys = ys or [r["y"] for r in T]
    part = [r["off"] + add(states(r["c"], r["t"] + (0 if move is None else move[i])), beta) for i, r in enumerate(T)]
    out = {}
    for d in sorted({r["date"] for r in T}):
        i, o = [k for k, r in enumerate(T) if r["date"] == d], [k for k, r in enumerate(T) if r["date"] != d]
        y = np.concatenate([ys[k] for k in o])
        a0, a1 = shift(np.concatenate([T[k]["off"] for k in o]), y), shift(np.concatenate([part[k] for k in o]), y)
        out[d] = sum((bits(part[k] + a1, ys[k]) - bits(T[k]["off"] + a0, ys[k])).sum() for k in i), sum(ys[k].sum() for k in i)
    return out


def per_event(g):
    b, n = np.sum(list(g.values()), 0)
    return b / n


def moves(T, rng):
    """one slide for each whale, 5 to 40 min between any two of a pair"""
    who = sorted({w for r in T for w in r["pair"]})
    while True:
        m = dict(zip(who, rng.integers(-1200, 1201, len(who))))
        d = [m[r["pair"][1]] - m[r["pair"][0]] for r in T]
        if min(map(abs, d)) >= 300:
            return d


def test(T, beta, rng, n=1999, ys=None):
    real = per_event(gain(T, beta, ys=ys))
    null = np.array([per_event(gain(T, beta, moves(T, rng), ys)) for _ in range(n)])
    return real, null, (1 + (null >= real).sum()) / (n + 1)


def codas(table_file, tags):
    """start of every listed coda by date, on the common clock, from all tags of the date"""
    with open(table_file, "rb") as h:
        assert hashlib.file_digest(h, "sha256").hexdigest() == RETAG, "a different coda table"
    out = {}
    with open(table_file, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            tag = next((t for t in tags if r["Tag"] == "sw" + t[5:]), None)
            if tag:
                t = float(r["TsTo"])
                at, n = SKIP.get(tag, (np.inf, 0))
                if t < END.get(tag, np.inf):
                    out.setdefault(tag[:8], []).append(t + (n if t > at else 0) + ADD[tag])
    return {d: np.sort(v) for d, v in out.items()}


def heard(when, t):
    """a coda began in the last HEARD seconds"""
    return (np.searchsorted(when, t, "right") > np.searchsorted(when, t - HEARD, "right")).astype(float)


def sound_gain(T, beta, C, move, ys=None):
    """Bits per event that a coda adds after the companion's movement. Its weight is learned on the other dates."""
    ys = ys or [r["y"] for r in T]
    off = [r["off"] + add(states(r["c"], r["t"]), beta) for r in T]
    H = [heard(C[r["date"]], r["t"] - move[r["date"]]) for r in T]
    out, w = {}, []
    for d in sorted({r["date"] for r in T}):
        i, o = [k for k, r in enumerate(T) if r["date"] == d], [k for k, r in enumerate(T) if r["date"] != d]
        y, f, h = (np.concatenate([q[k] for k in o]) for q in (ys, off, H))
        a, b = shift(f, y), logistic(np.c_[np.ones(len(h)), h], y, f)
        w.append(b[1])
        out[d] = sum((bits(off[k] + b[0] + b[1] * H[k], ys[k]) - bits(off[k] + a, ys[k])).sum() for k in i), sum(ys[k].sum() for k in i)
    return out, np.exp(np.mean(w))


def sound_test(T, beta, C, rng, n=999, ys=None):
    still = dict.fromkeys(C, 0)
    real, w = sound_gain(T, beta, C, still, ys)
    null = np.array([per_event(sound_gain(T, beta, C, {d: rng.choice([-1, 1]) * rng.integers(300, 2401) for d in C}, ys)[0]) for _ in range(n)])
    m = per_event(real)
    return m, null, (1 + (null >= m).sum()) / (n + 1), real, w


def made_up(T, eta, rng):
    """events drawn from a forecast; each state ends with its first event"""
    out = []
    for r, e in zip(T, eta):
        y = (rng.random(len(e)) < 1 / (1 + np.exp(-e))).astype(float)
        keep = np.concatenate([np.arange(len(k)) <= (np.flatnonzero(k)[0] if k.any() else len(k)) for k in np.split(y, np.flatnonzero(np.diff(r["n"])) + 1)])
        out.append(r | {"off": r["off"][keep], "t": r["t"][keep], "n": r["n"][keep], "y": y[keep]})
    return [u for u in out if u["y"].sum()]


def world(a):
    """one made-up sea: is a planted effect found? Companions or codas are slid first, so the true fit is never used"""
    kind, what, x, seed = a
    T, beta, C, level = POWER[kind]
    rng = np.random.default_rng(seed)
    if what == "movement":
        U = [r | {"c": Shifted(r["c"], q)} for r, q in zip(T, moves(T, rng))]
        U = made_up(U, [r["off"] + level + np.log(x) * (states(r["c"], r["t"]) == 1) for r in U], rng)
        return test(U, beta, rng, 99)[2] <= .05
    Q = {d: v + rng.choice([-1, 1]) * rng.integers(300, 2401) for d, v in C.items()}
    U = made_up(T, [r["off"] + level + np.log(x) * heard(Q[r["date"]], r["t"]) for r in T], rng)
    return sound_test(U, 0., Q, rng, 79)[2] <= .025


POWER = {}


def start(p):
    POWER.update(p)


def power(p, worlds=100):
    J = [("leave", "movement", x) for x in (1, 1.64, 2.5, 4, 8)] + [(k, "sound", x) for k in ("leave", "turn") for x in (1, 2, 4)]
    with ProcessPoolExecutor(6, initializer=start, initargs=(p,)) as ex:
        hit = list(ex.map(world, [(*j, n) for j in J for n in range(worlds)], chunksize=10))
    for i, (kind, what, x) in enumerate(J):
        print(f"   {kind}, {what}: chance raised x{x}: found in {np.mean(hit[i * worlds:(i + 1) * worlds]):.0%} of {worlds} made-up seas")


def main():
    here = Path(__file__).parent
    if "--train" in sys.argv:
        return train(sys.argv[1])
    model, S, rng = json.loads((here / "model.json").read_text()), dominica(sys.argv[1]), np.random.default_rng(2)
    C, P = codas(sys.argv[2], S), {}
    for kind in ("leave", "turn"):
        T, beta = table(S, model, kind), model[kind]["companion"] if kind == "leave" else 0.
        n = {r["pair"][0]: int(r["y"].sum()) for r in T}
        print(f"{kind}: {sum(n.values())} events of {len(n)} listeners, {len({r['date'] for r in T})} dates, a coda in the last minute in {np.mean(np.concatenate([heard(C[r['date']], r['t']) for r in T])):.0%} of rows")
        if "--plan" in sys.argv:
            P[kind] = T, beta, C, shift(np.concatenate([r["off"] for r in T]), np.concatenate([r["y"] for r in T]))
            continue
        if kind == "leave":
            r, null, p = test(T, beta, rng)
            print(f"   movement: frozen model adds {r:+.4f} bits per event, on slid records {null.mean():+.4f} ({np.percentile(null, 2.5):+.4f} to {np.percentile(null, 97.5):+.4f}), p {p:.4f} -> {'transferred' if p <= .05 and r > 0 else 'not transferred'}")
            print("   by date:", {d: round(v / n, 3) for d, (v, n) in gain(T, beta).items()})
        r, null, p, by, w = sound_test(T, beta, C, rng)
        print(f"   sound: a coda in the last minute (weight learned x{w:.2f}) adds {r:+.4f} bits per event, on slid codas {null.mean():+.4f} ({np.percentile(null, 2.5):+.4f} to {np.percentile(null, 97.5):+.4f}), p {p:.4f} -> {'sound adds' if p <= .025 and r > 0 else 'not shown'}")
        print("   by date:", {d: round(v / n, 3) for d, (v, n) in by.items()})
    if P:
        power(P)


class Shifted:
    def __init__(self, w, q):
        self.t0, self.state = w.t0 - q, w.state


if __name__ == "__main__":
    main()
