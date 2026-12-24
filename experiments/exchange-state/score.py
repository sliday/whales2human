"""Does a whole exchange of codas tell what the tagged whale is doing? See plan.md.

  score.py INPUTS --open      seven open encounters, the rule trained on the other six
  score.py INPUTS --held      four held-out encounters, one rule from all open ones
  score.py INPUTS --power     how often a planted link is found (two minutes on twelve cores)
INPUTS is a folder outside the repository with retagged.csv (S19A). Situations come from situations.csv, made by states.py without any sound.
"""
import csv, hashlib, os, sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")
import numpy as np

HERE = Path(__file__).resolve().parent
DIGEST = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
OPEN = {"061": "061", "078": "078", "090": "090+091", "091": "090+091", "103": "103", "106": "106", "115": "115", "133": "133+134", "134": "133+134"}
HELD = {"085": "085", "097": "097+100", "100": "097+100", "119": "119", "114": "114"}
CLASS = {"sinking_shallow": 0, "deep_descent": 0, "rising_shallow": 1, "deep_ascent": 1, "stay": 2}
NAMES = ("going down", "coming up", "staying shallow")
PAIRS = ((0, 1), (0, 2), (1, 2))
SIGNS = ("number of codas", "codas a minute", "time between starts", "overlap", "duration", "clicks", "pace", "spread of pace",
         "share 1+1+3", "share 5R", "share 4R", "share long", "number of kinds")


def read(folder):
    """Codas by tag (start, duration, clicks, kind, made by the wearer), situation of every 10 s window, time on the whale."""
    data = (Path(folder) / "retagged.csv").read_bytes()
    assert hashlib.sha256(data).hexdigest() == DIGEST, "retagged.csv differs from the pinned version"
    codas, where = defaultdict(list), defaultdict(list)
    for r in csv.DictReader(data.decode("utf-8-sig").splitlines()):
        codas[r["Tag"]].append((float(r["TsTo"]), float(r["Duration"]), int(float(r["nClicks"])), r["decision_tree_coda_type"], r["Focal"] not in ("", "0", "0.0")))
    for r in csv.DictReader(open(HERE / "situations.csv")):
        where["sw" + r["tag"][5:]] += [CLASS.get(r["situation"], -1)] * ((int(r["end_s"]) - int(r["start_s"])) // 10)
    on = {"sw" + r["tag"][5:]: (int(r["on_whale_s"]), int(r["off_whale_s"])) for r in csv.DictReader(open(HERE.parent / "behaviour-labels" / "deployments.csv"))}
    return codas, where, on


def exchanges(codas):
    """Runs of three codas or more with less than 30 s from one start to the next."""
    codas, out, run = sorted(codas), [], []
    for c in codas + [(1e12,)]:
        if run and c[0] - run[-1][0] >= 30:
            out += [run] if len(run) >= 3 else []
            run = []
        run.append(c)
    return out


def signs(run):
    s, d, n = (np.array([c[i] for c in run], float) for i in range(3))
    kind, m, d = [c[3] for c in run], len(run), np.maximum(d, 0.05)
    pace, end = np.log(d / np.maximum(n - 1, 1)), np.maximum.accumulate(s + d)
    share = lambda start: sum(k.startswith(start) for k in kind) / m
    return [np.log(m), np.log(60 * (m - 1) / max(s[-1] - s[0], 1)), np.log(np.median(np.diff(s)) + 0.2), np.mean(s[1:] < end[:-1]), np.log(d).mean(), np.log(n).mean(),
            pace.mean(), pace.std(), kind.count("1+1+3") / m, share("5R"), share("4R"), np.mean(n >= 7), len(set(kind)) / m ** 0.5]


def table(folder, encounters, single=True, other=None):
    """(encounter, tag, class, codas) of every exchange. single: of the tags of one day only the one with most exchanges."""
    codas, where, on = read(folder)
    where = other or where
    rows = []
    for tag in sorted(codas):
        if tag[2:5] not in encounters or tag == "sw133b":              # no coda of 133b is credited to its wearer (Focal is blank in all 157 rows)
            continue
        for run in exchanges(codas[tag]):
            if run[0][0] >= on[tag][0] + 20 and run[-1][0] <= on[tag][1] - 60:
                top = Counter(where[tag][int(run[0][0] // 10):int(run[-1][0] // 10) + 1]).most_common(1)
                if top and top[0][0] >= 0:
                    rows.append((encounters[tag[2:5]], tag, top[0][0], run))
    count = Counter(r[1] for r in rows)
    best = {tag[2:5]: max((count[t], t) for t in count if t[2:5] == tag[2:5])[1] for tag in count}
    return [r for r in rows if not single or best[r[1][2:5]] == r[1]]


def arrays(rows, part=lambda run: run):
    rows = [(e, t, y, part(run)) for e, t, y, run in rows]
    rows = [r for r in rows if len(r[3]) >= 3]
    return np.array([r[0] for r in rows]), np.array([r[1] for r in rows]), np.array([r[2] for r in rows]), np.array([signs(r[3]) for r in rows])


def scaled(X, e):
    X, whole = X.copy(), 0.15 * X.std(0) + 1e-9
    for q in set(e):
        X[e == q] = (X[e == q] - X[e == q].mean(0)) / (X[e == q].std(0) + whole)
    return X


def rule(X, y):
    """Linear rule: class means shrunk towards zero, covariance shrunk half way to a multiple of the identity."""
    mean = np.array([X[y == c].sum(0) / ((y == c).sum() + 3) for c in range(3)])
    S = (X - mean[y]).T @ (X - mean[y]) / len(X)
    return np.linalg.solve(0.5 * S + 0.5 * np.eye(len(S)) * np.trace(S) / len(S), mean.T).T


def ranked(V, y, e, only=None):
    """Share of pairs from one encounter and two classes that are ranked right."""
    share, weight = [], []
    for q in np.unique(e):
        for a, b in [only] if only else PAIRS:
            i, j = np.flatnonzero((e == q) & (y == a)), np.flatnonzero((e == q) & (y == b))
            if len(i) and len(j):
                D = (V[i, a] - V[i, b])[:, None] - (V[j, a] - V[j, b])[None]
                share.append(np.mean((D > 0) + 0.5 * (D == 0)))
                weight.append(len(i) * len(j) / (len(i) + len(j)))
    return np.average(share, weights=weight) if share else np.nan


def left_out(X, y, e):
    V = np.zeros((len(X), 3))
    for q in np.unique(e):
        V[e == q] = X[e == q] @ rule(X[e != q], y[e != q]).T
    return V


def turned(y, tag, rng):
    y = y.copy()
    for t in np.unique(tag):
        i = np.flatnonzero(tag == t)
        y[i] = np.roll(y[i], rng.integers(len(i)))
    return y


def against(f, y, tag, seed=1, n=4999):
    """Score, median and 95% range of the rotated scores, one-sided p."""
    rng, s = np.random.default_rng(seed), f(y)
    z = np.array([f(turned(y, tag, rng)) for _ in range(n)])
    z = z[np.isfinite(z)]
    return s, np.median(z), *np.quantile(z, (0.025, 0.975)), (1 + (z >= s - 1e-12).sum()) / (len(z) + 1)


def show(name, r):
    print(f"{name}: {r[0]:.1%} of pairs ranked right, chance {r[1]:.1%} ({r[2]:.1%} to {r[3]:.1%}), p = {r[4]:.4f}", flush=True)


# ---------------------------------------------------------------- made-up worlds: real exchanges, situations rotated, a link planted inside the natural spread of the signs

def link(Z, size, rng):
    w, V = np.linalg.eigh(np.cov(Z.T))
    B, I = V[:, w > 0.35] * np.sqrt(w[w > 0.35]), V[:, w > 0.35] / np.sqrt(w[w > 0.35])
    g = rng.normal(size=(3, B.shape[1]))
    g -= g.mean(0)
    g *= size / np.mean([np.linalg.norm(g[a] - g[b]) for a, b in PAIRS])
    return g @ B.T, I, g


def world(job):
    (e, t, y, X), size, seed, new = job
    rng, chance = np.random.default_rng((4, seed)), []
    yy, Z = turned(y, t, rng), scaled(X, e)
    M, I, g = link(Z, size, rng)
    Z = Z + M[yy]
    perfect = ranked(Z @ I @ g.T - 0.5 * (g ** 2).sum(1), yy, e)
    Z = scaled(Z, e)
    s = ranked(left_out(Z, yy, e), yy, e)
    found = (1 + sum(ranked(left_out(Z, q, e), q, e) >= s for q in (turned(yy, t, rng) for _ in range(99)))) / 100 <= 0.05
    W, ee = rule(Z, yy), np.repeat(np.arange(len(new)), new)           # new encounters with the same link
    q, h = X[rng.choice(len(X), len(ee))], y[rng.choice(len(y), len(ee))]
    Q = scaled(scaled(q, ee) + M[h], ee)
    s = ranked(Q @ W.T, h, ee)
    kept = (1 + sum(ranked(Q @ W.T, turned(h, ee, rng), ee) >= s for _ in range(99))) / 100 <= 0.05
    return perfect, found, kept


def power(folder, worlds=1000):
    data = arrays(table(folder, OPEN))
    new = list(Counter(arrays(table(folder, HELD))[0].tolist()).values())
    with ProcessPoolExecutor(12) as pool:
        for size in (0, 0.8, 1.2, 1.6):
            r = np.mean(list(pool.map(world, [(data, size, k, new) for k in range(worlds)], chunksize=20)), 0)
            print(f"a perfect reader ranks {r[0]:.0%} right: found {r[1]:.0%}, repeated on the held-out encounters {r[2]:.0%}", flush=True)


def main():
    folder = sys.argv[1]
    if "--power" in sys.argv:
        return power(folder)
    e, t, y, X = arrays(table(folder, OPEN))
    Z = scaled(X, e)
    if "--open" in sys.argv:
        print(len(y), "exchanges:", ", ".join(f"{n} {k}" for n, k in zip(np.bincount(y), NAMES)))
        r = against(lambda q: ranked(left_out(Z, q, e), q, e), y, t)
        show("MAIN", r)
        print("READING:", "FOUND" if r[4] <= 0.05 else "NOT FOUND")
        few = Z[:, 1:12]
        show("without the number of codas and of kinds", against(lambda q: ranked(left_out(few, q, e), q, e), y, t, 2))
        print("without one encounter:", ", ".join(f"{q} {ranked(left_out(scaled(X[e != q], e[e != q]), y[e != q], e[e != q]), y[e != q], e[e != q]):.0%}" for q in np.unique(e)))
    else:
        assert "--held" in sys.argv
        e2, t2, y2, X2 = arrays(table(folder, HELD))
        V = scaled(X2, e2) @ rule(Z, y).T
        print(len(y2), "held-out exchanges:", ", ".join(f"{n} {k}" for n, k in zip(np.bincount(y2), NAMES)))
        r = against(lambda q: ranked(V, q, e2), y2, t2, 3)
        show("HELD OUT", r)
        print("READING:", "CONFIRMED" if r[4] <= 0.05 else "NOT CONFIRMED")


if __name__ == "__main__":
    main()
