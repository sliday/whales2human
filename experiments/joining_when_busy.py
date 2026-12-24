"""Do whales join in less when other whales are already calling?

Implements experiments/joining-when-busy-plan.md. Needs Python 3.11+ and numpy.

    python3 -s -E experiments/joining_when_busy.py "$D" power [--studies 2000] [--procs 8]   # before the score
    python3 -s -E experiments/joining_when_busy.py "$D" score [--studies 2000]
    python3 -s -E experiments/joining_when_busy.py "$D" checks
    python3 -s -E experiments/joining_when_busy.py "$D" pooled --studies 300   # post hoc, not in the plan

D holds S01/DominicaCodas.csv and S19A/dswp-2014-2016-retagged-maor-2025.csv. join_cycle.py checks
both files and builds the silences, risk sets and T-548's covariates. The fit is the Cox class of
lead_placebo_interval.py. Both are used unchanged.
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

J = module("join_cycle")
SEED, BIG, SIZE, CUE_SD = 20261225, "2015-03-02", -0.53, 0.6
T = {1: 12.706205, 2: 4.302653, 3: 3.182446, 4: 2.776445, 5: 2.570582, 6: 2.446912, 7: 2.364624, 8: 2.306004,
     9: 2.262157, 10: 2.228139, 11: 2.200985, 12: 2.178813, 13: 2.160369, 14: 2.144787, 15: 2.131450}
NAMES = ("z", "c", "w", "o", "q", "b", "own", "voices", "all", "late")


class Data:
    """One row per silence compared at each start, the silence that ended first in its set."""

    def __init__(self, root, drop_near=False):
        rows = J.load(root, J.manifest())
        date = J.tag_dates(rows)
        flagged = J.flag_duplicates(rows, date)
        if drop_near:
            cls = J.ipi_classes(rows, J.signatures(rows, flagged))
            rows = J.without(rows, {k for k, c in cls.items() if c == "near"})
        r = J.quick(rows, date, flagged, stratum="voice")
        ivs, others = r["ivs"], r["O_idx"]
        wearer = {t: J.wearer_index(c["group"], flagged) for t, c in r["ctx"].items()}
        whale = {}
        with open(root / "S19A/dswp-2014-2016-retagged-maor-2025.csv", newline="", encoding="utf-8-sig") as f:
            for x in csv.DictReader(f):
                if x["Focal"].strip() == "1.0":
                    whale.setdefault(x["Tag"], x["IDN"].strip())
        out, sets, lab = [], [], []
        n = J.count_in
        for i, risk, e in r["rs"]:
            if len(risk) < 2:
                continue                   # a start with nothing to compare says nothing
            tag, voice = ivs[i]["tag"], ivs[i]["voice"]
            (won, wen), (oon, per) = wearer[tag], others[tag]
            mine = per.get(voice, [])
            for j in [i] + [k for k in risk if k != i]:
                t = ivs[j]["E"] + e
                a, z = t - J.HORIZON, t - J.CUE
                every, own = n(oon, a, z), n(mine, a, z)
                heard = sum(1 for k, x in per.items() if k != voice and n(x, a, z))
                out.append(J.covariates(t, voice, won, wen, oon, per)
                           + (math.log1p(every - own), math.log1p(own), heard, math.log1p(every),
                              1 if n(won, t - 4 * J.CUE, t - 3 * J.CUE) else 0))
                sets.append(len(lab))
            lab.append((ivs[i]["date"], whale[tag], str(voice)))
        self.v = dict(zip(NAMES, np.array(out, float).T))
        self.set = np.array(sets)
        self.date, self.whale, self.voice = (np.array(x) for x in zip(*lab))
        self.weight = 1 / np.bincount(self.set)[self.set]

    def keep(self, mask):
        d = object.__new__(Data)
        on = mask[self.set]
        d.v = {k: x[on] for k, x in self.v.items()}
        d.set = np.unique(self.set[on], return_inverse=True)[1]
        d.date, d.whale, d.voice = self.date[mask], self.whale[mask], self.voice[mask]
        d.weight = self.weight[on]
        return d

    def slope(self, name="b", cue="z", by="date"):
        """cue x (measure - its mean after a cue in the same day), from counts alone."""
        z, x, lab = self.v[cue], self.v[name], getattr(self, by)[self.set]
        out = np.zeros(len(x))
        for g in np.unique(lab):
            k = (lab == g) & (z > 0)
            if k.any():
                out[k] = x[k] - np.average(x[k], weights=self.weight[k])
        return out

    def cox(self, columns, lam=1.0, second=None):
        X = np.column_stack(columns)
        cut = np.flatnonzero(np.r_[True, self.set[1:] != self.set[:-1]])[1:]
        M = L.Cox([(None, s.tolist()) for s in np.split(X, cut)], list(self.date),
                  list(self.whale if second is None else second), lam)
        # a group speaks about the slope only if its first column varies
        M.speaks = []
        for names, g, _ in M.groups:
            M.speaks.append(np.array([np.ptp(X[(g[self.set] == k), 0]) > 1e-9 for k in range(len(names))]))
        return M

    def main(self, **kw):
        return self.cox([self.slope()] + [self.v[k] for k in ("z", "c", "w", "b", "q")], **kw)


def held(M, value, b):
    """Fit with the slope held at value."""
    b = b.copy()
    b[0] = value
    for _ in range(100):
        _, mean, cov = M.parts(b)
        H = cov.sum(0) + M.lam * np.eye(M.p)
        step = np.linalg.solve(H[1:, 1:], ((M.obs - mean).sum(0) - M.lam * b)[1:])
        b[1:] += step
        if np.abs(step).max() < 1e-9:
            return b
    raise RuntimeError("no convergence")


def left_out(M, obs, b, which):
    """The slope without each group, from full Newton steps for all groups at once."""
    names, g, own = M.groups[which]
    k, p = len(names), M.p
    use = (g[:, None] != np.arange(k)).astype(float)
    want = obs.T @ use
    B = np.repeat(b[:, None], k, 1)
    for _ in range(60):
        w = M.m[:, None] * np.exp(M.X @ B)
        w /= np.add.reduceat(w, M.at)[M.ev]
        w[own] = 0
        G = want - M.X.T @ w - M.lam * B
        H = (M.outer.T @ w).T.reshape(k, p, p) + M.lam * np.eye(p)
        E = np.stack([np.add.reduceat(w * M.X[:, i, None], M.at) for i in range(p)])
        H -= np.einsum("isk,jsk->kij", E, E)
        step = np.linalg.solve(H, G.T[:, :, None])[:, :, 0].T
        B += step
        if np.abs(step).max() < 1e-6:
            return B[0]
    raise RuntimeError("no convergence")


def errors(M, obs, b):
    """Independent starts, date sandwich, date jackknife, second jackknife."""
    _, mean, cov = M.parts(b)
    A = np.linalg.inv(cov.sum(0) + M.lam * np.eye(M.p))[0]
    names, g, _ = M.groups[0]
    s = np.array([((obs - mean)[g == k].sum(0)) @ A for k in range(len(names))])
    n = max(2, int(M.speaks[0].sum()))
    jack = [L.jack_se(left_out(M, obs, b, w)[M.speaks[w]]) for w in (0, 1)]
    cov_all = np.linalg.inv(cov.sum(0) + M.lam * np.eye(M.p))
    return math.sqrt(cov_all[0, 0]), math.sqrt((s @ s) * n / (n - 1)), jack[0], jack[1]


def t_of(M, which):
    return T[max(1, int(M.speaks[which].sum()) - 1)]


def profile(M, b):
    top, ends = M.value(b), []
    for s in (-1, 1):
        x, y = b[0], b[0] + 4 * s
        for _ in range(32):
            mid = (x + y) / 2
            x, y = (mid, y) if top - M.value(held(M, mid, b)) < 1.920729 else (x, mid)
        ends.append((x + y) / 2)
    return tuple(ends)


def report(title, M, dates=True, show=False, voices=False):
    b = M.fit(M.obs)
    e = errors(M, M.obs, b)
    R = {"profile": profile(M, b)}
    if dates:
        R["date sandwich, t"] = (b[0] - t_of(M, 0) * e[1], b[0] + t_of(M, 0) * e[1])
        R["date jackknife, t"] = (b[0] - t_of(M, 0) * e[2], b[0] + t_of(M, 0) * e[2])
    if M.speaks[1].sum() > 1:
        R["voice jackknife, t" if voices else "wearer jackknife, t"] = (b[0] - t_of(M, 1) * e[3], b[0] + t_of(M, 1) * e[3])
    wide = max(R, key=lambda k: R[k][1] - R[k][0])
    print(f"{title}: slope {b[0]:+.4f}, widest range {R[wide][0]:+.3f} to {R[wide][1]:+.3f} ({wide})", flush=True)
    if show:
        print("  coefficients", " ".join(f"{x:+.4f}" for x in b))
        print(f"  errors: starts {e[0]:.4f}, date sandwich {e[1]:.4f}, date jackknife {e[2]:.4f}, wearer jackknife {e[3]:.4f}")
        print(f"  dates that speak {int(M.speaks[0].sum())} of {len(M.speaks[0])}, wearers {int(M.speaks[1].sum())} of {len(M.speaks[1])}")
        for k, (x, y) in R.items():
            print(f"  {k:20s} {x:+.4f} to {y:+.4f}")
    return b, e, R[wide]


_S = {}


def simulate(job):
    world, level, sd, slope, first, count = job
    M, b0 = _S["M"], _S["b0"].copy()
    b0[0] = slope
    names, g, _ = M.groups[level]
    out = []
    for s in range(first, first + count):
        rng = np.random.default_rng([SEED, world, s])
        u = rng.standard_normal((2, len(names)))
        eta = M.X @ b0 + np.log(M.m) + CUE_SD * u[0][g][M.ev] * M.X[:, 1] + sd * u[1][g][M.ev] * M.X[:, 0]
        z = eta - np.log(rng.exponential(size=len(eta)))
        obs = M.X[np.flatnonzero(z == np.maximum.reduceat(z, M.at)[M.ev])]
        b = M.fit(obs, b0)
        out.append((b[0], *errors(M, obs, b)))
    return out


def worlds(pool, world, level, sd, slope, n):
    jobs = [(world, level, sd, slope, k, min(20, n - k)) for k in range(0, n, 20)]
    return np.array([x for part in pool.imap(simulate, jobs) for x in part])


def ends(M, r):
    """The widest range of every study, with ±1.96 independent-start errors for the profile."""
    half = np.max([1.96 * r[:, 1], t_of(M, 0) * r[:, 2], t_of(M, 0) * r[:, 3], t_of(M, 1) * r[:, 4]], 0)
    return r[:, 0] - half, r[:, 0] + half


def pooled(root, d, a):
    """Post hoc: all 14 days, each centred by itself, and attempts to break the result."""
    v, M = d.v, d.main()
    rest = [v[k] for k in ("z", "c", "w", "b", "q")]
    b, _, _ = report("all 14 days", M, show=True)
    report("without the suspicious calls", Data(root, drop_near=True).main())
    for k in ("voices", "all"):
        report(f"busy measured as {k}", d.cox([d.slope(k), v["z"], v["c"], v["w"], v[k], v["q"]]))
    report("centred by voice", d.cox([d.slope(by="voice")] + rest))
    report("wearer start 3 to 4 s before", d.cox([d.slope(cue="late"), v["late"]] + rest))
    _S.update(M=M, b0=held(M, 0.0, np.zeros(M.p)))
    with mp.get_context("fork").Pool(a.procs) as pool:
        for level, name in enumerate(("days differ", "wearers differ")):
            for sd in (0.0, 0.3):
                r = worlds(pool, 300 + 2 * level + (sd > 0), level, sd, 0.0, a.studies)
                print(f"no slope, {name}, slope SD {sd}: a slope this low in {100 * (r[:, 0] <= b[0]).mean():.1f}%, "
                      f"range below 0 in {100 * (ends(M, r)[1] < 0).mean():.1f}%", flush=True)


def gate(full):
    keep = [full.v[k] for k in ("z", "c", "w", "o", "q")]
    a = math.exp(full.cox(keep).fit(full.cox(keep).obs)[0])
    d = full.keep(full.date != BIG)
    M = d.cox([d.v[k] for k in ("z", "c", "w", "o", "q")])
    b = math.exp(M.fit(M.obs)[0])
    print(f"gate: T-548 {a:.4f}, without {BIG} {b:.2f}, starts with a comparison {len(full.date)} and {len(d.date)}")
    if f"{a:.4f} {b:.2f} {len(full.date)}" != "1.9233 2.65 1540":
        sys.exit("GATE FAILED")
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", type=Path)
    ap.add_argument("step", choices=("power", "score", "checks", "pooled"))
    ap.add_argument("--studies", type=int, default=2000)
    ap.add_argument("--procs", type=int, default=8)
    a = ap.parse_args()
    full = Data(a.root)
    d = gate(full)
    M = d.main()
    big = full.keep(full.date == BIG)
    after = [np.average(x.v["b"][x.v["z"] > 0], weights=x.weight[x.v["z"] > 0]) for x in (big, d)]
    print(f"mean b after a wearer start: {after[0]:.3f} on {BIG}, {after[1]:.3f} on the other days, "
          f"slope that explains it {math.log(1.52 / 2.65) / (after[0] - after[1]):.2f}")
    b0 = held(M, 0.0, np.zeros(M.p))
    _S.update(M=M, b0=b0)
    levels = ("days differ", "wearers differ")
    if a.step == "pooled":
        pooled(a.root, full, a)
        return
    if a.step == "power":
        print(f"dates that speak {int(M.speaks[0].sum())}, wearers {int(M.speaks[1].sum())}; {a.studies} studies per world")
        with mp.get_context("fork").Pool(a.procs) as pool:
            k = 0
            for level, name in enumerate(levels):
                for sd in (0.0, 0.3):
                    null = worlds(pool, k, level, sd, 0.0, a.studies)
                    hit = worlds(pool, k + 1, level, sd, SIZE, a.studies)
                    k += 2
                    crit = [np.quantile(null[:, 0] / null[:, c], .025) for c in (3, 4)]
                    lo, hi = ends(M, null)
                    l2, h2 = ends(M, hit)
                    also = (h2 < 0) & (hit[:, 0] / hit[:, 3] <= crit[0]) & (hit[:, 0] / hit[:, 4] <= crit[1])
                    print(f"{name}, slope SD {sd}: no slope, spread {null[:, 0].std(ddof=1):.3f}, range below 0 in {100 * (hi < 0).mean():.1f}%, "
                          f"excludes {SIZE} in {100 * (lo > SIZE).mean():.1f}%", flush=True)
                    print(f"    slope {SIZE} planted: mean {hit[:, 0].mean():+.3f}, range below 0 in {100 * (h2 < 0).mean():.1f}%, "
                          f"and p at most .025 in {100 * also.mean():.1f}%, wrongly excluded in {100 * (l2 > SIZE).mean():.1f}%", flush=True)
        return
    if a.step == "score":
        b, e, (lo, hi) = report("13 days", M, show=True)
        with mp.get_context("fork").Pool(a.procs) as pool:
            grid = [k / 10 for k in range(16)]
            means = [worlds(pool, 100 + k, 0, s, 0.0, 200)[:, 3].mean() for k, s in enumerate(grid)]
            sd = grid[int(np.argmin([abs(x - e[2]) for x in means]))]
            print("mean date-jackknife error by slope SD:", ", ".join(f"{s} {x:.3f}" for s, x in zip(grid, means)))
            print(f"slope SD used: {sd}")
            ps = []
            for level, name in enumerate(levels):
                r = worlds(pool, 200 + level, level, sd, 0.0, a.studies)
                p = [float((r[:, 0] / r[:, c] <= b[0] / e[c - 1]).mean()) for c in (3, 4)]
                ps += p
                print(f"no slope, {name}: spread {r[:, 0].std(ddof=1):.3f}, range below 0 in {100 * (ends(M, r)[1] < 0).mean():.1f}%, "
                      f"calibrated p by date {p[0]:.4f}, by wearer {p[1]:.4f}")
        first = "range below 0" if hi < 0 else "OPPOSITE" if lo > 0 else "NOT SHOWN"
        if hi < 0:
            first += ", all p at most .025: SUPPORTED if check 1 agrees" if max(ps) <= .025 else ", but p too large: NOT SHOWN"
        print(f"\nANSWER 1, joining falls when others are busy: {first}")
        print(f"ANSWER 2, this can explain 2 March: {'EXCLUDED' if lo > SIZE else 'NOT EXCLUDED'}")
        return

    v = d.v
    rest = [v[k] for k in ("z", "c", "w", "b", "q")]
    report("main", M)
    near = Data(a.root, drop_near=True)
    report("1. without the suspicious calls", near.keep(near.date != BIG).main())
    three = d.cox([d.slope(), d.slope("own"), d.slope("w")] + rest + [v["own"]])
    b, _, _ = report("2. with the slopes for own and wearer's rate", three)
    print(f"     own rate {b[1]:+.4f}, wearer's rate {b[2]:+.4f}")
    for k in ("voices", "all"):
        report(f"3. busy measured as {k}", d.cox([d.slope(k), v["z"], v["c"], v["w"], v[k], v["q"]]))
    days = [v["z"] * (d.date[d.set] == g) for g in np.unique(d.date)]
    report("4. one cue coefficient per day", d.cox([d.slope()] + days + rest[1:]))
    report("4. centred by voice", d.cox([d.slope(by="voice")] + rest))
    report("5. without 2015-03-26", d.keep(d.date != "2015-03-26").main())
    report("6. penalty 0.01", d.main(lam=0.01))
    report("7. wearer start 3 to 4 s before", d.cox([d.slope(cue="late"), v["late"]] + rest))
    for title, x in (("13 days", d), (BIG, big)):
        for name, on in (("no other call", x.v["b"] == 0), ("one or two", (x.v["b"] > 0) & (x.v["b"] < math.log(3.5))),
                         ("three or more", x.v["b"] > math.log(3.5))):
            cue = x.v["z"] * on
            first = np.r_[True, x.set[1:] != x.set[:-1]]
            O, E = cue[first].sum(), (cue * x.weight).sum()
            print(f"8. {title}, {name:14s}: joins {int(O):3d}, expected {E:7.2f}, ratio {O / E if E else float('nan'):.2f}; "
                  f"all starts {int(on[first].sum())}")
    report(f"9. inside {BIG}, one wearer", big.main(second=list(big.voice)), dates=False, voices=True)


if __name__ == "__main__":
    main()
