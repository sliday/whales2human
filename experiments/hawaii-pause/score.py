"""Does a whale off Hawaii hold back for two seconds after another whale's coda ends? See plan.md.

  score.py --selftest          synthetic worlds with a known answer
  score.py INPUTS --tags       the same rule on the Dominica tags, whose answer is known (T-465: 0.78)
  score.py INPUTS --power      how often the rule finds a planted pause in calls whose close timing was destroyed
  score.py INPUTS --score      the one planned score
INPUTS is a folder outside the repository with the files of inputs.sha256.
"""
import csv, hashlib, math, os, sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")  # eight workers, one thread each
import numpy as np

HERE = Path(__file__).resolve().parent
CUE, HISTORY, LIMIT, APART = 2.0, 60.0, 30.0, 1.0      # s, s, s, ms
LAM, SEED, NULLS = 1.0, 20261222, 400
SIZES = {"remote 2022-23": 0.44, "tags 2018": 0.68, "tags 2014-16": 0.78}


# ------------------------------------------------------------------ input

def opened(folder, name):
    """Rows of an input file whose digest is pinned. The one file of this repository is found next to us."""
    pins = dict(reversed(line.split()) for line in (HERE / "inputs.sha256").read_text().splitlines() if line)
    path = HERE.parent / name if name == "far-groups-codas.csv" else Path(folder) / name
    data = path.read_bytes()
    assert hashlib.sha256(data).hexdigest() == pins[name], f"{name} differs from the pinned version"
    return list(csv.DictReader(data.decode("utf-8-sig").splitlines()))


def clicks(row):
    gaps = [float(g) / 1000 for g in row["gaps_ms"].split()]
    return float(row["start"]) + np.concatenate([[0], np.cumsum(gaps)])


def echo(a, b):
    """T-1437's rule: three clicks and 75% of the shorter call match at one constant offset within 1.5 ms."""
    diff = (b[:, None] - a[None]).ravel()
    best = max(int((np.abs(diff - d) <= 0.0015).sum()) for d in diff)
    return best >= 3 and best >= 0.75 * min(len(a), len(b))


def hawaii(folder):
    """Series of calls: name, start, end, delay (ms), group. A series is an encounter, or a straight leg on 19 July."""
    series, dropped = defaultdict(list), 0
    for r in opened(folder, "near-join-calls.csv"):
        series[r["encounter"]].append((float(r["start"]), float(r["end"]), float(r["delay_ms"]), "", clicks(r)))
    far = opened(folder, "far-groups-codas.csv")
    for r in opened(folder, "hawaii-within-group-ipis.csv"):
        c = far[int(r["row_idx"])]
        series["2017-07-19 leg " + r["leg"]].append(
            (float(c["start"]), float(c["end"]), float(c["delay_ms"]), r["group"], clicks(c)))
    out = {}
    for name, calls in series.items():
        calls.sort(key=lambda c: c[:3])
        keep = []
        for c in calls:
            if any(0 < c[0] - k[0] <= 8 and abs(c[2] - k[2]) >= APART and echo(k[4], c[4]) for k in keep):
                dropped += 1
            else:
                keep.append(c)
        out[name] = tuple(np.array([c[i] for c in keep]) for i in range(4))
    return out, dropped


def tags(folder):
    """One series per tag. The wearer is direction 0, everybody else direction 9. A wearer's coda that another tag of the
    day lists with the same rhythm (2 ms) has an uncertain caller. It is left out."""
    rows, series = [], defaultdict(list)
    for r in opened(folder, "retagged.csv"):
        gaps, n = [float(r[f"ICI{k}"] or 0) for k in range(1, 41)], int(float(r["nClicks"]))
        if r["Focal"] and n <= 40 and all(g > 0 for g in gaps[:n - 1]):
            rows.append((r["Tag"], float(r["TsTo"]), float(r["Focal"]), gaps[:n - 1]))
    for tag, start, focal, gaps in rows:
        if focal and any(o[0][:5] == tag[:5] and o[0] != tag and len(o[3]) == len(gaps)
                         and all(abs(x - y) <= 0.002 for x, y in zip(gaps, o[3])) for o in rows):
            continue
        series[tag].append((start, start + sum(gaps), 0.0 if focal else 9.0, ""))
    return {k: tuple(np.array(x) for x in zip(*sorted(v))) for k, v in series.items()}


# ------------------------------------------------------------------ silences, cues and the model

def silences(series, listener=None):
    """From the end of each call to its caller's next start, if that comes within 30 s. (name, call, from, length)"""
    cases = []
    for name, (s, e, d, g) in series.items():
        for i in range(len(s)):
            if listener is None or d[i] == listener:
                later = np.flatnonzero((np.abs(d - d[i]) < APART) & (g == g[i]) & (np.arange(len(s)) > i))
                if len(later) and 0 < s[later[0]] - e[i] <= LIMIT:         # a start before the end is another whale
                    cases.append((name, i, e[i], s[later[0]] - e[i]))
    return cases


def table(series, cases, which="near", window=(0.0, CUE), stratum=lambda name: name[:10]):
    """For every start, the covariates (cue, others, own) of all silences of its stratum that lasted as long."""
    strata, rows = defaultdict(list), []
    for k, c in enumerate(cases):
        strata[stratum(c[0])].append(k)
    for members in strata.values():
        order = sorted(members, key=lambda k: cases[k][3])
        at = np.array([cases[k][3] for k in order])
        for k in members:
            name, i, t0, length = cases[k]
            m = np.searchsorted(at, length, "right")
            s, e, d, g = series[name]
            same = (np.abs(d - d[i]) < APART) & (g == g[i])
            other = np.sort(e[(np.abs(d - d[i]) >= APART) & (g == g[i]) if which == "near" else g != g[i]])
            count = lambda ends, lo, hi: np.searchsorted(ends, hi, "right") - np.searchsorted(ends, lo, "right")
            t = t0 + at[:m]
            rows.append(np.column_stack([order[:m], np.full(m, k), count(other, t - window[1], t - window[0]) > 0,
                                         np.log1p(count(other, t - HISTORY, t - CUE)),
                                         np.log1p(count(np.sort(e[same]), t - HISTORY, t + 1e-9))]))
    X = np.concatenate(rows)
    X = X[np.argsort(X[:, 0], kind="stable")]
    return X[:, 0].astype(int), X[:, 1].astype(int), X[:, 2:]


def fit(event, member, X, columns=(0, 1, 2)):
    """Cox partial likelihood with a ridge of 1. Returns the coefficients, expected cue starts and observed cue starts."""
    X = X[:, columns]
    _, first, size = np.unique(event, return_index=True, return_counts=True)
    group = np.repeat(np.arange(len(first)), size)
    self_ = event == member
    beta = np.zeros(X.shape[1])
    for _ in range(60):
        eta = X @ beta
        eta -= np.repeat(np.maximum.reduceat(eta, first), size)
        w = np.exp(eta)
        w /= np.repeat(np.add.reduceat(w, first), size)
        mean = np.add.reduceat(w[:, None] * X, first)
        grad = X[self_].sum(0) - mean.sum(0) - LAM * beta
        hess = (w[:, None] * X).T @ X - mean.T @ mean + LAM * np.eye(len(beta))
        step = np.linalg.solve(hess, grad)
        beta += step
        if np.abs(step).max() < 1e-9:
            break
    expected = float((np.add.reduceat(X[:, 0], first) / size).sum())
    return beta, expected, int(X[self_, 0].sum())


def spread(T, beta, label, columns=(0, 1, 2)):
    """Standard error of the cue's coefficient when silences of one unit may be alike (Lin and Wei's grouped sandwich)."""
    event, member, X = T
    X = X[:, columns]
    _, first, size = np.unique(event, return_index=True, return_counts=True)
    eta = X @ beta
    eta -= np.repeat(np.maximum.reduceat(eta, first), size)
    w = np.exp(eta)
    w /= np.repeat(np.add.reduceat(w, first), size)
    mean = np.repeat(np.add.reduceat(w[:, None] * X, first), size, axis=0)
    hess = (w[:, None] * X).T @ X - (w[:, None] * mean).T @ X + LAM * np.eye(len(beta))
    residual = ((event == member) - w)[:, None] * (X - mean)
    units, which = np.unique(label[member], return_inverse=True)
    total = np.zeros((len(units), len(beta)))
    np.add.at(total, which, residual)
    inverse = np.linalg.inv(hess)
    return math.sqrt((inverse @ (total.T @ total) @ inverse)[0, 0] * len(units) / (len(units) - 1))


def jackknife(T, label, columns=(0, 1, 2)):
    """Leave out all silences of one unit in turn, as starts and as comparisons."""
    event, member, X = T
    betas = []
    for u in np.unique(label):
        keep = (label[event] != u) & (label[member] != u)
        betas.append(fit(event[keep], member[keep], X[keep], columns)[0][0])
    b = np.array(betas)
    return math.sqrt((len(b) - 1) / len(b) * ((b - b.mean()) ** 2).sum()), dict(zip(np.unique(label), b))


def units(cases, seconds=600.0):
    names = {}
    return np.array([names.setdefault((c[0], int(c[2] // seconds)), len(names)) for c in cases])


def null_world(job):
    """The same score after every track was moved by 10-30 s: what the rule says when no whale minds another."""
    series, k, mix, kw = job
    world = mix(series, np.random.default_rng((SEED, 1, k)))
    cases = silences(world, kw.pop("listener", None))
    return fit(*table(world, cases, **kw))[0][0]


def summary(series, pool, mix=None, listener=None, nulls=NULLS, **kw):
    cases = silences(series, listener)
    T = table(series, cases, **kw)
    beta, expected, seen = fit(*T)
    null = np.array(list(pool.map(null_world, [(series, k, mix or scramble, dict(kw, listener=listener))
                                               for k in range(nulls)], chunksize=8)))
    se = max(spread(T, beta, units(cases)), jackknife(T, units(cases))[0], null.std(ddof=1))
    return dict(name=cases, starts=len(cases), seen=seen, expected=expected, raw=math.exp(beta[0]), se=se,
                null=np.median(null), b=beta[0] - np.median(null), p=(1 + (null <= beta[0]).sum()) / (nulls + 1), table=T)


def show(name, r):
    lo, hi, one = (math.exp(r["b"] + z * r["se"]) for z in (-1.96, 1.96, -1.645))
    print(f"{name:36s} {r['starts']:5d} starts, {r['seen']:3d} in the cue window vs {r['expected']:5.1f} | HR {math.exp(r['b']):.2f} "
          f"({lo:.2f}-{hi:.2f}), one-sided lower limit {one:.2f}, p {r['p']:.3f} | uncorrected {r['raw']:.2f}, no-effect worlds {math.exp(r['null']):.2f}", flush=True)


def reading(b, se, p, starts, expected, without, far=1.0):
    """The plan's table. `without`: corrected log hazard ratios with each encounter left out."""
    if starts < 100 or expected < 20:
        return "EVIDENCE GAP"
    if b + 1.96 * se < 0 and p <= 0.05 and max(without) < 0 and b < far:
        return "TRANSFERS"
    gone = [k for k, v in SIZES.items() if b - 1.645 * se > math.log(v) and min(without) > math.log(v)]
    return "NO PAUSE AS LARGE AS ON: " + ", ".join(gone) if gone else "UNDETERMINED"


# ------------------------------------------------------------------ worlds with a known answer

def scramble(series, rng):
    """Move the calls of each track together by 10-30 s, so bouts and own rhythms stay and close timing goes. A track
    takes a call within 0.5 ms of its last direction and 120 s of its last call."""
    out = {}
    for name, (s, e, d, g) in series.items():
        tracks, move = [], np.zeros(len(s))
        for i in np.argsort(s):
            near = [t for t in tracks if t[2] == g[i] and abs(t[0] - d[i]) <= 0.5 and s[i] - t[1] <= 120]
            t = min(near, key=lambda t: abs(t[0] - d[i])) if near else [0, 0, g[i], rng.uniform(10, 30) * rng.choice((-1, 1))]
            if not near:
                tracks.append(t)
            t[0], t[1], move[i] = d[i], s[i], t[3]
        order = np.argsort(s + move)
        out[name] = tuple(np.asarray(x)[order] for x in (s + move, e + move, d, g))
    return out


def plant(series, size, rng, travel=0.0):
    """A listener due to start within 2 s after a near call ends waits those 2 s out with probability 1 - size."""
    out = {}
    for name, (s, e, d, g) in series.items():
        s, e = s.copy(), e.copy()
        for i in np.argsort(s):
            other = (np.abs(d - d[i]) >= APART) & (g == g[i])
            late = s[i] - e[other] - rng.uniform(0, travel) if travel else s[i] - e[other]
            if ((late > 0) & (late <= CUE)).any() and rng.uniform() > size:
                s[i], e[i] = s[i] + CUE, e[i] + CUE
        order = np.argsort(s)
        out[name] = tuple(np.asarray(x)[order] for x in (s, e, d, g))
    return out


def together(series, rng):
    """For the tags: all other whales move together against the wearer."""
    out = {}
    for name, (s, e, d, g) in series.items():
        move = np.where(d > 0, rng.uniform(10, 30) * rng.choice((-1, 1)), 0.0)
        order = np.argsort(s + move)
        out[name] = tuple(np.asarray(x)[order] for x in (s + move, e + move, d, g))
    return out


def one_world(job):
    series, size, travel, null, sd, k = job
    rng = np.random.default_rng((SEED, 7, k))
    world = plant(scramble(series, rng), size, rng, travel)
    cases = silences(world)
    T = table(world, cases)
    beta, expected, _ = fit(*T)
    label = np.array([hash(c[0][:10]) for c in cases])
    without = [b - null for b in jackknife(T, label)[1].values()]
    b, se = beta[0] - null, max(spread(T, beta, units(cases)), sd)
    return b, reading(b, se, 0.0, len(cases), expected, without)


def power(series, pool, worlds=100):
    null = np.array(list(pool.map(null_world, [(series, 10_000 + k, scramble, {}) for k in range(200)], chunksize=8)))
    print("pause  travel  median HR  transfers  excludes .44  .68  .78  undetermined")
    for size, travel in ((1, 0), (0.78, 0), (0.68, 0), (0.44, 0), (0.68, 1.3), (0.44, 1.3)):
        jobs = [(series, size, travel, np.median(null), null.std(ddof=1), k) for k in range(worlds)]
        b, said = zip(*pool.map(one_world, jobs, chunksize=4))
        share = lambda word: sum(word in x for x in said) / worlds
        print(f"{size:5.2f}  {travel:6.1f}  {math.exp(np.median(b)):9.2f}  {share('TRANSFERS'):9.0%}  {share('remote'):12.0%} "
              f"{share('tags 2018'):4.0%} {share('tags 2014'):4.0%}  {share('UNDETERMINED'):12.0%}", flush=True)


def selftest():
    rng = np.random.default_rng(1)
    assert echo(np.array([0, .1, .3, .4]), np.array([1, 1.1, 1.3, 1.4])) and not echo(np.array([0, .1, .3]), np.array([1, 1.2, 1.25]))
    world = {}
    for k in range(4):
        calls = []
        for d in (0.0, 5.0):
            t = 0.0
            while t < 6000:
                t += rng.gamma(4, 1.5)
                calls.append((t, t + 0.8, d, ""))
                t += 0.8
        world[f"place-{k}   "] = tuple(np.array(x) for x in zip(*sorted(calls)))
    for size, lo, hi in ((1.0, 0.88, 1.14), (0.4, 0.3, 0.6)):
        w = plant(world, size, rng)
        beta, expected, seen = fit(*table(w, silences(w)))
        print(f"planted {size}: HR {math.exp(beta[0]):.3f}, {seen} vs {expected:.1f}")
        assert lo < math.exp(beta[0]) < hi
    # a call that ends after the start is never a cue, one that ends before it is
    one = {"x": (np.array([0., 5., 5.5]), np.array([1., 7., 6.]), np.array([0., 9., 0.]), np.array([""] * 3))}
    assert fit(*table(one, silences(one)))[2] == 0
    one["x"][1][1] = 5.4
    assert fit(*table(one, silences(one)))[2] == 1
    assert reading(-0.5, 0.1, 0.01, 500, 60, [-0.4]) == "TRANSFERS" and reading(-0.5, 0.1, 0.01, 90, 60, [-0.4]) == "EVIDENCE GAP"
    assert reading(0.0, 0.1, 0.5, 500, 60, [0.0]).endswith("tags 2014-16") and reading(-0.3, 0.2, 0.1, 500, 60, [-0.9]) == "UNDETERMINED"
    print("selftest passed")


def main():
    if "--selftest" in sys.argv:
        return selftest()
    folder = sys.argv[1]
    with ProcessPoolExecutor(8) as pool:
        if "--tags" in sys.argv:
            return show("Dominica tags 2014-16", summary(tags(folder), pool, together, 0.0, stratum=str))
        series, dropped = hawaii(folder)
        print("calls", {k: len(v[0]) for k, v in series.items()}, "| echo copies dropped", dropped)
        if "--power" in sys.argv:
            return power(series, pool)
        assert "--score" in sys.argv
        near = summary(series, pool)
        july = {k: v for k, v in series.items() if k.startswith("2017-07-19")}
        far = summary(july, pool, which="far")
        days = sorted({k[:10] for k in series})
        T, label = near["table"], np.array([days.index(c[0][:10]) for c in near["name"]])
        without = {days[k]: b - near["null"] for k, b in jackknife(T, label)[1].items()}
        show("NEAR callers, five encounters", near)
        print("   without one encounter:", {k: round(math.exp(b), 2) for k, b in without.items()})
        print("READING:", reading(near["b"], near["se"], near["p"], near["starts"], near["expected"], without.values(), far["b"]))
        print("\nReported, never in a reading, except that the far row must lie above the near one to transfer")
        show("19 July, groups 7 km or more apart", far)
        show("19 July, callers of one group", summary(july, pool))
        show("four other encounters", summary({k: v for k, v in series.items() if k not in july}, pool))
        for lo, hi in ((0, 0.5), (0.5, 1), (1, 2), (2, 4)):
            show(f"near, {lo}-{hi} s after the end", summary(series, pool, window=(lo, hi)))


if __name__ == "__main__":
    main()
