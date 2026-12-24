"""Does a companion follow the voice or the mover? Implements plan.md (meerkats, not whales).

    python3 -I experiments/voice-or-mover/score.py --counts  DIR   real calls, counts only, no companion's move
    python3 -I experiments/voice-or-mover/score.py --made-up DIR   real tracks, every call time made up
    python3 -I experiments/voice-or-mover/score.py --rehearse DIR  the score's own table, with made-up calls
    python3 -I experiments/voice-or-mover/score.py           DIR   the planned score

DIR holds the unpacked files of doi:10.17632/f6y7pcvz9p.1. Needs numpy. The files are read, and their
SHA-256 checked, by the reader of ../meerkat-control/score.py. Nothing from the download is run.
"""
import importlib.util
import pathlib
import sys

import numpy as np

W = 12              # steps of 10 s in the window: 120 s
PATCH, STILL = 5.0, 2.0
NEAR, FAR = 5.0, 50.0
COME = 10.0         # metres towards the place where the caller was
K = 10              # silent moments compared with each call
MINPOOL = 50
FLIPS = 4000
NAMES = ["caller moved, last 60 s", "caller moved, last 20 s", "caller away from companion, last 60 s",
         "companion moved, last 60 s", "companion moved, last 5 min", "distance", "others walking, share",
         "pull of the group's middle", "drift of the group's middle, last 120 s", "other callers, last 120 s",
         "companion called, last 120 s", "time of day", "caller moved, next 60 s", "caller moved, next 120 s",
         "caller away from companion, next 120 s"]
DURING = 3          # the last three columns describe the caller's movement inside the window
WEIGHT = np.array([2, 2, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2, 2, 2.0])    # the caller's own movement counts double


def reader():
    path = pathlib.Path(__file__).resolve().parent.parent / "meerkat-control" / "score.py"
    spec = importlib.util.spec_from_file_location("meerkat_control", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def back(P, k):
    """Displacement vector over the last k steps, NaN where unknown."""
    out = np.full(P.shape, np.nan)
    out[:, k:] = P[:, k:] - P[:, :-k]
    return out


def ahead(P, k):
    out = np.full(P.shape, np.nan)
    out[:, :-k] = P[:, k:] - P[:, :-k]
    return out


def size(v):
    return np.hypot(v[..., 0], v[..., 1])


def mean(v, axis):
    ok = ~np.isnan(v)
    n = ok.sum(axis)
    return np.where(n > 0, np.where(ok, v, 0).sum(axis) / np.maximum(n, 1), np.nan)


def triples(day):
    """All (caller, companion, step) that qualify whatever the calls are, what they look like and what came."""
    P, A = np.array(day["P"], float), np.array(day["A"], bool)
    n, m, _ = P.shape
    b1, b2, b6, b12, b30 = (back(P, k) for k in (1, 2, 6, 12, 30))
    a6, a12 = ahead(P, 6), ahead(P, 12)
    d60 = size(b6)
    heard = np.zeros((n, m), bool)                # own sound marked now, for the last 120 s and the next 10 s
    for t in range(12, m - 1):
        heard[:, t] = A[:, t - 12:t + 2].all(1)
    rows = []
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            gap = P[i] - P[j]
            dist = size(gap)
            u = gap / np.maximum(dist, 1e-9)[:, None]
            o = [x for x in range(n) if x not in (i, j)]
            walk = d60[o]
            share = mean(np.where(np.isnan(walk), np.nan, walk > PATCH), 0)
            pull = ((mean(P[o], 0) - P[j]) * u).sum(1)
            drift = (mean(b12[o], 0) * u).sum(1)
            come = np.full((W, m), np.nan)
            for k in range(1, W + 1):
                come[k - 1, :m - k] = ((P[j, k:] - P[j, :m - k]) * u[:m - k]).sum(1)
            full = ~np.isnan(come).any(0)
            far = np.full((W, m), np.nan)
            for k in range(1, W + 1):
                far[k - 1, :m - k] = size(P[j, k:] - P[j, :m - k])
            gone = np.where(full, np.where(full, far, 0).max(0), np.nan)
            best = np.where(full, np.where(full, come, 0).max(0), np.nan)
            z = np.stack([np.sqrt(d60[i]), np.sqrt(size(b2[i])), (b6[i] * u).sum(1),
                          np.sqrt(d60[j]), np.sqrt(size(b30[j])), dist, share, pull, drift,
                          np.zeros(m), np.zeros(m), np.arange(m) / 6.0,
                          np.sqrt(size(a6[i])), np.sqrt(size(a12[i])), (a12[i] * u).sum(1)], 1)
            ok = (heard[i] & full & (d60[j] <= PATCH) & (size(b1[j]) <= STILL) & (dist >= NEAR) & (dist <= FAR)
                  & (A[o].sum(0) >= 2) & ~np.isnan(z).any(1))
            t = np.flatnonzero(ok)
            if len(t):
                rows.append(np.column_stack([np.full(len(t), i), np.full(len(t), j), t, best[t], gone[t], z[t]]))
    R = np.concatenate(rows)
    return {"group": day["group"], "date": day["date"], "n": n, "m": m, "A": A, "P": P,
            "i": R[:, 0].astype(int), "j": R[:, 1].astype(int), "t": R[:, 2].astype(int),
            "best": R[:, 3], "gone": R[:, 4], "z": R[:, 5:], "walk": d60}


def voices(calls, n, m):
    """calls: (second, animal). First calls after 120 s of silence, by last step that ends 2 s before the call,
    and for each step who called in the last 120 s up to that step."""
    recent = np.zeros((n, m), bool)
    first = np.zeros((n, m), bool)
    last = [-1e9] * n
    for s, i in sorted(calls):
        lo = int((s - 2) // 10) + 1              # first step at which this call is in the past
        recent[i, max(0, lo):max(0, lo + W)] = True
        if s - last[i] > 120 and 0 <= lo - 1 < m:
            first[i, lo - 1] = True
        last[i] = s
    return first, recent


def pick(T, first, recent, mirror):
    """Case and comparison rows of one date. Mirror: the window ends where the call begins."""
    i, t = T["i"], T["t"]
    quiet = ~recent[i, t]
    if not mirror:
        return quiet & first[i, t], quiet & ~first[i, t]
    e = np.minimum(t + W, T["m"] - 1)
    same = (t + W < T["m"]) & quiet & ~recent[i, e]           # silent before and throughout the window
    return same & first[i, e], same & ~first[i, e]


def design(T, recent):
    z = T["z"].copy()
    who = recent[:, T["t"]].T.copy()
    row = np.arange(len(z))
    z[:, 10] = who[row, T["j"]]
    who[row, T["i"]] = False
    who[row, T["j"]] = False
    z[:, 9] = np.minimum(who.sum(1), 3)
    return z


def curve(z):
    return np.column_stack([np.ones(len(z)), z, z ** 2])


def compare(data, voice, mirror=False, during=True, plant=None, rng=None, act=None, others_only=False):
    """One row per call and companion: date, call, came, expected.
    others_only: the expected share is the forecast fitted on the other dates, nothing from this date."""
    cols = list(range(len(NAMES) if during else len(NAMES) - DURING))
    parts = []
    for d, T in enumerate(data):
        first, recent = voice[d]
        case, ctrl = pick(T, first, recent, mirror)
        z = design(T, recent)[:, cols]
        y = (T["best"] >= COME if act is None else act[d]).astype(float)
        parts.append((case, ctrl, z, y))
    # spread of each column and the forecast come from the silent moments of the other dates
    sums = []
    for case, ctrl, z, y in parts:
        g = z[ctrl]
        sums.append((len(g), g.sum(0), (g ** 2).sum(0)))
    N, S, Q = (sum(s[k] for s in sums) for k in range(3))
    norm = []
    mats = []
    mu0, sd0 = S / N, np.sqrt(np.maximum(Q / N - (S / N) ** 2, 1e-9))
    for case, ctrl, z, y in parts:
        X = curve((z[ctrl] - mu0) / sd0)
        mats.append((X.T @ X, X.T @ y[ctrl]))
    XX, XY = sum(a for a, _ in mats), sum(b for _, b in mats)
    out, dropped, balance = [], 0, []
    for d, T in enumerate(data):
        case, ctrl, z, y = parts[d]
        n1 = N - sums[d][0]
        mu = (S - sums[d][1]) / n1
        sd = np.sqrt(np.maximum((Q - sums[d][2]) / n1 - mu ** 2, 1e-9))
        beta = np.linalg.solve(XX - mats[d][0] + 10 * np.eye(len(XX)), XY - mats[d][1])
        f = np.clip(curve((z - mu0) / sd0) @ beta, 0, 1)
        v = (z - mu) / sd
        for c in np.flatnonzero(case):
            pool = np.flatnonzero(ctrl & (T["i"] == T["i"][c]))
            if len(pool) < MINPOOL:
                dropped += 1
                continue
            near = pool[np.argpartition((((v[pool] - v[c]) * WEIGHT[cols]) ** 2).sum(1), K)[:K]]
            e = f[c] if others_only else min(1.0, max(0.0, y[near].mean() + f[c] - f[near].mean()))
            out.append((d, T["i"][c] * 100000 + T["t"][c], y[c], e, z[c, 5], c))
            balance.append((v[c] - v[near].mean(0), v[c] - v[pool].mean(0)))
    out = np.array(out).reshape(-1, 6)
    if plant:                                     # half of the calls work, twice as strongly
        calls = {k: 2 * rng.integers(2) for k in {(a, b) for a, b, *_ in out}}
        for r in out:
            p = (plant - 1) * r[3] * calls[(r[0], r[1])] / max(1e-9, 1 - r[3])
            if r[2] == 0 and rng.random() < p:
                r[2] = 1
    return out, dropped, balance


def total(rows, nd):
    """Came minus expected, for each date."""
    return np.bincount(rows[:, 0].astype(int), rows[:, 2] - rows[:, 3], nd)


def flip(s, rng):
    """Chance that dates with random signs give at least this sum."""
    s = s[s != 0]
    if not len(s):
        return 1.0
    r = rng.choice([-1.0, 1.0], (FLIPS, len(s))) @ s
    return (1 + (r >= s.sum() - 1e-9).sum()) / (1 + FLIPS)


def ratio(rows):
    return rows[:, 2].sum() / rows[:, 3].sum() if len(rows) and rows[:, 3].sum() else np.nan


def span(rows, nd, rng, B=1000):
    o = np.bincount(rows[:, 0].astype(int), rows[:, 2], nd)
    e = np.bincount(rows[:, 0].astype(int), rows[:, 3], nd)
    has = np.flatnonzero(np.bincount(rows[:, 0].astype(int), minlength=nd))
    w = rng.choice(has, (B, len(has)))
    return np.percentile(o[w].sum(1) / np.maximum(e[w].sum(1), 1e-9), [2.5, 97.5])


def verdict(fw, mi, data, rng):
    """The planned decision."""
    nd = len(data)
    a, b = total(fw, nd), total(mi, nd)
    # the mirror is scaled to the same expected number, so that both sums are on one footing
    k = fw[:, 3].sum() / max(1e-9, mi[:, 3].sum())
    group = np.array([T["group"] for T in data])
    heavy = max(sorted(set(group)), key=lambda g: sum(group[int(r[0])] == g for r in fw))
    keep = group != heavy
    r = {"ratio": ratio(fw), "p": flip(a, rng), "mirror": ratio(mi), "p_mirror": flip(b, rng),
         "p_diff": flip(a - k * b, rng), "heavy": heavy, "ratio_rest": ratio(fw[keep[fw[:, 0].astype(int)]]),
         "p_rest": flip(a[keep], rng), "span": span(fw, nd, rng)}
    yes = r["p"] <= .05 and r["p_diff"] <= .05 and r["ratio_rest"] > 1 and r["p_rest"] <= .10
    r["says"] = "yes" if yes else "no" if r["span"][1] < 1.5 else "undecided"
    return r


# ---------------------------------------------------------------- made-up calls on real tracks
def own_rate(data, voice):
    """How often a first call begins, by the caller's own movement in the minute around. No companion is read."""
    edge = [1, 2, 5, 10]
    n, k = np.zeros(5), np.zeros(5)
    for T, (first, recent) in zip(data, voice):
        T["own"] = np.full((T["n"], T["m"]), -1)
        mv = np.full((T["n"], T["m"]), np.nan)
        mv[:, 3:-3] = size(T["P"][:, 6:] - T["P"][:, :-6])
        ok = ~np.isnan(mv) & T["A"]
        T["own"][ok] = np.digitize(mv[ok], edge)
        for b in range(5):
            n[b] += (T["own"] == b).sum()
            k[b] += ((T["own"] == b) & first).sum()
        T["calls"] = int((first & ok).sum())
    return k / n


def invent(T, rate, kind, rng):
    """Made-up first calls: the caller's own movement, choruses, own silence of 120 s, true coverage."""
    n, m = T["n"], T["m"]
    h = np.where(T["own"] >= 0, rate[T["own"]], 0.0)
    w = np.where(np.isnan(T["walk"]), 0, T["walk"] > PATCH).astype(float)      # walked in the last 60 s
    force = 12 if kind.startswith("strong") else 4
    if kind != "own":
        s = np.zeros((n, m))
        for t in range(12, m - 12):
            x = w[:, t + 6] + w[:, t + 12] + (0 if kind.endswith("onset") else w[:, t] + w[:, t - 6])
            s[:, t] = (x.sum() - x) / max(1, n - 1) / (2 if kind.endswith("onset") else 4)
        h = h * np.exp(force * s)
    h = h * T["calls"] / max(h.sum(), 1e-9)
    calls, last, chorus = [], np.full(n, -99), -99
    for t in range(m):
        p = h[:, t] * (2.5 if t - chorus <= 6 else 0.8)
        hit = np.flatnonzero((rng.random(n) < p) & (t - last > W))
        for i in hit:
            calls.append((t * 10 + 2 + 10 * rng.random(), i))
            last[i] = chorus = t
    return voices(calls, n, m)


def study(args):
    data, rate, kind, plant, seed = args
    rng = np.random.default_rng(seed)
    voice = [invent(T, rate, kind, rng) for T in data]
    fw, _, _ = compare(data, voice, plant=plant, rng=rng)
    mi, _, _ = compare(data, voice, mirror=True)
    r = verdict(fw, mi, data, rng)
    r["cases"], r["exp"] = len(fw), fw[:, 3].sum()
    return r


def show(name, rows, data, rng):
    nd = len(data)
    lo, hi = span(rows, nd, rng)
    print(f"{name:58s} {len({(a, b) for a, b, *_ in rows}):5d} {len(rows):6d} {rows[:, 2].sum():5.0f} "
          f"{rows[:, 3].sum():7.1f} {ratio(rows):6.2f} ({lo:.2f} to {hi:.2f})  p {flip(total(rows, nd), rng):.4f}")


def main():
    mode = sys.argv[1] if sys.argv[1].startswith("--") else "score"
    days = reader().load(sys.argv[-1])
    data = [triples(d) for d in days]
    pickcalls = lambda d, kinds: [(s, i) for s, i, ty in d["C"] if kinds & ty]
    voice = [voices(pickcalls(d, {"mo"}), T["n"], T["m"]) for d, T in zip(days, data)]
    rng = np.random.default_rng(20261224)

    if mode == "--counts":
        print("date       group   triples  silent  first calls  with a companion  cases  mirror cases")
        S = np.zeros(6, int)
        for T, (first, recent) in zip(data, voice):
            c, q = pick(T, first, recent, False)
            cm, _ = pick(T, first, recent, True)
            row = [len(T["t"]), q.sum(), first.sum(), len(set(zip(T["i"][c], T["t"][c]))), c.sum(), cm.sum()]
            S += np.array(row)
            print(T["date"], T["group"], *(f"{x:9d}" for x in row))
        print("all            ", *(f"{x:9d}" for x in S))
        print("first calls per 1,000 steps by the caller's own movement (<1, 1-2, 2-5, 5-10, >10 m):",
              np.round(1000 * own_rate(data, voice), 2))
        fw, drop, bal = compare(data, voice, act=[np.zeros(len(T["t"])) for T in data])
        print("cases with fewer than", MINPOOL, "silent moments of the same caller, left out:", drop)
        print("difference between call and comparison, in spreads: ten nearest moments | all silent moments")
        for k, nm in enumerate(NAMES):
            print(f"  {nm:42s} {np.mean([b[0][k] for b in bal]):6.2f} {np.mean([b[1][k] for b in bal]):6.2f}")
        return

    if mode == "--made-up":
        import concurrent.futures
        rate = own_rate(data, voice)
        N = 200
        print(f"{N} studies each. Every call time is made up, tracks are real.")
        print("calls follow                     planted  cases expected  ratio mirror   p<.05  p_diff<.05   yes    no")
        plan = [("own movement and choruses", "own", None), ("the same", "own", 1.5), ("the same", "own", 2.0),
                ("restless minutes, both sides", "restless", None), ("the same, strong", "strong restless", None),
                ("restless minutes, after only", "onset", None), ("the same, strong", "strong onset", None)]
        with concurrent.futures.ProcessPoolExecutor(2) as ex:
            for label, kind, plant in plan:
                rs = list(ex.map(study, [(data, rate, kind, plant, 1000 + s) for s in range(N)], chunksize=10))
                g = lambda k: np.array([r[k] for r in rs], float)
                say = [r["says"] for r in rs]
                print(f"{label:33s} {str(plant or '-'):>6s} {g('cases').mean():6.0f} {g('exp').mean():8.1f} "
                      f"{np.median(g('ratio')):6.2f} {np.median(g('mirror')):6.2f} {(g('p') <= .05).mean():7.1%} "
                      f"{(g('p_diff') <= .05).mean():9.1%} {say.count('yes') / N:7.1%} {say.count('no') / N:6.1%}", flush=True)
        return

    head = f"{'':58s} calls  cases  came expected ratio (95% range, dates redrawn)"
    if mode == "--rehearse":
        rate = own_rate(data, voice)
        voice = [invent(T, rate, "own", rng) for T in data]
        print("REHEARSAL: every call time below is made up\n")
    nd = len(data)
    fw, drop, _ = compare(data, voice)
    mi, dropm, _ = compare(data, voice, mirror=True)
    r = verdict(fw, mi, data, rng)
    print(head)
    show("MAIN same movement before and during, after the call", fw, data, rng)
    show("MIRROR the 120 s that end when the call begins", mi, data, rng)
    print(f"left out for fewer than {MINPOOL} silent moments: {drop} and {dropm}")
    print(f"after against before: ratio {r['ratio']:.2f} and {r['mirror']:.2f}, p {r['p_diff']:.4f}")
    print(f"without {r['heavy']}: ratio {r['ratio_rest']:.2f}, p {r['p_rest']:.4f}")
    print("PLANNED ANSWER:", r["says"], "\n")
    print("no vote")
    show("caller matched only on movement before the call", compare(data, voice, during=False)[0], data, rng)
    show("the same, mirror", compare(data, voice, during=False, mirror=True)[0], data, rng)
    show("forecast from other dates alone, movement before only", compare(data, voice, during=False, others_only=True)[0], data, rng)
    show("the same, silent moments", quiet_check(data, voice), data, rng)
    gone = [(T["gone"] >= 15).astype(float) for T in data]
    show("act: 15 m in any direction, as in T-2406", compare(data, voice, act=gone)[0], data, rng)
    show("the same, mirror", compare(data, voice, act=gone, mirror=True)[0], data, rng)
    for a, b in ((5, 15), (15, 30), (30, 50.01)):
        show(f"companion {a} to {b:.0f} m away", fw[(fw[:, 4] >= a) & (fw[:, 4] < b)], data, rng)
    for g in sorted({T["group"] for T in data}):
        show("only " + g, fw[[data[int(d)]["group"] == g for d in fw[:, 0]]], data, rng)
    if mode == "score":
        for kind, nm in (("ld", "lead calls"), ("al", "alarm calls"), ("soc", "social calls"), ("agg", "aggressive calls"),
                         ("sn", "short notes"), ("cc", "close calls")):
            v = [voices(pickcalls(d, {kind}), T["n"], T["m"]) for d, T in zip(days, data)]
            for mirror in (False, True):
                x = compare(data, v, mirror=mirror)[0]
                if len(x):
                    show(nm + (", mirror" if mirror else " instead of move calls"), x, data, rng)
    print("\ndate      group   cases came expected | mirror cases came expected")
    for d, T in enumerate(data):
        a, b = fw[fw[:, 0] == d], mi[mi[:, 0] == d]
        print(f"{T['date']}  {T['group']:7s} {len(a):4d} {a[:, 2].sum():4.0f} {a[:, 3].sum():7.1f}  | {len(b):6d} "
              f"{b[:, 2].sum():8.0f} {b[:, 3].sum():7.1f}")


def quiet_check(data, voice):
    """Is the forecast from other dates right for silent moments? One in 50 is taken."""
    fake = []
    for T, (first, recent) in zip(data, voice):
        f = np.zeros_like(first)
        f[:, ::50] = ~recent[:, ::50] & ~first[:, ::50]
        fake.append((f, recent))
    return compare(data, fake, during=False, others_only=True)[0]


if __name__ == "__main__":
    main()
