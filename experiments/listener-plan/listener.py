"""Do heard codas help to forecast a whale's next movement? The scorer of plan.md.

python3 -s listener.py counts S19A.csv MOVEDIR              codas and moments of each date, no movement score
python3 -s listener.py copies S19A.csv MOVEDIR              can every date give 999 displaced copies? no score
python3 -s listener.py real   S19A.csv MOVEDIR MODELDIR --plan-commit SHA
                                                            the real pairing, once, after the plan is public
Trials on displaced codas, with and without planted reactions: power.py.
"""
import collections
import csv
import decimal
import hashlib
import json
import math
import pathlib
import subprocess
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import forecast as F

SEC = 1_000_000                     # all coda times are whole microseconds
S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
SEED, COPIES, BIG = 20270101, 999, "2015-03-02"
DEFAULT = (.2250, .4668, .8151, .6585, .0824)      # share of codas listed at 0-0.5, 0.5-2, 2-200, 200-400, over 400 m
# date: tag, first and last second on the whale, real moments, listed shares
DATES = {
    "2014-04-16": ("14_106a", 9925, 30598, 31, DEFAULT),
    "2014-04-29": ("14_119b", 0, 31572, 59, (.2250, .2131, .9709, .6585, .0824)),
    "2015-03-02": ("15_061b", 0, 26738, 793, DEFAULT),
    "2015-03-19": ("15_078a", 0, 35538, 102, (.2250, .4668, .8151, .6585, .0191)),
    "2015-03-26": ("15_085a", 0, 34153, 291, DEFAULT),
    "2015-03-31": ("15_090b", 0, 32423, 180, (.6561, .8138, .9908, .8656, .0405)),
    "2015-04-01": ("15_091b", 5373, 29500, 103, (.0836, .4668, .9592, .8284, .0824)),
    "2015-04-07": ("15_097a", 0, 23060, 41, DEFAULT),
    "2015-04-10": ("15_100b", 0, 33917, 96, DEFAULT),
    "2016-04-12": ("16_103a", 0, 22118, 132, DEFAULT),
    "2016-04-24": ("16_115b", 0, 2908, 38, DEFAULT),
    "2016-05-12": ("16_133a", 0, 22222, 27, (.2250, .4668, .8151, .3196, .0108)),
    "2016-05-13": ("16_134a", 0, 13194, 30, DEFAULT)}
SPIKE = {"15_078a": 3999}           # one second with a false jump in depth


def kind(row):
    name, clicks = row["guy_coda_type"], int(float(row["nClicks"]))
    return 0 if name.startswith("1+1+3") else 1 if name.startswith("5R") else 2 if clicks == 4 else 3 if clicks >= 6 else 4


def codas(path):
    """Per tag: heard and own codas, each row (start, end, kind) in microseconds."""
    raw = pathlib.Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != S19A:
        sys.exit("unexpected S19A version")
    tags = collections.defaultdict(list)
    whole = lambda x: int((x * SEC).to_integral_value(decimal.ROUND_HALF_UP))
    for r in csv.DictReader(raw.decode("utf-8-sig").splitlines()):
        if r["Tag"] != "sw133b" and r["Focal"] != "":
            start = decimal.Decimal(r["TsTo"])
            length = sum(decimal.Decimal(r[f"ICI{k}"] or 0) for k in range(1, 41))
            tags[f"{r['Date'][-2:]}_{r['Tag'][2:]}"].append((whole(start), whole(start + length), int(float(r["Focal"])), kind(r)))
    out = {}
    for tag, rows in tags.items():
        rows.sort()
        rows = np.array([r for i, r in enumerate(rows) if i == 0 or r[0] - rows[i - 1][0] >= 10_000])
        out[tag] = [rows[rows[:, 2] == who][:, [0, 1, 3]] for who in (0, 1)]
    return out


def setup(table, folder):
    """One record per date, its codas on the whale only."""
    calls, D = codas(table), {}
    for d, (tag, on, off, real, share) in DATES.items():
        rec = dict(np.load(pathlib.Path(folder) / f"{tag}.npz"))
        rec["until"] = min(int(rec["until"]), off - 5)
        inside = [c[(c[:, 0] >= on * SEC) & (c[:, 1] < off * SEC)] for c in calls[tag]]
        v = dict(tag=tag, on=on, off=off, rec=rec, heard=inside[0], own=inside[1], share=np.array(share),
                 bad=F.total((~rec["fine"]).astype(int)), cap=real)
        if len(moments(v, v["heard"])) != real:
            sys.exit(f"{d}: {len(moments(v, v['heard']))} moments, the plan says {real}")
        D[d] = v
    return D


def moments(v, heard):
    """Whole seconds, every 5 s inside exchanges."""
    rec, on, off = v["rec"], v["on"], v["off"]
    e = np.sort(np.r_[heard[:, 1], v["own"][:, 1]])
    cut = np.flatnonzero(np.diff(e) > 60 * SEC)
    found = [np.empty(0, int)]
    for a, b in zip(e[np.r_[0, cut + 1]], e[np.r_[cut, len(e) - 1]]):
        t = np.arange(a // SEC + 5, b // SEC + 6, 5)
        t = t[(t >= 40) & (t + 60 < min(len(rec["p"]) - 12, rec["until"]))]
        t = t[v["bad"][t + 60] == v["bad"][t - 25]]
        if len(t) >= 16:
            found.append(t)
    t = np.unique(np.concatenate(found) // 5 * 5)
    t = t[(t >= on + 45) & (t + 65 < min(off, rec["until"]))]
    s = SPIKE.get(v["tag"], -10**6)
    return t[(s < t - 10) | (s > t + 31)]


def shifted(rng, v, g, moved):
    """The stream moved 60 to 600 s, at least 60 s from its true place (moved = microseconds each coda already is away)."""
    for _ in range(200):
        s = int(rng.integers(60 * SEC, 600 * SEC + 1)) * (1 if rng.integers(0, 2) else -1)
        if moved is not None and np.abs(moved + s).min() < 60 * SEC:
            continue
        keep = (g[:, 0] + s >= v["on"] * SEC) & (g[:, 1] + s < v["off"] * SEC)
        if keep.sum() >= 3 and 10 * keep.sum() >= 7 * len(g):
            return g[keep] + np.array([s, s, 0]), (np.zeros(len(g), np.int64) if moved is None else moved)[keep] + s
    return None, None


def cutdown(rng, t, cap):
    a = int(rng.integers(0, max(len(t) - cap, 0) + 1))
    return t[a:a + cap]


def copies(rng, v, g, moved, n, cap=None):
    """n displaced copies of the stream g, each with its own moments; None if the date cannot give them."""
    out = []
    for _ in range(6 * n):
        h, _ = shifted(rng, v, g, moved)
        if h is None:
            return None
        t = moments(v, h)
        if len(t) >= 16:
            out.append((h, cutdown(rng, t, cap or v["cap"])))
            if len(out) == n:
                return out
    return None


def count(times, t, a, b):
    """How many of the sorted times fall in [t+a, t+b)."""
    return np.searchsorted(times, (t + b) * SEC) - np.searchsorted(times, (t + a) * SEC)


def movement(v, rec, t, model):
    """What does not depend on heard codas: outcomes, forecast, past columns, state columns."""
    p, own = rec["p"], np.sort(v["own"][:, 1])
    rate, up = F.total(rec["rate"]), F.total(rec["up"])
    m = lambda c, a, b: (c[t + b] - c[t + a]) / (b - a)
    v1, d5 = (p[t - 5] - p[t - 15]) / 10, np.maximum(p[t - 5], 0)
    past = np.column_stack([v1, (p[t - 15] - p[t - 25]) / 10, np.log(m(rate, -15, -5) + .1), np.log(m(rate, -25, -15) + .1), m(up, -15, -5),
                            np.log1p(d5), np.log1p(d5)**2, v1 * np.log1p(d5), np.minimum(p[t - 5] / 50, 6),
                            count(own, t, -15, 0), np.log1p(count(own, t, -65, -5))])
    layer = np.searchsorted([.5, 2, 200, 400], p[t[:, None] - np.arange(1, 6)], "right")      # 0 to 4, from the surface down
    d8 = np.log1p(np.maximum(p[t - 8], 0))
    state = np.column_stack([d8, d8**2, np.minimum(p[t - 8] / 50, 6), count(own, t, -8, 0) > 0, count(own, t, -15, 0), np.log1p(count(own, t, -65, -5)),
                             v["share"][layer].mean(1), v["share"][layer].min(1), (layer <= 1).mean(1), (layer >= 3).mean(1), past[:, :5]])
    return F.outcomes(rec, t), F.predict(model, rec, t), past, state


def ten_cues(v, g, t):
    """The last coda that ended in [t-5, t). The control window asks the same at t+71, after the longest outcome."""
    g = g[np.lexsort((g[:, 0], g[:, 1]))]
    own = v["own"][np.lexsort((v["own"][:, 0], v["own"][:, 1]))]
    n, last = count(g[:, 1], t, -5, 0), np.searchsorted(g[:, 1], t * SEC) - 1
    on, at = n > 0, np.maximum(last, 0)
    k = np.where(on, g[at, 2], -1)
    before = np.where(last > 0, g[np.maximum(last - 1, 0), 2], -1)
    j = np.searchsorted(own[:, 1], (t - 5) * SEC) - 1
    mine = np.where(j >= 0, own[np.maximum(j, 0), 2], -2) if len(own) else np.full(len(t), -2)
    return np.column_stack([on, np.maximum(n - 1, 0), np.where(on, t - g[at, 1] / SEC, 0), np.where(on, (g[at, 1] - g[at, 0]) / SEC, 0),
                            *[k == c for c in range(4)], on & (k == before), on & (k == mine)]).astype(float)


def timing(g, t):
    """A coda is running; the last one ended 0-1, 1-2, 2-4, 4-8 s ago."""
    start, end, now = np.sort(g[:, 0]), np.sort(g[:, 1]), t * SEC
    j = np.searchsorted(end, now, "right")
    ago = np.where(j > 0, now - end[np.maximum(j - 1, 0)], 10**15)
    return np.column_stack([np.searchsorted(start, now) > j, *[(ago >= a * SEC) & (ago < b * SEC) for a, b in ((0, 1), (1, 2), (2, 4), (4, 8))]]).astype(float)


def stream(v, g, t, grid, fixed):
    """All columns of one stream on one date."""
    y, forecast, past, state = (x[np.searchsorted(grid, t)] for x in fixed)
    recent, rate = np.log1p(count(np.sort(g[:, 1]), t, -65, -5)), np.log1p(count(np.sort(g[:, 0]), t, -30, 0))
    return dict(y=y, main=(np.column_stack([past, recent]), forecast), other=(np.column_stack([state, rate]), forecast),
                cues=ten_cues(v, g, t), later=ten_cues(v, g, t + 71), now=timing(g, t), control=timing(g, t + 71), tag=v["tag"])


def standard(a):
    return (a - a.mean(0)) / (a.std(0) + 1e-9)


def leftover(Y, A, cuts, w, tags):
    """Outcomes after a ridge fitted on the other dates, scaled within dates, whitened. Also the design."""
    low, high = np.percentile(Y, [1, 99], 0)
    Y = np.clip(Y, low, high)
    M = np.column_stack([np.ones(len(A)), A])
    G = np.stack([M[a:b].T @ M[a:b] * x for (a, b), x in zip(cuts, w)])
    H = np.stack([M[a:b].T @ Y[a:b] * x for (a, b), x in zip(cuts, w)])
    ridge, r = np.diag(np.r_[1e-6, np.ones(A.shape[1])]), []
    for i, (a, b) in enumerate(cuts):
        rest = tags != tags[i]                                         # one tag a date
        R = Y[a:b] - M[a:b] @ np.linalg.solve(G[rest].sum(0) + ridge, H[rest].sum(0))
        r.append((R - R.mean(0)) / np.sqrt((R**2).mean(0)))
    r = np.concatenate(r)
    return M, r @ np.linalg.cholesky(np.linalg.inv(np.corrcoef(r.T) + .05 * np.eye(4)))


def sums(M, r, c, cuts, w, tiny):
    """Cues freed of the baseline, then date sums of cue times leftover (U) and of their squares (V)."""
    c, W = standard(c), M * np.repeat(w, [b - a for a, b in cuts])[:, None]
    c = c - M @ np.linalg.solve(W.T @ M + tiny * np.eye(M.shape[1]), W.T @ c)
    return np.stack([c[a:b].T @ r[a:b] for a, b in cuts]), np.stack([(c[a:b]**2).T @ r[a:b]**2 for a, b in cuts])


def five(M, r, c, cuts, w):
    """sum, on, ownon of five timing cues and their total 'any in the last 8 s'."""
    U, V = sums(M, r, np.column_stack([c, c[:, 1:].sum(1)]), cuts, w, 1e-6)
    x = w[:, None, None]
    z = (U * x).sum(0)**2 / ((V * x**2).sum(0) + 1e-9)
    single = np.clip(U**2 / (V + .01 * V.mean((1, 2), keepdims=True) + 1e-9), 0, 25)
    return z[:5].sum(), z[5].sum(), single[:, 5].sum()


def score(rows):
    """main score now and in the control window; sum, on, ownon of the second score now and in the control window. rows = one stream, a dict per date."""
    m, tags = np.array([len(r["y"]) for r in rows]), np.array([r["tag"] for r in rows])
    ends = np.cumsum(m)
    cuts, w = list(zip(ends - m, ends)), np.minimum(1, 400 / m)
    join = lambda key: np.concatenate([r[key] for r in rows])
    pair = lambda key: [np.concatenate([r[key][i] for r in rows]) for i in (0, 1)]
    Y = join("y")
    M, r = leftover(Y, np.column_stack([standard(x) for x in pair("main")]), cuts, w, tags)
    x, main = w[:, None, None], []
    for key in ("cues", "later"):
        U, V = sums(M, r, join(key), cuts, w, 1e-9)
        main.append(((U * x).sum(0)**2 / ((V * x**2).sum(0) + 1e-9)).sum())
    M, r = leftover(Y, np.column_stack([standard(x) for x in pair("other")]), cuts, w, tags)
    return [*main, *five(M, r, join("now"), cuts, w), *five(M, r, join("control"), cuts, w)]


def places(S):
    """S: streams by 8 scores, the observed one first. How many streams reach the observed one, itself included."""
    S = np.floor(np.asarray(S) * 1e6 + .5).astype(np.int64)            # scores are compared as whole millionths
    reach = lambda x: (x[None] >= x[:, None]).sum(1)
    out = {"main": int(reach(S[:, 0])[0]), "control": int(reach(S[:, 1])[0])}
    for name, first in (("second", 2), ("second_control", 5)):
        q = reach(S[:, first]) * reach(S[:, first + 1]) * reach(S[:, first + 2])
        out[name] = int((q <= q[0]).sum())
    return out


def compare(D, models, streams, records, big=BIG):
    """Score every stream on all dates and without the big one, 2 March 2015."""
    n = len(next(iter(streams.values())))
    rows = [[] for _ in range(n)]
    for d, s in streams.items():
        grid = np.unique(np.concatenate([t for _, t in s]))
        fixed = movement(D[d], records[d], grid, models[D[d]["tag"][:6]])
        for i, (g, t) in enumerate(s):
            rows[i].append(stream(D[d], g, t, grid, fixed))
    keep = [i for i, d in enumerate(streams) if d != big]
    S = {"all": [score(r) for r in rows]}
    if big:
        S["without"] = [score([r[i] for i in keep]) for r in rows]
    return {k: dict(scores=[float(x) for x in v[0]], places=places(v)) for k, v in S.items()}


def load_models(folder):
    import pickle                                                      # files you trained yourself with forecast.py
    m = [pickle.load(open(pathlib.Path(folder) / f"fold_{i}.pkl", "rb")) for i in range(7)]
    return {k: m[i] for k, i in F.FOLD.items()}


def reading(result, n, dates):
    """The table of the plan, in whole numbers. n = streams with the observed one."""
    a, b, c = result["all"]["places"]["main"], result["without"]["places"]["main"], result["all"]["places"]["control"]
    if n != COPIES + 1 or dates < 11:
        return "Not run"
    if 20 * a > n:
        return "Not shown"
    if 20 * b > n:
        return "Not shown. Rests on one date"
    return "A lead" if a < c else "Not shown. Not separable from a shared state"


def generator(seed, date, world):
    return np.random.default_rng([seed, int(date.replace("-", "")), world])


def public(commit):
    """The plan and these programs must be the ones in the named commit, and that commit must be on a remote branch."""
    git = lambda *a: subprocess.run(["git", "-C", str(HERE), *a], capture_output=True)
    if len(commit) != 40 or git("cat-file", "-e", commit + "^{commit}").returncode:
        sys.exit("refused: --plan-commit must be the full hash of a commit in this clone")
    if not git("branch", "-r", "--contains", commit).stdout.strip():
        sys.exit("refused: the plan commit is on no remote branch, so the plan is not public")
    for name in ("plan.md", "listener.py", "forecast.py", "movement.py", "power.py"):
        if git("show", f"{commit}:./{name}").stdout != (HERE / name).read_bytes():
            sys.exit(f"refused: {name} differs from the plan commit")


def real(table, folder, models, commit):
    public(commit)
    target = HERE / "result.json"
    if target.exists():
        sys.exit("refused: result.json exists, the real pairing was scored already")
    D, models, streams = setup(table, folder), load_models(models), {}
    for d, v in D.items():
        null = copies(generator(SEED, d, 0), v, v["heard"], None, COPIES)
        if null is not None:
            streams[d] = [(v["heard"], moments(v, v["heard"])), *null]
    if len(streams) < 11:
        sys.exit("Not run: fewer than 11 dates have 999 copies")
    result = compare(D, models, streams, {d: D[d]["rec"] for d in streams})
    result |= dict(plan=commit, dates=list(streams), reading=reading(result, COPIES + 1, len(streams)))
    target.write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1))


def main(a):
    if a[:1] == ["counts"] and len(a) == 3:
        for d, v in setup(*a[1:]).items():
            print(d, v["tag"], "heard", len(v["heard"]), "own", len(v["own"]), "moments", v["cap"])
    elif a[:1] == ["copies"] and len(a) == 3:
        for d, v in setup(*a[1:]).items():
            c = copies(generator(SEED, d, 0), v, v["heard"], None, COPIES)
            print(d, "no 999 copies" if c is None else f"999 copies, {sum(len(t) for _, t in c)} moments")
    elif a[:1] == ["real"] and len(a) == 6 and a[4] == "--plan-commit":
        real(*a[1:4], a[5])
    else:
        sys.exit(__doc__ + "\nrefused: the real pairing needs --plan-commit" if a[:1] == ["real"] else __doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
