"""Independent check of coda-context-plan.md. Usage: python coda_context_check.py s19a.csv

Written from the plan alone. Mixture weights come from SLSQP, not EM, and each fit is
certified: for a concave mixture likelihood, max_k mean(p_k / mix) - 1 bounds the
remaining gain in nats per coda.
"""
import csv
import sys
from collections import Counter, defaultdict

import numpy as np
from scipy.optimize import minimize

V, HALF, BACK, GAP, MEMORY, MIN_TARGETS = 115, .5, 5., 30., 8, 10
OWN8 = ["G", "own_rep", "own_next", "own_bag"]
MODELS = {
    "A": {"base": ["G"], "anyone": ["G", "any_rep", "any_next"], "own1": OWN8[:3],
          "bag": ["G", "own_bag"], "own8": OWN8, "own8+order": OWN8 + ["own_second"]},
    "B": {"own8": OWN8, "own8+partner": OWN8 + ["par_rep", "par_next", "par_bag"],
          "own8+future": OWN8 + ["fut_rep", "fut_next", "fut_bag"]}}
PAIRS = [("A", "own1", "anyone"), ("A", "own8", "own1"), ("A", "own8", "bag"),
         ("A", "own8+order", "own8"), ("B", "own8+partner", "own8"),
         ("B", "own8+future", "own8"), ("B", "own8+partner", "own8+future")]


def load(path):
    """Eligible codas of the largest tag per date, in (tag, recording, start) order."""
    rows, dropped = [], Counter()
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            try:
                start, dur, clicks = float(r["TsTo"]), float(r["Duration"]), float(r["nClicks"])
                valid = np.isfinite([start, dur, clicks]).all() and dur > 0
            except ValueError:
                valid = False
            if not valid or not r["guy_coda_type"].strip() or not r["Whale"].strip():
                dropped["missing or invalid field"] += 1
            elif clicks > 10:
                dropped["more than 10 clicks"] += 1
            else:
                rows.append(dict(tag=r["Tag"], rec=r["REC"], start=start, end=start + dur,
                                 dur=dur, type=r["guy_coda_type"], role=r["Whale"]))
    sizes, tags = Counter(r["tag"] for r in rows), {}
    for tag in sorted(sizes):
        if sizes[tag] > sizes.get(tags.get(tag[2:5]), 0):
            tags[tag[2:5]] = tag
    kept = [r for r in rows if tags[r["tag"][2:5]] == r["tag"]]
    dropped["other tag of the same date"] = len(rows) - len(kept)
    return sorted(kept, key=lambda r: (r["tag"], r["rec"], r["start"])), tags, dropped


def contexts(codas):
    """For every coda, indices of the codas each expert may use (latest / nearest first)."""
    exchanges = []
    for i, c in enumerate(codas):
        p = codas[i - 1] if i else None
        if p is None or (p["tag"], p["rec"]) != (c["tag"], c["rec"]) or c["start"] - p["start"] > GAP:
            exchanges.append([])
        exchanges[-1].append(i)
    out = {}
    for ex in exchanges:
        for i in ex:
            t = codas[i]
            past = [j for j in reversed(ex) if j != i and codas[j]["end"] <= t["start"]]
            later = [j for j in ex if j != i and codas[j]["start"] >= t["end"]]
            same = lambda j: codas[j]["role"] == t["role"]
            out[i] = dict(any=past[:1], own=[j for j in past if same(j)][:MEMORY],
                          par=[j for j in past if not same(j)][:MEMORY],
                          fut=[j for j in later if not same(j)][:MEMORY])
    return out


def key(kind, ctx, tok):
    """Conditioning token(s) of a 'what follows' expert, or None."""
    if kind == "second":
        return (tok[ctx["own"][1]], tok[ctx["own"][0]]) if len(ctx["own"]) > 1 else None
    return tok[ctx[kind][0]]


def experts(targets, tok, date, ctx, sample, held):
    """Expert probabilities of each target's token; counts skip `held` and the target's date."""
    kinds = {"A": ["any", "own", "second"], "B": ["own", "par", "fut"]}[sample]
    uni, uni_n = defaultdict(Counter), Counter()
    for i, y in enumerate(tok):
        uni[date[i]][y] += 1
        uni_n[date[i]] += 1
    # The own table always comes from sample A; partner and future tables from sample B.
    pair, ctx_n = defaultdict(Counter), defaultdict(Counter)
    for kind in kinds:
        for i in targets["B" if kind in ("par", "fut") else "A"]:
            x = key(kind, ctx[i], tok)
            if x is not None:
                pair[kind, x, tok[i]][date[i]] += 1
                ctx_n[kind, x][date[i]] += 1

    out = {}
    for i in targets[sample]:
        y, c, ban = tok[i], ctx[i], {held, date[i]}
        total = lambda by_date: sum(n for d, n in by_date.items() if d not in ban)
        follow = lambda kind, x, prior: ((total(pair.get((kind, x, y), {})) + BACK * prior)
                                         / (total(ctx_n.get((kind, x), {})) + BACK))
        g = (sum(uni[d][y] for d in uni if d not in ban) + HALF) / (total(uni_n) + HALF * V)
        e = {"G": g}
        for kind in kinds:
            if kind == "second":
                x = key(kind, c, tok)
                e["own_second"] = e["own_next"] if x is None else follow(kind, x, e["own_next"])
            else:
                e[kind + "_rep"] = float(tok[c[kind][0]] == y)
                e[kind + "_next"] = follow(kind, tok[c[kind][0]], g)
                e[kind + "_bag"] = float(np.mean([tok[j] == y for j in c[kind]]))
        out[i] = e
    return out


def fit(P):
    """Non-negative weights summing to one that maximise mean log(P w); returns (w, gap)."""
    k = P.shape[1]
    if k == 1:
        return np.ones(1), 0.
    loss = lambda w: -np.mean(np.log(np.maximum(P @ w, 1e-300)))
    grad = lambda w: -P.T @ (1 / np.maximum(P @ w, 1e-300)) / len(P)
    best = None
    for lead in (1 / k, .5, .9):  # restarts guard against an early stop
        w0 = np.full(k, (1 - lead) / (k - 1))
        w0[0] = lead
        w = minimize(loss, w0, jac=grad, method="SLSQP", bounds=[(0, 1)] * k,
                     constraints={"type": "eq", "fun": lambda w: w.sum() - 1,
                                  "jac": lambda w: np.ones(k)},
                     options={"ftol": 1e-13, "maxiter": 1000}).x
        w = np.maximum(w, 0) / np.maximum(w, 0).sum()
        gap = float((-grad(w)).max() - 1)
        if best is None or gap < best[1]:
            best = w, gap
        if gap < 1e-7:
            break
    return best


def main(path):
    codas, tags, dropped = load(path)
    ctx = contexts(codas)
    date = [c["tag"][2:5] for c in codas]
    types = {t: n for n, t in enumerate(sorted({c["type"] for c in codas}))}
    dur, kind = np.array([c["dur"] for c in codas]), np.array([types[c["type"]] for c in codas])
    A = [i for i in ctx if ctx[i]["own"]]
    targets = {"A": A, "B": [i for i in A if ctx[i]["par"] and ctx[i]["fut"]]}
    print("dropped:", dict(dropped))
    print("tags:", " ".join(tags[d] for d in sorted(tags)))
    print(f"codas {len(codas)}, sample A {len(targets['A'])}, sample B {len(targets['B'])}")

    scores, worst = defaultdict(dict), 0.
    for held in sorted(tags):
        train = np.array([d != held for d in date])
        edges = np.quantile(dur[train], [.2, .4, .6, .8])
        tok = (kind * 5 + np.searchsorted(edges, dur, side="right")).tolist()
        for s, models in MODELS.items():
            test = [i for i in targets[s] if date[i] == held]
            if not test:
                continue
            e = experts(targets, tok, date, ctx, s, held)
            for name, cols in models.items():
                P = lambda idx: np.array([[e[i][c] for c in cols] for i in idx])
                w, gap = fit(P([i for i in targets[s] if date[i] != held]))
                worst = max(worst, gap)
                scores[s, name][held] = float(np.mean(-np.log2(P(test) @ w)))

    used = {}
    for s in MODELS:
        n = Counter(date[i] for i in targets[s])
        used[s] = [d for d in sorted(tags) if n[d] >= MIN_TARGETS]
        print(f"\nsample {s}: targets per date", {d: n[d] for d in sorted(tags)},
              f"\n{len(used[s])} dates averaged; bits per coda")
        for name in MODELS[s]:
            print(f"  {name:13s}{np.mean([scores[s, name][d] for d in used[s]]):.4f}")
    print("\ngain in bits (positive = first model better), dates improved")
    for s, a, b in PAIRS:
        gain = np.array([scores[s, b][d] - scores[s, a][d] for d in used[s]])
        print(f"  {s} {a} vs {b}: {gain.mean():+.4f}, {(gain > 0).sum()}/{len(gain)}")
    print(f"\nlargest optimality gap over all fits: {worst:.1e} nats per coda")


if __name__ == "__main__":
    main(sys.argv[1])
