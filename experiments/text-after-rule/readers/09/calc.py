"""Packet 09: does a hunting whale fall silent while a companion clicks?
Usage: calc.py DATA_FOLDER [dump.json]"""
import hashlib, json, math, os, sys
from collections import defaultdict
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
DATES = ("sw02_254", "sw14_119", "sw15_061", "sw15_078", "sw15_090", "sw15_091", "sw18_140", "sw19_241", "sw21_215", "sw17_182", "sw17_186")
CLOCK = {"sw02_254a": 40164, "sw02_254b": 37731, "sw02_254c": 38055, "sw14_119a": 0, "sw14_119b": 1870.17,
         "sw15_061b": 0, "sw15_061c": 3833.84, "sw15_078a": 0, "sw15_078b": 1224.22, "sw15_078c": 2466.84, "sw15_078d": 3053.39,
         "sw15_090a": 0, "sw15_090b": 1449.72, "sw15_091a": 0, "sw15_091b": 2011.47, "sw18_140a": 0, "sw18_140b": 2093.46,
         "sw19_241a": 0, "sw19_241b": 4230.11, "sw21_215a": 0, "sw21_215b": 13570.05}
PAIRS = [("sw02_254", "ab ac bc"), ("sw14_119", "ab"), ("sw15_061", "bc"), ("sw15_078", "ab ac bc cd"), ("sw15_090", "ab"),
         ("sw15_091", "ab"), ("sw18_140", "ab"), ("sw19_241", "ab"), ("sw21_215", "ab")]
BUZZ = ("sw18_140", "sw19_241", "sw21_215")
DRAWS = 19999


def load(data):
    """one pass over clall.txt; the needed tags are cached next to this file as time, depth arrays in file order"""
    cache = os.path.join(HERE, "cache.npz")
    if not os.path.exists(cache):
        h, d = hashlib.sha256(), {}
        with open(os.path.join(data, "S429C/clall.txt"), "rb") as f:
            for n, line in enumerate(f):
                h.update(line)
                if n == 0:
                    continue
                p = line.split()
                tag = p[2].strip(b'"').decode()
                if tag[:8] in DATES:
                    z = p[3]
                    d.setdefault(tag, []).append((float(p[1]), float("nan") if z == b"NA" else float(z)))
        assert h.hexdigest() == SHA, "digest"
        np.savez(cache, **{k: np.array(v) for k, v in d.items()})
    return dict(np.load(cache))


def prepare(tz):
    """unique clicks, usual clicks, hunting dives, silences (all on the tag's own time)"""
    t, i = np.unique(tz[:, 0], return_index=True)
    z = tz[i, 1]
    g = np.diff(t)
    usual = np.r_[True, g > .2] & np.r_[g > .2, True]
    u, uz = t[usual], z[usual]
    cut = np.flatnonzero(np.diff(u) >= 480)
    a, b = np.r_[0, cut + 1], np.r_[cut, len(u) - 1]
    hunt = [(i, j) for i, j in zip(a, b) if u[j] - u[i] >= 600 and np.nanmedian(uz[i:j + 1]) >= 200]
    dives = [(u[i], u[j]) for i, j in hunt]
    whole = [(u[i], u[j]) for i, j in hunt if not (i == 0 and u[0] < 480) and j != len(u) - 1]   # both ends seen, for --variants only
    k = np.flatnonzero(g >= 5)
    return dict(t=t, u=u, dives=dives, whole=whole, gap=(t[k], t[k + 1]))


def shared(ua, ub):
    """five usual clicks in a row whose four gaps the other tag repeats within 2 ms, starting within 2.5 s"""
    ga, gb = np.diff(ua), np.diff(ub)
    A, B = np.zeros(len(ua), bool), np.zeros(len(ub), bool)
    lo, hi = np.searchsorted(ub, ua - 2.5, "left"), np.searchsorted(ub, ua + 2.5, "right")
    for i in range(len(ua) - 4):
        for j in range(lo[i], min(hi[i], len(ub) - 4)):
            if (np.abs(ga[i:i + 4] - gb[j:j + 4]) <= .002).all():
                A[i:i + 5] = B[j:j + 5] = True
    return np.sort(np.r_[ua[A], ub[B]]), int(A.sum()), int(B.sum())


def inside(s, gap, off):
    """is the moment s inside one of the gaps"""
    a, b = gap[0] + off, gap[1] + off
    k = np.searchsorted(a, s, "right") - 1
    return (k >= 0) & (s < b[np.maximum(k, 0)])


def stretches(W, min_gap=5, dives="dives", airguns=False, match_all=True):
    out, info = [], []
    for date, letters in PAIRS:
        for ab in letters.split():
            A, B = date + ab[0], date + ab[1]
            oa, ob = CLOCK[A], CLOCK[B]
            sh, na, nb = shared(W[A]["u"] + oa, W[B]["u"] + ob)
            if not match_all and date in ("sw02_254", "sw19_241"):
                sh = sh[:0]
            da, db = W[A][dives], W[B][dives]
            if B == "sw15_078c":
                db = [d for d in db if d[1] <= 16316]
            if A == "sw15_078c":
                da = [d for d in da if d[0] >= 16376]
            floor = 6432 + oa if A == "sw15_091a" else -np.inf
            if airguns and date == "sw02_254":
                floor = 55200
            n = 0
            for d in da:
                for e in db:
                    s, f = max(d[0] + oa, e[0] + ob, floor), min(d[1] + oa, e[1] + ob)
                    if f - s < 600:
                        continue
                    n += 1
                    m = s + np.arange(int(f - s)) + .5
                    k = np.searchsorted(sh, m)
                    near = np.full(len(m), np.inf)
                    if len(sh):
                        near = np.minimum(np.abs(m - sh[np.maximum(k - 1, 0)]), np.abs(m - sh[np.minimum(k, len(sh) - 1)]))
                    ga, gb = ((g[0][g[1] - g[0] >= min_gap], g[1][g[1] - g[0] >= min_gap]) for g in (W[A]["gap"], W[B]["gap"]))
                    out.append(dict(date=date, pair=date + ab, length=f - s, keep=near > 10, a=inside(m, ga, oa), b=inside(m, gb, ob)))
            info.append(dict(pair=date + ab, stretches=n, shared_clicks_first=na, shared_clicks_second=nb))
    return out, info


def by_shift(x, roll):
    """seconds with both silent for the true record (index 0) and for every shift -300..-60, 60..300"""
    k = x["keep"]
    if roll == "drop":                       # leave the seconds out first, then roll what remains
        a, b, k = x["a"][k], x["b"][k], np.ones(k.sum(), bool)
    else:                                    # keep the clock, count in the seconds that stay
        a, b = x["a"], x["b"]
    on = np.flatnonzero(a & k)
    n = len(a)
    f = lambda s: int(b[(on - s) % n].sum()) if n else 0
    return f(0), np.array([f(s) for s in SHIFTS])


SHIFTS = np.r_[np.arange(-300, -59), np.arange(60, 301)]


def score(S, roll="drop", seed=1):
    dates = [d for d, _ in PAIRS]
    rng = np.random.default_rng(seed)
    seen, draw = np.zeros(len(dates)), np.zeros((DRAWS, len(dates)))
    for x in S:
        i = dates.index(x["date"])
        s, r = by_shift(x, roll)
        seen[i] += s
        draw[:, i] += r[rng.integers(0, len(r), DRAWS)]
    exp = draw.mean(0)
    L, N = np.log((seen + 60) / (exp + 60)), np.log((draw + 60) / (exp + 60))
    def summ(ix):
        o, n = L[ix].mean(), N[:, ix].mean(1)
        sd = n.std(ddof=1)
        return dict(ratio=math.exp(o), low=math.exp(o - 1.96 * sd), high=math.exp(o + 1.96 * sd), sd_log=sd,
                    p_low=(1 + int((n <= o + 1e-12).sum())) / (DRAWS + 1), p_high=(1 + int((n >= o - 1e-12).sum())) / (DRAWS + 1))
    everyone = list(range(len(dates)))
    r = dict(all=summ(everyone), buzz=summ([dates.index(d) for d in BUZZ]), no_buzz=summ([i for i, d in enumerate(dates) if d not in BUZZ]),
             without={d: summ([j for j in everyone if j != i])["ratio"] for i, d in enumerate(dates)},
             date={d: dict(seen=int(seen[i]), expected=float(exp[i]), **summ([i])) for i, d in enumerate(dates)})
    a, w, z = r["all"], list(r["without"].values()), r["buzz"]["ratio"]
    if a["p_low"] <= .025 and max(w) < 1 and z < 1:
        v = "One listens while the other clicks"
    elif a["p_high"] <= .025 and min(w) > 1 and z > 1:
        v = "Silent together"
    elif a["low"] > .8:
        v = "No turn-taking of 20% or more"
    else:
        v = "Undetermined"
    return dict(verdict=v, **r)


def counts(S):
    r = dict(stretches=len(S), hours=sum(x["length"] for x in S) / 3600, dates=len({x["date"] for x in S}), pairs=len({x["pair"] for x in S}))
    per = {}
    for d, _ in PAIRS:
        T = [x for x in S if x["date"] == d]
        sec, kept = sum(len(x["keep"]) for x in T), sum(int(x["keep"].sum()) for x in T)
        per[d] = dict(stretches=len(T), seconds=sec, left_out_share=1 - kept / sec if sec else None, seconds_kept=kept,
                      first_silent=sum(int((x["a"] & x["keep"]).sum()) for x in T), second_silent=sum(int((x["b"] & x["keep"]).sum()) for x in T))
    r["per_date"] = per
    return r


if __name__ == "__main__":
    raw = load(sys.argv[1])
    W = {k: prepare(v) for k, v in raw.items() if k in CLOCK}
    S, info = stretches(W)
    res = dict(counts=counts(S), pairs=info, dives={k: len(w["dives"]) for k, w in W.items()}, score=score(S))
    if res["score"]["all"]["p_low"] <= .025:            # the plan asks for this only if the ratio is low
        res["gaps_of_10_s"] = score(stretches(W, 10)[0])
    if "--variants" in sys.argv:                        # other readings, added after the first count, never deciding
        res["variants"] = {}
        for nm, kw, roll in (("as_taken", {}, "drop"), ("roll_on_the_clock", {}, "fixed"), ("complete_dives", dict(dives="whole"), "drop"),
                             ("no_air_gun_hours_2002", dict(airguns=True), "drop"), ("complete_and_no_air_gun_hours", dict(dives="whole", airguns=True), "drop"),
                             ("no_shared_click_rule_2002_2019", dict(match_all=False), "drop")):
            T = stretches(W, **kw)[0]
            q = score(T, roll)
            res["variants"][nm] = dict(stretches=len(T), hours=sum(x["length"] for x in T) / 3600, verdict=q["verdict"], buzz=q["buzz"]["ratio"],
                                       without_min=min(q["without"].values()), without_max=max(q["without"].values()), **q["all"])
    print(json.dumps(res, indent=1))
    if len(sys.argv) > 2 and sys.argv[2] != "--variants":
        json.dump(res, open(sys.argv[2], "w"), indent=1)
