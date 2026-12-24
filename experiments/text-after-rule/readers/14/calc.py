"""T02 pace retention across a pause. Usage: python calc.py DATA_FOLDER  (tables/ is read next to this file)."""
import csv, sys, os, math, json, datetime as dt, itertools
from collections import defaultdict, Counter
import numpy as np

DATA = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
rd = lambda p: list(csv.DictReader(open(p, encoding="utf-8-sig")))
retag = rd(os.path.join(DATA, "S19A", "retag.csv"))
ctx = {int(r["row"]): r for r in rd(os.path.join(HERE, "tables", "experiments__galapagos-ocean__extensions__dominica__retag_context.csv"))}
s01 = [(float(r["TsTo"]), r["REC"]) for r in rd(os.path.join(DATA, "S01", "sperm-whale-dialogues.csv")) if r["REC"].startswith("sw061b")]
tagdate = {}
for e in rd(os.path.join(HERE, "tables", "tools__encounters.csv")):
    for v in e["views"].split():
        if v.startswith("S19A:") and e["state"] in ("development", "spent"):
            tagdate["sw" + v[5:]] = dt.date.fromisoformat(e["date"])

STRATA = ["<5", "5-15", "15-60", "60-300", ">=300"]
def stratum(g): return sum(g >= b for b in (5, 15, 60, 300))
def band(d): return (d >= 20) + (d >= 40)

def record(r):
    if r["REC"] != "sw061b00": return r["REC"]
    hit = {q[6:9] for t, q in s01 if abs(t - float(r["TsTo"])) <= 1e-4 + 1e-9}
    return "sw061b" + hit.pop() if len(hit) == 1 else None

# ---------- wearer rows, eligibility
tags, rejects = defaultdict(list), Counter()
for i, r in enumerate(retag):
    if r["Whale"] != "1": continue
    line = i + 2; c = ctx[line]; assert c["tag"] == r["Tag"]
    n = int(float(r["nClicks"])); icis = [float(r[f"ICI{j}"] or 0) for j in range(1, 41)]
    g = icis[:n - 1]; why = None
    if not r["Focal"].startswith("1"): why = "focal"
    elif c["motion"] != "ok": why = "motion"
    elif c["dual_credit"] != "0": why = "dual_credit"
    elif c["depth_m"] == "": why = "depth"
    elif not (len(r["IDN"]) == 4 and r["IDN"].isdigit() and r["IDN"] not in ("0000", "9999")): why = "IDN"
    elif not (len(r["Unit"]) == 1 and r["Unit"].isalpha()): why = "unit"
    elif not r["guy_coda_type"].strip() or "NOISE" in r["guy_coda_type"].upper(): why = "type"
    elif not 3 <= n <= 41: why = "nClicks"
    elif min(g) <= 0: why = "gaps"
    rejects[why or "eligible"] += 1
    w = dict(line=line, tag=r["Tag"], date=tagdate[r["Tag"]], on=float(r["TsTo"]), ok=why is None)
    if w["ok"]:
        w.update(n=n, type=r["guy_coda_type"], key=(r["IDN"], r["guy_coda_type"], n), x=math.log(sum(g) / len(g)),
                 end=w["on"] + sum(g), depth=float(c["depth_m"]), rec=record(r))
        if n >= 5: w["con"] = math.log(np.mean(g[-2:]) / np.mean(g[:-2]))
    tags[r["Tag"]].append(w)
for t in tags: tags[t].sort(key=lambda w: (w["on"], w["line"]))

# ---------- cases
drop, all1, all2 = Counter(), [], []
for t in sorted(tags):
    W = tags[t]
    for j in range(1, len(W)):
        a, b = W[j - 1], W[j]
        if not b["ok"]: continue
        if not a["ok"]: drop["previous row rejected"] += 1; continue
        if a["key"] != b["key"]: drop["ID, type or count differs"] += 1; continue
        g = b["on"] - a["end"]
        if g <= 0: drop["pause not positive"] += 1; continue
        drop["matching pairs"] += 1
        if j >= 5:
            six = W[j - 5:j + 1]
            if all(w["ok"] and w["key"] == b["key"] for w in six) and all(v["on"] > u["end"] for u, v in zip(six, six[1:])):
                all2.append(dict(tag=t, date=b["date"], line=b["line"], y=b["x"], h=[w["x"] for w in six[4::-1]],
                                 samerec=len({w["rec"] for w in six}) == 1 and b["rec"] is not None))
        ref = [w for w in W[:j - 1] if w["ok"] and w["key"] == b["key"] and w["end"] < a["on"]]
        if len(ref) < 2: drop["fewer than two references"] += 1; continue
        c = dict(tag=t, date=b["date"], line=b["line"], y=b["x"], p=a["x"], m=float(np.median([w["x"] for w in ref])), g=g,
                 s=stratum(g), n=b["n"], type=b["type"], band=band(a["depth"]),
                 samerec=a["rec"] == b["rec"] and a["rec"] is not None, sameband=band(a["depth"]) == band(b["depth"]))
        if b["n"] >= 5: c["con"] = a["con"]; c["dev"] = abs(a["con"] - float(np.median([w["con"] for w in ref])))
        all1.append(c)

def cap(cases, key, k):
    seen, out = Counter(), []
    for c in cases:                          # already in tag, time order
        seen[key(c)] += 1
        if seen[key(c)] <= k: out.append(c)
    return out
P1 = cap(all1, lambda c: (c["tag"], c["s"]), 10)
P2 = cap(all2, lambda c: c["tag"], 20)
elig3 = [c for c in all1 if c["n"] >= 5]
P3 = cap(elig3, lambda c: c["tag"], 20)

# ---------- helpers
def by_date(cases, loss):
    d = defaultdict(list)
    for c, l in zip(cases, loss): d[c["date"]].append(l)
    return {k: float(np.mean(v)) for k, v in sorted(d.items())}
eq = lambda d: float(np.mean(list(d.values())))
def others(date, dates): return [d for d in dates if abs((d - date).days) > 1]
def choose(tab, train):                      # tab: list of (setting, {date: loss}), first listed wins ties
    best = None
    for s, d in tab:
        v = np.mean([d[t] for t in train])
        if best is None or v < best[1] - 1e-12: best = (s, v)
    return best[0]
def contest(cand, base):
    ds = sorted(cand); g = np.array([base[d] - cand[d] for d in ds]); D = len(g)
    signs = np.array(list(itertools.product((1, -1), repeat=D)))
    loo = [(g.sum() - v) / (D - 1) for v in g] if D > 1 else [float("nan")]
    return dict(reduction=1 - eq(cand) / eq(base), gain=float(g.mean()), dates=D, min_gain_after_deletion=float(min(loo)),
                sign_flip=float(np.mean((signs @ g) / D >= g.mean() - 1e-12)), dates_better=int((g > 0).sum()))
def passes(c): return c["reduction"] >= .05 and c["min_gain_after_deletion"] > 0 and c["sign_flip"] <= .025
def restricted(cases, losses, keep):
    idx = [i for i, c in enumerate(cases) if keep(c)]
    out = {"cases": len(idx), "dates": len({cases[i]["date"] for i in idx})}
    if idx:
        for k, l in losses.items(): out[k] = eq(by_date([cases[i] for i in idx], [l[i] for i in idx]))
    return out

# ---------- prediction 1
WS = [0, .25, .5, .75, 1]; TS = [2, 5, 10, 20, 30, 60, 120, 300, 600, 1800, 3600]
FAM = {"mixture": [(w, lambda g, w=w: w) for w in WS], "hard": [(t, lambda g, t=t: float(g < t)) for t in TS],
       "smooth": [(t, lambda g, t=t: 2 ** (-g / t)) for t in TS]}
err = lambda c, w: abs(c["y"] - (c["m"] + w * (c["p"] - c["m"])))
dates1 = sorted({c["date"] for c in P1})
loss1 = {"p": [err(c, 1) for c in P1], "m": [err(c, 0) for c in P1]}; chosen1 = defaultdict(dict)
for f, members in FAM.items():
    tab = [(s, by_date(P1, [err(c, w(c["g"])) for c in P1])) for s, w in members]
    for d in dates1: chosen1[d][f] = choose(tab, others(d, dates1))
    loss1[f] = [err(c, dict(members)[chosen1[c["date"]][f]](c["g"])) for c in P1]
D1 = {k: by_date(P1, v) for k, v in loss1.items()}
both = [d for d in dates1 if len({c["g"] < chosen1[d]["hard"] for c in P1 if c["date"] == d}) == 2]
R1 = {k: contest(D1["hard"], D1[k]) for k in ("smooth", "mixture", "p", "m")}
strata1 = {STRATA[s]: restricted(P1, loss1, lambda c, s=s: c["s"] == s) for s in range(5)}
sens1 = {"same_record": restricted(P1, loss1, lambda c: c["samerec"]), "same_band": restricted(P1, loss1, lambda c: c["sameband"]),
         "both": restricted(P1, loss1, lambda c: c["samerec"] and c["sameband"])}
if len(dates1) < 4 or len(both) < 4: v1 = "inconclusive"
else: v1 = "lead" if all(passes(R1[k]) for k in ("smooth", "mixture", "p")) else "no lead"

# ---------- prediction 2
dates2 = sorted({c["date"] for c in P2}); DEC = np.array([1, .5, .25, .125, .0625]); DEC /= DEC.sum()
lossk = {k: [abs(c["y"] - np.mean(c["h"][:k])) for c in P2] for k in range(1, 6)}
tab = [(k, by_date(P2, lossk[k])) for k in range(1, 6)]
chosen2 = {d: choose(tab, others(d, dates2)) for d in dates2 if others(d, dates2)}
loss2 = {f"k{k}": lossk[k] for k in lossk}
loss2["selected"] = [lossk[chosen2[c["date"]]][i] for i, c in enumerate(P2)]
loss2["decay"] = [abs(c["y"] - float(np.dot(DEC, c["h"]))) for c in P2]
D2 = {k: by_date(P2, v) for k, v in loss2.items()}
R2 = contest(D2["selected"], D2["k1"]); R2d = contest(D2["decay"], D2["k1"])
sens2 = restricted(P2, loss2, lambda c: c["samerec"])
v2 = "inconclusive" if len(dates2) < 4 else "lead" if passes(R2) else "no lead"

# ---------- prediction 3
J = math.log(1.15); y3 = np.array([float(abs(c["y"] - c["p"]) >= J) for c in P3])
base = np.array([[c["p"], c["p"] - c["m"], abs(c["p"] - c["m"]), c["n"], c["band"], c["type"] == "1+1+3", c["type"] == "5R1"] for c in P3], float)
full = np.hstack([base, np.array([[c["con"], c["dev"]] for c in P3])])
cd = np.array([c["date"].toordinal() for c in P3]); dates3 = sorted({c["date"] for c in P3})
def ridge(X, tr, te):
    w = np.array([1 / np.sum(cd[tr] == d) for d in cd[tr]]); A = X[tr]; mu = w @ A / w.sum()
    sd = np.sqrt(w @ (A - mu) ** 2 / w.sum()); sd[sd < 1e-12] = 1
    Z = np.hstack([np.ones((len(tr), 1)), (A - mu) / sd]); P = .5 * np.eye(Z.shape[1]); P[0, 0] = 0
    b = np.linalg.solve(Z.T @ (w[:, None] * Z) + P, Z.T @ (w * y3[tr]))
    return np.clip(np.hstack([np.ones((len(te), 1)), (X[te] - mu) / sd]) @ b, 0, 1)
pred = {k: np.full(len(P3), np.nan) for k in ("baseline", "full", "constant")}
for d in dates3:
    te = np.where(cd == d.toordinal())[0]; trd = [o.toordinal() for o in others(d, dates3)]; tr = np.where(np.isin(cd, trd))[0]
    pred["baseline"][te] = ridge(base, tr, te); pred["full"][te] = ridge(full, tr, te)
    pred["constant"][te] = np.mean([y3[cd == o].mean() for o in trd])
loss3 = {k: list((v - y3) ** 2) for k, v in pred.items()}
D3 = {k: by_date(P3, v) for k, v in loss3.items()}
R3 = contest(D3["full"], D3["baseline"])
sens3 = restricted(P3, loss3, lambda c: c["samerec"])
v3 = "inconclusive" if len(dates3) < 4 else "lead" if passes(R3) else "no lead"

# ---------- output
iso = lambda d: {str(k): v for k, v in d.items()}
out = dict(
    counts=dict(wearer_rows=sum(map(len, tags.values())), row_status=dict(rejects), pair_status=dict(drop),
        p1_eligible=len(all1), p1_scored=len(P1), p1_dates=len(dates1), p1_tags=len({c["tag"] for c in P1}),
        p1_scored_by_stratum={STRATA[s]: sum(c["s"] == s for c in P1) for s in range(5)},
        p1_scored_by_date=iso(Counter(c["date"] for c in P1)), p1_dates_both_sides_of_cut=len(both),
        p2_eligible=len(all2), p2_scored=len(P2), p2_dates=len(dates2), p2_scored_by_date=iso(Counter(c["date"] for c in P2)),
        p3_eligible=len(elig3), p3_scored=len(P3), p3_dates=len(dates3), p3_jumps=int(y3.sum()), p3_scored_by_date=iso(Counter(c["date"] for c in P3))),
    scores=dict(p1_error={k: eq(v) for k, v in D1.items()}, p1_hard_against=R1, p1_chosen=iso(chosen1), p1_strata=strata1, p1_checks=sens1,
        p1_by_date={k: iso(v) for k, v in D1.items()},
        p2_error={k: eq(v) for k, v in D2.items()}, p2_selected_against_last=R2, p2_decay_against_last=R2d, p2_chosen=iso(chosen2), p2_same_record=sens2,
        p3_brier={k: eq(v) for k, v in D3.items()}, p3_full_against_baseline=R3, p3_same_record=sens3),
    verdicts=dict(p1=v1, p2=v2, p3=v3))
print(json.dumps(out, indent=1, default=float))
