"""Does the wearer's earlier state account for the timing gain?
usage: python calc.py DATA_FOLDER [--table deployments-1632.csv] [--detail]
Without --table the on/off times are a stated substitute (first run, result.json);
with it they are on_whale_s and off_whale_s of the #1632 table (second run, result2.json).
Times are exact integers in units of 1e-18 s."""
import csv, json, math, os, sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal, getcontext
import numpy as np
import scipy.io as sio

getcontext().prec = 60
S = 10 ** 18
NS = S // 10 ** 9
LAGS = (Decimal("1.5"), Decimal("1.25"), Decimal("1.75"), Decimal("3"))
NO_MOTION = {"sw078c", "sw091a", "sw133a"}
MOVED = {"sw119b", "sw061b", "sw078a", "sw078c", "sw090b", "sw091b", "sw100b"}


def T(x):
    v = Decimal(x) * S
    assert v == int(v)
    return int(v)


def dayfirst(s):
    d, m, y = s.replace("/", "-").split("-")
    return date(int(y), int(m), int(d))


# ---------- codas ----------
def load(root):
    s01 = {r["codaNUM2018"]: dayfirst(r["Date"]) for r in
           csv.DictReader(open(os.path.join(root, "S01", "DominicaCodas.csv"), encoding="utf-8-sig", newline=""))}
    tags = defaultdict(list)
    path = os.path.join(root, "S19A", "dswp-2014-2016-retagged-maor-2025.csv")
    for line, r in enumerate(csv.DictReader(open(path, encoding="utf-8-sig", newline="")), 2):
        n = int(float(r["nClicks"]))
        gaps = [T(r[f"ICI{k}"]) for k in range(1, min(n - 1, 40) + 1)]
        start = reach = T(r["TsTo"])
        known = 0
        for g in gaps:
            if g <= 0:
                break
            reach += g
            known += 1
        role = {"1": 1, "0": 0}.get(r["Focal"].split(".")[0] if r["Focal"] else "", None)
        tags[r["Tag"]].append(dict(line=line, tag=r["Tag"], rec=r["REC"], n=n, gaps=gaps, start=start,
                                   reach=reach, complete=known == n - 1 and n <= 40, role=role,
                                   whale=r["Whale"], flag=False, date=s01.get(r["codaNUM2018"])))
    day = {}
    for t, rows in tags.items():
        rows.sort(key=lambda r: (r["start"], r["line"]))
        day[t] = Counter(r["date"] for r in rows if r["date"]).most_common(1)[0][0]
        mx, c = None, -1
        for r in rows:
            if mx is None or r["start"] > mx + 30 * S:
                c, mx = c + 1, r["reach"]
            mx = max(mx, r["reach"])
            r["cluster"] = c
        end = defaultdict(int)
        for r in rows:
            end[r["cluster"]] = max(end[r["cluster"]], r["reach"])
        for r in rows:
            r["cend"] = end[r["cluster"]]
    tol = S // 500
    bydate = defaultdict(list)
    for t in tags:
        bydate[day[t]].append(t)
    for group in bydate.values():
        for a in group:
            for b in group:
                if a == b:
                    continue
                idx = defaultdict(list)
                for r in tags[b]:
                    idx[r["n"]].append(r)
                for w in tags[a]:
                    if w["role"] == 1:
                        for r in idx[w["n"]]:
                            if all(abs(x - y) <= tol for x, y in zip(w["gaps"], r["gaps"])):
                                w["flag"] = r["flag"] = True
    return tags, day


def intervals(rows):
    out = []
    flags = [(r["start"], r["reach"]) for r in rows if r["flag"]]
    blocks = [r["reach"] for r in rows if r["role"] == 0 and not r["complete"]]
    bs = [r for r in rows if r["role"] == 1]
    for i, b in enumerate(bs):
        if not b["complete"]:
            continue
        E = b["reach"]
        nxt = bs[i + 1] if i + 1 < len(bs) else None
        if any(s <= E and q >= E - 60 * S for s, q in flags):
            continue
        if nxt and nxt["start"] <= E:
            continue
        if any(q <= E < q + 7 * S for q in blocks):
            continue
        nf = min((s for s, _ in flags if s > E), default=None)
        lim = min([E + 60 * S, b["cend"]] + [q for q in blocks if q > E])
        stop = lim if nf is None else min(lim, nf)
        if stop <= E:
            continue
        ev = bool(nxt and nxt["cluster"] == b["cluster"] and nxt["start"] <= lim and (nf is None or nxt["start"] < nf))
        if ev:
            stop = nxt["start"]
        out.append(dict(b=b, E=E, stop=stop, dur=stop - E, event=ev, nxt=nxt))
    return out


class History:
    def __init__(self, rows):
        bs = [r for r in rows if r["role"] == 1]
        self.B = [r["start"] for r in bs]
        self.Bc = [r["cluster"] for r in bs]
        self.A = [r["start"] for r in rows if r["role"] == 0]
        last, beats = {}, []
        for r in rows:
            if r["role"] == 0:
                if r["whale"] in last:
                    a2, d = r["start"] / S, r["start"] / S - last[r["whale"]] / S
                    if 1.5 <= d <= 8:
                        beats += [(a2 + k * d, a2) for k in (1, 2) if k * d <= 12]
                last[r["whale"]] = r["start"]
        beats.sort()
        self.beats, self.born = [b for b, _ in beats], [a for _, a in beats]

    def count(self, L, lo, hi):
        return bisect_left(L, hi) - bisect_left(L, lo)

    def cols(self, t, E):
        tf = t / S
        i = bisect_left(self.B, t) - 1
        due = None
        if i >= 1 and self.Bc[i] == self.Bc[i - 1]:
            d = self.B[i] / S - self.B[i - 1] / S
            if 1.5 <= d <= 8:
                due = self.B[i] / S + d
        lo, hi = bisect_left(self.beats, tf - .5 - 1e-6), bisect_right(self.beats, tf + .5 + 1e-6)
        beat = any(abs(self.beats[k] - tf) <= .5 and self.born[k] < tf for k in range(lo, hi))
        l1 = math.log1p
        return ([float(due is not None and abs(due - tf) <= .5), float(due is None),
                 l1(self.count(self.B, t - 60 * S, t)), l1(self.count(self.A, t - 60 * S, t - S)), float(beat)],
                [l1(self.count(self.B, t - 12 * S, t)), (E - self.B[i]) / S,
                 4. if due is None else min(abs(due - tf), 4.)],
                l1(self.count(self.A, t - S, t)), l1(self.count(self.A, t - 9 * S, t - 8 * S)))


# ---------- sensors ----------
class Sensor:
    def __init__(self, root, tag):
        f = [x for x in os.listdir(os.path.join(root, "S06")) if x.split("prh")[0].split("_")[1] == tag[2:]][0]
        m = sio.loadmat(os.path.join(root, "S06", f))
        self.fs = float(m["fs"].ravel()[0])
        self.p, self.pitch, self.A = m["p"].ravel(), m["pitch"].ravel(), m["A"].astype(float)
        deep = np.where(self.p > 2)[0] / self.fs
        self.on, self.off = float(deep[deep >= 5][0]), float(deep[-1])
        self.dur = len(self.p) / self.fs

    def cols(self, times, lag):
        """times: exact ints. Nine M columns; nan where a sample is missing."""
        f2, L = int(round(2 * self.fs)), T(lag)
        k = np.arange(101)
        if f2 == 20:
            idx = np.array([((t - L) * f2 - 1) // (2 * S) for t in times])[:, None] - k
        else:
            idx = np.array([[((t - L - j * (S // 10)) * f2 - 1) // (2 * S) for j in range(101)] for t in times])
        bad = (idx < 0).any(1) | (idx >= len(self.p)).any(1)
        idx = np.clip(idx, 0, len(self.p) - 1)
        p, q, A = self.p[idx], self.pitch[idx], self.A[idx[:, :21]]
        step = np.linalg.norm(A[:, :-1] - A[:, 1:], axis=2)
        with np.errstate(invalid="ignore"):
            M = np.column_stack([np.log1p(np.maximum(p[:, 0], 0)), p[:, 0] < 1, p[:, 0] > 10,
                                 (p[:, 0] - p[:, 20]) / 2, (p[:, 0] - p[:, 100]) / 10, q[:, 0], q[:, 0] - q[:, 20],
                                 np.log(1e-10 + step[:, :10].mean(1)), np.log(1e-10 + step[:, 10:20].mean(1))])
        M[bad | ~np.isfinite(p[:, [0, 20, 100]]).all(1)] = np.nan
        return M


# ---------- choice model ----------
class Sets:
    """Events as consecutive blocks of member rows; `own` marks the member that ended."""
    def __init__(self, ev, own, evdate):
        self.ev, self.own = ev, own
        first = np.r_[True, ev[1:] != ev[:-1]]
        self.ptr = np.where(first)[0]
        self.id = np.cumsum(first) - 1
        self.date = evdate[ev[self.ptr]]
        assert (np.add.reduceat(own.astype(int), self.ptr) == 1).all()

    def logp(self, eta):
        m = np.maximum.reduceat(eta, self.ptr)
        e = np.exp(eta - m[self.id])
        s = np.add.reduceat(e, self.ptr)
        return (eta - m[self.id])[self.own] - np.log(s), e / s[self.id]

    def fit(self, X, keep_event, start):
        rows = keep_event[self.id]
        sub = Sets.__new__(Sets)
        X, own = X[rows], self.own[rows]
        ev = self.id[rows]
        first = np.r_[True, ev[1:] != ev[:-1]]
        sub.ptr, sub.id, sub.own = np.where(first)[0], np.cumsum(first) - 1, own
        b, Xown = start.copy(), X[own].sum(0)
        obj = lambda b: sub.logp(X @ b)[0].sum() - .5 * b @ b
        cur = obj(b)
        for _ in range(100):
            _, w = sub.logp(X @ b)
            wX = X * w[:, None]
            mean = np.add.reduceat(wX, sub.ptr)
            g = Xown - mean.sum(0) - b
            H = X.T @ wX - mean.T @ mean + np.eye(len(b))
            d = np.linalg.solve(H, g)
            if g @ d < 1e-13:
                break
            s = 1.
            while obj(b + s * d) < cur - 1e-12 and s > 1e-6:
                s /= 2
            b = b + s * d
            cur = obj(b)
        return b

    def lodo(self, X):
        """held-date log probability per event and held-date linear score per row"""
        out, eta = np.empty(len(self.ptr)), np.empty(len(X))
        full = self.fit(X, np.ones(len(self.ptr), bool), np.zeros(X.shape[1]))
        for d in np.unique(self.date):
            b = self.fit(X, self.date != d, full)
            r = (self.date == d)[self.id]
            eta[r] = X[r] @ b
        return self.logp(eta)[0], eta


def subset(sets_ev, own, member_ok):
    """drop missing members, then events without own member or without a rival"""
    ok = member_ok.copy()
    n = sets_ev.max() + 1
    has_own = np.bincount(sets_ev[ok & own], minlength=n) > 0
    size = np.bincount(sets_ev[ok], minlength=n)
    return ok & (has_own & (size >= 2))[sets_ev]


def main():
    root, detail = sys.argv[1], "--detail" in sys.argv
    tags, day = load(root)
    iv, by_tag = [], {}
    for t in sorted(tags):
        got = intervals(tags[t])
        by_tag[t] = list(range(len(iv), len(iv) + len(got)))
        iv += got
    hist = {t: History(tags[t]) for t in tags}
    ordn = {d: n for n, d in enumerate(sorted(set(day.values())))}
    names = sorted(set(day.values()))

    ev, mem, own, times, H, O, C, D, evdate, evtag, evint = [], [], [], [], [], [], [], [], [], [], []
    for t in sorted(tags):
        for i in by_tag[t]:
            if not iv[i]["event"]:
                continue
            e = len(evdate)
            evdate.append(ordn[day[t]]); evtag.append(t); evint.append(i)
            wait = iv[i]["dur"]
            for j in by_tag[t]:
                if iv[j]["dur"] >= wait - NS:
                    tt = iv[j]["E"] + wait
                    h, o, c, dd = hist[t].cols(tt, iv[j]["E"])
                    ev.append(e); mem.append(j); own.append(i == j); times.append(tt)
                    H.append(h); O.append(o); C.append(c); D.append(dd)
    ev, mem, own, evdate = np.array(ev), np.array(mem), np.array(own), np.array(evdate)
    H, O, C, D = np.array(H), np.array(O), np.array(C)[:, None], np.array(D)[:, None]
    rowtag = np.array(evtag)[ev]

    counts = dict(rows=sum(map(len, tags.values())), flagged_rows=sum(r["flag"] for v in tags.values() for r in v),
                  parent_intervals=len(iv), parent_events=len(evdate), parent_dates=len(set(evdate.tolist())),
                  parent_member_rows=len(ev), parent_singleton_events=int((np.bincount(ev) == 1).sum()))
    P = Sets(ev, own, evdate)
    g = P.lodo(np.hstack([H, C]))[0] - P.lodo(H)[0]
    scores = dict(parent_gain_H_C_over_H=g.mean(),
                  parent_gain_equal_date_mean=np.mean([g[P.date == d].mean() for d in np.unique(P.date)]))
    print("parent intervals per tag", {t: len(v) for t, v in by_tag.items() if v})
    print("parent events per date", {str(names[d]): int((P.date == d).sum()) for d in np.unique(P.date)})

    # sensors
    table = None
    if "--table" in sys.argv:
        with open(sys.argv[sys.argv.index("--table") + 1], encoding="utf-8-sig", newline="") as fh:
            table = {"sw" + r["tag"].split("_")[1]: (float(r["on_whale_s"]), float(r["off_whale_s"]))
                     for r in csv.DictReader(fh) if r["on_whale_s"] and r["off_whale_s"]}
    M = {L: np.full((len(ev), 9), np.nan) for L in LAGS}
    inside, inside_file = np.zeros(len(ev), bool), np.zeros(len(ev), bool)
    tf = np.array([t / S for t in times])
    for t in sorted(set(evtag) - NO_MOTION):
        sn = Sensor(root, t)
        if table is not None:
            sn.on, sn.off = table.get(t, (math.inf, -math.inf))
        r = np.where(rowtag == t)[0]
        inside[r] = (tf[r] - 60 >= sn.on + 30) & (tf[r] <= sn.off - 30)
        inside_file[r] = (tf[r] - 60 >= 30) & (tf[r] <= sn.dur - 30)
        for L in LAGS:
            for part in np.array_split(r, max(1, len(r) // 20000)):
                M[L][part] = sn.cols([times[k] for k in part], L)
        print(f"{'substitute' if table is None else 'table'} bounds {t} on {sn.on:.1f} off {sn.off:.1f} file {sn.dur:.1f}")
    finite = np.all([np.isfinite(M[L]).all(1) for L in LAGS], axis=0)

    def analyse(ok, lags=(LAGS[0],), extra=True):
        k = subset(ev, own, ok)
        Q = Sets(ev[k], own[k], evdate)
        res = dict(events=len(Q.ptr), members=int(k.sum()), dates=len(np.unique(Q.date)))
        lp = {}
        f = lambda name, X: lp.setdefault(name, Q.lodo(X))
        f("H", H[k]); f("HC", np.hstack([H, C])[k])
        f("HO", np.hstack([H, O])[k]); f("HOC", np.hstack([H, O, C])[k])
        for n, L in enumerate(lags):
            s = "" if n == 0 else f"_lag{L}"
            f("HOM" + s, np.hstack([H, O, M[L]])[k]); f("HOMC" + s, np.hstack([H, O, M[L], C])[k])
            if extra:
                f("HOMD" + s, np.hstack([H, O, M[L], D])[k])
        G = {"G_H": lp["HC"][0] - lp["H"][0], "G_HO": lp["HOC"][0] - lp["HO"][0]}
        for n, L in enumerate(lags):
            s = "" if n == 0 else f"_lag{L}"
            G["G_HOM" + s] = lp["HOMC" + s][0] - lp["HOM" + s][0]
            G["state_gain" + s] = lp["HOM" + s][0] - lp["H"][0]
            if extra:
                G["displaced" + s] = lp["HOMD" + s][0] - lp["HOM" + s][0]
        G["O_gain"] = lp["HO"][0] - lp["H"][0]
        return k, Q, res, lp, G

    ok = inside & finite
    k, Q, res, lp, G = analyse(ok, LAGS)
    var = np.maximum.reduceat(C[k, 0], Q.ptr) > np.minimum.reduceat(C[k, 0], Q.ptr)
    counts.update(primary_events=res["events"], primary_member_rows=res["members"], primary_dates=res["dates"],
                  primary_events_C_varying=int(var.sum()), primary_dates_C_varying=len(np.unique(Q.date[var])))
    ds = np.unique(Q.date)
    for name, v in G.items():
        scores[name] = v.mean()
        if name in ("G_H", "G_HO", "G_HOM", "state_gain", "displaced"):
            per = {str(names[d]): float(v[Q.date == d].mean()) for d in ds}
            scores[name + "_equal_date_mean"] = np.mean(list(per.values()))
            dele = [v[Q.date != d].mean() for d in ds]
            scores[name + "_min_delete_one_scored_date"], scores[name + "_max_delete_one_scored_date"] = min(dele), max(dele)
            counts[name + "_positive_dates"] = sum(x > 0 for x in per.values())
            print(name, "per date", {a: round(b, 5) for a, b in per.items()})
    evs = {str(names[d]): int((Q.date == d).sum()) for d in ds}
    print("primary events per date", evs)
    largest = min(ds, key=lambda d: (-(Q.date == d).sum(), d))
    _, _, r2, _, G2 = analyse(ok & (evdate[ev] != largest))
    counts.update(events_without_largest_date=r2["events"])
    for n in ("G_H", "G_HO", "G_HOM", "state_gain", "displaced"):
        scores[n + "_without_largest_date"] = G2[n].mean()
    print("largest date", names[largest])

    # repeats and the control for the missing table
    rec = np.array([x["b"]["rec"] for x in iv])
    same_rec = rec[mem] == rec[np.array(evint)[ev]]
    for lab, mask in (("no_moved_tags", ok & ~np.isin(rowtag, sorted(MOVED))), ("same_REC", ok & same_rec),
                      ("whole_file_bounds_control", inside_file & finite)):
        _, _, r3, _, G3 = analyse(mask, extra=False)
        counts[f"events_{lab}"], counts[f"dates_{lab}"] = r3["events"], r3["dates"]
        for n in ("G_H", "G_HOM", "state_gain"):
            scores[f"{n}_{lab}"] = G3[n].mean()

    # direct disagreement check
    eC = Q.lodo(C[k])[1]
    score = {}
    for r, (e, j) in enumerate(zip(ev[k], mem[k])):
        score[(e, j)] = (lp["HOM"][1][r], lp["HOMC"][1][r], eC[r])
    of_int = {i: e for e, i in enumerate(evint)}
    groups = defaultdict(list)
    for t in sorted(tags):
        for i in by_tag[t]:
            groups[(t, iv[i]["b"]["rec"])].append(i)
    n = Counter(); dis_dates, disC_dates = set(), set()
    for (t, _), g_ in groups.items():
        for a, b in zip(g_[::2], g_[1::2]):
            n["pairs"] += 1
            s, l = (a, b) if iv[a]["dur"] < iv[b]["dur"] else (b, a)
            if not iv[s]["event"] or iv[s]["dur"] <= 0 or iv[l]["dur"] - iv[s]["dur"] <= NS:
                continue
            n["pairs_decided"] += 1
            e = of_int[s]
            if (e, s) not in score or (e, l) not in score:
                continue
            n["pairs_scored"] += 1
            x, y = score[(e, s)], score[(e, l)]
            dS, dF, dC = (x[q] - y[q] for q in range(3))
            n["pairs_state_right"] += dS > 0; n["pairs_full_right"] += dF > 0
            if s == a:  # the first of the pair was shorter: its spacing sets the due time of the second
                n["pairs_first_shorter"] += 1; n["pairs_first_shorter_state_right"] += dS > 0
            if dS * dF < 0:
                n["disagreements"] += 1; n["disagreements_state_right"] += dS > 0; dis_dates.add(day[t])
                if detail:
                    print("disagree", t, "origin lines", iv[s]["b"]["line"], iv[l]["b"]["line"], "return line",
                          iv[s]["nxt"]["line"], "right:", "state" if dS > 0 else "with C")
            if dS * dC < 0:
                n["C_alone_disagreements"] += 1; n["C_alone_disagreements_state_right"] += dS > 0; disC_dates.add(day[t])
    for q in ("pairs", "pairs_decided", "pairs_scored", "pairs_state_right", "pairs_full_right", "disagreements",
              "pairs_first_shorter", "pairs_first_shorter_state_right", "disagreements_state_right", "C_alone_disagreements", "C_alone_disagreements_state_right"):
        counts[q] = int(n[q])
    counts["disagreement_dates"] = len(dis_dates)

    enough = counts["primary_events_C_varying"] >= 100 and counts["primary_dates_C_varying"] >= 5
    c = dict(G_H_positive=scores["G_H"] > 0, state_gain_positive=scores["state_gain"] > 0,
             halved=scores["G_HOM"] <= scores["G_H"] / 2,
             halved_without_largest=scores["G_HOM_without_largest_date"] <= scores["G_H_without_largest_date"] / 2)
    direct_ok = n["disagreements"] >= 20 and len(dis_dates) >= 5
    c["state_wins_disagreements"] = 2 * n["disagreements_state_right"] > n["disagreements"]
    if not enough:
        verdict = "inconclusive"
    elif not all(v for q, v in c.items() if q != "state_wins_disagreements"):
        verdict = "retire this quantitative prediction"
    elif not direct_ok:
        verdict = "inconclusive (direct disagreement check)"
    else:
        verdict = "state explanation holds" if c["state_wins_disagreements"] else "retire this quantitative prediction"
    resid = dict(adjusted_positive=scores["G_HOM"] > 0, above_displaced=scores["G_HOM"] > scores["displaced"],
                 most_dates=2 * counts["G_HOM_positive_dates"] > len(ds),
                 without_largest=scores["G_HOM_without_largest_date"] > 0,
                 every_lag=all(scores["G_HOM" + ("" if q == 0 else f"_lag{L}")] > 0 for q, L in enumerate(LAGS)))
    out = dict(counts=counts, scores={a: float(b) for a, b in scores.items()}, verdict=verdict,
               conditions={a: bool(b) for a, b in c.items()}, direct_check_supported=bool(direct_ok),
               residual_timing={a: bool(b) for a, b in resid.items()})
    print(json.dumps(out, indent=1))


main()
