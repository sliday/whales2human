"""Do T-465's and T-548's ranges still exclude "no effect" with whole whales left out?

Implements experiments/one-whale-ranges-plan.md. Needs Python 3.11+ and numpy.

    python3 -s -E experiments/one_whale_ranges.py "$D" T-465 [--studies 2000] [--procs 6]
    python3 -s -E experiments/one_whale_ranges.py "$D" T-548
    python3 -s -E experiments/one_whale_ranges.py "$D" T-548-tag       # reported, does not decide
    ... --null --studies 1000 with --lam 0 | --drop 2015-03-02 | --tau 0.4      # attempts to break it

D holds S01/DominicaCodas.csv and S19A/dswp-2014-2016-retagged-maor-2025.csv. The published
programs own_cycle.py and join_cycle.py check both files and build every silence, risk set and
covariate. The fit is the Cox class of lead_placebo_interval.py, unchanged.
"""
import argparse
import csv
import importlib.util
import math
import multiprocessing as mp
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def module(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


L = module("lead_placebo_interval")        # sets one thread per process, then loads numpy
import numpy as np  # noqa: E402

SEED, Z = 20261224, 1.96
T = {5: 2.570582, 6: 2.446912, 7: 2.364624, 8: 2.306004, 9: 2.262157, 10: 2.228139,
     11: 2.200985, 12: 2.178813, 13: 2.160369, 14: 2.144787}      # Student t, 97.5%
GATE = {"T-465": (959, "0.7809", "0.6332", "0.9632"), "T-548": (1617, "1.9233", "1.0288", "3.5954"),
        "T-548-tag": (1617, "2.0373", "1.1849", "3.5031")}


def build(root, which):
    """Risk sets as (tag, [covariates, the observed start first]), dates and wearers."""
    P = module("own_cycle" if which == "T-465" else "join_cycle")
    rows = P.load(root, P.manifest())
    date = P.tag_dates(rows)
    flagged = P.flag_duplicates(rows, date)
    sets = []
    if which == "T-465":
        ivs, _, ctx = P.build(rows, date, flagged)
        rs = P.risk_sets(ivs)
        oth = {t: P.ends_index(c["group"]) for t, c in ctx.items()}
        own = {t: sorted(r["end"] for r in c["group"] if r["focal"] == 1 and r["complete"]
                         and r["line"] not in flagged) for t, c in ctx.items()}
        for (i, _, _), (_, X, pos) in zip(rs, P.design(ivs, rs, oth, own)):
            sets.append((ivs[i]["tag"], [X[pos]] + X[:pos] + X[pos + 1:]))
    else:
        r = P.quick(rows, date, flagged, stratum="tag" if which.endswith("tag") else "voice")
        for (i, _, _), (_, cnt, ev) in zip(r["rs"], r["D"]):
            rest = cnt.copy()
            rest[ev] -= 1
            sets.append((r["ivs"][i]["tag"], [ev] + list(rest.elements())))
    whale = {}
    with open(root / "S19A/dswp-2014-2016-retagged-maor-2025.csv", newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if r["Focal"].strip() == "1.0":
                whale.setdefault(r["Tag"], r["IDN"].strip())
    return sets, [date[s[0]] for s in sets], [whale[s[0]] for s in sets]


def linked(dates, whales):
    """One label for all starts joined by a shared date or wearer."""
    up = {}

    def top(x):
        while up.setdefault(x, x) != x:
            x = up[x]
        return x
    for d, w in zip(dates, whales):
        up[top(("d", d))] = top(("w", w))
    return [str(top(("d", d))) for d in dates]


def held(M, value, b):
    """Fit with the cue coefficient held at value."""
    b = b.copy()
    b[0] = value
    for _ in range(100):
        _, mean, cov = M.parts(b)
        g = (M.obs - mean).sum(0) - M.lam * b
        H = cov.sum(0) + M.lam * np.eye(M.p)
        step = np.linalg.solve(H[1:, 1:], g[1:])
        b[1:] += step
        if np.abs(step).max() < 1e-9:
            return b
    raise RuntimeError("no convergence")


def fit(M, obs, b0):
    """The Cox class's Newton fit. If it overshoots, as it rarely does in wide worlds, halve the steps."""
    try:
        with np.errstate(all="ignore"):
            return M.fit(obs, b0)
    except (RuntimeError, np.linalg.LinAlgError):
        pass

    def value(b):
        return (obs @ b).sum() - M.parts(b)[0].sum() - M.lam / 2 * b @ b
    b, now = b0.copy(), value(b0)
    for _ in range(200):
        _, mean, cov = M.parts(b)
        step = np.linalg.solve(cov.sum(0) + M.lam * np.eye(M.p), (obs - mean).sum(0) - M.lam * b)
        size = min(1.0, 1.0 / np.abs(step).max())
        while size > 1e-9 and value(b + size * step) < now - 1e-9:
            size /= 2
        b = b + size * step
        now = value(b)
        if np.abs(step).max() < 1e-6:
            return b
    raise RuntimeError("no convergence")


def left_out(M, obs, b, which):
    """The cue coefficient without each group. Full Newton steps, all groups at once.

    The Cox class holds the curvature fixed here, which fails in worlds with a wide spread.
    """
    names, g, own = M.groups[which]
    k, p = len(names), M.p
    use = (g[:, None] != np.arange(k)).astype(float)               # starts x groups
    want = obs.T @ use
    _, mean, cov = M.parts(b)
    G = want - mean.T @ use - M.lam * b[:, None]
    H = np.einsum("sij,sk->kij", cov, use) + M.lam * np.eye(p)
    B = b[:, None] + np.linalg.solve(H, G.T[:, :, None])[:, :, 0].T
    for _ in range(50):
        w = M.m[:, None] * np.exp(M.X @ B)
        w /= np.add.reduceat(w, M.at)[M.ev]
        w[own] = 0
        G = want - M.X.T @ w - M.lam * B
        H = (M.outer.T @ w).T.reshape(k, p, p) + M.lam * np.eye(p)
        for i in range(p):
            ei = np.add.reduceat(w * M.X[:, i, None], M.at)
            for j in range(i, p):
                ej = ei if i == j else np.add.reduceat(w * M.X[:, j, None], M.at)
                v = (ei * ej).sum(0)
                H[:, i, j] -= v
                if i != j:
                    H[:, j, i] -= v
        step = np.linalg.solve(H, G.T[:, :, None])[:, :, 0].T
        B += step
        if np.abs(step).max() < 1e-6:
            return B[0]
    raise RuntimeError("no convergence")


_S = {}


def simulate(job):
    world, level, tau, planted, first, count, short = job
    M, b0 = _S["M"], _S["b"] if planted else _S["b0"]
    names, g, _ = M.groups[level]
    out = []
    for s in range(first, first + count):
        rng = np.random.default_rng([SEED, world, s])
        eta = M.X @ b0 + np.log(M.m)
        if tau:
            eta += (tau * rng.standard_normal(len(names)))[g][M.ev] * M.X[:, 0]
        z = eta - np.log(rng.exponential(size=len(eta)))
        obs = M.X[np.flatnonzero(z == np.maximum.reduceat(z, M.at)[M.ev])]
        b = fit(M, obs, b0)
        out.append((b[0], L.jack_se(left_out(M, obs, b, 0)),
                    0.0 if short else L.jack_se(left_out(M, obs, b, 1))))
    return out


def spread(pool, world, level, tau, n, planted=False, short=False):
    jobs = [(world, level, tau, planted, k, min(20, n - k), short) for k in range(0, n, 20)]
    return np.array([x for part in pool.imap(simulate, jobs) for x in part])


def show(d, se, q):
    return f"{math.exp(d - q * se):.4f} to {math.exp(d + q * se):.4f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", type=Path)
    ap.add_argument("result", choices=GATE)
    ap.add_argument("--studies", type=int, default=2000)
    ap.add_argument("--procs", type=int, default=6)
    ap.add_argument("--tau", type=float, help="skip the matching and use this spread")
    ap.add_argument("--lam", type=float, default=1.0)
    ap.add_argument("--drop", help="leave out this date")
    ap.add_argument("--ranges", action="store_true", help="Part A only")
    ap.add_argument("--null", action="store_true", help="only the two worlds that decide")
    a = ap.parse_args()
    sets, dates, whales = build(a.root, a.result)
    M = L.Cox(sets, dates, whales)
    L.C = np.eye(M.p)[0]                   # the contrast is the cue coefficient itself
    b = M.fit(M.obs)
    sd = L.jack_se(left_out(M, M.obs, b, 0))
    got = (len(sets), *(f"{math.exp(b[0] + s * sd):.4f}" for s in (0, -Z, Z)))
    print(f"{a.result} gate:", *got)
    if got != GATE[a.result]:
        sys.exit("GATE FAILED")
    print("gate PASS")
    if a.drop or a.lam != 1:
        keep = [k for k, d in enumerate(dates) if d != a.drop]
        sets, dates, whales = ([x[k] for k in keep] for x in (sets, dates, whales))
        M = L.Cox(sets, dates, whales, a.lam)
        b = M.fit(M.obs)
        sd = L.jack_se(left_out(M, M.obs, b, 0))
        print(f"changed: penalty {a.lam}, without {a.drop}, {len(sets)} starts")
    d, sign = b[0], 1 if b[0] > 0 else -1
    left = left_out(M, M.obs, b, 1)
    sw = L.jack_se(left)
    td, tw = (T[len(M.groups[k][0]) - 1] for k in (0, 1))

    sm, ss = M.errors(M.obs, b)
    top, ends = M.value(b), []
    for s in (-1, 1):
        x, y = d, d + 2.5 * s
        for _ in range(30):
            mid = (x + y) / 2
            x, y = (mid, y) if top - M.value(held(M, mid, b)) < 1.92 else (x, mid)
        ends.append((x + y) / 2)
    ranges = {"profile": tuple(ends), "date sandwich, t": (d - td * ss, d + td * ss),
              "date jackknife, t": (d - td * sd, d + td * sd),
              "wearer jackknife, t": (d - tw * sw, d + tw * sw)}
    print(f"\nPart A, hazard ratio {math.exp(d):.4f}, coefficient {d:.6f}, "
          f"{len(M.groups[0][0])} dates, {len(M.groups[1][0])} wearers")
    print(f"  published, dates, 1.96   SE {sd:.4f}  {show(d, sd, Z)}")
    print(f"  wearers, 1.96            SE {sw:.4f}  {show(d, sw, Z)}")
    print(f"  independent starts       SE {sm:.4f}  {show(d, sm, Z)}")
    print(f"  date sandwich            SE {ss:.4f}")
    for k, (x, y) in ranges.items():
        print(f"  {k:24s}            {math.exp(x):.4f} to {math.exp(y):.4f}")
    G = L.Cox(sets, dates, linked(dates, whales), a.lam)
    sg, n = L.jack_se(left_out(G, G.obs, b, 1)), len(G.groups[1][0])
    print(f"  linked groups, t ({n})     SE {sg:.4f}  {show(d, sg, T[n - 1])}")
    order = np.argsort(sign * left)
    print("  weakest without wearer", ", ".join(f"{M.groups[1][0][k]} {math.exp(left[k]):.4f}" for k in order[:3]))
    wide = max(ranges, key=lambda k: ranges[k][1] - ranges[k][0])
    lo, hi = ranges[wide]
    out = lo > 0 or hi < 0
    print(f"replacement range: {wide}, {math.exp(lo):.4f} to {math.exp(hi):.4f}, "
          f"{'excludes' if out else 'INCLUDES'} 1")
    if a.ranges:
        return

    b0 = held(M, 0.0, b)
    _S.update(M=M, b0=b0, b=b)
    with mp.get_context("fork").Pool(a.procs) as pool:
        tau = a.tau
        if tau is None:
            grid = [k / 10 for k in range(16)]
            means = [spread(pool, 100 + k, 0, t, 200, short=True)[:, 1].mean() for k, t in enumerate(grid)]
            tau = grid[int(np.argmin([abs(x - sd) for x in means]))]
            print("mean date-jackknife error by spread:", ", ".join(f"{t} {x:.3f}" for t, x in zip(grid, means)))
        print(f"spread used: {tau}\n\nPart B, {a.studies} studies per world. Wrong in the claimed direction, 2.5% meant")
        ps = []
        rules = (("dates, 1.96 (published)", 1, Z), ("dates, t", 1, td), ("wearers, 1.96", 2, Z), ("wearers, t", 2, tw))
        for world, (name, level, t) in enumerate((("alike", 0, 0.0), ("dates differ", 0, tau), ("wearers differ", 1, tau))):
            if a.null and not world:
                continue
            r = spread(pool, world, level, t, a.studies)
            print(f"no effect, {name}: true spread {r[:, 0].std(ddof=1):.4f}, mean {r[:, 0].mean():+.4f}, "
                  f"mean error by date {r[:, 1].mean():.4f}, by wearer {r[:, 2].mean():.4f}")
            for label, k, q in rules:
                n = int((sign * r[:, 0] - q * r[:, k] > 0).sum())
                x, y = L.wilson(n, len(r))
                tail = ("  TOO MANY" if x > .04 else "  ADEQUATE" if y < .04 else "  UNRESOLVED") if k == 1 and q == Z else ""
                print(f"  {label:24s} {100 * n / len(r):5.2f}% ({100 * x:.2f} to {100 * y:.2f}){tail}")
            pd, pw = (float((sign * r[:, 0] / r[:, k] >= sign * d / s).mean()) for k, s in ((1, sd), (2, sw)))
            print(f"  calibrated p: by date {pd:.4f}, by wearer {pw:.4f}")
            if world:
                ps += [pd, pw]
        for world, (name, level) in enumerate(() if a.null else (("dates differ", 0), ("wearers differ", 1)), 10):
            r = spread(pool, world, level, tau, a.studies, planted=True)
            print(f"published effect planted, {name}: true spread {r[:, 0].std(ddof=1):.4f}, mean {r[:, 0].mean():+.4f}")
            for label, k, q in rules:
                hit = np.abs(r[:, 0] - d) <= q * r[:, k]
                print(f"  {label:24s} catches it {100 * hit.mean():5.1f}%, "
                      f"excludes 1 in {100 * (sign * r[:, 0] - q * r[:, k] > 0).mean():5.1f}%")
    verdict = "FALLS" if not out else "HOLDS" if max(ps) <= .025 else "FRAGILE"
    note = ", though all calibrated p are at most .025" if not out and max(ps) <= .025 else ""
    print(f"\nVERDICT {a.result}, 'the range excludes no effect': {verdict}{note} "
          f"(calibrated p {', '.join(f'{p:.4f}' for p in ps)})")


if __name__ == "__main__":
    main()
