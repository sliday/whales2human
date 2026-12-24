"""Does a run of three different codas come back on other days more often than its pairs explain? See plan.md.

Usage: python3 -I score.py S19A.csv S02.csv --count | --planted | --real      (needs numpy and pandas)
"""
import hashlib, sys
from collections import Counter, defaultdict
import numpy as np
import pandas as pd

SHA = {"17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856", "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"}
GAP, NEAR_S, NEAR_N, DRAWS = 15.0, 600.0, 20, 1000
MONTHS = {"מרץ": 3, "אפר": 4, "מאי": 5}


def day_of(text):
    d, m, y = str(text).replace("/", "-").split("-")
    m = next((v for k, v in MONTHS.items() if m.startswith(k)), None) or int(m)
    return pd.Timestamp(int(y), m, int(d))


def triples(seq, date, group):
    """seq: (position, type, clicks) in time order. Equal neighbours are one; keep A B C with three different types."""
    s = []
    for x in seq:
        if not s or s[-1][1] != x[1]: s.append(x)
    return [dict(date=date.toordinal(), group=group, pos=b[0], a=a[1], b=b[1], c=c[1], step=min(abs(a[2] - b[2]), abs(b[2] - c[2]), abs(a[2] - c[2])))
            for a, b, c in zip(s, s[1:], s[2:]) if a[1] != c[1]]


def dominica(path):
    """One tag a day, each caller apart; a pause over 15 s from the end of a call to the next ends the run."""
    d = pd.read_csv(path, low_memory=False); d["day"] = d.Date.map(day_of)
    n = d.groupby(["day", "Tag"]).size(); d = d[[n[a, b] == n[a].max() for a, b in zip(d.day, d.Tag)]]
    d = d[d.guy_coda_type.notna() & d.Whale.notna() & (d.nClicks <= 10)]
    out = []
    for (day, tag, rec, who), q in d.groupby(["day", "Tag", "REC", "Whale"]):
        q = q.sort_values("TsTo"); run, last = [], None
        for t, dur, k, m in zip(q.TsTo, q.Duration, q.guy_coda_type, q.nClicks):
            if last is not None and t - last > GAP: out += triples(run, day, "Dominica"); run = []
            run.append((t, k, int(m))); last = t + dur
        out += triples(run, day, "Dominica")
    return out, NEAR_S, 0


def pacific(path):
    """Calls in catalogue order within clan, date, group and number prefix. Callers are unknown."""
    d = pd.read_csv(path, low_memory=False, encoding="utf-8-sig")
    d = d[(d.date.astype(str).str.len() == 10) & d.clan_name.notna()].copy()
    x = d.coda_number.astype(str); d["k"] = pd.to_numeric(x.str.extract(r"(\d+)$")[0]); d["pre"] = x.str.replace(r"\d+$", "", regex=True)
    out = []
    for (clan, day, *_), q in d.sort_values("k", kind="stable").groupby(["clan_name", "date", "grpvar", "pre"], dropna=False):
        run = []
        for i, (k, m) in enumerate(zip(q.coda_type, q.nclicks)):
            if pd.isna(k): out += triples(run, pd.Timestamp(day), clan); run = []; continue
            run.append((i, str(k), int(m)))
        out += triples(run, pd.Timestamp(day), clan)
    return out, NEAR_N, 30


def cells(T, near):
    """Triples that may trade their last coda: same group, date and middle coda, within `near` of each other."""
    g = defaultdict(list)
    for i, t in enumerate(T): g[t["group"], t["date"], t["b"], int(t["pos"] // near)].append(i)
    return [v for v in g.values() if len(v) > 1]


def mix(A, C, G, rng, sweeps=3):
    """Trade last codas inside cells. Never makes or breaks A B A, so the pairs and the plain returns stay as they are."""
    C = list(C); size = np.array([len(g) for g in G])
    if not len(size): return C
    which = np.repeat(np.arange(len(G)), size); which = np.tile(which, sweeps); r = rng.random((2, len(which)))
    I, J = (r * size[which]).astype(int).tolist()
    for g, i, j in zip(which.tolist(), I, J):
        g = G[g]; i, j = g[i], g[j]; x, y = C[i], C[j]
        if x != y and x != A[j] and y != A[i]: C[i], C[j] = y, x
    return C


def returns(T, C, apart):
    """Pairs of the same A B C on dates more than `apart` days apart, and the dates of each."""
    d = defaultdict(Counter)
    for t, c in zip(T, C): d[t["group"], t["a"], t["b"], c][t["date"]] += 1
    n = 0
    for v in d.values():
        k = sorted(v.items())
        n += sum(x * y for i, (p, x) in enumerate(k) for q, y in k[i + 1:] if q - p > apart)
    return n, {k: len(v) for k, v in d.items()}


def test(T, near, apart, seed, draws=DRAWS, C=None):
    A = [t["a"] for t in T]; C = [t["c"] for t in T] if C is None else C
    G, rng = cells(T, near), np.random.default_rng(seed); real, dates = returns(T, C, apart); X = mix(A, C, G, rng, 30); N = []
    for _ in range(draws): X = mix(A, X, G, rng); N.append(returns(T, X, apart))
    null = np.array([n for n, _ in N])
    return real, null, (1 + (null >= real).sum()) / (1 + draws), dates, [d for _, d in N]


def planted(T, near, apart, share, seed, phrases=3):
    """Shuffle first, so nothing real is seen. Then make a few fixed A B C, one set a group, by trading last codas."""
    A = [t["a"] for t in T]; G, rng = cells(T, near), np.random.default_rng(seed); C = mix(A, [t["c"] for t in T], G, rng, 30)
    count = defaultdict(Counter)
    for i in range(len(T)): count[T[i]["group"]][A[i], T[i]["b"], C[i]] += 1
    pick = {g: [k for k, _ in v.most_common(20)] for g, v in count.items()}
    pick = {g: {(k[0], k[1]): k[2] for k in [v[j] for j in rng.permutation(len(v))[:phrases]]} for g, v in pick.items()}; made = 0
    for g in G:
        for i in g:
            want = pick[T[i]["group"]].get((A[i], T[i]["b"]))
            if want is None or C[i] == want or rng.random() > share: continue
            for j in rng.permutation(g):
                if C[j] == want and A[j] != C[i] and pick[T[j]["group"]].get((A[j], T[j]["b"])) != want: C[i], C[j] = C[j], C[i]; made += 1; break
    return C, made


def main():
    for p in sys.argv[1:3]: assert hashlib.sha256(open(p, "rb").read()).hexdigest() in SHA, "different table version"
    for name, (T, near, apart) in (("Dominica, one caller", dominica(sys.argv[1])), ("Pacific, all callers", pacific(sys.argv[2]))):
        if "--only" in sys.argv and not name.startswith(sys.argv[sys.argv.index("--only") + 1]): continue
        G = cells(T, near); free = sum(map(len, G)); print(f"== {name}: {len(T)} runs of three different codas, {len({(t['group'], t['date']) for t in T})} group dates, {free} can trade")
        if "--count" in sys.argv: print("   ", dict(Counter(t["group"] for t in T)))
        if "--planted" in sys.argv:
            for phrases in (0, 5, 10, 20):
                hit, made = 0, []
                for s in range(20):
                    C, m = planted(T, near, apart, 1.0, 100 + s, phrases); made.append(m); hit += test(T, near, apart, s, 99, C)[2] <= .025
                print(f"    {phrases} phrases a group: {np.mean(made):.0f} calls moved, found {hit} of 20", flush=True)
        if "--real" in sys.argv:
            for label, keep in (("all", lambda t: True), ("neighbours at least 2 clicks apart", lambda t: t["step"] >= 2)):
                S = [t for t in T if keep(t)]; real, null, p, dates, ND = test(S, near, apart, 1)
                print(f"  {label}: {len(S)} runs, returns {real}, shuffled {null.mean():.1f} ({np.quantile(null, .025):.0f} to {np.quantile(null, .975):.0f}), ratio {real / max(null.mean(), 1e-9):.2f}, p {p:.4f}")
                for g in sorted({t["group"] for t in S}):
                    U = [t for t in S if t["group"] == g]; r, n, q, *_ = test(U, near, apart, 2, 500); print(f"      {g}: {len(U)} runs, {r} v {n.mean():.1f}, p {q:.3f}")
                big = Counter((t["group"], t["date"]) for t in S).most_common(1)[0][0]; U = [t for t in S if (t["group"], t["date"]) != big]
                r, n, q, *_ = test(U, near, apart, 3); print(f"      without the largest date {big[0]} {pd.Timestamp.fromordinal(big[1]).date()}: {r} v {n.mean():.1f}, p {q:.4f}")
                base = defaultdict(list); [base[k].append(v) for d in ND for k, v in d.items()]
                z = lambda k, v: (v - sum(base[k]) / len(ND)) / max(.5, np.sqrt(max(0, sum(x * x for x in base[k]) / len(ND) - (sum(base[k]) / len(ND)) ** 2)))
                top = np.array([max(z(k, v) for k, v in d.items()) for d in ND])
                for k, v in sorted(((k, v) for k, v in dates.items() if v >= 3), key=lambda kv: -z(*kv))[:6]: print(f"      {' > '.join(k[1:])} ({k[0]}): {v} dates, shuffled {sum(base[k]) / len(ND):.1f}, p over all phrases {(1 + (top >= z(k, v)).sum()) / (1 + len(top)):.3f}")


if __name__ == "__main__": main()
