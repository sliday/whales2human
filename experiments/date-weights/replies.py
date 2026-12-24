"""T-866 with dates weighted by how much each can tell: does a heard call help to say when the wearer calls next?
The rules are in plan.md. The forecasts are those of ../omnibus_granger.py, unchanged. Only the way dates are put
together differs.

  replies.py TABLE --calibrate KIND   made-up answers of a known size, never the real times of the wearer's calls.
                                      KIND is 'just started', 'answer', 'form' or 'kinds'
  replies.py TABLE --score PART       the real calls. PART is 'once' for the seven dates of T-866 without the codas that
                                      the table credits to both tagged whales, 'page' for the same with them,
                                      'one tag' for one tag on each date, or 'all' for all fourteen dates without them

TABLE is the S19A table named in ../same-call/inputs.sha256. Needs numpy, scipy.
"""
import csv
import importlib.util
import math
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from functools import cache
from pathlib import Path
from types import SimpleNamespace

import numpy as np

HERE = Path(__file__).resolve().parent


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


og, pl = load("og", HERE.parent / "omnibus_granger.py"), load("pool", HERE / "pool.py")
sc = load("sc", HERE.parent / "same-call" / "same_call.py")          # only for turning the order of codas
HEARD, DAYS, ROOM = 5, 3, 2        # as in moves.py: a kind counts on a date if heard 5 times, and needs 3 dates
START = ["a_start05"]
MODELS = {**og.MODELS, "M1s": og.MODELS["M1"] + START, "M2s": og.MODELS["M2"] + START}
# question: larger model, smaller model, how the null breaks the link, the model that holds when the answer is no
ASK = {"everything": ("M3", "M0", "shift", "M0"), "timing": ("M2", "M1", "shift", "M1"),
       "just started": ("M1s", "M1", "shift", "M1"), "rest of timing": ("M2s", "M1s", "shift", "M1s"),
       "form": ("M3", "M2", "form", "M2")}
LONG = int(og.MAXGAP / og.W)       # bins in 30 s
NAMES = og.B_COLS + og.SLOW + og.FINE + og.FORM + og.EXTRA


def labels(opps):
    return np.array([o["date"] for o in opps]), np.array(["%s %s" % o["key"] for o in opps])


def together(x, date, rec):
    """Mean gain per date, and its standard error from one noise level for all dates, whole recordings as units."""
    days = np.unique(date)
    n = np.array([(date == d).sum() for d in days])
    g = np.array([x[date == d].mean() for d in days])
    r = np.bincount(np.unique(rec, return_inverse=True)[1], x - g[np.searchsorted(days, date)])
    noise = (r ** 2).sum() / len(x) * len(r) / (len(r) - len(days))
    return days, g, np.sqrt(noise / n)


def gains(opps, ftr, C, dates, asks):
    ll = og.score(opps, ftr, C, None, dates, sorted({m for q in asks for m in ASK[q][:2]}))
    return {q: ll[ASK[q][0]] - ll[ASK[q][1]] for q in asks}


def effect(ftr, X, x, date, rec, days, where=True):
    """Per date: how the log odds of a call change with x, on top of a forecast (columns X) learned on the other dates.
    A level of its own for each date. Only the bins in where. Standard errors from one noise level for all dates,
    recordings as units."""
    haz, _, y, gid = ftr
    b, info, score, blocks = [], [], [], []
    for d in days:
        te = date[gid] == d
        w, mu, sd = og.fit(haz[~te], X[~te], y[~te])
        te = te & where
        eta = np.hstack([haz[te], (X[te] - mu) / sd]) @ w
        D, c = np.column_stack([np.ones(te.sum()), x[te]]), np.zeros(2)
        for _ in range(50):
            p = 1 / (1 + np.exp(-(eta + D @ c)))
            H = D.T @ (D * (p * (1 - p))[:, None]) + 1e-6 * np.eye(2)
            step = np.linalg.solve(H, D.T @ (y[te] - p))
            c += np.clip(step, -1, 1)
            if np.abs(step).max() < 1e-9:
                break
        free = D[:, 1] - H[0, 1] / H[0, 0]
        i = (free ** 2 * p * (1 - p)).sum()
        r = np.unique(rec[gid[te]], return_inverse=True)[1]
        b.append(c[1]), info.append(i)
        score.append(np.bincount(r, free * (y[te] - p))), blocks.append(np.bincount(r, free ** 2 * p * (1 - p)))
    noise = max(1, np.concatenate([u ** 2 for u in score]).sum() / np.concatenate(blocks).sum())
    info = np.array(info)
    ok = info > 1                                   # a date without enough cases of x says nothing
    return np.array(days)[ok], np.array(b)[ok], np.sqrt(noise / info[ok])


def last_heard(path, opps, recs):
    """For every bin the number of the last coda heard if it ended under 30 s ago, else -1.
    For every coda heard its kind, as named in the table, and its recording."""
    with open(path, encoding="utf-8", newline="") as f:
        named = [r["guy_coda_type"] for r in csv.DictReader(f)]
    ends, kind, rec, out = {}, [], [], []
    for i, (key, r) in enumerate((k, r) for k, r in recs.items() if r["a"]):
        end = np.array([a["end"] for a in r["a"]])
        o = np.argsort(end, kind="stable")
        ends[key] = end[o], len(kind) + o
        kind += [named[a["row"] - 2] for a in r["a"]]
        rec += [i] * len(end)
    for o in opps:
        end, number = ends.get(o["key"], (np.array([np.inf]), np.array([-1])))
        j = np.searchsorted(end, o["t"], "right") - 1
        out.append(np.where((j >= 0) & (o["t"] - end[np.maximum(j, 0)] < og.MAXGAP), number[np.maximum(j, 0)], -1))
    return np.concatenate(out), np.array(kind), np.array(rec)


def kinds(ftr, X, date, last, kind, rec, draws, rng, without=""):
    """For every kind of coda and date: how the log odds of a call differ while a coda of that kind is the last one heard
    from those after the other kinds heard that day, on top of a forecast (columns X) learned on the other dates.
    In every draw but the first the kinds of a recording are turned by a random step. Put together by pl.by_kind."""
    haz, _, y, gid = ftr
    names, code = np.unique(kind, return_inverse=True)
    turn = code.astype(np.int16)[np.column_stack([np.arange(len(kind)), sc.rotations(rec, draws, rng)])]
    cells = {q: [] for q in names}
    for d in (d for d in np.unique(date) if d != without):
        te = date[gid] == d
        w, mu, sd = og.fit(haz[~te], X[~te], y[~te])
        m = te & (last >= 0)
        eta, level = np.hstack([haz[m], (X[m] - mu) / sd]) @ w, 0
        for _ in range(30):                                                 # a level of its own for the date
            p = 1 / (1 + np.exp(-(eta + level)))
            level += (y[m] - p).sum() / (p * (1 - p)).sum()
        now, v = turn[last[m]], p * (1 - p)
        up, size = (np.array([np.bincount(k, q, len(names)) for k in now.T]) for q in (y[m] - p, v))
        size = size - size ** 2 / v.sum()
        room, times = size[1:].mean(0), np.bincount(code[np.unique(last[m])], minlength=len(names))
        for i, q in enumerate(names):
            if times[i] >= HEARD and room[i] > ROOM:
                cells[q].append((d, room[i], (up[:, i] / np.maximum(size[:, i], room[i] / 4))[:, None], np.ones(1)))
    return pl.by_kind({q: [np.array(v) for v in zip(*r)] for q, r in cells.items() if len(r) >= DAYS})


def doublings(A, name):
    """log2 of the click count or duration of the last coda heard within 30 s, centred. 0 if none was heard."""
    v, n = A[:, NAMES.index(name)], A[:, NAMES.index("a_logn")]
    return np.where(n > 0, (v - v[n > 0].mean()) / math.log(2), 0)


def disputed(path):
    """Rows credited to two tagged whales at once: same date and click count, every gap within 2 ms, wearer on two tags."""
    day, own, bad = {**og.DEV, **og.REUSED}, {}, set()
    with open(path, encoding="utf-8", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), start=2):
            if r["Tag"] in day and r["Focal"] == "1.0":
                n = int(float(r["nClicks"]))
                own.setdefault((day[r["Tag"]], n), []).append((i, r["Tag"], np.array([float(r[f"ICI{k}"]) for k in range(1, min(n, 41))])))
    for v in own.values():
        for i, a in enumerate(v):
            bad |= {q for b in v[i + 1:] if a[1] != b[1] and len(a[2]) and np.abs(a[2] - b[2]).max() < .002 for q in (a[0], b[0])}
    return bad


@cache
def setup(path, part="page"):
    out = disputed(path) if part in ("once", "all") else set()
    rows = [r for r in og.read(path) if (r["tag"] in og.DEV or part == "all") and r["row"] not in out]
    opps, recs, _ = og.build(rows)
    if part == "one tag":                            # on every date the tag with most gaps
        n = Counter((o["date"], o["key"][0]) for o in opps)
        best = {min((-c, tag) for (q, tag), c in n.items() if q == d)[1] for d in {o["date"] for o in opps}}
        opps, recs, _ = og.build([r for r in rows if r["tag"] in best])
    return opps, recs, og.assemble(opps), sorted({o["date"] for o in opps})


# ---- made-up answers ----

@cache
def world(path):
    """Every gap of the seven dates continued to 30 s, and the fitted chance of a call in each bin."""
    opps, recs, ftr, _ = setup(path)
    C = og.cols(ftr[1], og.a_matrix(opps, recs), MODELS)
    own = {}
    for r in og.read(path):
        if r["focal"]:
            own.setdefault((r["tag"], r["rec"]), []).append(r["start"])
    long = []
    for o in opps:
        ts = og.W * np.arange(LONG)
        t = o["t"][0] + ts
        before = np.array([s for s in own[o["key"]] if s < t[0]])
        bf = np.repeat(o["bf"][:1], LONG, 0)
        bf[:, 4] = np.log1p([np.sum(before >= u - 60) for u in t])
        long.append({**o, "t": t, "bf": bf, "haz": np.stack([((ts >= a) & (ts < b)).astype(float) for a, b in zip(og.HAZ, og.HAZ[1:])], 1)})
    full = np.hstack([np.vstack([o["bf"] for o in long]), og.a_matrix(long, recs)])
    haz, CL = np.vstack([o["haz"] for o in long]), og.cols(full[:, :5], full[:, 5:], MODELS)
    eta = {}
    for m in {a[3] for a in ASK.values()}:
        w, mu, sd = og.fit(ftr[0], C[m], ftr[2])
        eta[m] = np.hstack([haz, (CL[m] - mu) / sd]) @ w
    return opps, haz, CL, eta, {"just started": full[:, NAMES.index("a_start05")], "answer": full[:, NAMES.index("a_end12")],
                                "form": doublings(full, "a_logn")}, last_heard(path, long, recs)


PUSH = {"just started": (["everything", "timing", "just started"], (1.25, 1.5, 2.)),
        "answer": (["everything", "timing"], (1.25, 1.5, 2.)), "form": (["everything", "form"], (1.15, 1.3, 1.6)),
        "kinds": (["form"], (1.15, 1.3, 1.6))}


def invent(path, kind, factor, uneven, seed, asks=None):
    """One made-up study. The odds of a call are multiplied by factor in the half second after another voice starts
    ('just started'), from 1 to 2 s after its coda ends ('answer'), per doubling of the clicks in the last coda heard
    ('form'), or multiplied after some kinds of coda and divided after the others, at random ('kinds').
    If uneven, the push differs by date, by as much as its own size."""
    opps, haz, CL, eta, push, (heard, name, stream) = world(path)
    rng, (date, rec) = np.random.default_rng(seed), labels(opps)
    if kind == "kinds":
        push = {kind: np.where(heard >= 0, rng.choice([-1., 1.], len(name))[np.unique(name, return_inverse=True)[1]][heard], 0)}
    days = np.unique(date)
    b = np.repeat((math.log(factor) * (1 + uneven * rng.normal(size=len(days))))[np.searchsorted(days, date)], LONG)
    out = {}
    for ask in asks or PUSH[kind][0]:
        p = 1 / (1 + np.exp(-(eta[ASK[ask][3]] + (b * push[kind] if kind else 0))))
        y = (rng.random(len(p)) < p).reshape(-1, LONG)
        has, last = y.any(1), y.argmax(1)
        k = ((np.arange(LONG) <= last[:, None]) & has[:, None]).ravel()
        inner = [o for o, h in zip(opps, has) if h]
        ftr = (haz[k], None, (y & (np.arange(LONG) == last[:, None])).ravel()[k].astype(float), np.repeat(np.arange(len(inner)), last[has] + 1))
        here = sorted({o["date"] for o in inner})
        g = gains(inner, ftr, {m: v[k] for m, v in CL.items()}, here, [ask])[ask]
        d, m, se = together(g, date[has], rec[has])
        w, rest = pl.pool(m, se)[0], d != og.LARGEST
        out[ask] = [m.mean(), w, (m > 0).sum() >= 5 and m[rest].mean() > 0, (m > 0).sum() >= 5 and pl.pool(m[rest], se[rest])[0] > 0, 0]
        if ask == "form" and (kind == "kinds" or not kind):
            out["by kind"] = [sc.tail(v[0, 0], v[1:, 0]) for v in kinds(ftr, CL["M2s"][k], date[has], heard[k], name, stream, 200, rng)[1]] + [0, 0, 0]
        if kind != "kinds" and ask == PUSH.get(kind, [[0]])[0][-1]:
            _, m, se = effect(ftr, CL[ASK[ask][1]][k], push[kind][k], date[has], rec[has], here)
            mean, err = pl.pool(m, se)[:2]
            lo, hi = pl.interval(mean, err, len(m))
            out[ask][4] = lo < math.log(factor) < hi
    return out


def job(a):
    return invent(*a)


def calibrate(path, kind, empty=200, tries=60, workers=2):
    """Share of made-up studies above what 5% of studies without any effect reach, for equal and for weighted dates,
    and the share that would pass the whole rule of T-866, with its minimum of 0.02 bits."""
    with ProcessPoolExecutor(workers) as ex:
        limit = {}
        rs = list(ex.map(job, [(path, "", 1., 0., j, PUSH[kind][0]) for j in range(empty)], chunksize=5))
        for a in PUSH[kind][0]:
            v = np.array([r[a] for r in rs], float)
            limit[a] = np.quantile(v[:, :2], .95, axis=0)
            print(f"no effect, {a}: equal {v[:, 0].mean():+.4f} (SD {v[:, 0].std():.4f}, 5% above {limit[a][0]:+.4f}), "
                  f"weighted {v[:, 1].mean():+.4f} (SD {v[:, 1].std():.4f}, 5% above {limit[a][1]:+.4f})", flush=True)
        if kind == "kinds":
            v = np.array([r["by kind"] for r in rs], float)
            print(f"no effect, by kind: seen (p <= .05) in {np.mean(v[:, 0] <= .05):.0%} for equal dates, {np.mean(v[:, 1] <= .05):.0%} weighted", flush=True)
        for i, (f, u) in enumerate((f, u) for f in PUSH[kind][1] for u in (0., 1.)):
            rs = list(ex.map(job, [(path, kind, f, u, 1000 * (i + 1) + j) for j in range(tries)], chunksize=5))
            for a in rs[0]:
                v = np.array([r[a] for r in rs], float)
                if a == "by kind":
                    print(f"{kind} x{f}{', differs by date' if u else '':17} {a:13} seen: equal {np.mean(v[:, 0] <= .05):4.0%} weighted {np.mean(v[:, 1] <= .05):4.0%}", flush=True)
                    continue
                seen, passed = v[:, :2] > limit[a], (v[:, :2] > np.maximum(limit[a], og.MIN_GAIN)) & (v[:, 2:4] > 0)
                print(f"{kind} x{f}{', differs by date' if u else '':17} {a:13} seen: equal {seen[:, 0].mean():4.0%} weighted {seen[:, 1].mean():4.0%} | "
                      f"passes the rule: equal {passed[:, 0].mean():4.0%} weighted {passed[:, 1].mean():4.0%} | mean gain {v[:, 0].mean():+.4f} {v[:, 1].mean():+.4f}"
                      + (f" | interval holds x{f} in {v[:, 4].mean():.0%}" if a == PUSH[kind][0][-1] and kind != "kinds" else ""), flush=True)


# ---- the real calls ----

def null_job(a):
    path, part, how, seed = a
    opps, recs, ftr, days = setup(path, part)
    date, rec = labels(opps)
    rng = np.random.default_rng([seed, 866])
    if how == "any shift":                           # T-866 shifts by 25 to 75% of a recording, this one by any share
        A = og.a_matrix(opps, recs, "shift", SimpleNamespace(uniform=lambda lo, hi: rng.uniform(0, 1)))
    else:
        A = og.a_matrix(opps, recs, how, rng)
    asks = [q for q in ASK if ASK[q][2] == ("form" if how == "form" else "shift")]
    return {q: means(g, date, rec)[0] for q, g in gains(opps, ftr, og.cols(ftr[1], A, MODELS), days, asks).items()}


def means(g, date, rec):
    """Equal and weighted mean of dates, both also without the largest date."""
    out = []
    for k in (np.ones(len(g), bool), date != og.LARGEST):
        d, m, se = together(g[k], date[k], rec[k])
        out += [m.mean(), pl.pool(m, se)[0]]
        if len(out) == 2:
            whole = d, m, se
    return out, whole


def rule(gain, rest, share, above):
    """The four steps of T-866 for one way to put dates together."""
    steps = [gain >= og.MIN_GAIN, above >= 5 / 7, share < .05, rest > 0]
    return "supported" if all(steps) else "inconclusive" if steps[0] and steps[2] else "fails"


def score(path, part, nulls=200):
    opps, recs, ftr, days = setup(path, part)
    date, rec = labels(opps)
    A = og.a_matrix(opps, recs)
    C = og.cols(ftr[1], A, MODELS)
    print(f"== {part}: {len(days)} dates, {len({k[0] for k in recs})} tags, {len(set(rec))} recordings, {len(opps)} gaps ==")
    print("Bits per gap saved by adding to the forecast", flush=True)
    real = gains(opps, ftr, C, days, list(ASK))
    with ProcessPoolExecutor(4 if part == "all" else 2) as ex:
        null = {how: list(ex.map(null_job, [(path, part, how, s) for s in range(nulls)], chunksize=5)) for how in ("shift", "any shift", "form")}
    for ask, g in real.items():
        now, (d, m, se) = means(g, date, rec)
        print(f"{ask} ({ASK[ask][0]} - {ASK[ask][1]}), above zero on {(m > 0).sum()} of {len(m)} dates")
        pl.report(d, m, se, " bits")
        for how in ("form",) if ask == "form" else ("shift", "any shift"):
            v = np.array([r[ask] for r in null[how]])
            share = (v >= np.array(now)).mean(0)
            print(f"    {how}: matched or beaten by {share[0]:.1%} for equal dates, {share[1]:.1%} weighted"
                  + ("" if how == "any shift" else f". Rule of T-866: equal {rule(now[0], now[2], share[0], np.mean(m > 0))}, "
                     f"weighted {rule(now[1], now[3], share[1], np.mean(m > 0))}")
                  + f". Without {og.LARGEST} {now[2]:+.4f} and {now[3]:+.4f}", flush=True)
    def size(name, d, m, se, more=""):
        mean, err, tau, share = pl.pool(m, se)
        lo, hi, low, high = np.exp(pl.interval(mean, err, len(m)) + pl.interval(mean, np.hypot(err, tau), len(m)))
        print(f"  {name:40} x{math.exp(mean):.2f} ({lo:.2f} to {hi:.2f}; {low:.2f} to {high:.2f}), equal dates x{math.exp(m.mean()):.2f}, "
              f"largest weight {share.max():.0%}{more}. By date: " + " ".join(f"{q:.2f}" for q in np.exp(m)), flush=True)

    print("The odds that the wearer starts a call in the next quarter second, times. In brackets the 95% interval of the mean, then of a new date")
    full = np.hstack([ftr[1], A])
    see = [("another voice started under 0.5 s ago", "M1", "a_start05"), ("another voice is calling", "M1s", "a_inprog"),
           ("its coda ended 0 to 1 s ago", "M1s", "a_end01"), ("1 to 2 s ago", "M1s", "a_end12"), ("2 to 4 s ago", "M1s", "a_end24"),
           ("4 to 8 s ago", "M1s", "a_end48"), ("twice the clicks in the last coda heard", "M2s", "a_logn"), ("twice its duration", "M2s", "a_logdur")]
    for name, base, column in see:
        x = doublings(full, column) if column in og.FORM else full[:, NAMES.index(column)]
        size(name, *effect(ftr, C[base], x, date, rec, days))
    last, kind, stream = last_heard(path, opps, recs)
    cells, both = kinds(ftr, C["M2s"], date, last, kind, stream, 2000, np.random.default_rng(866))
    rest = kinds(ftr, C["M2s"], date, last, kind, stream, 2000, np.random.default_rng(867), og.LARGEST)[1]
    print("The same after each kind of coda, against the other kinds heard that day, on top of all the timing. "
          + ", ".join(f"{how}: p {sc.tail(v[0, 0], v[1:, 0]):.3f}, without {og.LARGEST} {sc.tail(r[0, 0], r[1:, 0]):.3f}" for how, v, r in zip(("equal dates", "weighted"), both, rest)))
    for q, (d, b, se) in cells.items():
        z = pl.pool(b[:, :, 0].T, se[:, 0])[0]
        z = abs(z - z[1:].mean())
        x = np.append(kind == q, False)[last].astype(float)
        size(q, *effect(ftr, C["M2s"], x, date, rec, list(d), last >= 0), f", p {sc.tail(z[0], z[1:]):.3f}")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print(__doc__)
        sys.exit("--help" not in sys.argv)
    {"--calibrate": calibrate, "--score": score}[sys.argv[2]](sys.argv[1], sys.argv[3])
