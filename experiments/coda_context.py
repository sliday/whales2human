"""Where does the information about the next coda come from? See coda-context-plan.md.
Usage: python3 experiments/coda_context.py PATH/dswp-2014-2016-retagged-maor-2025.csv   (needs numpy)
"""
import csv, hashlib, sys
from collections import Counter, defaultdict
import numpy as np

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
GAP, BACK, KAPPA, ALPHA, BINS = 30.0, 8, 5.0, .5, 5
ANY, OWN, BAG, ORDER = ("any_rep", "any_next"), ("own_rep", "own_next"), ("own_bag",), ("own_two",)
MODELS = {"base": (), "anyone": ANY, "own1": OWN, "bag": BAG, "own8": OWN + BAG, "own8+order": OWN + BAG + ORDER,
          "own8+partner": OWN + BAG + ("par_rep", "par_next", "par_bag"), "own8+future": OWN + BAG + ("fut_rep", "fut_next", "fut_bag")}


def load(path):
    raw = open(path, "rb").read(); assert hashlib.sha256(raw).hexdigest() == SHA, "different table version"
    rows, bad = [], Counter()
    for i, r in enumerate(csv.DictReader(raw.decode("utf-8-sig").splitlines())):
        try: t, d, n = float(r["TsTo"]), float(r["Duration"]), int(float(r["nClicks"]))
        except ValueError: bad["unreadable"] += 1; continue
        if n > 10: bad["over 10 clicks"] += 1; continue
        if not d > 0 or not r["guy_coda_type"] or not r["Whale"]: bad["no duration, type or role"] += 1; continue
        rows.append(dict(row=i + 2, tag=r["Tag"], day=r["Tag"][2:5], rec=r["REC"], t=t, end=t + d, d=d, kind=r["guy_coda_type"], who=r["Whale"], focal=r["Focal"] in ("1", "1.0")))
    size = Counter(r["tag"] for r in rows); best = {}
    for tag in sorted(size): best[tag[2:5]] = max(best.get(tag[2:5], tag), tag, key=lambda x: size[x])
    return [r for r in rows if best[r["day"]] == r["tag"]], bad, best


def targets(rows):
    """Every coda with a completed own coda in the same exchange. Indices only, so tokens can be refitted per fold."""
    groups, out = defaultdict(list), []
    for k, r in enumerate(rows): groups[r["tag"], r["rec"]].append(k)
    for g in groups.values():
        g.sort(key=lambda k: (rows[k]["t"], rows[k]["row"])); cut = [0] + [i for i in range(1, len(g)) if rows[g[i]]["t"] - rows[g[i - 1]]["t"] > GAP] + [len(g)]
        for a, b in zip(cut, cut[1:]):
            ex = g[a:b]
            for k in ex:
                x = rows[k]; done = [j for j in ex if rows[j]["end"] <= x["t"] and j != k]
                own = [j for j in done if rows[j]["who"] == x["who"]][-BACK:]; par = [j for j in done if rows[j]["who"] != x["who"]][-BACK:]
                fut = [j for j in ex if rows[j]["t"] >= x["end"] and rows[j]["who"] != x["who"]][:BACK]
                if own: out.append(dict(k=k, day=x["day"], any=done[-1], own=own, par=par, fut=fut, B=bool(par and fut), focal=x["focal"]))
    return out


def tokens(rows, held, kind_only):
    if kind_only: return [r["kind"] for r in rows], 23
    edges = np.quantile([r["d"] for r in rows if r["day"] != held], np.linspace(0, 1, BINS + 1)[1:-1])
    return [f'{r["kind"]}/{int(np.searchsorted(edges, r["d"], side="right"))}' for r in rows], 23 * BINS


class Counts:
    def __init__(self): self.pair, self.ctx = defaultdict(Counter), defaultdict(Counter)
    def add(self, day, c, y): self.pair[day][c, y] += 1; self.ctx[day][c] += 1; self.pair["all"][c, y] += 1; self.ctx["all"][c] += 1
    def p(self, c, y, skip, back):
        n = self.pair["all"][c, y] - sum(self.pair[s][c, y] for s in skip); m = self.ctx["all"][c] - sum(self.ctx[s][c] for s in skip)
        return (n + KAPPA * back) / (m + KAPPA)


def experts(rows, T, held, tok, V, swap):
    """Probability each expert gives the true token. Training dates are scored without their own date."""
    uni, table = Counts(), {n: Counts() for n in ("any", "own", "two", "par", "fut")}
    for k, r in enumerate(rows): uni.add(r["day"], 0, tok[k])
    y = [swap.get(i, None) for i in range(len(T))]; y = [tok[t["par"][-1]] if s else tok[t["k"]] for t, s in zip(T, y)]
    for t, v in zip(T, y):
        table["any"].add(t["day"], tok[t["any"]], v); table["own"].add(t["day"], tok[t["own"][-1]], v)
        if len(t["own"]) > 1: table["two"].add(t["day"], (tok[t["own"][-2]], tok[t["own"][-1]]), v)
        if t["B"]: table["par"].add(t["day"], tok[t["par"][-1]], v); table["fut"].add(t["day"], tok[t["fut"][0]], v)
    P = defaultdict(list)
    for t, v in zip(T, y):
        skip = {held, t["day"]}; n = uni.pair["all"][0, v] - sum(uni.pair[s][0, v] for s in skip); m = uni.ctx["all"][0] - sum(uni.ctx[s][0] for s in skip)
        g = (n + ALPHA) / (m + ALPHA * V); P["G"].append(g)
        for name, last, bag in (("any", t["any"], None), ("own", t["own"][-1], t["own"]), ("par", t["par"][-1] if t["B"] else None, t["par"]), ("fut", t["fut"][0] if t["B"] else None, t["fut"])):
            if last is None: P[name + "_rep"].append(0.); P[name + "_next"].append(g); P[name + "_bag"].append(0.); continue
            P[name + "_rep"].append(float(tok[last] == v)); P[name + "_next"].append(table[name].p(tok[last], v, skip, g))
            if bag: P[name + "_bag"].append(sum(tok[j] == v for j in bag) / len(bag))
        P["own_two"].append(table["two"].p((tok[t["own"][-2]], tok[t["own"][-1]]), v, skip, P["own_next"][-1]) if len(t["own"]) > 1 else P["own_next"][-1])
    return {k: np.array(v) for k, v in P.items()}


def fit(X):
    w = np.full(X.shape[1], 1 / X.shape[1]); old = -np.inf
    for _ in range(20000):
        mix = X @ w; now = np.log(mix).mean()
        if now - old < 1e-10: break
        old = now; w = w * (X / mix[:, None]).mean(0)
    return w


def run(rows, T, names, use, kind_only=False, swap={}):
    """Bits per target, by model. `use` marks the targets that are both fitted and scored."""
    day = np.array([t["day"] for t in T]); use = np.array(use); loss = {m: np.full(len(T), np.nan) for m in names}; weights = {m: [] for m in names}
    for held in sorted(set(day[use])):
        P = experts(rows, T, held, *tokens(rows, held, kind_only), swap)
        for m in names:
            X = np.stack([P["G"]] + [P[e] for e in MODELS[m]], 1); w = fit(X[use & (day != held)]); pick = use & (day == held); loss[m][pick] = -np.log2(X[pick] @ w); weights[m].append(w)
    return loss, day, {m: np.mean(w, 0).round(3).tolist() for m, w in weights.items()}


def compare(loss, day, a, b, pick=None, rng=None):
    """How many bits b saves over a. Dates weigh the same."""
    ok = ~np.isnan(loss[a]) if pick is None else pick & ~np.isnan(loss[a]); G = {str(d): float((loss[a] - loss[b])[ok & (day == d)].mean()) for d in sorted(set(day)) if (ok & (day == d)).sum() >= 10}
    v = np.array(list(G.values())); boot = np.random.default_rng(1).choice(v, (10000, len(v))).mean(1)
    return v.mean(), *np.percentile(boot, [2.5, 97.5]), int((v > 0).sum()), len(v), G


def say(name, c): print(f"  {name:<34} {c[0]:+.4f} bits  [{c[1]:+.4f}, {c[2]:+.4f}]  {c[3]}/{c[4]} dates")


def main(path):
    rows, bad, best = load(path); T = targets(rows); NEAR = defaultdict(list)
    for k, r in enumerate(rows): NEAR[r["tag"], r["rec"]].append(k)
    A = [True] * len(T); B = [t["B"] for t in T]
    print("excluded", dict(bad), "| tags", list(best.values())); print("codas", len(rows), "| sample A", len(T), "| sample B", sum(B), "| B by date", dict(Counter(t["day"] for t in T if t["B"])))
    own = ("base", "anyone", "own1", "bag", "own8", "own8+order"); par = ("own8", "own8+partner", "own8+future")
    def level(loss, day, ns):
        for m in ns: print(f"  {m:<14} {np.mean([loss[m][(day == d) & ~np.isnan(loss[m])].mean() for d in sorted(set(day)) if ((day == d) & ~np.isnan(loss[m])).sum() >= 10]):.4f} bits per coda")
    a, day, wa = run(rows, T, own, A); print("\nSample A"); level(a, day, own)
    for n, x, y in (("own last vs anyone's last", "anyone", "own1"), ("own last eight vs own last", "own1", "own8"), ("last coda's place vs bag", "bag", "own8"), ("second order", "own8", "own8+order")): say(n, compare(a, day, x, y))
    b, day, wb = run(rows, T, par, B); print("\nSample B"); level(b, day, par)
    main_ = compare(b, day, "own8", "own8+partner"); say("partner added", main_); say("unheard future partner added", compare(b, day, "own8", "own8+future")); say("partner vs unheard future", compare(b, day, "own8+future", "own8+partner"))
    print("  partner gain by date", {d: round(v, 3) for d, v in main_[5].items()}); print("  mean weights, G first", wb["own8+partner"])
    print("\nSensitivity, sample B: partner added, then partner vs unheard future")
    big = Counter(t["day"] for t in T if t["B"]).most_common(1)[0][0]; focal = [t["B"] and t["focal"] for t in T]
    for n, use, kind in (("type alone", B, True), ("wearer as caller", focal, False), (f"without {big}", [u and t["day"] != big for u, t in zip(B, T)], False)):
        l, d, _ = run(rows, T, par, use, kind); say(n, compare(l, d, "own8", "own8+partner")); say("", compare(l, d, "own8+future", "own8+partner"))
    kinds = {h: tokens(rows, h, False)[0] for h in set(day)}; change = np.array([kinds[t["day"]][t["k"]] != kinds[t["day"]][t["own"][-1]] for t in T])
    say("caller changed its token", compare(b, day, "own8", "own8+partner", change)); say("", compare(b, day, "own8+future", "own8+partner", change)); print("  caller repeated its last token", round(1 - change.mean(), 4), "of sample A;", round(1 - change[np.array(B)].mean(), 4), "of B")
    print("\nPlanted copying, sample B"); idx = [i for i, u in enumerate(B) if u]
    for share in (.05, .1, .2):
        pick = np.random.default_rng(7).choice(idx, int(share * len(idx)), replace=False); l, d, _ = run(rows, T, par, B, swap={int(i): True for i in pick}); say(f"{share:.0%}: partner added", compare(l, d, "own8", "own8+partner")); say("     partner vs unheard future", compare(l, d, "own8+future", "own8+partner"))

    print("\nAdded after review: partner without needing a later partner coda"); P = [bool(t["par"]) for t in T]
    for t in T: t["B"] = bool(t["par"]); t["fut"] = t["fut"] or [t["own"][-1]]                      # the future model is not run here
    l, d, _ = run(rows, T, ("own8", "own8+partner"), P); print("  targets", sum(P)); say("partner added", compare(l, d, "own8", "own8+partner")); T = targets(rows)
    lap = sum(any(rows[j]["who"] != rows[t["k"]]["who"] and rows[j]["t"] < rows[t["k"]]["end"] and rows[j]["end"] > rows[t["k"]]["t"] for j in near) for t, near in ((t, NEAR[rows[t["k"]]["tag"], rows[t["k"]]["rec"]]) for t in T if t["B"]))
    print("  sample B targets overlapped by another role", lap, "of", sum(B))
    print("\nAdded after review: copies that carry on into later codas (mean of 5 seeds: gain, lowest gain, seeds passing 0.05 bits + interval + 70% of dates; then partner minus future)")
    order = sorted(range(len(rows)), key=lambda k: (rows[k]["tag"], rows[k]["rec"], rows[k]["t"], rows[k]["row"])); last = {t["k"]: t["par"][-1] for t in T if t["par"]}
    for who in ("both", "one"):
        for share in (.05, .1, .2):
            res = []
            for seed in range(5):
                rng = np.random.default_rng(seed); sim = [dict(r) for r in rows]
                for k in order:
                    if k in last and rng.random() < share and (who == "both" or rows[k]["who"] == "1"): sim[k]["kind"], sim[k]["d"] = sim[last[k]]["kind"], sim[last[k]]["d"]
                l, d, _ = run(sim, T, par, B); res.append((compare(l, d, "own8", "own8+partner"), compare(l, d, "own8+future", "own8+partner")[0]))
            g = [r[0][0] for r in res]; ok = sum(r[0][0] >= .05 and r[0][1] > 0 and r[0][3] >= .7 * r[0][4] for r in res); print(f"  {who:<5}{share:.0%}: {np.mean(g):+.3f}, {min(g):+.3f}, {ok}/5; {np.mean([r[1] for r in res]):+.3f}")


if __name__ == "__main__": main(sys.argv[1])
