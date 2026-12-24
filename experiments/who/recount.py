"""Checks after the recount of @siriusfreak in #2310. No vote.   python3 recount.py NAME [...]

Every number is for a whale heard 12 to 90 minutes after itself and after a whale that is surely another."""
import csv
import sys

import numpy as np

import after as A
import who as W


def line(lab, T, week, c, end="\n"):
    m = np.isfinite(T[:, c]).all(1)
    v, q, _, k = W.fit(T[m, 1], T[m][:, c], week[m])
    print(f"  {lab:58s} " + ", ".join(W.text(x, y) for x, y in zip(v, q.T)) + f"  {m.sum()} whales, {k} weeks", end=end)


def quiet(name, d):
    """the pace less what goes with loudness: a line in signal to noise and in noise level, fitted on the season"""
    r = [x for x in csv.DictReader(open(W.HERE.parent / "aeon" / W.PACE[name][0])) if x["station_day"][:-8] == W.PACE[name][1]]
    X = np.array([(float(x["snr"]), float(x["noise"])) for x in r])
    near = abs(d["t"][:, None] - d["t"]) < W.USUAL
    X = X - near @ X / near.sum(1)[:, None]
    ok = np.isfinite(X).all(1)
    b = np.linalg.lstsq(X[ok], d["z"][ok], rcond=None)[0]
    print(f"  {name}: log pace rises by {b[0]:+.4f} for 1 dB, correlation {np.corrcoef(X[ok, 0], d['z'][ok])[0, 1]:+.2f}")
    return {**d, "z": d["z"] - X @ b}


def main(names):
    D = [W.load(n) for n in names]
    R = [W.relate(d) for d in D]
    T, week, _ = A.rows(D, R)
    print(" and ".join(names), "\n-- as planned")
    line("another whale alone", T, week, [3])
    line("own and another's", T, week, [2, 3])

    print("-- without each week in turn, the lowest and the highest")
    for lab, c in (("another whale alone", [3]), ("another's beside its own", [2, 3])):
        m = np.isfinite(T[:, c]).all(1)
        out = []
        for u in np.unique(week[m]):
            k = m & (week != u)
            v, q, *_ = W.fit(T[k, 1], T[k][:, c], week[k])
            out.append((v[-1], *q[:, -1], u, (m & (week == u)).sum()))
        out.sort()
        for o in (out[0], out[-1]):
            print(f"  {lab:28s} without week {o[3]:12s} ({o[4]} whales) {W.text(o[0], o[1:3])}")
        print(f"  {'':28s} lower end above 0 in {sum(o[1] > 0 for o in out)} of {len(out)}, upper end below 0.2 in {sum(o[2] < .2 for o in out)}")

    print("-- how often each verdict of rule 4 comes for a true share, others mixed among the foretold whales")
    m = np.isfinite(T[:, [2, 3]]).all(1)
    rng = np.random.default_rng(1)
    for share in (0, .05, .1, .15, .2, .25):
        n = np.zeros(3)
        for _ in range(400):
            x = rng.permutation(T[m, 3])
            q = W.fit(T[m, 1] + share * x, np.c_[T[m, 2], x], week[m], 200)[1][:, 1]
            n += q[0] > 0, q[0] <= 0 and q[1] < .2, q[0] <= 0 and q[1] >= .2
        print(f"  true share {share:.2f}: adds {n[0] / 400:.0%}, little or nothing {n[1] / 400:.0%}, open {n[2] / 400:.0%}")

    print("-- loudness taken out of every pace")
    Q = [quiet(n, d) for n, d in zip(names, D)]
    t, w, _ = A.rows(Q, R)
    line("another whale alone", t, w, [3])
    line("own and another's", t, w, [2, 3])

    print("-- usual pace without the whale's own recording and its hour, the past only")
    P = []
    for d in D:
        back = d["t"][:, None] - d["t"]
        k = (back > 3) & (back < 2 * W.USUAL)
        with np.errstate(all="ignore"):
            P.append({**d, "z": np.where(k.sum(1) >= 5, d["pace"] - k @ d["pace"] / k.sum(1), np.nan)})
    U = [[] for _ in range(2)]
    for d, r in zip(P, R):
        i, j, dt, one, kind = r
        ok = np.isfinite(d["z"][i]) & np.isfinite(d["z"][j])
        t = W.targets(d, tuple(x[ok] for x in r))
        U[0].append(t)
        U[1].append(d["week"][t[:, 0].astype(int)])
    U = [np.concatenate(x) for x in U]
    line("another whale alone", *U, [3])
    line("own and another's", *U, [2, 3])

    print("-- pairs with one spacing, one recording: every pair, as the words of the plan have it, and pairs more than 12 degrees apart, as scored")
    dt, one, kind = (np.concatenate([r[k] for r in R]) for k in (2, 3, 4))
    wk = np.concatenate([d["week"][r[0]] for d, r in zip(D, R)])
    apart = np.concatenate([abs((d["bearing"][r[0]] - d["bearing"][r[1]] + 180) % 360 - 180) for d, r in zip(D, R)])
    v, b, _ = W.share(kind, ~one & (dt > .2) & (dt < 1.5), wk)
    for lab, k in (("every pair", one), ("more than 12 degrees apart", one & (apart > 12))):
        a, c, n = W.share(kind, k, wk)
        print(f"  {lab:28s} {a:.1%} of {n}, 12 to 90 minutes apart more by {W.text(100 * (v - a), 100 * np.percentile(b - c, [2.5, 97.5]))} points")


if __name__ == "__main__":
    main(sys.argv[1:])
