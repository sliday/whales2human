"""Independent recount of plan.md, written from the plan text alone.

recount.py --test                     synthetic sanity tests only
recount.py --score [--worlds N] ...   the real score
Times are integers in 0.1 ms, directions integers in 0.001 ms.
"""
import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
import argparse, csv, json, math, multiprocessing as mp
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
S = 10000                 # units per second
MS = 1000                 # delay units per millisecond
JULY19 = "2017-07-19"
OPT = dict(cue=2 * S, near_hi=60 * S, maxsil=30 * S, ridge=1.0, overlap="none",
           ref="opener", far_other="far", echo="anchor", echo_on=True, cue_lo=0,
           seed=20171, block0=0, track_from="end")


# ---------- input ----------
def units(x):
    return int(round(float(x) * S))


def clicks_of(start, gaps):
    return units(start) + np.concatenate([[0], np.cumsum([round(float(g) * 10) for g in gaps.split()])]).astype(np.int64)


def load():
    """list of series: dict(enc, leg, st, en, d, g, clicks)"""
    rows = {}
    with open(os.path.join(HERE, "in/near-join-calls.csv")) as f:
        for r in csv.DictReader(f):
            rows.setdefault((r["encounter"], "-"), []).append(
                (units(r["start"]), units(r["end"]), round(float(r["delay_ms"]) * MS), 0, clicks_of(r["start"], r["gaps_ms"])))
    with open(os.path.join(HERE, "in/far-groups-codas.csv")) as f:
        far = list(csv.DictReader(f))
    with open(os.path.join(HERE, "in/hawaii-within-group-ipis.csv")) as f:
        for h in csv.DictReader(f):
            r = far[int(h["row_idx"])]
            rows.setdefault((JULY19, h["leg"]), []).append(
                (units(r["start"]), units(r["end"]), round(float(r["delay_ms"]) * MS), "ACD".index(h["group"]), clicks_of(r["start"], r["gaps_ms"])))
    return [series(k[0], k[1], v) for k, v in sorted(rows.items())]


def series(enc, leg, calls):
    calls = sorted(calls, key=lambda c: (c[0], c[1]))
    a = lambda i: np.array([c[i] for c in calls], dtype=np.int64)
    return dict(enc=enc, leg=leg, st=a(0), en=a(1), d=a(2), g=a(3), clicks=[c[4] for c in calls])


# ---------- echo rule ----------
def matched(a, b, mode):
    """most clicks of b that sit on a + one constant offset, each within 1.5 ms"""
    diff = b[:, None] - a[None, :]
    best = 0
    if mode == "anchor":                      # offsets proposed by click pairs, +-1.5 ms around
        for off in np.unique(diff):
            hit = np.abs(diff - off) <= 15
            best = max(best, min(hit.any(1).sum(), hit.any(0).sum()))
    else:                                     # "free": any real offset, so a 3 ms wide window
        for off in np.unique(diff):
            hit = (diff >= off) & (diff <= off + 30)
            best = max(best, min(hit.any(1).sum(), hit.any(0).sum()))
    return int(best)


def drop_echoes(s, mode="anchor"):
    kept = []
    for i in range(len(s["st"])):
        copy = False
        for k in kept:
            if s["st"][i] - s["st"][k] > 8 * S or abs(s["d"][i] - s["d"][k]) < MS:
                continue
            m = matched(s["clicks"][k], s["clicks"][i], mode)
            if m >= 3 and m >= 0.75 * min(len(s["clicks"][k]), len(s["clicks"][i])):
                copy = True
                break
        if not copy:
            kept.append(i)
    kept = np.array(kept, dtype=int)
    return dict(enc=s["enc"], leg=s["leg"], st=s["st"][kept], en=s["en"][kept], d=s["d"][kept], g=s["g"][kept],
                clicks=[s["clicks"][i] for i in kept])


# ---------- moving worlds ----------
def tracks_of(s, since="end"):
    last_d, last_t, last_g, lab = [], [], [], []
    for i in range(len(s["st"])):
        best, bd = -1, None
        for k in range(len(last_d)):
            q = abs(s["d"][i] - last_d[k])
            if last_g[k] == s["g"][i] and q <= MS // 2 and s["st"][i] - last_t[k] <= 120 * S and (bd is None or q < bd):
                best, bd = k, q
        if best < 0:
            best = len(last_d)
            last_d.append(0); last_t.append(0); last_g.append(s["g"][i])
        last_d[best], last_t[best] = s["d"][i], s["en"][i] if since == "end" else s["st"][i]
        lab.append(best)
    return np.array(lab)


def moved(ser, labs, rng):
    out = []
    for s, lab in zip(ser, labs):
        n = lab.max() + 1
        mv = np.round(rng.uniform(10, 30, n) * S).astype(np.int64) * rng.choice([-1, 1], n)
        st, en = s["st"] + mv[lab], s["en"] + mv[lab]
        o = np.lexsort((en, st))
        out.append(dict(enc=s["enc"], leg=s["leg"], st=st[o], en=en[o], d=s["d"][o], g=s["g"][o]))
    return out


# ---------- silences and covariates ----------
def silences(s, opt):
    """(opener index, closer index) of every silence in one series"""
    res = []
    n = len(s["st"])
    for i in range(n):
        same = np.nonzero((np.abs(s["d"][i + 1:] - s["d"][i]) < MS) & (s["g"][i + 1:] == s["g"][i]))[0] + i + 1
        if opt["overlap"] == "next":          # look past overlapping starts
            same = same[s["st"][same] >= s["en"][i]]
        if len(same) == 0:
            continue
        k = same[0]
        if 0 <= s["st"][k] - s["en"][i] <= opt["maxsil"]:
            res.append((i, k))
    return res


def strata(ser, opt, mode="near"):
    """per encounter: dict(dur, block, X[event, silence, 3])"""
    enc = {}
    for s in ser:
        order = np.argsort(s["en"], kind="stable")
        for i, k in silences(s, opt):
            ref = i if opt["ref"] == "opener" else k
            own_group = s["g"] == s["g"][ref]
            gap = np.abs(s["d"] - s["d"][ref])
            own = own_group & (gap < MS)
            near = own_group & (gap >= MS)
            far = ~own_group
            cue_from = near if mode == "near" else far
            oth_from = near if (mode == "near" or opt["far_other"] == "near") else far
            E = s["en"]
            enc.setdefault(s["enc"], []).append((int(s["st"][k] - s["en"][i]), int(s["en"][i]), int((s["st"][k] + opt["block0"] * S) // (600 * S)),
                                                 E[order][cue_from[order]], E[order][oth_from[order]], E[order][own[order]]))
    out = {}
    for name, L in enc.items():
        dur = np.array([x[0] for x in L])
        n = len(L)
        X = np.zeros((n, n, 3))
        for j, (dj, e0, _, c, o, w) in enumerate(L):
            t = e0 + dur                      # time at which silence j has lasted as long as event k's
            cnt = lambda e, lo, hi: np.searchsorted(e, t - lo, "right") - np.searchsorted(e, t - hi, "left")
            X[:, j, 0] = cnt(c, opt["cue_lo"], opt["cue"]) > 0
            X[:, j, 1] = np.log1p(np.searchsorted(o, t - 2 * S, "left") - np.searchsorted(o, t - opt["near_hi"], "left"))
            X[:, j, 2] = np.log1p(cnt(w, 0, 60 * S))
        out[name] = dict(dur=dur, block=np.array([x[2] for x in L]), X=X)
    return out


# ---------- Cox model, stratified by encounter, Breslow ----------
def cox(st, ridge, keep=None):
    """keep: {encounter: bool mask over silences}. Returns beta, information (with ridge)."""
    parts = []
    for name, s in st.items():
        k = np.ones(len(s["dur"]), bool) if keep is None else keep[name]
        if k.sum() == 0:
            continue
        d = s["dur"][k]
        R = d[None, :] >= d[:, None]          # row = event, column = silence that lasted as long
        X = (s["X"] if k.all() else s["X"][np.ix_(k, k)])
        parts.append((X[R], X[np.arange(len(d)), np.arange(len(d))], np.concatenate([[0], np.cumsum(R.sum(1))[:-1]]), R.sum(1)))
    b = np.zeros(3)

    def evaluate(b):
        ll, U, I = -0.5 * ridge * b @ b, -ridge * b, ridge * np.eye(3)
        for F, own, at, m in parts:
            w = np.exp(F @ b)
            S0 = np.add.reduceat(w, at)
            P = F * (w / np.repeat(S0, m))[:, None]
            xb = np.add.reduceat(P, at, axis=0)
            ll += (own @ b - np.log(S0)).sum()
            U = U + (own - xb).sum(0)
            I = I + P.T @ F - xb.T @ xb
        return ll, U, I

    ll, U, I = evaluate(b)
    for _ in range(50):
        step = np.linalg.solve(I, U)
        f = 1.0
        while True:
            nl, nU, nI = evaluate(b + f * step)
            if nl >= ll - 1e-10 or f < 1e-6:
                break
            f /= 2
        b, ll, U, I = b + f * step, nl, nU, nI
        if np.abs(f * step).max() < 1e-9:
            break
    return b, I


def sandwich(st, b, I):
    scores = {}
    for name, s in st.items():
        X, d = s["X"], s["dur"]
        R = (d[None, :] >= d[:, None]).astype(float)
        w = R * np.exp(X @ b)
        S0 = w.sum(1)
        xb = np.einsum("kj,kjp->kp", w / S0[:, None], X)
        dg = np.arange(len(d))
        U = X[dg, dg] - xb - np.einsum("kj,kjp->jp", w / S0[:, None], X - xb[:, None, :])
        for j in dg:
            scores[(name, s["block"][j])] = scores.get((name, s["block"][j]), 0) + U[j]
    G = np.array(list(scores.values()))
    A = np.linalg.inv(I)
    return math.sqrt((A @ (G.T @ G) @ A)[0, 0]), len(G)


def jackknife(st, ridge):
    blocks = sorted({(n, b) for n, s in st.items() for b in s["block"]})
    v = np.array([cox(st, ridge, {n: (np.ones(len(s["dur"]), bool) if n != bn else s["block"] != bb)
                                  for n, s in st.items()})[0][0] for bn, bb in blocks])
    g = len(v)
    return math.sqrt((g - 1) / g * ((v - v.mean()) ** 2).sum()), g


def counts(st):
    o = e = n = 0.0
    for s in st.values():
        d = s["dur"]
        R = d[None, :] >= d[:, None]
        c = s["X"][:, :, 0]
        o += c[np.arange(len(d)), np.arange(len(d))].sum()
        e += ((c * R).sum(1) / R.sum(1)).sum()
        n += len(d)
    return int(n), int(o), e


def only(st, names):
    return {k: v for k, v in st.items() if k in names}


def fits(ser, opt):
    """raw log HR of the cue for: all, without each encounter, 19 July near, other four, 19 July far"""
    st = strata(ser, opt)
    names = sorted(st)
    r = {"all": cox(st, opt["ridge"])[0][0]}
    for x in names:
        r["without " + x] = cox(only(st, [n for n in names if n != x]), opt["ridge"])[0][0]
    if JULY19 in names:
        r["19 July near"] = cox(only(st, [JULY19]), opt["ridge"])[0][0]
        r["19 July far"] = cox(strata([s for s in ser if s["enc"] == JULY19], opt, "far"), opt["ridge"])[0][0]
    return r


_W = {}


def _init(ser, labs, opt):
    _W.update(ser=ser, labs=labs, opt=opt)


def _world(seed):
    return fits(moved(_W["ser"], _W["labs"], np.random.default_rng([_W["opt"]["seed"], seed])), _W["opt"])


def worlds(ser, opt, seeds, procs=4):
    labs = [tracks_of(s, opt["track_from"]) for s in ser]
    with mp.get_context("fork").Pool(procs, _init, (ser, labs, opt)) as p:
        return p.map(_world, seeds, chunksize=2)


def prepare(ser, opt):
    return [drop_echoes(s, opt["echo"]) for s in ser] if opt["echo_on"] else ser


def summarise(ser, opt, W, full=True):
    st = strata(ser, opt)
    real = fits(ser, opt)
    n, o, e = counts(st)
    res = dict(starts=n, observed=o, expected=round(e, 2), worlds=len(W), raw_HR=math.exp(real["all"]))
    med = {k: float(np.median([w[k] for w in W])) for k in real}
    cor = {k: real[k] - med[k] for k in real}
    mv = np.array([w["all"] for w in W])
    res.update(median_moved_HR=math.exp(med["all"]), corrected_HR=math.exp(cor["all"]), corrected_log_HR=cor["all"],
               share_as_low=float((mv <= real["all"]).mean()),
               corrected={k: round(math.exp(v), 4) for k, v in cor.items()},
               raw={k: round(math.exp(v), 4) for k, v in real.items()},
               median_moved={k: round(math.exp(v), 4) for k, v in med.items()},
               share_low={k: float(np.mean([w[k] <= real[k] for w in W])) for k in real})
    if full:
        b, I = cox(st, opt["ridge"])
        sj, g = jackknife(st, opt["ridge"])
        sw, _ = sandwich(st, b, I)
        sm = float(mv.std(ddof=1))
        se = max(sj, sw, sm)
        res.update(se_jackknife=sj, se_sandwich=sw, se_moved=sm, blocks=g, beta_raw=[round(float(x), 4) for x in b],
                   CI95=[math.exp(cor["all"] - 1.959964 * se), math.exp(cor["all"] + 1.959964 * se)],
                   lower95_one_sided=math.exp(cor["all"] - 1.644854 * se))
        res["per_encounter"] = {k: counts(only(st, [k])) for k in sorted(st)}
        if JULY19 in st:
            fst = strata([s for s in ser if s["enc"] == JULY19], opt, "far")
            fb, fI = cox(fst, opt["ridge"])
            fj, fg = jackknife(fst, opt["ridge"])
            fw, _ = sandwich(fst, fb, fI)
            fm = float(np.std([w["19 July far"] for w in W], ddof=1))
            c, s = cor["19 July far"], max(fj, fw, fm)
            res["far"] = dict(counts=counts(fst), se=[fj, fw, fm], blocks=fg, CI95=[math.exp(c - 1.959964 * s), math.exp(c + 1.959964 * s)])
        res["reading"] = reading(res)
    return res


def reading(r):
    if r["starts"] < 100 or r["expected"] < 20:
        return ["Evidence gap"]
    wo = [v for k, v in r["corrected"].items() if k.startswith("without")]
    far = r["corrected"].get("19 July far", math.inf)
    if r["CI95"][1] < 1 and r["share_as_low"] <= 0.05 and max(wo) < 1 and r["corrected_HR"] < far:
        return ["Transfers"]
    out = [f"No pause as large as {x}" for x in (0.44, 0.68, 0.78) if r["lower95_one_sided"] > x and min(wo) > x]
    return out or ["Undetermined"]


# ---------- synthetic tests ----------
def brute(ser, opt, mode):
    """the same covariates with plain loops, straight from the plan's sentences"""
    sil = []
    for si, s in enumerate(ser):
        for i in range(len(s["st"])):
            nxt = [k for k in range(len(s["st"])) if k > i and s["g"][k] == s["g"][i] and abs(int(s["d"][k]) - int(s["d"][i])) < MS]
            if nxt and 0 <= s["st"][nxt[0]] - s["en"][i] <= 30 * S:
                sil.append((s["enc"], si, i, nxt[0], int(s["st"][nxt[0]] - s["en"][i])))
    rows = {}
    for a in sil:
        for b in sil:
            if b[0] != a[0] or b[4] < a[4]:
                continue
            s, i = ser[b[1]], b[2]
            t = int(s["en"][i]) + a[4]
            cue = oth = own = 0
            for q in range(len(s["st"])):
                age = t - int(s["en"][q])
                same_g = s["g"][q] == s["g"][i]
                close = abs(int(s["d"][q]) - int(s["d"][i])) < MS
                src = (same_g and not close) if mode == "near" else not same_g
                if src and 0 <= age <= 2 * S:
                    cue = 1
                if src and 2 * S < age <= 60 * S:
                    oth += 1
                if same_g and close and 0 <= age <= 60 * S:
                    own += 1
            rows[(a[1:], b[1:])] = (cue, math.log(1 + oth), math.log(1 + own))
    return sil, rows


def fake(rng, enc, T, whales, pause=1.0, group=None):
    """whales calling in shared bouts; a start due within 2 s of another's coda is let through with prob = pause"""
    ev = []
    for w in range(whales):
        t = rng.uniform(0, 30)
        while t < T:
            for _ in range(rng.integers(3, 12)):
                ev.append((t, w, rng.uniform(0.3, 1.2)))
                t += 1.2 + rng.gamma(3, 2.0)
            t += rng.exponential(60)
    ev.sort()
    calls, ends = [], []
    for t, w, L in ev:
        g = 0 if group is None else group[w]
        if pause < 1 and rng.random() > pause:
            while True:
                hit = [e for e, v, h in ends[-40:] if v != w and h == g and 0 <= t - e <= 2]
                if not hit:
                    break
                t = max(hit) + 2 + rng.exponential(0.5)
        ends.append((t + L, w, g))
        cl = np.sort(rng.integers(0, round(L * S), 4)); cl = np.concatenate([[0], cl, [round(L * S)]]) + round(t * S)
        calls.append((round(t * S), round((t + L) * S), int((w * 3 - 6) * MS + rng.integers(-200, 201)), g, cl))
    return series(enc, "-", calls)


def test():
    opt = dict(OPT)
    rng = np.random.default_rng(1)
    base = np.array([0, 1000, 2500, 4000, 7000])
    mk = lambda t, d, c: (t + int(c[0]), t + int(c[-1]), d, 0, t + c)
    # echo: copy from elsewhere drops; same direction stays; other rhythm stays; >8 s stays; a partial copy (3 of 4) drops
    s = series("x", "-", [mk(0, 0, base), mk(20000, 5000, base + np.array([0, 10, -10, 5, 0])), mk(40000, 300, base),
                          mk(60000, 7000, np.array([0, 700, 2000, 4100, 6000])), mk(121000, 9000, base),
                          mk(130000, -9000, np.array([0, 1000, 2500, 6000]))])
    k = drop_echoes(s)
    assert list(k["st"]) == [0, 40000, 60000, 121000], k["st"]
    # chain: a copy of a dropped copy more than 8 s from the kept original stays
    s = series("x", "-", [mk(0, 0, base), mk(50000, 5000, base), mk(100000, 9000, base)])
    assert list(drop_echoes(s)["st"]) == [0, 100000]
    # tracks
    s = series("x", "-", [mk(0, 0, base), mk(10000, 400, base), mk(20000, 800, base), mk(30000, 2000, base), mk(1400000, 800, base)])
    assert list(tracks_of(s)) == [0, 0, 0, 1, 2]
    # silences: overlap, 30 s limit
    s = series("x", "-", [(0, 10000, 0, 0, base), (5000, 20000, 0, 0, base), (50000, 60000, 0, 0, base), (360001, 370000, 0, 0, base), (670000, 680000, 0, 0, base)])
    assert silences(s, opt) == [(1, 2), (3, 4)], silences(s, opt)
    assert silences(s, dict(opt, overlap="next")) == [(0, 2), (1, 2), (3, 4)]
    # covariates equal the plain-loop version, near and far, several legs in one encounter
    ser = [fake(rng, "a", 300, 4, 1, [0, 0, 1, 1]), fake(rng, "a", 200, 3, 1, [0, 0, 1]), fake(rng, "b", 200, 4, 1, [0, 0, 1, 1])]
    ser = moved(ser, [tracks_of(s) for s in ser], rng)
    for mode in ("near", "far"):
        sil, rows = brute(ser, opt, mode)
        st = strata(ser, opt, mode)
        for name in st:
            idx = [x[1:] for x in sil if x[0] == name]
            assert len(idx) == len(st[name]["dur"])
            for ka, a in enumerate(idx):
                for kb, b in enumerate(idx):
                    if (a, b) in rows:
                        assert np.allclose(rows[(a, b)], st[name]["X"][ka, kb]), (mode, a, b)
    # Cox: closed form, one binary covariate; numeric gradient; sandwich close to model SE on independent data
    n = 500
    x = rng.integers(0, 2, n).astype(float)
    d = np.round(rng.exponential(1 / np.exp(-0.7 * x)) * 1e7).astype(np.int64)
    X = np.zeros((n, n, 3)); X[:, :, 0] = x
    st = {"z": dict(dur=d, block=np.arange(n), X=X)}
    b, I = cox(st, 1e-9)
    lo, hi = -5.0, 5.0
    R = d[None, :] >= d[:, None]
    n1, n0 = (R * x).sum(1), (R * (1 - x)).sum(1)
    for _ in range(80):
        m = (lo + hi) / 2
        if x.sum() - (n1 * math.exp(m) / (n1 * math.exp(m) + n0)).sum() > 0: lo = m
        else: hi = m
    assert abs(b[0] - lo) < 1e-6 and abs(b[0] + 0.7) < 0.3, (b, lo)
    b1, I1 = cox(st, 1.0)
    se = math.sqrt(1 / I1[0, 0])
    assert abs(sandwich(st, b1, I1)[0] / se - 1) < 0.15
    assert abs(jackknife({"z": dict(dur=d, block=np.arange(n) // 10, X=X)}, 1.0)[0] / se - 1) < 0.35
    print("unit tests pass; Cox", b[0], "closed form", lo)
    # planted effects through the whole chain
    for pause in (1.0, 0.44):
        got = []
        for rep in range(3):
            r = np.random.default_rng([7, rep])
            ser = [fake(r, e, 1800, 4, pause) for e in "abcde"]
            res = summarise(ser, opt, worlds(ser, opt, range(24)), full=rep == 0)
            got.append((round(res["raw_HR"], 3), round(res["median_moved_HR"], 3), round(res["corrected_HR"], 3)))
            if rep == 0:
                print({k: res[k] for k in ("starts", "observed", "expected", "se_jackknife", "se_sandwich", "se_moved", "blocks", "reading")})
        print("planted", pause, "raw, median moved, corrected:", got)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--test", action="store_true")
    p.add_argument("--score", action="store_true")
    p.add_argument("--worlds", type=int, default=400)
    p.add_argument("--set", action="append", default=[], help="option=value, for sensitivity to a choice")
    a = p.parse_args()
    opt = dict(OPT)
    for kv in a.set:
        k, v = kv.split("=")
        opt[k] = type(OPT[k])(v) if not isinstance(OPT[k], bool) else v == "1"
    if a.test:
        test()
    if a.score:
        raw = load()
        ser = prepare(raw, opt)
        res = dict(options=a.set)
        for when, q in (("calls_in", raw), ("calls_kept", ser)):
            res[when] = {}
            for s in q:
                res[when][s["enc"]] = res[when].get(s["enc"], 0) + len(s["st"])
        res["tracks"] = sum(int(tracks_of(s).max()) + 1 for s in ser)
        res.update(summarise(ser, opt, worlds(ser, opt, range(a.worlds)), full=True))
        print(json.dumps(res, indent=1, default=float))
