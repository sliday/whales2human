"""The checks named in plan.md. checks.py S06 retag.csv"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import again as g
import power as P

G = {}


def start(a, b):
    known = {k.split("/")[-1]: v for v, k in (line.split() for line in (g.HERE / "inputs.sha256").read_text().splitlines())}
    tags = sorted(k[:9] for k in known if k.startswith("sw"))
    G["T"], G["F"] = g.table({t: g.depth(a, t, known) for t in tags}, g.codas(b, tags)), json.loads((g.HERE / "frozen.json").read_text())
    P.B.update(G)                                                      # power.py on the new tags, their codas in place


def expected(T, F, kind):
    """departures the frozen forecast without codas expects right after a cue, level from the other dates"""
    a, want, seen, on, n = np.array(F["any"]["without"]), 0, 0, 0, 0
    for d in {r["date"] for r in T}:
        o = [r for r in T if r["date"] != d]
        s = g.m.shift(np.concatenate([r["off"] + r["Z"] @ a for r in o]), np.concatenate([r["y"] for r in o]))
        for r in T:
            if r["date"] == d:
                h = kind(r)
                want += (h / (1 + np.exp(-(r["off"] + r["Z"] @ a + s)))).sum()
                seen, on, n = seen + (h * r["y"]).sum(), on + h.sum(), n + len(h)
    return f"cue on in {int(on)} of {n} moments, {int(seen)} departures then, {want:.1f} expected"


def job(name):
    T, F, rng, old = G["T"], G["F"], np.random.default_rng(5), g.WINDOW
    if name.startswith("without sw"):
        T = [r for r in T if r["date"] != name[8:]]
    if name.startswith("window"):
        g.WINDOW = int(name.split()[1])
    if name == "without the posture terms":
        # weights fitted once more on the twelve old tags, never on the new ones
        known = {k.split("/")[-1]: v for v, k in (line.split() for line in (g.HERE.parent / "next-move" / "inputs.sha256").read_text().splitlines())}
        O = g.table({t: g.depth(sys.argv[1], t, known) for t in g.OLD}, g.codas(sys.argv[2], g.OLD))
        c = lambda f: np.concatenate([f(r) for r in O])
        y, off, one = c(lambda r: r["y"]), c(lambda r: r["off"]), c(lambda r: r["Z"][:, :1])
        F = {"any": {"without": g.m.logistic(one, y, off), "with": g.m.logistic(np.c_[one, c(lambda r: g.cue(r, "any"))], y, off)}}
        T = [r | {"Z": r["Z"][:, :1]} for r in T]
    if name == "the wearer's own codas":
        T = [r | {"c": [r["c"][0], np.array([]), np.array([])]} for r in T]
    if name == "other whales' codas":
        T = [r | {"c": [np.array([]), r["c"][1], np.array([])]} for r in T]
    real, null, p, _ = g.test(T, F, "any", rng, 999)
    note = "" if name == "without the posture terms" else "; " + expected(T, F, lambda r: g.cue(r, "any"))
    g.WINDOW = old
    return f"  {name:28s} {real:+.4f} bits, on slid codas {null.mean():+.4f} (to {np.percentile(null, 95):+.4f}), p {p:.3f}{note}"


def main():
    start(*sys.argv[1:3])
    J = ["as planned"] + [f"without {d}" for d in sorted({r["date"] for r in G["T"]})]
    J += ["window 30 s", "window 120 s", "window 300 s", "without the posture terms", "the wearer's own codas", "other whales' codas"]
    with ProcessPoolExecutor(6, initializer=start, initargs=tuple(sys.argv[1:3])) as ex:
        print("\n".join(ex.map(job, J)))
        sizes = (1, .45, .18, .1)
        hit = list(ex.map(P.world, [("any", s, n) for s in sizes for n in range(150)], chunksize=10))
    print("Power on the new tags, their codas in place, departures redrawn from the frozen forecast:")
    for i, s in enumerate(sizes):
        print(f"  chance x{s}: repeated in {np.mean(hit[150 * i:150 * i + 150]):.0%} of 150 made-up seas")


if __name__ == "__main__":
    main()
