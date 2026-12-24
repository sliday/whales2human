"""Independent recount: what residents do after a newcomer starts to click. Written from plan.md only."""
import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
import csv, sys, math, json
from collections import defaultdict
from multiprocessing import Pool
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def load(minutes_csv, pairs_csv):
    rec = {}
    with open(minutes_csv) as f:
        for r in csv.DictReader(f):
            R = rec.setdefault(r["recording"], dict(day=r["station_day"], minutes=int(r["minutes"]),
                                                    depth=defaultdict(dict), range={}))
            assert R["day"] == r["station_day"] and R["minutes"] == int(r["minutes"])
            w, m = r["whale"], int(r["minute"])
            assert m not in R["depth"][w], "duplicate row"
            R["depth"][w][m] = float(r["depth"])
            assert R["range"].setdefault(w, float(r["range"])) == float(r["range"])
    pairs = set()
    with open(pairs_csv) as f:
        for r in csv.DictReader(f):
            pairs.add((r["recording"], frozenset((r["whale_a"], r["whale_b"]))))
    return rec, pairs


def residents(rec, pairs, near_rule="mean", drop="none_listed", last_minute=2):
    """One dict per resident-minute. arr: 0 none, 1 farther, 2 nearer."""
    out, dropped = [], 0
    for name, R in rec.items():
        D = R["depth"]
        first = {w: min(d) for w, d in D.items()}
        for w, d in D.items():
            for m in range(1, R["minutes"] - last_minute + 1):
                if m - 1 not in d or m not in d:
                    continue
                new = [v for v in D if v != w and first[v] == m]
                listed = [v for v in new if (name, frozenset((v, w))) in pairs]
                if new and not listed:
                    dropped += 1
                    continue
                if drop == "any_unlisted" and len(listed) < len(new):
                    dropped += 1
                    continue
                arr = 0
                if listed:
                    rs = [R["range"][v] for v in listed]
                    ref = {"mean": np.mean, "min": np.min, "max": np.max}[near_rule](rs)
                    arr = 2 if ref < R["range"][w] else 1
                out.append(dict(rec=name, day=R["day"], whale=w, m=m, arr=arr, last=d[m] - d[m - 1],
                                depth=d[m], range=R["range"][w],
                                others=sum(1 for v in D if v != w and m - 1 in D[v]),
                                heard=m - first[w], five=R["minutes"] == 5,
                                leave=(m + 1) not in d,
                                move=d[m + 1] - d[m] if m + 1 in d else np.nan))
    return out, dropped


class Problem:
    def __init__(self, rows):
        self.rows = rows
        a = lambda k, t=float: np.array([r[k] for r in rows], dtype=t)
        self.n = len(rows)
        _, self.g = np.unique([r["rec"] for r in rows], return_inverse=True)
        self.G = self.g.max() + 1
        self.days, self.d = np.unique([r["day"] for r in rows], return_inverse=True)
        self.arr = a("arr", int)
        self.y = a("leave")
        self.move = a("move")
        last, depth, rng, oth, heard, m = a("last"), a("depth"), a("range"), a("others"), a("heard"), a("m")
        one = np.ones(self.n)
        dz = (depth - 400) / 200
        self.X0 = np.column_stack([one, last > 10, last < -10, dz, np.log(rng / 1500), oth,
                                   np.minimum(heard, 4) - 2, a("five")] + [m == k for k in range(2, 8)]).astype(float)
        self.Z0 = np.column_stack([one, last, dz, oth])
        self.stay = ~np.isnan(self.move)

    def logit(self, A, w=None, prior_w=None, start=None, ridge=0.1, var=1.0, free_last=0):
        """Penalised logistic with one intercept per recording. w: weight of each row; prior_w: of each recording's prior."""
        X = np.column_stack([self.X0, A])
        g, G = self.g, self.G
        w = np.ones(self.n) if w is None else w
        pw = np.ones(G) if prior_w is None else prior_w
        pen = np.full(X.shape[1], ridge); pen[0] = 0
        b = np.zeros(X.shape[1]) if start is None else start.copy()
        u = np.zeros(G)

        def obj(b, u):
            e = X @ b + u[g]
            return (w * (self.y * e - np.logaddexp(0, e))).sum() - .5 * (pen * b * b).sum() - .5 * (pw * u * u).sum() / var
        cur = obj(b, u)
        for it in range(60):
            e = X @ b + u[g]
            p = 1 / (1 + np.exp(-e))
            r = w * (self.y - p); W = w * p * (1 - p)
            gb = X.T @ r - pen * b
            gu = np.bincount(g, r, G) - pw * u / var
            Huu = np.bincount(g, W, G) + pw / var
            WX = W[:, None] * X
            C = np.column_stack([np.bincount(g, WX[:, j], G) for j in range(X.shape[1])])
            ok = Huu > 0
            inv = np.where(ok, 1 / np.where(ok, Huu, 1), 0)
            S = X.T @ WX + np.diag(pen) - C.T @ (inv[:, None] * C)
            db = np.linalg.solve(S, gb - C.T @ (inv * gu))
            du = inv * (gu - C @ db)
            t = 1.0
            while True:
                new = obj(b + t * db, u + t * du)
                if new >= cur - 1e-10 or t < 1e-6:
                    break
                t /= 2
            b, u = b + t * db, u + t * du
            done = abs(new - cur) < 1e-10 and np.abs(db).max() < 1e-7
            cur = new
            if done:
                break
        else:
            raise RuntimeError("no convergence")
        self.last_u, self.last_S = u, S
        return b

    def ols(self, A, w=None):
        s = self.stay
        Z = np.column_stack([self.Z0, A])[s]
        ww = np.ones(self.n)[s] if w is None else w[s]
        sw = np.sqrt(ww)[:, None]
        return np.linalg.lstsq(Z * sw, self.move[s] * sw[:, 0], rcond=None)[0]

    def effects(self, arr=None, w=None, prior_w=None, start=(None, None)):
        arr = self.arr if arr is None else arr
        two = np.column_stack([arr == 1, arr == 2]).astype(float)
        any_ = (arr > 0).astype(float)[:, None]
        b2 = self.logit(two, w, prior_w, start[0])
        b1 = self.logit(any_, w, prior_w, start[1])
        z = self.ols(any_, w)
        return np.array([b2[-2], b2[-1], b1[-1], b2[-1] - b2[-2], z[-1]]), (b2, b1)


P = None


def _boot(seed_n):
    seed, n, shared = seed_n
    rg = np.random.default_rng(seed)
    K = len(P.days)
    day_of_rec = np.zeros(P.G, int); day_of_rec[P.g] = P.d
    _, st = P.effects()
    out = []
    for _ in range(n):
        c = np.bincount(rg.integers(0, K, K), minlength=K).astype(float)
        # a day drawn k times: k separate copies of its recordings (their intercepts coincide) => weight k on data and prior
        pw = np.ones(P.G) if shared else np.where(c[day_of_rec] > 0, c[day_of_rec], 1.0)
        out.append(P.effects(w=c[P.d], prior_w=pw, start=st)[0])
    return np.array(out)


def deal(rg, arr, g, within=None):
    """Shuffle labels inside each recording (only among rows of `within` if given)."""
    idx = np.arange(len(arr)) if within is None else np.flatnonzero(within)
    base = idx[np.argsort(g[idx], kind="stable")]
    perm = idx[np.lexsort((rg.random(len(idx)), g[idx]))]
    new = arr.copy(); new[base] = arr[perm]
    return new


def _perm(seed_n):
    seed, n, _ = seed_n
    rg = np.random.default_rng(seed)
    _, st = P.effects()
    out = []
    for _ in range(n):
        e = P.effects(arr=deal(rg, P.arr, P.g), start=st)[0]
        alt = P.ols((deal(rg, P.arr, P.g, P.stay) > 0).astype(float)[:, None])[-1]
        out.append(np.append(e, alt))
    return np.array(out)


def many(fn, total, seed, flag=False, procs=4):
    k = procs * 4
    sizes = [total // k + (i < total % k) for i in range(k)]
    ss = np.random.SeedSequence(seed).spawn(k)
    with Pool(procs) as pool:
        return np.vstack(pool.map(fn, [(s, n, flag) for s, n in zip(ss, sizes)], chunksize=1))


def reading_leave(orr, lo, hi, p_up, p_dn, any_or):
    if lo > 1 and p_up <= .025 and any_or > 1: return "They leave"
    if hi < 1 and p_dn <= .025 and any_or < 1: return "They stay longer"
    if lo >= .5 and hi <= 2: return "No twofold change"
    return "Undetermined"


def reading_depth(lo, hi, p_up, p_dn):
    if lo > 0 and p_up <= .025: return "They sink"
    if hi < 0 and p_dn <= .025: return "They rise"
    if lo >= -10 and hi <= 10: return "No shift of 10 m a minute"
    return "Undetermined"


def score(rows, B=2000, N=1999, seed=1, shared=False, quiet=False):
    global P
    P = Problem(rows)
    est = P.effects()[0]
    boot = many(_boot, B, seed, shared)
    perm = many(_perm, N, seed + 1000)
    q = lambda v: np.percentile(v, [2.5, 97.5])
    up = lambda j, e: (1 + (perm[:, j] >= e - 1e-9).sum()) / (N + 1)
    dn = lambda j, e: (1 + (perm[:, j] <= e + 1e-9).sum()) / (N + 1)
    res = dict(n=P.n, recordings=int(P.G), days=len(P.days), farther=int((P.arr == 1).sum()), nearer=int((P.arr == 2).sum()),
               case_days=len(set(P.d[P.arr > 0])), leave=float(P.y.mean()), moves=int(P.stay.sum()),
               leave_raw={k: (int(P.y[P.arr == i].sum()), int((P.arr == i).sum())) for i, k in enumerate(("none", "farther", "nearer"))})
    for j, k in enumerate(("farther", "nearer", "any", "ratio")):
        lo, hi = np.exp(q(boot[:, j]))
        res[k] = dict(OR=math.exp(est[j]), lo=lo, hi=hi, p_up=up(j, est[j]), p_dn=dn(j, est[j]))
    res["ratio"]["share_above_1"] = float((boot[:, 3] > 0).mean())
    lo, hi = q(boot[:, 4])
    res["move"] = dict(m=est[4], lo=lo, hi=hi, p_up=up(4, est[4]), p_dn=dn(4, est[4]), p_up_alt=up(5, est[4]), p_dn_alt=dn(5, est[4]))
    f = res["farther"]; mv = res["move"]
    res["reading_leave"] = reading_leave(f["OR"], f["lo"], f["hi"], f["p_up"], f["p_dn"], res["any"]["OR"])
    res["reading_depth"] = reading_depth(mv["lo"], mv["hi"], mv["p_up"], mv["p_dn"])
    res["prediction2"] = res["ratio"]["share_above_1"] >= .975
    if not quiet:
        print(json.dumps(res, indent=1, default=float))
    return res


FILES = dict(first=("first-minutes.csv", "first-pairs.csv"), second=("vertical-minutes.csv", "heading-pairs.csv"))


def season(which, **kw):
    a, b = FILES[which]
    rec, pairs = load(f"{HERE}/in/{a}", f"{HERE}/in/{b}")
    rows, dropped = residents(rec, pairs, **kw)
    return rec, pairs, rows, dropped


if __name__ == "__main__":
    rec, pairs, rows, dropped = season(sys.argv[1])
    print("recordings in table", len(rec), "dropped resident-minutes", dropped)
    score(rows)
