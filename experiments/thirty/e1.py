"""E1: block-wise clock check of the click file against the motion sensors on 24 Dominica tags.

Frozen plan: experiments/thirty/plans.md, section E1, and the shared rules in experiments/thirty-plan.md.
Reads S429C click times (common.clicks) and S06 movement (click_clock.movement), one file at a time.

  python -I e1.py D --selftest    synthetic data with a known answer (asserts)
  python -I e1.py D --calibrate   synthetic curves only: counts, null spread, planted steps; it caches each
                                  tag in D/CUE/thirty_e1 and stops after about 90 s: repeat until it reports
  python -I e1.py D --score       the real score, once, after code and calibration are pushed

Pause edges and lags are click_clock's: curves() picks the pauses, match() places a mean curve against
the reference (lag in -20..+20 s, positive = movement late). lags() below is match() vectorised for many
mean curves at once; the selftest checks that both give the same lag.

Choices made before scoring
- Pauses: click_clock.curves() on the raw click-file clock; a pause is left out if either edge lies
  within 30 s of 6,432 s on 091a or 16,346.25 s on 078c (common.near_skip).
- Blocks: 7,200 s from the tag's first raw click, by the pause's last click before the gap. Blocks
  without pauses do not exist. A block under 20 pauses merges into the previous one (the next, if
  first), repeated from the earliest such block until all hold >= 20 or one block is left.
- Controls 091a and 078c: two blocks, before and after their skip; 091a passes if flagged with
  lag_after - lag_before in [-15.23, -7.23] s; 078c contradicts if |lag_after - lag_before| >= 6 s.
- Reference for a scored tag: mean of the whole-record mean curves of the other scored tags (115b is
  not eligible); for the controls, of all scored tags.
- S is taken at the adjacent pair with the largest |difference| (first one on ties); 'both lags inside
  +-19 s' refers to that pair. Permutations: rng.permuted of the block labels, default_rng([1, *tag]).
- Test-level p: min(1, k x smallest p_tag), k = scored tags. Leave one date out: the same over the
  other dates' tags (k = their number). Direction: dates whose median p_tag is below .5 (S above
  the permutation median) out of dates with a scored tag. units = scored tags. abstain = yes if 091a
  is not flagged with a step of -11.23 +- 4 s.
- Step or drift: blocks j-1 and j (before the step between j and j+1) agree within 3 s; with j = 0
  there is no earlier block and it is reported as a step. Persistence: every later block within 3 s
  of lag_(j+1). lasting(): the largest step of the S06 depth from 600 s before the last pause of block
  j to 600 s after the first pause of block j+1, with the --missing filters. REC changes: first codas
  of a new REC file (common.codas) between those two pauses.
- Identity check: median |z - S06 depth| at lag 0 and at the best lag in -60..60 s (1-s steps).
- Sensitivity (synthetic only, no real block lag): each pause gets the reference at its real edges
  plus two noise windows of the tag's own movement, centred c and c + its real gap, with c on a 1-s
  grid deeper than 200 m and no edge of any >= 4 s gap of the usual clicks (nor the first or last
  click) in [c - 120, c + 150] s. The step starts at a uniformly drawn pause 2..n (sign +-1 at random)
  and shifts the reference (padded by 12 s from the other tags' pauses). Location error = first pause
  of block j+1 minus the first shifted pause. In calibration a permutation run stops once two null S
  reach S (p > .002 is then certain, the flag decision is unchanged). Controls: no step, and a step of
  -11.23 s at the skip, 40 tries each. Detection is also shown by where the step falls (under a quarter
  or over three quarters of the pauses before it, or in between). Insensitive tags are listed by
  --calibrate; --score does not recompute them.

Deviations from the plan
- Tries per tag: 40 at 12 s and 20 each at 0, 6 and 9 s, not 100 each, to keep --calibrate within
  minutes on a shared machine (the plan's 999 permutations per decision are kept). The 80% rule for an
  insensitive tag rests on 40 tries (standard error about 6 points).
- The script is e1.py, not e1_blocks.py, as the thirty scripts are named by ID.
"""
import contextlib
import io
import json
import re
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as c  # noqa: E402
import click_clock as cc  # noqa: E402

nc = c.nc
ID = "E1"
TAGS = ("sw14_106a", "sw14_106b", "sw14_114a", "sw14_114b", "sw14_119a", "sw14_119b", "sw15_061a", "sw15_061b",
        "sw15_061c", "sw15_078a", "sw15_078b", "sw15_078c", "sw15_085a", "sw15_090a", "sw15_090b", "sw15_090c",
        "sw15_091a", "sw15_091b", "sw15_097a", "sw15_100a", "sw15_100b", "sw16_103a", "sw16_115b", "sw16_133a")
CONTROLS = {"sw15_091a": c.SKIP_091A, "sw15_078c": c.SKIP_078C}
SIDE, FAR = cc.SIDE, cc.FAR
N = 2 * (SIDE - FAR) + 1                       # 801 samples in each compared window
EXTRA = 120                                    # 12 s of padding for shifted references
BLOCK, MIN_PAUSES, STEP, EDGE, ALPHA, PERMS, BATCH = 7200., 20, 6., 19., .002, 999, 111
TRIES = {0.: 20, 6.: 20, 9.: 20, 12.: 40}


def pauses(t, moved, depth):
    """click_clock.curves()'s pauses: last usual click before a 4-30 s gap and first after it."""
    u = nc.usual(t)
    g = np.diff(u)
    k = np.array([k for k in np.flatnonzero((g > 4) & (g < 30)) if 10 < k < len(g) - 10
                  and np.median(g[k - 10:k]) < 1.6 and np.median(g[k + 1:k + 11]) < 1.6], int)
    k = k[(u[k] > 100) & (u[k] < len(moved) / 10 - 140)]
    k = k[depth[(u[k] * 10).astype(int)] > 200]
    return u[k], u[k + 1]


def windows(moved, at, extra=0):
    """Movement from 60 + extra s before to 60 + extra s after each moment, less its mean over +-60 s."""
    x = moved[(np.asarray(at) * 10).astype(int)[:, None] + np.arange(-SIDE - extra, SIDE + extra + 1)]
    return x - x[:, extra:x.shape[1] - extra].mean(1, keepdims=True)


def labels(t0, s, tag):
    """Block of each pause (see the docstring); controls split at their skip."""
    if tag in CONTROLS:
        return (s > CONTROLS[tag]).astype(int)
    b = ((s - t0) // BLOCK).astype(int)
    groups = [[k] for k in np.unique(b)]
    size = [np.isin(b, g).sum() for g in groups]
    while len(groups) > 1 and min(size) < MIN_PAUSES:
        j = next(i for i, n in enumerate(size) if n < MIN_PAUSES)
        k = min(j, (j - 1) if j else 1)
        groups[k] += groups.pop(k + 1)
        size[k] += size.pop(k + 1)
    lab = np.zeros(len(s), int)
    for i, g in enumerate(groups):
        lab[np.isin(b, g)] = i
    return lab


def tag_data(tag, t, moved, depth):
    s, e = pauses(t, moved, depth)
    near = c.near_skip(tag, s) | c.near_skip(tag, e)
    s, e = s[~near], e[~near]
    X = np.stack([windows(moved, s, EXTRA), windows(moved, e, EXTRA)], 1)
    lab = labels(t[0], s, tag) if len(s) else np.zeros(0, int)
    ok = len(s) and lab.max() >= 1 and np.bincount(lab).min() >= MIN_PAUSES
    return dict(tag=tag, t=t, moved=moved, depth=depth, s=s, e=e, near=int(near.sum()), lab=lab, scored=bool(ok),
                X=X[..., EXTRA:-EXTRA], ext=X.mean(0) if len(s) else None)


def load(D, tags=TAGS):
    cl = c.clicks(D, set(tags))
    out = {}
    for k in tags:
        moved, depth = cc.movement(next(Path(D, "S06").glob(f"{k}prh*.mat")))
        out[k] = tag_data(k, cl[k][0], moved, depth)
    return out


def references(data):
    """Padded reference per tag: mean of the other scored tags' whole-record mean curves (controls: all scored)."""
    ok = [k for k, d in data.items() if d["scored"] and k not in CONTROLS]
    return {k: np.mean([data[q]["ext"] for q in ok if q != k], 0) for k in data if data[k]["ext"] is not None}


# ---------- lags ----------

def wsum(x):
    cs = np.concatenate([np.zeros(x.shape[:-1] + (1,)), np.cumsum(x, -1)], -1)
    return cs[..., N:] - cs[..., :-N]


def parts(X, ref):
    """Per curve: numerator of the correlation and window sum at each of the 401 lags (both linear in X)."""
    m = ref[:, FAR:-FAR] - ref[:, FAR:-FAR].mean(1, keepdims=True)
    num = np.fft.irfft(np.fft.rfft(X, 2048) * np.conj(np.fft.rfft(m, 2048)), 2048)[..., :2 * FAR + 1]
    n = len(X)
    return dict(X=X.reshape(n, -1), num=num.reshape(n, -1), s1=wsum(X).reshape(n, -1), mm=(m * m).sum(1))


def lags(W, P):
    """click_clock.match lag (s) of each weighted mean of the curves (rows of W)."""
    k = len(W)
    M, num, s1 = ((W @ P[x]).reshape(k, 2, -1) for x in ("X", "num", "s1"))
    r = num / np.sqrt((wsum(M * M) - s1 * s1 / N) * P["mm"][:, None])
    return (r.mean(1).argmax(1) - FAR) / 10


def onehot(lab):
    W = (lab[None] == np.arange(lab.max() + 1)[:, None]).astype(float)
    return W / W.sum(1, keepdims=True)


def scan(P, lab):
    """Block lags, S, the pair j, j+1 where it is reached, and whether S >= 6 s with both lags inside +-19 s."""
    L = lags(onehot(lab), P)
    d = np.abs(np.diff(L))
    j = int(d.argmax())
    return L, d[j], j, bool(d[j] >= STEP and max(abs(L[j]), abs(L[j + 1])) <= EDGE)


def null_S(P, lab, rng, S=None):
    """S after random reassignment of pauses to blocks of the same sizes; with S, stop once two reach it."""
    B, n, out = lab.max() + 1, len(lab), []
    size = np.bincount(lab)
    for _ in range(PERMS // BATCH):
        perm = rng.permuted(np.tile(lab, (BATCH, 1)), axis=1)
        W = np.zeros((BATCH, B, n))
        W[np.arange(BATCH)[:, None], perm, np.arange(n)] = 1 / size[perm]
        L = lags(W.reshape(-1, n), P).reshape(BATCH, B)
        out.append(np.abs(np.diff(L, axis=1)).max(1))
        if S is not None and (np.concatenate(out) >= S).sum() >= 2:
            break
    return np.concatenate(out)


def seed(tag):
    return [1, *tag.encode()]


# ---------- calibration ----------

def noise_pool(d):
    u = nc.usual(d["t"])
    g = np.diff(u)
    edges = np.sort(np.r_[u[:-1][g >= 4], u[1:][g >= 4], u[0], u[-1]])
    grid = np.arange(max(100., u[0]), min(len(d["moved"]) / 10 - 170, u[-1]), 1.)
    k = np.minimum(np.searchsorted(edges, grid - 120), len(edges) - 1)
    free = (edges[k] < grid - 120) | (edges[k] > grid + 150)
    return grid[free & (d["depth"][(grid * 10).astype(int)] > 200)]


def synthetic(d, ref_ext, pool, rng, shift, at):
    """Reference at the real pause edges, shifted by `shift` s from pause `at` on, plus the tag's own movement."""
    n, w = len(d["s"]), np.arange(2 * SIDE + 1)
    c0 = rng.choice(pool, n)
    noise = np.stack([windows(d["moved"], c0), windows(d["moved"], c0 + d["e"] - d["s"])], 1)
    i = EXTRA - np.round(np.where(np.arange(n) >= at, shift, 0.) * 10).astype(int)
    base = ref_ext[:, i[:, None] + w].transpose(1, 0, 2)
    return base - base.mean(-1, keepdims=True) + noise


def tries(d, ref_ext, pool, size, k, fixed=None):
    """One synthetic try: S, flagged (0/1), location error, last minus first block lag, share of pauses before."""
    rng = np.random.default_rng(seed(d["tag"]) + [int(abs(size) * 100), k])
    n = len(d["s"])
    if fixed is not None:
        at, shift = fixed, size
    else:
        at, shift = (rng.integers(1, n), size * rng.choice([-1, 1])) if size else (n, 0.)
    P = parts(synthetic(d, ref_ext, pool, rng, shift, at), ref_ext[:, EXTRA:-EXTRA])
    L, S, j, ok = scan(P, d["lab"])
    flag = ok and c.p_upper(null_S(P, d["lab"], rng, S), S) <= ALPHA
    loc = d["s"][d["lab"] == j + 1][0] - d["s"][at] if flag and at < n else np.nan
    return float(S), float(flag), float(loc), float(L[-1] - L[0]), at / n


def sensitivity(d, ref):
    pool, n = noise_pool(d), len(d["s"])
    if d["tag"] in CONTROLS:
        at = int(np.searchsorted(d["s"], CONTROLS[d["tag"]]))
        plan = {0.: n, -c.LOST_091A: at}
        return dict(pool=len(pool), **{str(x): [tries(d, ref, pool, x, i, a) for i in range(TRIES[12.])]
                                       for x, a in plan.items()})
    return dict(pool=len(pool), **{str(x): [tries(d, ref, pool, x, i) for i in range(TRIES[x])] for x in TRIES})


def calibrate(data, D, budget=90.):
    """Sensitivity per tag, cached in D/CUE/thirty_e1, so that one run stops starting tags after `budget` s."""
    start, folder = time.time(), Path(D) / "CUE" / "thirty_e1"
    folder.mkdir(exist_ok=True)
    REF = references(data)
    scored = [k for k, d in data.items() if d["scored"] and k not in CONTROLS]
    got = {}
    for k in scored + list(CONTROLS):
        f = folder / f"{k}.json"
        if f.exists() and json.loads(f.read_text())["tries"] == str(TRIES):
            got[k] = json.loads(f.read_text())["res"]
        elif time.time() - start < budget:
            got[k] = sensitivity(data[k], REF[k])
            f.write_text(json.dumps(dict(tries=str(TRIES), res=got[k])))
    if len(got) < len(scored) + len(CONTROLS):
        print(f"{ID} calibration partial: {len(got)} of {len(scored) + len(CONTROLS)} tags done; run --calibrate again")
        return
    print(f"{ID} calibration: synthetic curves only (reference at the real pause edges plus the tag's own movement "
          "away from pauses); no real block lag or match is computed")
    print("eligible pauses per tag: date, pauses (left out near a skip), per block, scored")
    for k, d in data.items():
        print(f"  {k} {k[:8]}: {len(d['s'])} ({d['near']}), {np.bincount(d['lab']).tolist() if len(d['s']) else []}, "
              f"{'control' if k in CONTROLS else 'yes' if d['scored'] else 'NOT SCORED'}")
    print(f"{len(scored)} scored tags on {len({k[:8] for k in scored})} dates")
    print(f"per tag, {TRIES[0.]} tries without a step: false alarms, S 95% and max; planted steps of 6, 9 and 12 s "
          f"({TRIES[6.]}/{TRIES[9.]}/{TRIES[12.]} tries): flagged, median |location error| in s, flagged when under a "
          "quarter or over three quarters of the pauses precede the step / otherwise")
    weak, alarms, pooled = [], [], {x: [] for x in (6., 9., 12.)}
    for k in scored:
        r = {x: np.array(got[k][str(x)]) for x in TRIES}
        S0, f0 = r[0.][:, 0], r[0.][:, 1]
        alarms += list(f0)
        row = [f"{k}: noise pool {got[k]['pool']} s, false alarms {f0.mean():.0%}, null S 95% "
               f"{np.quantile(S0, .95):.1f} max {S0.max():.1f}"]
        for x in (6., 9., 12.):
            f, loc, frac = r[x][:, 1].astype(bool), r[x][:, 2], r[x][:, 4]
            end = (frac < .25) | (frac > .75)
            pooled[x].append(r[x])
            row.append(f"{x:.0f} s {f.mean():.0%} ({np.median(np.abs(loc[f])) if f.any() else np.nan:.0f}; "
                       f"{f[end].mean() if end.any() else np.nan:.0%}/{f[~end].mean() if (~end).any() else np.nan:.0%})")
            if x == 12. and f.mean() < .8:
                weak.append(k)
        print("  " + "; ".join(row))
    for k in CONTROLS:
        for x, label in ((0., "no step"), (-c.LOST_091A, "step -11.23 s at the skip")):
            r = np.array(got[k][str(x)])
            print(f"  control {k}, {label}, {len(r)} tries: flagged {r[:, 1].mean():.0%}, flagged with a step within 4 s "
                  f"of -11.23 {np.mean(r[:, 1].astype(bool) & (np.abs(r[:, 3] + c.LOST_091A) <= 4)):.0%}, "
                  f"|step| >= 6 s {np.mean(np.abs(r[:, 3]) >= 6):.0%}")
    for x, v in pooled.items():
        v = np.concatenate(v)
        end = (v[:, 4] < .25) | (v[:, 4] > .75)
        print(f"all scored tags, {x:.0f}-s step: flagged {v[:, 1].mean():.0%} of {len(v)} tries; near an end "
              f"{v[end, 1].mean():.0%}, in the middle half {v[~end, 1].mean():.0%}")
    print(f"false alarms over all scored tags: {np.mean(alarms):.1%} of {len(alarms)} tries (plan: at most 1%)")
    print(f"insensitive tags (12-s step flagged in under 80% of tries): {len(weak)} of {len(scored)} {weak}")


# ---------- score ----------

def lasting(d, a, b):
    """Largest lasting S06 depth step between a and b (s), with click_clock.missing()'s filters."""
    p = d["depth"][int(max(a, 0) * 10):int(b * 10)]
    i, step, before, after = cc.lasting(p, 30, 7)
    speed = (before + after) * 10 / 2
    size = np.where((p[i] > 20) & (np.abs(before - after) * 10 < .3) & (np.abs(speed) > .1), np.abs(step), 0)
    j = size.argmax()
    with np.errstate(all="ignore"):
        return f"largest lasting depth step {step[j]:.2f} m at {a + i[j] / 10:.0f} s ({step[j] / speed[j]:.1f} s of travel)"


def report(d, ref, codas):
    P = parts(d["X"], ref[:, EXTRA:-EXTRA])
    L, S, j, ok = scan(P, d["lab"])
    rng = np.random.default_rng(seed(d["tag"]))
    p = c.p_upper(null_S(P, d["lab"], rng), S)
    flag = ok and p <= ALPHA
    n = len(d["s"])
    whole = lags(np.full((1, n), 1 / n), P)[0]
    boot = lags(rng.multinomial(n, np.full(n, 1 / n), size=PERMS) / n, P)
    print(f"  {d['tag']} {d['tag'][:8]}: pauses {np.bincount(d['lab']).tolist()}, block lags {L.tolist()} s, S {S:.1f} s "
          f"between blocks {j} and {j + 1}, p {p:.4f}, {'FLAGGED' if flag else 'not flagged'}; whole record {whole:.1f} s, "
          f"resampled within 3 s of 0 {np.mean(np.abs(boot) <= 3):.2f}, 95% {np.quantile(boot, .025):.1f} to "
          f"{np.quantile(boot, .975):.1f} s")
    if flag:
        a, b = d["s"][d["lab"] == j][-1], d["s"][d["lab"] == j + 1][0]
        kind = "step (no earlier block)" if j == 0 else "step" if abs(L[j] - L[j - 1]) <= 3 else "drift"
        stays = np.all(np.abs(L[j + 1:] - L[j + 1]) <= 3)
        cod = codas.get(d["tag"], [])
        rec = [y["start"] for x, y in zip(cod, cod[1:]) if y["rec"] != x["rec"] and a <= y["start"] <= b]
        print(f"    change between {a:.0f} and {b:.0f} s: {kind}, {'persists' if stays else 'does not persist'}; "
              f"{lasting(d, a - 600, b + 600)}; REC file changes there {[round(x) for x in rec]}")
    return L, S, p, flag


def identity(D):
    """Which list is the Dominica 134a: median |z - S06 depth| at lag 0 and at the best lag in -60..60 s."""
    depth = cc.movement(next(Path(D, "S06").glob("sw16_134aprh*.mat")))[1]
    for k, (t, z) in c.clicks(D, {"sw16_134a", "sw16_134ad"}).items():
        ok = np.isfinite(z)
        t, z = t[ok], z[ok]
        med = {}
        for lag in range(-60, 61):
            i = ((t + lag) * 10).astype(int)
            m = (i >= 0) & (i < len(depth))
            med[lag] = (np.median(np.abs(z[m] - depth[i[m]])), np.mean(np.abs(z[m] - depth[i[m]]) < 2))
        b = min(med, key=lambda x: med[x][0])
        print(f"  {k}: median |z - S06| {med[0][0]:.1f} m at lag 0, {med[b][0]:.1f} m at {b:+d} s, under 2 m "
              f"{med[b][1]:.0%}{' -> the Dominica 134a' if med[b][1] >= .8 else ''}")


def score(data, codas=None, D=None):
    codas = codas or {}
    REF = references(data)
    scored = [k for k, d in data.items() if d["scored"] and k not in CONTROLS]
    print(f"{ID} score: {len(scored)} scored tags; not scored: "
          f"{[k for k, d in data.items() if not d['scored'] and k not in CONTROLS]}; eligible pauses "
          f"{sum(len(d['s']) for d in data.values())}, left out near a skip {sum(d['near'] for d in data.values())}")
    res = {k: report(data[k], REF[k], codas) for k in scored}
    print("controls (two blocks, split at the skip):")
    ctl = {k: report(data[k], REF[k], codas) for k in CONTROLS if k in data}
    L91, _, _, f91 = ctl["sw15_091a"]
    positive = f91 and abs(L91[1] - L91[0] + c.LOST_091A) <= 4
    contra = abs(ctl["sw15_078c"][0][1] - ctl["sw15_078c"][0][0]) >= STEP
    print(f"  091a step {L91[1] - L91[0]:+.1f} s: positive control {'detected' if positive else 'NOT DETECTED (abstain)'}; "
          f"078c step {ctl['sw15_078c'][0][1] - ctl['sw15_078c'][0][0]:+.1f} s: "
          f"{'CONTRADICTS a shared skip' if contra else 'no step of 6 s or more'}")
    if D is not None:
        print("identity of the sw16_134a lists (no vote):")
        identity(D)
    flagged = [k for k in scored if res[k][3]]
    p = {k: res[k][2] for k in scored}
    dates = sorted({k[:8] for k in scored})
    test = min(1., len(p) * min(p.values()))
    lodo = []
    for x in dates:
        own = [v for k, v in p.items() if k[:8] == x]
        rest = [v for k, v in p.items() if k[:8] != x]
        lodo.append(min(1., len(rest) * min(rest)) if rest else 1.)
        print(f"  {x}: {len(own)} tags, {sum(k[:8] == x for k in flagged)} flagged, date p {min(1., len(own) * min(own)):.4f}, "
              f"median p_tag {np.median(own):.3f}; without it {sum(k[:8] != x for k in flagged)} flagged, p {lodo[-1]:.4f}")
    up = sum(np.median([v for k, v in p.items() if k[:8] == x]) < .5 for x in dates)
    print(f"PRIMARY: {len(flagged)} of {len(scored)} scored tags flagged {flagged}; per date: "
          + ", ".join(f"{x} {sum(k[:8] == x for k in flagged)}/{sum(k[:8] == x for k in scored)}" for x in dates))
    verdict = ("abstains: the positive control 091a is not detected" if not positive else
               "fails: a new clock fault" if flagged else "fails: 078c steps" if contra else
               "holds for steps of 6 s or more at the measured sensitivity")
    print(f"verdict on 'one clock per tag apart from 091a': {verdict}")
    print(f"RESULT {ID} p={test:.4f} lodo_max={max(lodo):.4f} direction={up}/{len(dates)} units={len(scored)} "
          f"abstain={'no' if positive else 'yes'}")


# ---------- selftest ----------

def fake(rng, tag, hours=8., step=0., at=np.inf):
    """Synthetic tag: clicks every ~0.5 s in 40-min dives at 500 m with 5-15 s pauses about every 150 s;
    movement is smoothed noise with a bump 3 s after each pause start and 2 s after each end, `step` s
    later from `at` on (negative: the click file runs ahead, as on 091a)."""
    T, t, x = hours * 3600, [], 0.
    while x < T:
        if x % 3000 < 2400:
            t.append(x)
            x += rng.uniform(5, 15) if rng.random() < 1 / 300 else rng.uniform(.45, .55)
        else:
            x = (x // 3000 + 1) * 3000
    t = np.array(t)
    grid = np.arange(int(T * 10)) / 10
    moved = np.convolve(rng.normal(0, 1, len(grid)), np.ones(11) / 11, "same")
    depth = np.where(grid % 3000 < 2400, 500., 0.)
    s, e = pauses(t, moved, depth)
    for a, lag in ((s, 3), (e, 2)):
        for y in a + lag + np.where(a >= at, step, 0.):
            k = int(y * 10)
            moved[k - 30:k + 31] += np.exp(-(np.arange(-30, 31) / 15.) ** 2)
    return tag_data(tag, t, moved, depth)


def selftest():
    rng = np.random.default_rng(4)
    ref = np.cumsum(rng.normal(size=(2, 2 * SIDE + 1)), 1)
    X = np.cumsum(rng.normal(size=(40, 2, 2 * SIDE + 1)), -1) + 4 * ref
    want = [(cc.match(x, ref).argmax() - FAR) / 10 for x in X]
    assert lags(np.eye(40), parts(X, ref)).tolist() == want
    assert labels(0., np.r_[np.full(5, 10.), np.full(30, 8000.), np.full(3, 15000.), np.full(40, 22000.)],
                  "x").tolist() == [0] * 38 + [1] * 40
    assert labels(0., np.full(10, 1.), "x").tolist() == [0] * 10
    d = fake(rng, "sw98_001a", hours=4)
    want = cc.curves(d["t"], d["moved"], d["depth"])
    assert np.allclose(np.stack([windows(d["moved"], d["s"]), windows(d["moved"], d["e"])], 1), want)
    # a step in the middle is not flagged: shuffled blocks are half and half and flip between both lags
    data = {"sw98_001a": fake(rng, "sw98_001a", step=10, at=6 * 3600), "sw98_001b": fake(rng, "sw98_001b"),
            "sw98_002a": fake(rng, "sw98_002a"), "sw98_003a": fake(rng, "sw98_003a"),
            "sw15_091a": fake(rng, "sw15_091a", step=-c.LOST_091A, at=c.SKIP_091A),
            "sw15_078c": fake(rng, "sw15_078c")}
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        score(data)
    text = out.getvalue()
    print("\n".join("  " + x for x in text.splitlines() if "FLAGGED" in x or "RESULT" in x or "control" in x))
    assert "PRIMARY: 1 of 4 scored tags flagged ['sw98_001a']" in text, text
    assert "positive control detected" in text and "no step of 6 s or more" in text, text
    m = re.search(rf"RESULT {ID} p=([0-9.]+) lodo_max=([0-9.]+) direction=\d+/3 units=4 abstain=no$", text.strip())
    assert m and float(m[1]) <= .004 and float(m[2]) > .05, text
    pool = noise_pool(data["sw98_002a"])
    REF = references(data)
    n = len(data["sw98_002a"]["s"])
    S, flag, loc = tries(data["sw98_002a"], REF["sw98_002a"], pool, 12., 0, fixed=n - n // 5)[:3]
    assert flag and abs(S - 12) < 1.5 and abs(loc) <= 7200, (S, flag, loc)
    assert not tries(data["sw98_002a"], REF["sw98_002a"], pool, 0., 0)[1]


if __name__ == "__main__":
    D, mode = sys.argv[1], sys.argv[2]
    if mode == "--selftest":
        selftest()
        print(f"{ID} selftest ok")
    elif mode == "--calibrate":
        calibrate(load(D), D)
    elif mode == "--score":
        score(load(D), c.codas(D), D)
    else:
        raise SystemExit(__doc__)
