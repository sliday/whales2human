"""Reviewer's extra questions about posthoc.py. Uses score.py and posthoc.py as they are (not independent of them).

    python3 -I experiments/voice-or-mover/review_power.py DIR      (2 processes, about 10 minutes)
"""
import concurrent.futures
import importlib.util
import pathlib
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("posthoc", pathlib.Path(__file__).resolve().parent / "posthoc.py")
H = importlib.util.module_from_spec(spec)
sys.modules["posthoc"] = H
spec.loader.exec_module(H)
S = H.S


def exact(s):
    """The planned p with every one of the 2^dates sign patterns instead of 4,000 random ones."""
    s = s[s != 0]
    a, b = s[:len(s) // 2], s[len(s) // 2:]
    sums = lambda v: (np.where((np.arange(2 ** len(v))[:, None] >> np.arange(len(v))) & 1, 1.0, -1.0) @ v)
    A, B = np.sort(sums(a)), sums(b)
    return (len(A) - np.searchsorted(A, s.sum() - 1e-9 - B)).sum() / 2 ** len(s)


def main():
    days = S.reader().load(sys.argv[1])
    data = [S.triples(d) for d in days]
    voice = [S.voices([(s, i) for s, i, ty in d["C"] if "mo" in ty], T["n"], T["m"]) for d, T in zip(days, data)]
    nd = len(data)
    rng = np.random.default_rng(3)
    group = np.array([T["group"] for T in data])
    print("1. Exact p of the planned rule (all sign patterns)")
    seen = {}
    for during in (True, False):
        for tight in (False, True):
            fw, mi, r = H.run(data, voice, rng, pick=H.strict if tight else H.PICK, during=during)
            a, b = S.total(fw, nd), S.total(mi, nd)
            k = fw[:, 3].sum() / mi[:, 3].sum()
            seen[during, tight] = r["ratio"]
            print(f"   {'walk before and after' if during else 'walk before only':22s} {'silent throughout' if tight else 'as planned':18s} "
                  f"ratio {r['ratio']:.3f} p {exact(a):.4f} | after minus mirror p {exact(a - k * b):.4f} | "
                  f"without {r['heavy']} {r['ratio_rest']:.2f} p {exact(a[group != r['heavy']]):.4f}", flush=True)
    print("2. How often is a planted link as low as the observed ratio when only the walk before is matched? 200 studies a row")
    rate = S.own_rate(data, voice)
    with concurrent.futures.ProcessPoolExecutor(2) as ex:
        for tight in (False, True):
            for plant in (1.0, 1.25, 1.5, 2.0):
                x = np.array(list(ex.map(H.low, [(data, rate, plant, False, tight, 9000 + s) for s in range(200)], chunksize=10)))
                o = seen[False, tight]
                print(f"   {'silent throughout' if tight else 'as planned':18s} observed {o:.2f}, planted {plant:.2f}: middle {np.median(x):.2f}, "
                      f"as low in {(x <= o).mean():.1%}, as high in {(x >= o).mean():.1%}", flush=True)


if __name__ == "__main__":
    main()
