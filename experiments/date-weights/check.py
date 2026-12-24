"""Second count of plan.md with other code and other solvers. No part of moves.py, replies.py or pool.py is used.

  check.py D     D holds the files named in ../same-call/inputs.sha256

Movement after a coda comes from ../same-call/check.py, which was written from the plan of T-1079 alone. The caller's and the
wearer's history comes from ../omnibus_granger.py. Needs numpy, scipy and pandas.
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize, minimize_scalar
from scipy.stats import t as student

HERE = Path(__file__).resolve().parent


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


walk, talk = load("walk", HERE.parent / "same-call" / "check.py"), load("talk", HERE.parent / "omnibus_granger.py")


def pooled(b, se):
    """Restricted maximum likelihood by a plain search over tau, then the interval of Hartung and Knapp."""
    b, v = np.asarray(b, float), np.asarray(se, float) ** 2

    def loss(tau):
        w = 1 / (v + tau ** 2)
        return (np.log(1 / w).sum() + np.log(w.sum()) + (w * (b - np.average(b, weights=w)) ** 2).sum()) / 2
    top = 3 * np.ptp(b) + 1e-12
    grid = np.linspace(0, top, 400)
    i = int(np.argmin([loss(q) for q in grid]))
    tau = minimize_scalar(loss, bounds=(grid[max(i - 1, 0)], grid[min(i + 1, 399)]), method="bounded", options={"xatol": 1e-10}).x
    tau = 0. if loss(0.) <= loss(tau) else tau
    w = 1 / (v + tau ** 2)
    mean = np.average(b, weights=w)
    err = np.sqrt(max(1, (w * (b - mean) ** 2).sum() / (len(b) - 1)) / w.sum())
    half = student.ppf(.975, len(b) - 1) * err
    return mean, mean - half, mean + half, w.max() / w.sum()


# ---- part 2: movement ----

def codas(data, without):
    """As collect() in ../same-call/check.py, but one more tag can be left out. One tag per date, the one with most codas."""
    found = []
    for tag, rows in walk.load_codas(data).groupby("Tag"):
        if tag != without:
            track = walk.Track(data, tag)
            for _, q in rows[~rows.own].iterrows():
                after, before = walk.forecast(track, rows, q.end, q.opened), walk.forecast(track, rows, q.TsTo - 5, q.opened)
                if after and before:
                    found.append([q.date, tag, q.Name, f"{tag} {q.exchange}", q.TsTo, q.guy_coda_type, after])
    t = pd.DataFrame(found, columns=["date", "tag", "listener", "exchange", "start", "kind", "after"])
    t = t[t.groupby("exchange").start.transform("size") >= 5]
    n = t.groupby(["date", "tag"]).size().reset_index(name="n").sort_values("n").groupby("date").tail(1)
    return t[t.tag.isin(n.tag)].sort_values(["date", "start"]).reset_index(drop=True)


def surprises(t):
    """What the listener's own past does not explain, in natural units, limited to four spreads."""
    past, move = (np.array([a[i] for a in t.after]) for i in (0, 1))
    out, who = np.zeros_like(move), t.listener.to_numpy()
    for name in np.unique(who):
        tr = who != name
        w = 1 / pd.Series(who[tr]).map(pd.Series(who[tr]).value_counts()).to_numpy(float)
        mid = np.average(past[tr], axis=0, weights=w)
        size = np.sqrt(np.average((past[tr] - mid) ** 2, axis=0, weights=w))
        X = np.column_stack([np.ones(len(past)), (past - mid) / size])
        r = np.sqrt(w)[:, None]
        b = np.linalg.lstsq(np.vstack([r * X[tr], np.eye(X.shape[1])[1:]]), np.vstack([r * move[tr], np.zeros((X.shape[1] - 1, 5))]))[0]
        miss = move - X @ b
        cap = 4 * np.sqrt(np.average(miss[tr] ** 2, axis=0, weights=w))
        out[~tr] = np.clip(miss[~tr], -cap, cap)
    return out


def moves(data, without, draws=400):
    t = codas(data, without)
    y, kinds = surprises(t), sorted(set(t.kind))
    rng, cells = np.random.default_rng(1), []
    for date, rows in t.groupby("date"):
        i, clock = rows.index.to_numpy(), rows.start - rows.start.mean()
        dummies = pd.get_dummies(rows.exchange, dtype=float).to_numpy()
        frame = np.column_stack([dummies, dummies * clock.to_numpy()[:, None]])
        q = np.linalg.svd(frame, full_matrices=False)
        base = q[0][:, q[1] > 1e-9 * q[1].max()]
        flat = y[i] - base @ (base.T @ y[i])
        block = [np.flatnonzero(rows.exchange.to_numpy() == e) for e in rows.exchange.unique()]
        spun = np.empty((draws, *flat.shape))
        for d in range(draws):
            for j in block:
                spun[d, j] = np.roll(flat[j], rng.integers(len(j)), axis=0)
        for k in kinds:
            x = (rows.kind == k).to_numpy(float)
            free = x - base @ (base.T @ x)
            if x.sum() < 5 or free @ free <= 2:
                continue
            fit = np.linalg.lstsq(np.column_stack([x, frame]), y[i])[0][0]          # kind, exchanges and drifts all at once
            cells.append((k, date, free @ free, fit, np.tensordot(free, spun, (0, 1)) / (free @ free), (flat ** 2).mean(0)))
    many = pd.Series([c[0] for c in cells]).value_counts()
    cells = [c for c in cells if many[c[0]] >= 3]
    room = np.array([c[2] for c in cells])
    factor = sum(c[2] ** 2 * c[4].var(0) / c[5] for c in cells) / room.sum()
    print(f"{len(t)} codas, {t.date.nunique()} dates, {len(set(c[0] for c in cells))} kinds")
    for k in kinds:
        mine = [c for c in cells if c[0] == k]
        for m in range(5) if mine else ():
            mean, lo, hi, share = pooled([c[3][m] for c in mine], [np.sqrt(factor[m] * c[5][m] / c[2]) for c in mine])
            print(f"  {k:7} {walk.MEASURES[m]:14} {mean:+.4f} ({lo:+.4f} to {hi:+.4f}), largest weight {share:.0%}")


# ---- part 1: calls ----

def hazard(H, X, y):
    """The penalised logistic forecast of T-866 by Newton steps."""
    mu, sd = X.mean(0), X.std(0)
    D = np.hstack([H, (X - mu) / sd])
    w, pen = np.zeros(D.shape[1]), np.r_[np.zeros(H.shape[1]), np.ones(X.shape[1])]
    w[:H.shape[1]] = np.log(y.mean() / (1 - y.mean()))
    for _ in range(40):
        p = 1 / (1 + np.exp(-(D @ w)))
        step = np.linalg.solve(D.T @ (D * (p * (1 - p))[:, None]) + np.diag(pen), D.T @ (y - p) - pen * w)
        w += step
        if np.abs(step).max() < 1e-10:
            break
    return lambda h, x: np.hstack([h, (x - mu) / sd]) @ w


def calls(path):
    raw = pd.read_csv(path, encoding="utf-8-sig", low_memory=False)
    own = raw[raw.Focal.eq(1) & raw.Tag.isin(talk.DEV)]
    twice = set()
    for _, q in own.groupby([own.Tag.map(talk.DEV), "nClicks"]):
        g = q[[f"ICI{k}" for k in range(1, 41)]].to_numpy(float)[:, :max(int(q.nClicks.iloc[0]) - 1, 0)]
        for a in range(len(q)):
            near = (np.abs(g - g[a]).max(1) < .002) & (q.Tag != q.Tag.iloc[a]).to_numpy() if g.shape[1] else np.zeros(len(q), bool)
            twice |= {q.index[a] + 2} if near.any() else set()
    rows = [r for r in talk.read(path) if r["tag"] in talk.DEV and r["row"] not in twice]
    opps, recs, _ = talk.build(rows)
    H, B, y, gap = talk.assemble(opps)
    F = pd.DataFrame(np.hstack([B, talk.a_matrix(opps, recs)]), columns=talk.B_COLS + talk.SLOW + talk.FINE + talk.FORM + talk.EXTRA)
    date, rec = (np.array([str(f(o)) for o in opps])[gap] for f in (lambda o: o["date"], lambda o: o["key"]))
    print(f"{len(twice)} rows credited twice left out, {len(opps)} gaps")
    # the last coda heard, by a plain walk through each recording
    named, last, which = raw.guy_coda_type.to_numpy(), np.full(len(y), None, object), np.zeros(len(y), int)
    start = np.concatenate([o["t"] for o in opps])
    for key in {o["key"] for o in opps}:
        a = sorted(recs[key]["a"], key=lambda v: v["end"])
        for i in np.flatnonzero(rec == str(key)):
            old = [v for v in a if v["end"] <= start[i]]
            if old and start[i] - old[-1]["end"] < 30:
                last[i], which[i] = named[old[-1]["row"] - 2], old[-1]["row"]
    M1 = talk.B_COLS + talk.SLOW
    near, timing = M1 + ["a_start05"], M1 + talk.FINE + ["a_start05"]
    heard = F.a_logn > 0

    def double(c):
        return np.where(heard, (F[c] - F[c][heard].mean()) / np.log(2), 0)
    ask = [("another voice started under 0.5 s ago", M1, F.a_start05, slice(None))]
    ask += [(n, near, F[c], slice(None)) for n, c in (("another voice is calling", "a_inprog"), ("its coda ended 0 to 1 s ago", "a_end01"),
            ("1 to 2 s ago", "a_end12"), ("2 to 4 s ago", "a_end24"), ("4 to 8 s ago", "a_end48"))]
    ask += [("twice the clicks in the last coda heard", timing, double("a_logn"), slice(None)), ("twice its duration", timing, double("a_logdur"), slice(None))]
    some = np.array([v is not None for v in last])
    ask += [(k, timing, (last == k).astype(float), some) for k in sorted(set(last[some]))]
    # the kinds of a recording turned by a random step, to see how much a date can tell about a kind on average
    rng, turned = np.random.default_rng(1), []
    lists = [np.array([v["row"] for v in r["a"]], int) for r in recs.values() if r["a"]]
    for _ in range(300):
        to = np.zeros(len(raw) + 2, int)
        for v in lists:
            to[v] = np.roll(v, rng.integers(len(v)))
        turned.append(named[to[which] - 2])
    for name, base, x, where in ask:
        x, use, got = np.asarray(x, float), np.zeros(len(y), bool), []
        use[where] = True
        for d in np.unique(date):
            te = date == d
            if x[te & use].std() == 0 or where is some and len(set(which[te & use & (x == 1)])) < 5:
                continue
            eta = hazard(H[~te], F[base].to_numpy()[~te], y[~te])(H[te], F[base].to_numpy()[te])
            te_use = use[te]
            X = np.column_stack([np.ones(te_use.sum()), x[te][te_use]])

            def loss(c):
                e = X @ c + eta[te_use]
                return np.logaddexp(0, e).sum() - y[te][te_use] @ e, X.T @ (1 / (1 + np.exp(-e)) - y[te][te_use])
            if where is some:
                level = minimize(lambda c: (loss([c[0], 0])[0], loss([c[0], 0])[1][:1]), [0.], jac=True, method="BFGS", options={"gtol": 1e-7}).x[0]
                v = 1 / (2 + 2 * np.cosh(eta[te_use] + level))
                s = np.array([v[(q[te][te_use] == name)].sum() for q in turned])
                if (s - s ** 2 / v.sum()).mean() <= 2:
                    continue
            c = minimize(loss, np.zeros(2), jac=True, method="BFGS", options={"gtol": 1e-7}).x
            p = 1 / (1 + np.exp(-(X @ c + eta[te_use])))
            v = p * (1 - p)
            free = x[te][te_use] - np.average(x[te][te_use], weights=v)
            units = pd.DataFrame({"r": rec[te][te_use], "u": free * (y[te][te_use] - p), "i": free ** 2 * v}).groupby("r").sum()
            got.append((c[1], units.i.sum(), (units.u ** 2).sum()))
        b, info, score = np.array(got).T if got else np.zeros((3, 1))
        ok = info > 1
        if ok.sum() > (2 if where is some else 1):
            mean, lo, hi, share = pooled(b[ok], np.sqrt(max(1, score.sum() / info.sum()) / info[ok]))
            print(f"  {name:40} x{np.exp(mean):.2f} ({np.exp(lo):.2f} to {np.exp(hi):.2f}), largest weight {share:.0%}, {ok.sum()} dates")


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] == "--help":
        print(__doc__)
        sys.exit("--help" not in sys.argv)
    calls(f"{sys.argv[1]}/S19A/dswp-2014-2016-retagged-maor-2025.csv")
    for tag in ("sw133b", ""):
        moves(sys.argv[1], tag)
