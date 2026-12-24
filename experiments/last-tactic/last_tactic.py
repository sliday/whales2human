"""Is the last buzz of a dive Type B more often than the whale's state before it predicts? See plan.md.

python3 -I last_tactic.py worlds                 invented data only
python3 -I last_tactic.py counts RELEASE_FOLDER  who qualifies, no answer
python3 -I last_tactic.py realworlds RELEASE_FOLDER  real buzzes, invented types
python3 -I last_tactic.py score RELEASE_FOLDER   the answer
"""
import csv
import hashlib
import os
import sys
from collections import defaultdict
from multiprocessing import Pool

import numpy as np

FILES = {
    "data/dswp/buzz_events.csv": "69c6d1d6d615d947f16f199446d461ea818a8e12ec5cb0d04243f8f450e9bf2a",
    "results/dswp/buzz_events_labelled.csv": "390cceb2dd5bf21c4d41544200f6036419ca21ff27c7c35ec318c9fbd7cbcc74",
    "data/dswp/trajectory_index.csv": "441ccdbbab0d4a366d9880d16ede9486b8e693c8eaf6204dc189c78e42bb81c6",
}
NAMES = ["ln order", "time in dive", "depth", "depth below deepest earlier buzz",
         "vertical velocity before", "its square", "heading down before"]
WORLDS = 2000


# ---------------------------------------------------------------- the score
def logistic(a, y):
    """Newton steps, ridge 1e-6 per row on every coefficient."""
    ridge = 1e-6 * len(y)
    b = np.zeros(a.shape[1])
    for _ in range(100):
        p = 1 / (1 + np.exp(-np.clip(a @ b, -35, 35)))
        g = a.T @ (p - y) + ridge * b
        h = (a * (p * (1 - p))[:, None]).T @ a + ridge * np.eye(len(b))
        step = np.linalg.solve(h, g)
        size = np.abs(step).max()
        b -= step if size <= 5 else step * 5 / size
        if size < 1e-9:
            break
    else:
        raise RuntimeError("logistic fit did not settle")
    return b


def chance(a, b):
    return 1 / (1 + np.exp(-np.clip(a @ b, -35, 35)))


def design(unit, x):
    ids, code = np.unique(unit, return_inverse=True)
    z = np.empty((len(x), 0)) if x.shape[1] == 0 else (x - x.mean(0)) / x.std(0)
    return ids, code, np.c_[np.eye(len(ids))[code], z]


def signs(u):
    """Share of all sign patterns of u whose sum is at least the real sum. Exact."""
    def sums(v):
        s = np.zeros(1)
        for e in v:
            s = np.r_[s + e, s - e]
        return s
    left, right = sums(u[: len(u) // 2]), np.sort(sums(u[len(u) // 2:]))
    eps = 1e-9 * (1 + np.abs(u).sum())
    hits = len(right) - np.searchsorted(right, u.sum() - eps - left, "left")
    return hits.sum() / (len(left) * len(right))


def analyse(unit, last, y, x, exact=True):
    ids, code, a = design(unit, x)
    y = y.astype(float)
    l = last.astype(float)
    # link between ending and type, both cleared of the covariates
    p = chance(a, logistic(a, y))
    v = p * (1 - p)
    gamma = np.linalg.solve((a * v[:, None]).T @ a + 1e-9 * np.eye(a.shape[1]), a.T @ (v * l))
    u = np.bincount(code, (l - a @ gamma) * (y - p), len(ids))
    # size: observed minus expected B among last buzzes, rule fitted on the others
    e = chance(a[last], logistic(a[~last], y[~last]))
    d = np.bincount(code[last], y[last] - e, len(ids))
    n = np.bincount(code[last], None, len(ids))
    out = {"ids": ids, "u": u, "d": d, "n": n, "expected": e.sum(), "observed": y[last].sum(),
           "excess": d.sum() / n.sum(), "positive": int((u > 0).sum()),
           "loo": min((d.sum() - d[i]) / (n.sum() - n[i]) for i in range(len(ids)) if n[i] < n.sum())}
    if exact:
        out["p"] = signs(u)
    return out


def verdict(r, clean_excess=None):
    if (r["p"] <= .01 and r["excess"] >= .10 and r["positive"] >= 13 and r["loo"] >= .05
            and (clean_excess is None or clean_excess >= .05)):
        return "MORE THAN THE STATE BEFORE THE BUZZ EXPLAINS"
    if r["excess"] < .05 and r["p"] > .05:
        return "RESTATES DIVE PHASE"
    return "INCONCLUSIVE"


# ---------------------------------------------------------------- invented data
DIVES = [3, 4, 5, 6, 6, 7, 7, 7, 9, 9, 9, 9, 10, 14, 14, 18, 22, 24, 30, 30]


def invent(kind, plant, rng):
    """20 whales, 243 dives. Upward velocity is negative, as in the release."""
    rows = []
    for w, dives in enumerate(DIVES):
        own = rng.normal(0, .15)
        for _ in range(dives):
            n = int(np.clip(round(rng.normal(15, 5)), 3, 27))
            up = np.arange(n) >= n - min(rng.choice(4, p=[.25, .4, .25, .1]), n - 1)
            before = np.where(up, rng.normal(-1.2, .3, n), rng.normal(0, .6, n))
            after = np.where(up, rng.normal(-1.2, .3, n), rng.normal(0, .6, n))
            if kind == "turn":
                after[-1] = rng.normal(-1.4, .3)
            t = 550 + np.cumsum(rng.exponential(120, n))
            depth = rng.normal(700, 80) + rng.normal(0, 40, n) - 150 * np.cumsum(up)
            deepest = np.maximum.accumulate(np.r_[depth[0], depth[:-1]])
            speed = {"plain": 1.3, "phase": 1 + .5 * np.abs(before), "step": 1 + .8 * (before < -.8),
                     "turn": 1 + .25 * np.abs(before) + .25 * np.abs(after)}[kind]
            speed = speed + own + rng.normal(0, .35 if kind == "plain" else .3, n)
            rows.append(np.c_[np.full(n, w), np.arange(n) == n - 1, speed, rng.normal(0, 1, n),
                              np.log(np.arange(1, n + 1)), t / 1000, depth / 100, (depth - deepest) / 100,
                              before, before ** 2, before >= 0, after, after ** 2, after >= 0])
    m = np.vstack(rows)
    z = (m[:, 2] - m[:, 2].mean()) / m[:, 2].std() + m[:, 3] + plant * m[:, 1]
    keep = np.abs(z) >= .45
    m = m[keep]
    return m[:, 0].astype(int), m[:, 1] == 1, z[keep] > 0, m[:, 4:11], m[:, 4:14]


SETTINGS = [("type unrelated to phase", "plain", 0), ("phase drives both", "phase", 0),
            ("phase drives both, by a step", "step", 0), ("phase, and B goes with the end", "phase", .55),
            ("phase, and B goes with the end", "phase", .80), ("ascent begins during the buzz", "turn", 0)]


def one_world(job):
    s, i = job
    _, kind, plant = SETTINGS[s]
    unit, last, y, x, xx = invent(kind, plant, np.random.default_rng([20261224, s, i]))
    out = []
    for cov in (x, xx):
        r = analyse(unit, last, y, cov)
        out.append((r["excess"], r["p"], verdict(r)[0]))
    return out


def report(name, rows):
    ex = np.array([r[0] for r in rows])
    p = np.array([r[1] for r in rows])
    v = [r[2] for r in rows]
    print(f"{name:52s} excess {100 * ex.mean():+5.1f} points  p<=.05 {np.mean(p <= .05):.4f}  p<=.01 {np.mean(p <= .01):.4f}"
          f"  MORE {v.count('M') / len(v):.4f}  RESTATES {v.count('R') / len(v):.4f}  INCONCLUSIVE {v.count('I') / len(v):.4f}")


def worlds():
    print(f"invented data, {WORLDS} worlds each")
    with Pool() as pool:
        for s, (name, _, plant) in enumerate(SETTINGS):
            res = pool.map(one_world, [(s, i) for i in range(WORLDS)], chunksize=25)
            label = name + (f" (push {plant})" if plant else "")
            report(label, [r[0] for r in res])
            report("   the same, state after the buzz known too", [r[1] for r in res])


# ---------------------------------------------------------------- the release
def load(folder):
    for name, sha in FILES.items():
        got = hashlib.sha256(open(os.path.join(folder, name), "rb").read()).hexdigest()
        if got != sha:
            sys.exit(f"{name}: other version, SHA-256 {got}")
    read = lambda name: list(csv.DictReader(open(os.path.join(folder, name), newline="")))
    events, labelled, index = (read(n) for n in FILES)
    kind = {r["event_id"]: r["buzz_type"] for r in labelled}
    assert len(kind) == len(labelled) == len(events) and {r["event_id"] for r in events} == set(kind)
    assert set(kind.values()) <= {"A", "B", "?", ""}, set(kind.values())
    f = lambda r, c: float(r[c]) if r[c] not in ("", "nan", "NaN") else np.nan
    dives = defaultdict(list)
    for r in events:
        dives[r["deployment_id"], r["dive_id"]].append(r)
    seconds = {r["dive_id"]: (int(r["n_samples"]) / float(r["sampling_rate_hz"]), r["truncated"] == "True") for r in index}
    rows = []
    for (dep, dive), buzzes in sorted(dives.items()):
        buzzes.sort(key=lambda r: float(r["buzz_start_s"]))
        order = [int(float(r["buzz_order_in_dive"])) for r in buzzes]
        end = max(f(r, "buzz_end_s") for r in buzzes)
        clean = dive in seconds and not seconds[dive][1] and seconds[dive][0] - end >= 60
        deepest = None
        for k, r in enumerate(buzzes, 1):
            depth = f(r, "avg_depth_m")
            before, after = f(r, "pre_buzz_vertical_velocity_m_s"), f(r, "post_buzz_vertical_velocity_m_s")
            rows.append(dict(
                whale=r["individual_id"], dep=dep, dive=dive, type=kind[r["event_id"]], last=k == len(buzzes),
                terminal=np.isnan(f(r, "post_buzz_pause_s")), clean=clean, gaps=order != list(range(1, len(order) + 1)),
                ramp=f(r, "ramp_up_duration_s"), speed=f(r, "avg_speed_3d_m_s"),
                x=[np.log(k), f(r, "buzz_start_s") / 1000, depth / 100, 0 if deepest is None else (depth - deepest) / 100,
                   before, before ** 2, f(r, "vertical_direction_before") == 1],
                post=[after, after ** 2, f(r, "vertical_direction_after") == 1]))
            deepest = depth if deepest is None else max(deepest, depth)
    return rows


def arrays(rows, post=False, none=False, unit="whale", y=None):
    x = np.array([r["x"] + (r["post"] if post else []) for r in rows], float)
    assert np.isfinite(x).all()
    if none:
        x = x[:, :0]
    y = np.array([r["type"] == "B" for r in rows]) if y is None else y
    return np.array([r[unit] for r in rows]), np.array([r["last"] for r in rows]), y, x


def typed(rows):
    return [r for r in rows if r["type"] in ("A", "B")]


def counts(folder):
    rows = load(folder)
    t = typed(rows)
    whales = lambda q: len({r["whale"] for r in q})
    print(f"buzzes {len(rows)}, dives {len({(r['dep'], r['dive']) for r in rows})}, deployments {len({r['dep'] for r in rows})}, whales {whales(rows)}")
    print(f"with a type {len(t)}, among them last of their dive {sum(r['last'] for r in t)}")
    lasts = [r for r in rows if r["last"]]
    print(f"last buzzes {len(lasts)}, no later click before surfacing {sum(r['terminal'] for r in lasts)} (such buzzes in all {sum(r['terminal'] for r in rows)})")
    clean = [r for r in t if r["clean"]]
    print(f"clean dives {len({(r['dep'], r['dive']) for r in rows if r['clean']})}, typed last buzzes in them {sum(r['last'] for r in clean)}")
    print(f"dives with a gap in the buzz numbers {len({(r['dep'], r['dive']) for r in rows if r['gaps']})}")
    _, last, _, x = arrays(t)
    lo, hi = np.quantile(x[~last], [.01, .99], axis=0)
    out = (x[last] < lo) | (x[last] > hi)
    print("share of last buzzes outside the 1st to 99th percentile of the other buzzes:")
    for name, s in zip(NAMES, out.mean(0)):
        print(f"  {name:34s} {s:.2f}")
    print(f"  {'on at least one':34s} {out.any(1).mean():.2f}")


REAL = None


def real_world(job):
    push, i = job
    unit, last, p, x = REAL
    rng = np.random.default_rng([7, int(push * 100), i])
    odds = np.log(p / (1 - p)) + push * last
    r = analyse(unit, last, rng.random(len(p)) < 1 / (1 + np.exp(-odds)), x)
    return r["excess"], r["p"], verdict(r)[0]


def realworlds(folder):
    global REAL
    unit, last, y, x = arrays(typed(load(folder)))
    _, _, a = design(unit, x)
    REAL = unit, last, chance(a, logistic(a, y.astype(float))), x
    print(f"real buzzes, invented types, {WORLDS} worlds each; the clean-dive condition is not applied")
    with Pool() as pool:
        for push in (0, .5, .75):
            report(f"types drawn from the covariates, log-odds push {push}", pool.map(real_world, [(push, i) for i in range(WORLDS)], chunksize=25))


def line(name, r):
    p = f"  p {r['p']:.6f}" if "p" in r else ""
    print(f"{name:58s} last buzzes {r['n'].sum():3d}  B {r['observed']:4.0f}  expected {r['expected']:6.1f}  excess {100 * r['excess']:+5.1f} points"
          f"  lowest without one {100 * r['loo']:+5.1f}  positive {r['positive']}/{len(r['ids'])}{p}")


def score(folder):
    rows = load(folder)
    t = typed(rows)
    a_end, b_end = (sum(r["last"] for r in t if r["type"] == k) for k in "AB")
    a_all, b_all = (sum(r["type"] == k for r in t) for k in "AB")
    print(f"last of the dive among typed buzzes: A {a_end}/{a_all} = {a_end / a_all:.4f}, B {b_end}/{b_all} = {b_end / b_all:.4f}")
    line("whale only", analyse(*arrays(t, none=True)))
    main = analyse(*arrays(t))
    line("PRIMARY: state before the buzz", main)
    line("state before and after the buzz", analyse(*arrays(t, post=True)))
    clean = analyse(*arrays([r for r in t if r["clean"]]))
    line("clean dives only", clean)
    _, last, _, x = arrays(t)
    lo, hi = np.quantile(x[~last], [.01, .99], axis=0)
    edge = ((x[last] < lo) | (x[last] > hi)).mean(0).max()
    print("VERDICT:", "INCONCLUSIVE (last buzzes lie outside the range of the others)" if edge > .5 else verdict(main, clean["excess"]))
    print("\nwhale  last  B minus expected  link")
    for i in np.argsort(-main["n"]):
        print(f"{main['ids'][i]:6s} {main['n'][i]:4d}  {main['d'][i]:+6.2f}  {main['u'][i]:+6.2f}")
    refit = [analyse(*arrays([r for r in t if r["whale"] != w]), exact=False)["excess"] for w in main["ids"]]
    print(f"refitted without each whale: excess {100 * min(refit):+.1f} to {100 * max(refit):+.1f} points")
    print("\nfixed checks")
    line("dives without a gap in the buzz numbers", analyse(*arrays([r for r in t if not r["gaps"]])))
    full = [r for r in rows if np.isfinite(r["ramp"]) and np.isfinite(r["speed"])]
    ramp, speed = (np.array([r[k] for r in full]) for k in ("ramp", "speed"))
    rank = lambda v: np.array([(np.sum(v < q) + np.sum(v <= q) + 1) / 2 for q in v]) / len(v)
    line(f"every complete buzz ({len(full)}), nearer corner", analyse(*arrays(full, y=rank(ramp) + rank(speed) > 1 + 1 / len(full))))
    line("same buzzes, only: ramp-up above the median", analyse(*arrays(full, y=ramp > np.median(ramp))))
    line("same buzzes, only: speed above the median", analyse(*arrays(full, y=speed > np.median(speed))))
    dep = analyse(*arrays(t, unit="dep"), exact=False)
    rng = np.random.default_rng(34)
    hits = sum(int((rng.choice([-1., 1.], (100000, len(dep["u"]))) @ dep["u"] >= dep["u"].sum() - 1e-9).sum()) for _ in range(10))
    dep["p"] = (1 + hits) / 1000001
    line("deployment as the unit, 1,000,000 random patterns", dep)
    end = [dict(r, last=r["terminal"]) for r in t]
    line("no later click before surfacing, as the ending", analyse(*arrays(end), exact=False))


if __name__ == "__main__":
    {"worlds": worlds, "counts": lambda: counts(sys.argv[2]), "realworlds": lambda: realworlds(sys.argv[2]),
     "score": lambda: score(sys.argv[2])}[sys.argv[1]]()
