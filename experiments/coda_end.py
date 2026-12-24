"""Usage: python3 -I experiments/coda_end.py DATA_DIR [--gate | --power SIMS | --test] [--procs N]

Does a whale's next start depend on whether another whale's coda has ended, or only on how long ago it began?
Implements coda-end-plan.md. Starts of the other whale's codas are held fixed and their durations are shuffled among
neighbouring codas. DATA_DIR holds S19A/, S01/ and S04/*.xls, and the unchanged parents t929/ (#929's catch_up.py),
t738/, t465/ and t548/ (#548's join_cycle.py), all checked by SHA-256. Needs numpy and xlrd. Nothing is written.

--gate prints anchors, exposure and duration spread, --power simulates the plan's worlds, --test runs the self-tests,
and no flag prints the gate and then scores.
"""

import argparse
import hashlib
import importlib.util
import itertools
import math
import multiprocessing
from collections import Counter
from pathlib import Path

import numpy as np

CODE = {
    "t929/catch_up.py": "033ea4791ce1ed2bfedecbc108af9efe35aedd06d3c68dfc9449fad567188667",
    "t548/join_cycle.py": "4b59f0fab5757015fc63aab33c7fead3395b527a38f4bd8571b0a6b0cfbaef18",
}
EDGES = (0, 0.2, 0.4, 0.6, 0.8, 1, 1.2, 1.4, 1.6, 2, 2.5, 3, 4, 6)  # s since the latest cue coda began
CONTEXT = ((0, 6), (0, 0.6), (0.6, 1.2), (1.2, 2))  # lags over which the block's mean duration may matter
WINDOW, HISTORY, RECENT, HORIZON = 2.0, 60.0, 4.0, 60.0
LATE = 1.6  # s; at longer lags almost no coda is still running
DELAYS = (0, 0.15, 0.3)  # s a listener may need to notice that a coda is over
BLOCK, SHUFFLES, RIDGE, SEED = 10, 4999, 0.01, 20261222
JUST = 1e-6  # s; "strictly before" for times kept as floats
JOINING = 1.9  # #548's hazard ratio for starting within 1 s of the wearer's coda onset, one baseline per voice
EDGE_NAMES = ("end edge", "release edge")
WEARER, OTHERS = "wearer listens", "others listen"
ANCHORS = {  # silences, starts, risk rows, and the parents' recorded hazard ratio of their own end cue
    "S19A wearer": (1002, 959, 100565, "0.775679"),
    "S04 wearer": (244, 234, 12406, "0.676369"),
    "S19A others": (1774, 1617, 103716, "0.729940"),
}


def module(data, name):
    path = data / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != CODE[name]:
        raise SystemExit(f"SHA-256 mismatch for {name}")
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------- silences and cue codas


class Data:
    """Silences of every listener and the cue codas they can hear, in seconds. A view is one cohort on one tag."""

    def __init__(self, views):
        sil, cues, block, self.views, n = [], [], [], [], 0
        for v in views:
            mine, first = sorted(v["cues"], key=lambda c: c[0]), len(cues)
            m = max(1, round(len(mine) / BLOCK))
            cues += mine
            block += [n + min(i * m // max(len(mine), 1), m - 1) for i in range(len(mine))]
            n += m
            self.views.append(dict(v, slice=slice(first, len(cues))))
            sil += [(len(self.views) - 1, *s) for s in v["silences"]]
        self.view, self.E, self.L, self.event, self.stratum, self.listener = map(np.array, zip(*sil, strict=True))
        self.start, end, self.clicks, _ = (np.array(x) for x in zip(*cues, strict=True))
        self.dur, self.block = end - self.start, np.array(block)

    def of(self, silence, key):
        return self.views[self.view[silence]][key]


def seconds(U, rows):
    return np.array(sorted(r["start"] / U for r in rows))


def view(cohort, family, tag, ivs, cues, own, third, U):
    names = sorted(own)
    number = {w: i for i, w in enumerate(names)}
    who = [v.get("voice", "") for v in ivs]
    return {
        "cohort": cohort,
        "family": family,
        "tag": tag,
        "date": ivs[0]["date"],
        "silences": [
            (v["E"] / U, v["L"] / U, bool(v["event"]), f"{cohort} {tag} {w}", number[w])
            for v, w in zip(ivs, who, strict=True)
        ],
        "cues": [(r["start"] / U, r["end"] / U, r["n"], r["ipi"]) for r in cues],
        "own": [own[w] for w in names],
        "third": [third[w] for w in names],
    }


def wearer_views(cohort, oc, ivs, ctx, flagged):
    """The tag wearer listens; every complete coda of another whale is a cue."""
    out = []
    for tag, c in ctx.items():
        mine, rows = [v for v in ivs if v["tag"] == tag], c["group"]
        if mine:
            own = seconds(oc.U, [r for r in rows if r["focal"] == 1 and r["line"] not in flagged])
            cues = [r for r in rows if r["focal"] == 0 and r["complete"]]
            out.append(view(cohort, WEARER, tag, mine, cues, {"": own}, {"": np.array([])}, oc.U))
    return out


def other_views(jc, ivs, ctx, flagged):
    """Every labelled voice that is not the wearer listens; the wearer's complete codas are the cues."""
    out = []
    for tag, c in ctx.items():
        mine, free = [v for v in ivs if v["tag"] == tag], [r for r in c["group"] if r["line"] not in flagged]
        if mine:
            heard = [r for r in free if r["focal"] == 0]
            voices = {r["voice"] for r in heard}
            own = {w: seconds(jc.U, [r for r in heard if r["voice"] == w]) for w in voices}
            third = {w: seconds(jc.U, [r for r in heard if r["voice"] != w]) for w in voices}
            cues = [r for r in free if r["focal"] == 1 and r["complete"]]
            out.append(view("S19A others", OTHERS, tag, mine, cues, own, third, jc.U))
    return out


def repeats(jc, rows, flagged):
    """Codas whose own label began its previous coda at most LATE earlier: the most that merged labels could hide."""
    last, n = {}, 0
    for r in sorted((r for r in rows if r["line"] not in flagged and r["focal"] in (0, 1)), key=lambda r: r["start"]):
        label = r["voice"] if r["focal"] == 0 else r["tag"]
        n += label in last and r["start"] - last[label] <= LATE * jc.U
        last[label] = r["start"]
    return n


def load(data):
    """(views, parents for the anchors, views with clear pulse intervals, repeated labels)."""
    cu, jc = module(data, "t929/catch_up.py"), module(data, "t548/join_cycle.py")
    m, oc = cu.load(data)
    groups, _, _ = cu.cohorts(m, oc, data)
    views, parents = [], {}
    for name, (_, flagged, ivs, _, ctx) in groups.items():
        parents[f"{name} wearer"] = (oc, ivs, ctx, flagged)
        views += wearer_views(f"{name} wearer", oc, ivs, ctx, flagged)
    rows = jc.load(data, jc.manifest())
    dates = jc.tag_dates(rows)
    flagged = jc.flag_duplicates(rows, dates)
    ivs, _, ctx, _ = jc.build(rows, dates, flagged)
    parents["S19A others"] = (jc, ivs, ctx, flagged)

    centres = jc.signatures(rows, flagged)
    kinds = jc.ipi_classes(rows, centres)
    ivs_far, _, ctx_far, _ = jc.build(jc.without(rows, {x for x, k in kinds.items() if k != "far"}), dates, flagged)
    clear = other_views(jc, ivs_far, ctx_far, flagged)
    for v in views:
        centre = centres.get(v["tag"], (None,))[0]
        if centre is not None:
            far = [c for c in v["cues"] if c[3] is not None and abs(c[3] - centre) > jc.NEAR]
            clear.append(dict(v, cues=far))
    return views + other_views(jc, ivs, ctx, flagged), parents, clear, repeats(jc, rows, flagged)


# ---------------------------------------------------------------- risk rows and terms


def recent(times, t, lo, hi):
    """How many of the sorted times fall in (t - lo, t - hi]."""
    return np.searchsorted(times, t - hi, "right") - np.searchsorted(times, t - lo, "right")


def risk_rows(d, L=None, event=None):
    """One row per start and silence at risk: every silence of the same stratum that lasted at least as long."""
    L, event = (d.L, d.event) if L is None else (L, event)
    out, n = [], 0
    for s in np.unique(d.stratum):
        idx = np.flatnonzero(d.stratum == s)
        v, who = d.views[d.view[idx[0]]], d.listener[idx[0]]
        begun, own, third = d.start[v["slice"]], v["own"][who], v["third"][who]
        for i in idx[event[idx]]:
            at = idx[L[idx] >= L[i]]
            t = d.E[at] + L[i]
            k = np.searchsorted(begun, t, "right") - 1
            lag = np.where(k >= 0, t - (begun[np.maximum(k, 0)] if len(begun) else 0), np.inf)
            out.append(
                {
                    "start": np.full(len(at), n),
                    "is_start": at == i,
                    "silence": at,
                    "lag": lag,
                    "cue": np.where(k >= 0, k + v["slice"].start, -1),
                    "cues": np.log1p(recent(begun, t, HISTORY, RECENT)),
                    "own": np.log1p(recent(own, t, HISTORY, JUST)),  # without a start at t, which is what we predict
                    "third_on": recent(third, t, 1.0, 0) > 0,
                    "third": np.log1p(recent(third, t, HISTORY, 0)),
                }
            )
            n += 1
    return {k: np.concatenate([x[k] for x in out]) for k in out[0]}


def only(r, keep):
    """The rows of the starts whose own silence passes keep, renumbered."""
    ok = np.array([keep(i) for i in r["silence"][r["is_start"]]])
    rows = ok[r["start"]]
    out = {k: x[rows] for k, x in r.items()}
    out["start"] = (np.cumsum(ok) - 1)[out["start"]]
    return out


def within(lag, lo, hi):
    return (lag > lo) & (lag <= hi) if lo else lag <= hi


def base_terms(d, r, block):
    """Everything but the coda's end: lag since its start, recent calling, and the block's mean duration by lag."""
    mean = np.bincount(block, d.dur) / np.maximum(np.bincount(block), 1)
    m = np.where(r["cue"] >= 0, mean[block[np.maximum(r["cue"], 0)]] - d.dur.mean(), 0.0)
    cols = [within(r["lag"], a, b) for a, b in itertools.pairwise(EDGES)]
    cols += [r["cues"], r["own"], r["third_on"], r["third"]]
    cols += [m * within(r["lag"], a, b) for a, b in CONTEXT]
    return np.column_stack(cols).astype(float)


def end_terms(r, dur, delay):
    """End edge: the latest cue coda is still running, or ended at most delay ago. Release edge: it ended up to 2 s
    before that, at lags above LATE."""
    heard = (r["cue"] >= 0) & (r["lag"] <= EDGES[-1])
    since = np.where(heard, r["lag"] - dur[np.maximum(r["cue"], 0)] - delay, np.inf)
    return (since <= 0).astype(float), ((since > 0) & (since <= WINDOW) & (r["lag"] > LATE)).astype(float)


# ---------------------------------------------------------------- fit and shuffles


def fit(X, r):
    """Conditional likelihood of each start against its risk set, with a small ridge. Returns (beta, row weights)."""
    first = np.flatnonzero(np.diff(r["start"], prepend=-1))
    size, beta = np.diff(np.append(first, len(X))), np.zeros(X.shape[1])
    for _ in range(60):
        eta = X @ beta
        w = np.exp(eta - eta.max())
        w /= np.repeat(np.add.reduceat(w, first), size)
        weighted = w[:, None] * X
        mean = np.add.reduceat(weighted, first, axis=0)
        H = weighted.T @ X - mean.T @ mean + RIDGE * np.eye(len(beta))
        step = np.linalg.solve(H, X[r["is_start"]].sum(0) - mean.sum(0) - RIDGE * beta)
        beta = beta + step
        if np.abs(step).max() < 1e-9:
            return beta, w
    raise ArithmeticError("no convergence")


def shuffled(d, rng, block):
    """Durations permuted among the cue codas of each block."""
    out = np.empty_like(d.dur)
    out[np.argsort(block, kind="stable")] = d.dur[np.lexsort((rng.random(len(block)), block))]
    return out


def excess_of(r, w):
    """Excess starts, observed minus expected, as a function of the cue codas' durations: edges by delays."""
    heard = np.flatnonzero((r["cue"] >= 0) & (r["lag"] <= EDGES[-1]))
    lag, cue, late = r["lag"][heard], r["cue"][heard], r["lag"][heard] > LATE
    gain = r["is_start"][heard] - w[heard]

    def excess(dur):
        since, out = lag - dur[cue], np.empty((2, len(DELAYS)))
        for j, delay in enumerate(DELAYS):
            run = since <= delay
            out[:, j] = gain[run].sum(), gain[late & ~run & (since <= delay + WINDOW)].sum()
        return out

    return excess


def shuffle_test(d, r, n=SHUFFLES, seed=SEED, block=None):
    """For each edge, the delay with the largest |z| against shuffled durations, and the p of that maximum."""
    block = d.block if block is None else block
    _, w = fit(base_terms(d, r, block), r)
    excess, rng = excess_of(r, w), np.random.default_rng(seed)
    u, null = excess(d.dur), np.array([excess(shuffled(d, rng, block)) for _ in range(n)])
    centre, sd = null.mean(0), null.std(0)
    z, best = (u - centre) / sd, np.abs((null - centre) / sd).max(2)
    out = []
    for k in range(2):
        j = int(np.abs(z[k]).argmax())
        out.append(
            {
                "z": z[k, j],
                "p": (1 + (best[:, k] >= abs(z[k, j]) - 1e-9).sum()) / (1 + n),
                "delay": j,
                "all": z[k],
                "excess": u[k, j] - centre[k, j],
                "sd": sd[k, j],
            }
        )
    return out


def hazard_ratios(d, r):
    """HR of each edge's term at each delay, added alone to the base terms, with a delete-one-date jackknife."""

    def betas(q):
        X = base_terms(d, q, d.block)
        terms = [x for delay in DELAYS for x in end_terms(q, d.dur, delay)]
        return np.array([fit(np.column_stack([X, x]), q)[0][-1] for x in terms])

    dates = sorted({d.of(i, "date") for i in r["silence"][r["is_start"]]})
    full = betas(r)
    left = np.array([betas(only(r, lambda i, x=x: d.of(i, "date") != x)) for x in dates])
    se = np.sqrt((len(left) - 1) / len(left) * ((left - left.mean(0)) ** 2).sum(0))
    out = np.exp(np.column_stack([full, full - 1.96 * se, full + 1.96 * se]))
    return out.reshape(len(DELAYS), 2, 3).swapaxes(0, 1)


# ---------------------------------------------------------------- gate


def anchor(cohort, parents):
    """The parent's own hazard ratio of its end cue, and its number of risk rows."""
    lib, ivs, ctx, flagged = parents[cohort]
    if cohort == "S19A others":
        risk = lib.risk_sets(ivs, "voice")
        wearer = {t: lib.wearer_index(c["group"], flagged) for t, c in ctx.items()}
        others = {t: lib.other_index(c["group"], flagged) for t, c in ctx.items()}
        beta = lib.fit(lib.design(ivs, risk, wearer, others), lib.FULL)[1]
    else:
        risk = lib.risk_sets(ivs)
        own = {
            t: sorted(r["end"] for r in c["group"] if r["focal"] == 1 and r["complete"] and r["line"] not in flagged)
            for t, c in ctx.items()
        }
        ends = {t: lib.ends_index(c["group"]) for t, c in ctx.items()}
        beta = lib.fit(lib.design(ivs, risk, ends, own), lib.FULL)[0]
    return math.exp(beta), sum(len(at) for _, at, _ in risk)


def gate(d, r, parents, repeated):
    ok = True
    print("== Anchors: this script's counts and risk rows, and the parents' recorded hazard ratios recomputed")
    for cohort, (silences, starts, rows, hr) in ANCHORS.items():
        got, at = anchor(cohort, parents)
        mine = np.array([d.of(i, "cohort") == cohort for i in range(len(d.E))])
        here = (int(mine.sum()), int(d.event[mine].sum()), int(mine[r["silence"]].sum()))
        same = here == (silences, starts, rows) and at == rows and f"{got:.6f}" == hr
        ok = ok and same
        print(
            f"  {cohort}: silences {here[0]}, starts {here[1]}, risk rows {here[2]}, parent's HR {got:.6f}: "
            f"{'pass' if same else 'FAIL'}"
        )
    print("== Exposure, whether or not a start followed")
    running, _ = end_terms(r, d.dur, 0)
    for lo, hi in ((0.2, LATE), (LATE, 4.0)):
        at = within(r["lag"], lo, hi)
        since = r["lag"][at] - d.dur[r["cue"][at]]
        a, b = int(running[at].sum()), int(((since > 0) & (since <= WINDOW)).sum())
        print(
            f"  latest cue coda began {lo}-{hi} s ago: risk rows {at.sum()}, still running {a}, over for less than 2 s "
            f"{b}, over for longer {at.sum() - a - b}"
        )
    inner = (d.dur - (np.bincount(d.block, d.dur) / np.bincount(d.block))[d.block]).std()
    print(
        f"  cue codas {len(d.dur)} in {len(set(d.block))} blocks; SD of duration {d.dur.std():.3f} s, within blocks "
        f"{inner:.3f} s"
    )
    print(f"  2014-2016 codas that begin within {LATE} s of the previous coda with their own label: {repeated}")
    print(f"GATE: {'pass' if ok else 'failed instrument'}")
    return ok


# ---------------------------------------------------------------- score


def line(name, tests, hr=None):
    for k, (what, t) in enumerate(zip(EDGE_NAMES, tests, strict=True)):
        print(
            f"  {name}, {what}: z {t['z']:+.4f} at {DELAYS[t['delay']]} s to notice the end, p {t['p']:.4f}; excess "
            f"{t['excess']:+.4f} starts; z by delay " + ", ".join(f"{z:+.4f}" for z in t["all"])
        )
        if hr is not None:
            shown = ", ".join(f"{x:.6f} ({lo:.6f} to {hi:.6f})" for x, lo, hi in hr[k])
            print(f"      HR by delay (date jackknife): {shown}")


def answers(pooled, parts, hr):
    """The plan's reading. parts are the same tests per family and without the busiest date."""

    def holds(k, sign):
        at = pooled[k]["delay"]
        return pooled[k]["p"] <= 0.05 and all(sign * t[k]["all"][at] > 0 for t in (pooled, *parts))

    if holds(0, -1):
        return "caller mix-ups or missed overlaps dominate"
    if holds(0, 1):
        return "joining and holding back follow the coda's end" if holds(1, -1) else "joining follows the coda's end"
    if pooled[0]["p"] > 0.05 and max(upper for _, _, upper in hr[0]) < JOINING:
        return "the coda's start is enough"
    return "undetermined"


def score(d, r, clear, repeated):
    print("== Primary: three cohorts pooled, all labelled cue codas")
    pooled, hr = shuffle_test(d, r), hazard_ratios(d, r)
    line("pooled", pooled, hr)
    busiest = Counter(d.of(i, "date") for i in r["silence"][r["is_start"]]).most_common(1)[0][0]
    cuts = {f: only(r, lambda i, f=f: d.of(i, "family") == f) for f in (WEARER, OTHERS)}
    cuts[f"without {busiest}"] = only(r, lambda i: d.of(i, "date") != busiest)
    parts = []
    for name, q in cuts.items():
        parts.append(shuffle_test(d, q))
        line(name, parts[-1])
    worst = (pooled[0]["excess"] - repeated) / pooled[0]["sd"]
    print(f"  worst case for merged labels: end edge z {worst:+.4f} if all {repeated} repeated labels hid a start")
    print(f"READING: {answers(pooled, parts, hr)}")

    print("== Reported, never in the reading")
    for cohort in ANCHORS:
        q = only(r, lambda i, c=cohort: d.of(i, "cohort") == c)
        line(cohort, shuffle_test(d, q), hazard_ratios(d, q))
    c = Data(clear)
    q = risk_rows(c)
    line(f"clear pulse intervals ({q['start'].max() + 1} starts)", shuffle_test(c, q), hazard_ratios(c, q))
    line("blocks of about 20 codas", shuffle_test(d, r, block=d.block // 2))
    same = np.unique(np.column_stack([d.block, d.clicks]), axis=0, return_inverse=True)[1].reshape(-1)
    line("shuffled only between codas of equal click count", shuffle_test(d, r, block=same))


# ---------------------------------------------------------------- simulated worlds

STEP = 0.02


def hazards(d):
    """Pooled start rate per cohort by time since the listener's own coda ended, on the simulation grid."""
    grid, out = np.arange(1, round(HORIZON / STEP) + 1) * STEP, {}
    edges = np.concatenate([np.arange(0, 10, 0.5), np.arange(10, 61, 5)])
    cohort = np.array([d.of(i, "cohort") for i in range(len(d.E))])
    for c in np.unique(cohort):
        L, event = d.L[cohort == c], d.event[cohort == c]
        exposed = [np.clip(L - a, 0, b - a).sum() for a, b in itertools.pairwise(edges)]
        starts = np.histogram(L[event] - 1e-9, edges)[0]
        rate = starts / np.maximum(exposed, STEP)
        out[c] = rate[np.searchsorted(edges, grid - STEP / 2) - 1]
    return out


WORLDS = {  # start: HRs for 1 s after a cue coda's start and the next 2 s; end: HRs while it runs and for 2 s after
    "nothing matters": {},
    "locked to the start, HR 1.9 then 0.73": {"start": (1.9, 0.73)},
    "locked to the end, HR 1.9 then 0.73": {"end": (1.9, 0.73)},
    "the same, the end noticed 0.3 s late": {"end": (1.9, 0.73), "late": 0.3},
    "joining locked to the end, no holding back": {"end": (1.9, 1)},
    "joining locked to the start, holding back 0.73 to the end": {"start": (1.9, 1), "end": (1, 0.73)},
    "long codas come in busy bouts": {"bouts": True},
    "25% of cue codas are the listener's own": {"start": (1.9, 1), "own": 0.25},
    "40% of overlapping starts missed": {"start": (1.9, 1), "missed": 0.4},
}


def multiplier(spec, lag, since, long_block):
    (a, b), (c, e) = spec.get("start", (1, 1)), spec.get("end", (1, 1))
    state = since - spec.get("late", 0)
    out = np.where(lag <= 1, a, np.where(lag <= 3, b, 1.0))
    out *= np.where(state <= 0, c, np.where(state <= WINDOW, e, 1.0))
    out *= np.where(since <= 0, 1 - spec.get("missed", 0), 1.0)
    if "bouts" in spec:
        out *= np.where(long_block & (lag <= 1.2), 3.0, np.where(long_block & (lag <= 3), 0.5, 1.0))
    return out


class Grid:
    """Every simulation step of every real silence: its lag and state, the cue coda, and the own-cycle rate."""

    def __init__(self, d):
        rate, mean = hazards(d), np.bincount(d.block, d.dur) / np.bincount(d.block)
        steps = [int((HORIZON if e else x) / STEP) for x, e in zip(d.L, d.event, strict=True)]
        self.first, cues, lags, rates = np.append(0, np.cumsum(steps)), [], [], []
        for i, n in enumerate(steps):
            v = d.views[d.view[i]]
            t = d.E[i] + np.arange(1, n + 1) * STEP
            begun = d.start[v["slice"]]
            k = np.searchsorted(begun, t, "right") - 1
            lags.append(np.where(k >= 0, t - (begun[np.maximum(k, 0)] if len(begun) else 0), np.inf))
            cues.append(np.where(k >= 0, k + v["slice"].start, -1))
            rates.append(rate[v["cohort"]][:n])
        self.lag, self.cue, self.rate = np.concatenate(lags), np.concatenate(cues), np.concatenate(rates)
        self.since = np.where(self.cue >= 0, self.lag - d.dur[self.cue], np.inf)
        self.long_block = (self.cue >= 0) & (mean[d.block[self.cue]] > 1.0)
        self.cohort_rate = [rate[d.views[v]["cohort"]] for v in d.view]


def simulate(d, g, spec, rng, go=None):
    """Real silences, cue starts and durations; simulated next starts. Returns (lengths, starts)."""
    go = g.rate * multiplier(spec, g.lag, g.since, g.long_block) if go is None else go
    if spec.get("own"):  # after its own coda the listener restarts its cycle, and it cannot overlap itself
        go = go.copy()
        mine = np.flatnonzero((g.cue >= 0) & (rng.random(len(d.dur)) < spec["own"])[g.cue])
        which = np.searchsorted(g.first, mine, "right") - 1
        after = np.maximum(g.since[mine] / STEP, 0).astype(int)
        rates = np.array(g.cohort_rate)
        go[mine] = np.where(g.since[mine] <= 0, 0, rates[which, np.minimum(after, rates.shape[1] - 1)])
    hit = np.flatnonzero(rng.random(len(go), dtype=np.float32) < STEP * go)
    who, at = np.unique(np.searchsorted(g.first, hit, "right") - 1, return_index=True)
    L, event = np.diff(g.first) * STEP, np.zeros(len(d.E), bool)
    L[who], event[who] = (hit[at] - g.first[who] + 1) * STEP, True
    return L, event


_JOB = {}


def one_world(seed):
    d, rng = _JOB["d"], np.random.default_rng(seed)
    r = risk_rows(d, *simulate(d, _JOB["grid"], _JOB["spec"], rng, _JOB["go"]))
    return [(t["z"], t["p"]) for t in shuffle_test(d, r, n=199, seed=seed)]


def power(d, sims, procs):
    g = Grid(d)
    print(f"== {sims} simulated data sets per world: share with p <= 0.05, by direction", flush=True)
    for k, (name, spec) in enumerate(WORLDS.items()):
        _JOB.update(d=d, grid=g, spec=spec, go=g.rate * multiplier(spec, g.lag, g.since, g.long_block))
        with multiprocessing.get_context("fork").Pool(procs) as pool:
            z, p = np.moveaxis(np.array(pool.map(one_world, [1000 * k + s for s in range(sims)], chunksize=2)), 2, 0)
        up, down = ((p <= 0.05) & (z > 0)).mean(0), ((p <= 0.05) & (z < 0)).mean(0)
        print(
            f"  {name}: end edge, more starts while running {up[0]:.2f}, fewer {down[0]:.2f}, mean z "
            f"{z[:, 0].mean():+.2f}; release edge, more {up[1]:.2f}, fewer {down[1]:.2f}, mean z {z[:, 1].mean():+.2f}",
            flush=True,
        )


# ---------------------------------------------------------------- self-tests


def toy(n=400, seed=1):
    """One listener and one caller on one tag, codas at random moments."""
    rng = np.random.default_rng(seed)
    cue = np.cumsum(rng.uniform(4, 9, n))
    ends = np.cumsum(rng.uniform(5, 9, n))
    cues = [(a, a + x, 5, None) for a, x in zip(cue, rng.choice([0.4, 1.2], n), strict=True)]
    sil = [(e, min(rng.exponential(5) + 0.5, 30.0), True, "s", 0) for e in ends]
    one = {"cohort": "S19A wearer", "family": WEARER, "tag": "t", "date": "2030-01-01"}
    return Data([dict(one, silences=sil, cues=cues, own=[ends], third=[np.array([])])])


def self_test():
    d = toy()
    r = risk_rows(d)
    for q in np.random.default_rng(0).choice(len(r["lag"]), 200, replace=False):  # rows against a direct count
        t = d.E[r["silence"][q]] + d.L[r["silence"][r["is_start"]][r["start"][q]]]
        before = d.start[d.start <= t]
        assert (len(before) == 0) == (r["cue"][q] < 0)
        if len(before):
            assert abs(r["lag"][q] - (t - before[-1])) < 1e-9
            assert math.isclose(r["cues"][q], math.log1p(((d.start > t - 60) & (d.start <= t - 4)).sum()))
    s = shuffled(d, np.random.default_rng(3), d.block)
    assert (s != d.dur).any()
    assert all(sorted(s[d.block == b]) == sorted(d.dur[d.block == b]) for b in set(d.block))
    run, post = end_terms(r, d.dur, 0)
    assert not (run * post).any()
    assert set(np.bincount(d.block)) <= {9, 10, 11}
    _, w = fit(base_terms(d, r, d.block), r)
    for j, delay in enumerate(DELAYS):  # the fast excess against its definition
        for k, x in enumerate(end_terms(r, d.dur, delay)):
            assert math.isclose(excess_of(r, w)(d.dur)[k, j], x[r["is_start"]].sum() - w @ x, abs_tol=1e-9)

    g = Grid(d)
    for spec, signs in (
        ({}, (0, 0)),
        ({"start": (3, 0.4)}, (0, 0)),
        ({"end": (3, 1)}, (1, 0)),
        ({"end": (3, 1), "late": 0.3}, (1, 0)),
        ({"end": (1, 0.3)}, (1, -1)),
    ):
        z = []
        for k in range(12):
            q = risk_rows(d, *simulate(d, g, spec, np.random.default_rng(k)))
            z.append([t["all"].mean() for t in shuffle_test(d, q, 199, k)])
        for got, sign in zip(np.mean(z, 0), signs, strict=True):
            assert abs(got) < 0.9 if sign == 0 else got * sign > 0.9, (spec, np.mean(z, 0))

    def t(z0, p0, z1=0.0, p1=0.9):
        return [{"z": z, "p": p, "delay": 0, "all": [z]} for z, p in ((z0, p0), (z1, p1))]

    narrow, wide = [[(1.1, 0.7, 1.8)]], [[(1.1, 0.5, 2.4)]]
    good, both = t(3, 0.01, -3, 0.01), "joining and holding back follow the coda's end"
    assert answers(good, [good], wide) == both
    assert answers(good, [t(1, 0.4, 1, 0.4)], wide) == "joining follows the coda's end"
    assert answers(t(3, 0.01), [good], wide) == "joining follows the coda's end"
    assert answers(good, [t(-1, 0.4)], narrow) == "undetermined"
    assert answers(t(-3, 0.01), [t(-1, 0.3)], wide) == "caller mix-ups or missed overlaps dominate"
    assert answers(t(1, 0.3, -3, 0.01), [good], narrow) == "the coda's start is enough"
    assert answers(t(1, 0.3), [good], wide) == "undetermined"
    print("self-tests passed")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data", type=Path)
    ap.add_argument("--procs", type=int, default=1)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--gate", action="store_true")
    mode.add_argument("--power", type=int, metavar="SIMS")
    mode.add_argument("--test", action="store_true")
    args = ap.parse_args()
    if args.test:
        return self_test()
    views, parents, clear, repeated = load(args.data)
    d = Data(views)
    if args.power:
        return power(d, args.power, args.procs)
    r = risk_rows(d)
    if gate(d, r, parents, repeated) and not args.gate:
        score(d, r, clear, repeated)


if __name__ == "__main__":
    main()
