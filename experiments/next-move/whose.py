"""Chosen after the score. Whose coda holds a whale at the surface, and is it more than a long rest?

whose.py S06 retag.csv     prints counts and gains, no single time
"""
import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

import next_move as m

G = {}


def listed(table_file, tags):
    """per tag: (start on the common clock, 1 made by the wearer, 0 by another whale, -1 not known)"""
    out = {t: [] for t in tags}
    with open(table_file, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            tag = next((t for t in tags if r["Tag"] == "sw" + t[5:]), None)
            t = float(r["TsTo"])
            if tag and t < m.END.get(tag, np.inf):
                at, n = m.SKIP.get(tag, (np.inf, 0))
                out[tag].append((t + (n if t > at else 0) + m.ADD[tag], float(r["Focal"] or -1)))
    return {t: np.array(sorted(v)).reshape(-1, 2) for t, v in out.items()}


def start(a, b):
    S = m.dominica(a)
    model = json.loads(Path(m.__file__).with_name("model.json").read_text())
    T = m.table(S, model, "leave")
    L = listed(b, S)
    beta = model["leave"]["companion"]
    for r in T:
        x, c = r["pair"]
        r["base"] = r["off"] + m.add(m.states(r["c"], r["t"]), beta)
        mine = L[x][L[x][:, 1] == 1, 0]
        far = np.sort(np.r_[L[x][L[x][:, 1] == 0, 0], L[c][L[c][:, 1] == 1, 0]])
        near = np.abs(far[:, None] - mine[None, :]).min(1) < 3 if len(mine) and len(far) else np.zeros(len(far), bool)
        every = np.sort(np.concatenate([L[t][:, 0] for t in L if t[:8] == r["date"]]))
        r["codas"] = {"any": every, "the whale's own": mine, "another whale's": far[~near], "the tagged companion's own": L[c][L[c][:, 1] == 1, 0]}
        z = r["c"]
        k = np.clip(r["t"] - z.t0, 0, len(z.z) - 1)
        r["up"] = (z.z[k] < m.SURFACE).astype(float)
        first = np.r_[0, np.flatnonzero(np.diff(r["n"])) + 1]
        size = np.diff(np.r_[first, len(r["n"])])
        r["begin"], r["finish"] = np.repeat(r["t"][first], size), np.repeat(r["t"][first + size - 1], size)
    G["T"] = T


def within(when, t, window):
    return (np.searchsorted(when, t, "right") > np.searchsorted(when, t - window, "right")).astype(float)


def gain(T, H, Z=None):
    """bits per event of H beyond the offset and the covariates Z, weights from the other dates"""
    D, bits, n, w = sorted({r["date"] for r in T}), {}, 0, []
    Z = Z or [np.ones((len(r["y"]), 1)) for r in T]
    for d in D:
        i, o = [k for k, r in enumerate(T) if r["date"] == d], [k for k, r in enumerate(T) if r["date"] != d]
        y, f = np.concatenate([T[k]["y"] for k in o]), np.concatenate([T[k]["base"] for k in o])
        z, h = np.concatenate([Z[k] for k in o]), np.concatenate([H[k] for k in o])
        a, b = m.logistic(z, y, f), m.logistic(np.c_[z, h], y, f)
        w.append(b[-1])
        bits[d] = sum((m.bits(T[k]["base"] + np.c_[Z[k], H[k]] @ b, T[k]["y"]) - m.bits(T[k]["base"] + Z[k] @ a, T[k]["y"])).sum() for k in i)
        n += sum(T[k]["y"].sum() for k in i)
    return sum(bits.values()) / n, np.exp(np.mean(w)), sum(v > 0 for v in bits.values())


def slid(T, who, window, rng):
    q = {d: rng.choice([-1, 1]) * rng.integers(300, 2401) for d in sorted({r["date"] for r in T})}
    return [within(r["codas"][who], r["t"] - q[r["date"]], window) for r in T]


def turned(T, who, window, rng):
    """the codas of each stay move round inside that stay, together for all pairs of a date; long rests keep their codas"""
    u = {}
    out = []
    for r in T:
        h = np.zeros(len(r["t"]))
        for a in np.unique(r["begin"]):
            k = r["begin"] == a
            b = r["finish"][k][0] + m.STEP
            c = r["codas"][who]
            c = c[(c >= a - 60) & (c < b)]
            s = u.setdefault((r["pair"][0], a), rng.random())
            size = b - (a - 60)
            h[k] = within(np.sort(a - 60 + (c - (a - 60) + s * size) % size), r["t"][k], window)
        out.append(h)
    return out


def job(a):
    name, who, window, null, cov, drop = a
    T = [r for r in G["T"] if r["date"] != drop]
    rng = np.random.default_rng(7)
    H = [within(r["codas"][who], r["t"], window) for r in T]
    one = lambda r: np.ones(len(r["t"]))
    Z = None
    if cov == "companion up":
        Z = [np.c_[one(r), r["up"]] for r in T]
    if cov == "coda earlier in this rest":
        Z = [np.c_[one(r), [float(np.any((r["codas"][who] >= b - 60) & (r["codas"][who] <= t - window))) for b, t in zip(r["begin"], r["t"])]] for r in T]
    real, w, k = gain(T, H, Z)
    f = turned if null == "inside the rest" else slid
    d = np.array([gain(T, f(T, who, window, rng), Z)[0] for _ in range(499)])
    e = sum(int((h * r["y"]).sum()) for h, r in zip(H, T))
    return f"  {name:58s} chance x{w:.2f}, {real:+.3f} bits per event, by chance {d.mean():+.3f} (to {np.percentile(d, 95):+.3f}), p {(1 + (d >= real).sum()) / 500:.3f}; better on {k} dates; {e} of {sum(int(r['y'].sum()) for r in T)} pair events and {np.concatenate(H).mean():.0%} of rows right after one"


def main():
    J = [("any coda, 60 s, slid", "any", 60, "slid", None, None), ("any coda, 60 s, moved inside the rest", "any", 60, "inside the rest", None, None)]
    for who in ("the whale's own", "another whale's", "the tagged companion's own"):
        J += [(f"{who}, slid", who, 60, "slid", None, None), (f"{who}, moved inside the rest", who, 60, "inside the rest", None, None)]
    J += [(f"another whale's, {n} s, moved inside the rest", "another whale's", n, "inside the rest", None, None) for n in (30, 120, 300)]
    J += [(f"any coda, {n} s, moved inside the rest", "any", n, "inside the rest", None, None) for n in (30, 120, 300)]
    J += [(f"any coda, beyond: {c}", "any", 60, "slid", c, None) for c in ("companion up", "coda earlier in this rest")]
    J += [(f"another whale's, beyond: {c}", "another whale's", 60, "slid", c, None) for c in ("companion up", "coda earlier in this rest")]
    J += [(f"any coda, moved inside the rest, without {d}", "any", 60, "inside the rest", None, d) for d in ("sw14_119", "sw15_061", "sw15_078", "sw15_090", "sw15_091", "sw16_133")]
    with ProcessPoolExecutor(6, initializer=start, initargs=(sys.argv[1], sys.argv[2])) as ex:
        print("\n".join(ex.map(job, J)))


if __name__ == "__main__":
    main()
