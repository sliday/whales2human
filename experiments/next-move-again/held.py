"""Correction after the score (found by @yesetsissenov in review of #1577 and #1593): weights and score with the last depth held
through the 11 s gap of sw15_091a. Writes frozen-held.json, the weights to use on new recordings.

held.py S06 retag.csv
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "next-move"))
import gap  # noqa: E402,F401  repairs next_move.Whale
import again as g  # noqa: E402


def names(folder):
    return {k.split("/")[-1]: v for v, k in (line.split() for line in (folder / "inputs.sha256").read_text().splitlines())}


def fit(T, kind):
    k = [g.rows(r, kind) for r in T]
    cat = lambda f: np.concatenate([f(r)[q] for r, q in zip(T, k)])
    Z, y, off, h = cat(lambda r: r["Z"]), cat(lambda r: r["y"]), cat(lambda r: r["off"]), cat(lambda r: g.cue(r, kind))
    return {"without": g.m.logistic(Z, y, off).round(5).tolist(), "with": g.m.logistic(np.c_[Z, h], y, off).round(5).tolist()}


def alike(T, width):
    """departures expected after a coda if the rate were that of all rests of the same date and age"""
    out = 0
    for d in {r["date"] for r in T}:
        R = [r for r in T if r["date"] == d]
        a = np.concatenate([np.exp(g.m.rows(r["w"], "leave")[0][:, 1]) // width for r in R])
        y, h = np.concatenate([r["y"] for r in R]), np.concatenate([g.cue(r, "any") for r in R])
        out += sum(y[a == b].mean() * h[a == b].sum() for b in set(a[h > 0]))
    return out


def main():
    folder, table = sys.argv[1:3]
    old, new = names(HERE.parent / "next-move"), names(HERE)
    F = g.table({t: g.depth(folder, t, old) for t in g.OLD}, g.codas(table, g.OLD))
    W = {k: fit(F, k) for k in ("any", "other")}
    (HERE / "frozen-held.json").write_text(json.dumps(W, indent=1) + "\n")
    tags = sorted(k[:9] for k in new if k.startswith("sw"))
    T = [r for r in g.table({t: g.depth(folder, t, new) for t in tags}, g.codas(table, tags)) if len(r["y"])]
    days = sorted({r["date"] for r in T})                              # again.test walks a set, so its p moves a little from run to run
    for k, name in (("any", "a coda in the last minute"), ("other", "another whale's, the wearer silent for five minutes")):
        rng = np.random.default_rng(1)
        real = g.score(T, W, k)[0]
        null = np.array([g.score(T, W, k, {d: rng.choice([-1, 1]) * rng.integers(300, 2401) for d in days})[0] for _ in range(9999)])
        p = (1 + (null >= real).sum()) / 10000
        print(f"{name}: weight x{np.exp(W[k]['with'][-1]):.2f}, adds {real:+.4f} bits per departure, p {p:.4f}")
    print(f"expected after a coda from rests of the same date and age: {alike(T, 60):.2f} (one-minute steps), {alike(T, 120):.2f} (two minutes)")


if __name__ == "__main__":
    main()
