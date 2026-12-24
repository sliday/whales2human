#!/usr/bin/env python3
"""Audit of T-1443: input corrections and an interval for the copy rate. Plan: plan.md.

python3 -I audit.py RETAGGED.csv --check   method on planted answers only, prints no real result
python3 -I audit.py RETAGGED.csv --score   corrected rescore and interval
Standard library only.
"""
import collections, csv, hashlib, importlib.util, pathlib, random, sys
from concurrent.futures import ProcessPoolExecutor

HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("t1443", HERE.parent / "wearer_heard_type.py")
T = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T)
DEP = HERE.parent / "behaviour-labels" / "deployments.csv"
DEP_SHA = "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"
GRID = [i / 50 for i in range(46)]          # copy rates 0 to .90


def same(a, b):
    return a["n"] == b["n"] and all(abs(x - y) <= .002 for x, y in zip(a["ici"], b["ici"]))


def opportunities(rows):
    """T-1443's frozen rule, keeping the three rows P, H, X, with the reasons to exclude each case."""
    raw = DEP.read_bytes()
    if hashlib.sha256(raw).hexdigest() != DEP_SHA:
        sys.exit("deployment table checksum mismatch")
    wear_time = {}
    for d in csv.DictReader(raw.decode().splitlines()):
        yy, tag = d["tag"][2:].split("_")
        wear_time["20" + yy, "sw" + tag] = float(d["on_whale_s"]), float(d["off_whale_s"])
    gmap, out = T.groups(rows), []
    for tag in sorted({r["tag"] for r in rows}):
        rs = sorted((r for r in rows if r["tag"] == tag), key=lambda r: r["t0"])
        W, O = [r for r in rs if r["wear"]], [r for r in rs if not r["wear"]]
        for P, X in zip(W, W[1:]):
            end, s = P["t0"] + P["dur"], X["t0"]
            if not 1 <= s - end <= 20:
                continue
            heard = [o for o in O if o["t0"] > end and o["t0"] + o["dur"] <= s - .5]
            if not heard or any(o["t0"] < s and o["t0"] + o["dur"] > s - .5 for o in O):
                continue
            H = heard[-1]
            if None in (P["typ"], H["typ"], X["typ"]):
                continue
            plc = [o for o in O if s < o["t0"] <= s + 10]
            why = set()
            on, off = wear_time.get((X["date"][-4:], tag), (None, None))
            if on is None:
                why.add("no attachment record")
            elif P["t0"] < on or X["t0"] + X["dur"] > off:
                why.add("tag not on whale")
            if any(T.shared_with_other_wearer(rows, r) for r in (P, X)):
                why.add("wearer coda credited to two wearers")
            if any(same(H, w) and abs(H["t0"] - w["t0"]) <= 2 for w in W):
                why.add("heard coda is a copy of a wearer row")
            known = {o["tag"] for o in rows if o["wear"] and o["tag"] != tag
                     and o["date"] == H["date"] and same(H, o)}
            out.append(dict(tag=tag, grp=gmap[tag], P=P["typ"], H=H["typ"], X=X["typ"], t=s,
                            PL=plc[0]["typ"] if plc else None, why=why, known=bool(known)))
    return out


def strata(opp, by_p):
    d = collections.defaultdict(list)
    for i, o in enumerate(opp):
        d[(o["tag"], o["P"]) if by_p else o["tag"]].append(i)
    return list(d.values())


def excess(X, H, st):
    """Matches of X and H above the exact mean when H is shuffled inside each stratum."""
    s = 0.0
    for idx in st:
        a, b = collections.Counter(X[i] for i in idx), collections.Counter(H[i] for i in idx)
        s += sum(X[i] == H[i] for i in idx) - sum(a[c] * b[c] for c in a) / len(idx)
    return s


def plant(X, H, st, q, rng):
    """Break any real link by shuffling H inside strata, then copy H into X at rate q."""
    H2 = list(H)
    for idx in st:
        v = [H[i] for i in idx]
        rng.shuffle(v)
        for i, h in zip(idx, v):
            H2[i] = h
    return [h if rng.random() < q else x for x, h in zip(X, H2)], H2


def tail(X, H, st, q, obs, n, rng):
    """Share of planted tables whose excess is at or below / at or above the observed one."""
    lo = hi = 0
    for _ in range(n):
        e = excess(*plant(X, H, st, q, rng), st)
        lo += e <= obs + 1e-9
        hi += e >= obs - 1e-9
    return (lo + 1) / (n + 1), (hi + 1) / (n + 1)


def upper(X, H, st, n, rng, level=.05):
    """Largest copy rate on GRID not rejected at one-sided 5% (bisection, tail falls with q)."""
    obs, a, b = excess(X, H, st), 0, len(GRID) - 1
    if tail(X, H, st, GRID[b], obs, n, rng)[0] > level:
        return GRID[b]
    if tail(X, H, st, 0, obs, n, rng)[0] <= level:
        return 0.0
    while b - a > 1:
        m = (a + b) // 2
        if tail(X, H, st, GRID[m], obs, n, rng)[0] > level:
            a = m
        else:
            b = m
    return GRID[b]                          # first rejected rate, so the bound errs upward


def cover(job):
    X, H, st, q, seed, runs = job
    rng, ok, below = random.Random(seed), 0, 0
    for _ in range(runs):
        x, h = plant(X, H, st, q, rng)
        u = upper(x, h, st, 200, rng)
        ok += u >= q
        below += u < .30
    return ok, below, runs


def corrected(opp):
    return [o for o in opp if not o["why"]]


def main():
    opp = opportunities(T.load(sys.argv[1]))
    if len(opp) != 155:
        sys.exit("T-1443 selection not reproduced")
    good = corrected(opp)
    print("opportunities", len(opp), "kept", len(good), "groups", len({o["grp"] for o in good}))
    print("excluded for", dict(collections.Counter(w for o in opp for w in o["why"])))
    X, H = [o["X"] for o in good], [o["H"] for o in good]
    if "--check" in sys.argv:
        for by_p in (True, False):
            st = strata(good, by_p)
            print("strata", "tag and own last type" if by_p else "tag", len(st))
            qs, k = (0, .1, .2, .3, .4), 4
            jobs = [(X, H, st, q, 1000 * j + int(q * 100), 100) for q in qs for j in range(k)]
            with ProcessPoolExecutor(8) as ex:
                res = list(ex.map(cover, jobs))
            for a, q in enumerate(qs):
                part = res[a * k:(a + 1) * k]
                n = sum(r[2] for r in part)
                print(f"  planted {q:.2f}: bound at or above it {sum(r[0] for r in part)}/{n}, "
                      f"bound below .30 {sum(r[1] for r in part)}/{n}")
        return
    print("\n1. Frozen T-1443 rule on the corrected cases")
    pooled, p, npos, nbig = T.report(good, "H", 2000, 20261222)
    plc = [o for o in good if o["PL"] is not None]
    pl, _, _ = T.gains(plc, "PL")
    real, _, _ = T.gains(plc, "H")
    print(f"   real {real:+.5f} against placebo {pl:+.5f} on {len(plc)}")
    print("   VERDICT", "FAIL" if pooled <= 0 or p > .20 else "SUPPORT" if p <= .05 and
          npos * 3 >= 2 * nbig and real > pl else "INCONCLUSIVE")
    print("\n2. Copy rate, one-sided 95% upper bound (first rejected rate, steps of .02)")
    sets = [("corrected", good), ("all 155", opp)]
    sets += [("without group of " + ",".join(sorted({o["tag"] for o in good if o["grp"] == g})),
              [o for o in good if o["grp"] != g]) for g in sorted({o["grp"] for o in good})]
    for by_p in (True, False):
        print("  shuffled inside", "tag and own last type (primary)" if by_p else "tag (second)")
        for name, s in sets:
            x, h, st = [o["X"] for o in s], [o["H"] for o in s], strata(s, by_p)
            rng, obs = random.Random(1443), excess(x, h, st)
            up = upper(x, h, st, 2000, rng)
            print(f"   {name}: n {len(s)}, X=H {sum(a == b for a, b in zip(x, h))}, excess {obs:+.2f}, "
                  f"p(copy) {tail(x, h, st, 0, obs, 2000, rng)[1]:.3f}, upper bound {up:.2f}")
    k = [o for o in good if o["known"]]
    print("\n3. Heard caller is another tagged whale:", len(k), "cases,",
          sum(o["X"] == o["H"] for o in k), "match, tags", dict(collections.Counter(o["tag"] for o in k)))


if __name__ == "__main__":
    main()
