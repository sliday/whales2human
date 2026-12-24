"""Checks chosen AFTER the score of double_marks.py. Same inputs and Python.

    python3 -I experiments/double-marks/after.py "$D"
"""
import importlib.util
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("double_marks", HERE / "double_marks.py")
dm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dm)
e = math.exp


def main(root):
    rows, whale, tdate, flagged, dbl, gap, d, near = dm.setup(root)
    D = [i for v in d.values() for i in v]
    M = dm.Model(rows, tdate, flagged, whale)
    b0 = M.fit()[0]

    def ratio(rr):
        m = dm.Model(rr, tdate, flagged, whale)
        b, X, H = m.fit()
        return dm.fmt(e(b[0]), m.range(b, X, H))

    print("1. other limits for a double mark: codas, repaired, dropped, near misses (limit to 40 ms) dropped")
    print("   (as many near misses as codas are wanted; where too few exist the last two are not comparable)")
    keep = dm.MS
    for ms in (.1, 1, 2, 5, 10, 20):
        dm.MS = int(ms * 10 ** 9)
        k, g = dm.marks(rows)
        dd, nn = dm.classes(rows, g)
        DD = [i for v in dd.values() for i in v]
        rng = np.random.default_rng([dm.SEED, 7])
        r3 = [e(M.fit(dm.draw_near(rng, dd, nn), start=b0)[0][0]) for _ in range(200)]
        have, used = sum(map(len, nn.values())), len(dm.draw_near(rng, dd, nn))
        print(f"   {ms} ms: {len(DD)}, {ratio(dm.repaired(rows, k)[0])}, {e(M.fit(DD)[0][0]):.2f}, "
              f"{np.median(r3):.2f} ({used} of {have} near misses dropped"
              f"{'' if used == len(DD) else '; NOT COMPARABLE with ' + str(len(DD)) + ' codas'})")
    dm.MS = keep

    print("2. repaired in one side only, and codas with a doubled first click taken out")
    w = {i: k for i, k in dbl.items() if rows[i]["focal"] == 1}
    o = {i: k for i, k in dbl.items() if rows[i]["focal"] == 0}
    print("   wearer's codas only", ratio(dm.repaired(rows, w)[0]))
    print("   other codas only", ratio(dm.repaired(rows, o)[0]))
    first = [i for i in D if 0 in dbl[i]]
    print(f"   {len(first)} other codas whose first click is doubled no longer a cue: {e(M.fit(first)[0][0]):.2f}")

    print("3. repaired, without one date at a time")
    fixed = dm.repaired(rows, dbl)[0]
    for x in sorted({v for v in tdate.values() if v}):
        rr = [r for r in fixed if tdate.get(r["tag"]) != x]
        print("  ", x, f"{e(dm.Model(rr, tdate, flagged, whale).fit()[0][0]):.2f}", end=";")
    print()

    print("4. codas begun in the second before (heard) and after (not yet heard) the wearer's start")
    rng = np.random.default_rng([dm.SEED, 8])
    r = []
    for _ in range(300):
        b = M.fit(dm.draw_near(rng, d, near), lead=True)[0]
        r.append((e(b[0]), e(b[1]), e(b[0] - b[1])))
    b = M.fit(D, lead=True)[0]
    print(f"   doubles dropped {e(b[0]):.2f} {e(b[1]):.2f} ratio {e(b[0] - b[1]):.2f} | near misses dropped, "
          "medians and 90%:", ", ".join(f"{np.median(x):.2f} ({np.quantile(x, .05):.2f} to "
                                        f"{np.quantile(x, .95):.2f})" for x in zip(*r)))

    print("5. how many other codas have a click close to one of the wearer's, by distance,")
    print("   against the wearer's clicks moved by 60 to 400 ms either way (mean of 36 moves)")
    lim = [0, 1, 5, 10, 20, 40]
    tab = dm.click_table(rows)

    def near_count(shift):
        best = {}
        for wc, oc in tab.values():
            for i, x in zip(oc[:, 1].tolist(), dm.nearest(oc[:, 0], wc[:, 0] + shift).tolist()):
                best[i] = min(best.get(i, x), x)
        v = np.array(list(best.values())) / dm.MS
        return np.array([(v <= b).sum() for b in lim[1:]])
    real = near_count(0)
    fake = np.mean([near_count(s * k * dm.MS) for k in range(60, 401, 20) for s in (-1, 1)], 0)
    for b, a, c in zip(lim[1:], real, fake):
        print(f"   up to {b} ms: {a} against {c:.0f}")

    print("6. the published fit code of T-737 on the repaired table (exact arithmetic, own double-mark search)")
    W = dm.WJ
    bad = set()
    by = {}
    for i, r in enumerate(rows):
        if r["focal"] in (0, 1):
            by.setdefault(r["tag"], ([], []))[r["focal"]].append(i)
    for o_, w_ in by.values():
        for i in w_:
            for j in o_:
                if rows[j]["start"] > rows[i]["last"] + W.U or rows[i]["start"] > rows[j]["last"] + W.U:
                    continue
                for p, a in enumerate(rows[i]["clicks"]):
                    for q, c in enumerate(rows[j]["clicks"]):
                        if abs(a - c) <= W.U // 1000:
                            bad |= {(i, p), (j, q)}
    new = []
    for i, r in enumerate(rows):
        c = [x for k, x in enumerate(r["clicks"]) if (i, k) not in bad]
        if len(c) == len(r["clicks"]):
            new.append(r)
        elif len(c) > 1:
            new.append(dict(r, clicks=c, start=c[0], last=c[-1], end=c[-1] if r["complete"] else None))
    ivs, _, ctx, _ = W.build(new, tdate, flagged)
    X = W.design(ivs, W.risk_sets(ivs), {t: W.tag_lists(c["group"], flagged) for t, c in ctx.items()})
    print(f"   clicks deleted {len(bad)}, starts {len(X)}, ratio {e(W.fit(X, W.FULL)[0]):.4f}, "
          f"seen {W.observed(X)}, expected {W.e_own(X):.2f}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
