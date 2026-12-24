"""First program, shared code. Rules and constants: plan.md sections 5-7.
Every first_*.py is called as: script.py INPUT.csv OUTPUT_FOLDER"""
import hashlib, io, itertools, json, math, os, re, sys, datetime as dt
from collections import defaultdict
from fractions import Fraction as F
import numpy as np, pandas as pd

if len(sys.argv) < 3:
    raise SystemExit("usage: script.py INPUT.csv OUTPUT_FOLDER")
SRC, OUT = sys.argv[1], os.path.join(sys.argv[2], "")
os.makedirs(OUT, exist_ok=True)
SHA = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
WEST_ID, EAST_ID = {33, 41, 43}, {47, 49, 82}      # west set is foreign in HEL, east set in BAL
REG = {"HEL": "east", "BAL": "west"}


class Stop(Exception):
    pass


def expect(name, got, want):
    if got != want:
        raise Stop(f"STOP: {name}: got {got}, plan says {want}")
    print(f"ok  {name}: {got}")


def load():
    raw = open(SRC, "rb").read()
    h = hashlib.sha256(raw).hexdigest()
    if h != SHA:
        raise Stop("STOP: SHA-256 mismatch " + h)
    d = pd.read_csv(io.BytesIO(raw), keep_default_na=False,
                    dtype={"socunit": str, "dialectname": str, "codacontam": str, "loc": str})
    if d[["grpvar", "codatype", "year", "month", "day"]].dtypes.map(lambda t: t.kind).ne("i").any():
        raise Stop("STOP: a key column is not whole numbers")
    d["date_"] = [dt.date(a, b, c) for a, b, c in zip(d.year, d.month, d.day)]
    return d, h


def names_of(s):
    return re.findall(r"[A-Z][a-z]+", s.replace("UNK", ""))


def components(strings, merged):
    par = {}
    def find(x):
        while par[x] != x:
            x = par[x]
        return x
    for s in strings:
        n = names_of(s)
        for x in n:
            par.setdefault(x, x)
        for x in n[1:]:
            par[find(x)] = find(n[0])
    m = [x for x in merged if x in par]
    for x in m[1:]:
        par[find(x)] = find(m[0])
    return {x: find(x) for x in par}


def chain(reps, gap):
    """reps: rows with first,last. New cluster when first date > gap days after last date of the previous."""
    out, k, prev = {}, 0, None
    for r in sorted(reps, key=lambda r: (r["first"], r["last"], r["g"])):
        if prev is None or (r["first"] - prev).days > gap:
            k += 1
        out[r["g"]] = k
        prev = r["last"]
    return out


def number(raw):
    """dict g->any label  =>  dict g->1.. in order of smallest grpvar"""
    m = {}
    for g in sorted(raw):
        m.setdefault(raw[g], len(m) + 1)
    return {g: m[raw[g]] for g in raw}


def structure(d):
    """All 68 well-sampled repertoires with every clustering. Touches no coda type."""
    reps = []
    for g, x in d.groupby("grpvar"):
        if len(x) < 25:
            continue
        for c in ("loc", "socunit", "year"):
            if x[c].nunique() != 1:
                raise Stop(f"STOP: {c} varies inside grpvar {g}")
        reps.append(dict(g=int(g), loc=x["loc"].iloc[0], n=len(x), unit=x.socunit.iloc[0],
                         year=int(x.year.iloc[0]), first=x.date_.min(), last=x.date_.max(),
                         months=sorted(set(map(int, x.month))), dates=sorted(set(x.date_))))
    e = [r for r in reps if r["loc"] == "HEL"]; w = [r for r in reps if r["loc"] == "BAL"]
    strings = sorted({r["unit"] for r in e})
    if any(not names_of(s) for s in strings):
        raise Stop(f"STOP: a unit string holds no name: {strings}")
    ab = components(strings, ("Zak", "Zante", "Zakpylos", "Pylos")); a = components(strings, ())
    C = {"primary": {**{r["g"]: "E" + ab[names_of(r["unit"])[0]] for r in e}},
         "rule_a": {r["g"]: a[names_of(r["unit"])[0]] for r in e},
         "east_year": {r["g"]: r["year"] for r in e},
         "west30": chain(w, 30), "west7": chain(w, 7), "west_year": {r["g"]: r["year"] for r in w}}
    C = {k: number(v) for k, v in C.items()}
    return reps, e, w, strings, C


def by_order(lab):
    n = defaultdict(int)
    for v in lab.values():
        n[v] += 1
    return dict(n)


# ---------- tests ----------
def cls(count, total, D):
    if 100 * count <= 2 * total:
        return "holds" if D > 0 else "reversed"
    return "not established" if 10 * count >= total else "borderline"


def pack(D, count, total, **k):
    return dict(D=float(D), count=int(count), total=int(total), p=int(count) / int(total), cls=cls(count, total, D), **k)


def shares(rep_y, lab):
    """rep_y g->y (int/Fraction/float), lab g->cluster. Returns cluster -> list of y, sorted by cluster."""
    m = defaultdict(list)
    for g in sorted(rep_y):
        m[lab[g]].append(rep_y[g])
    return {c: m[c] for c in sorted(m)}


def exact_dp(east, west):
    """east, west: lists of exact cluster shares (Fractions). Count over all C(E+W,E) relabellings."""
    m, r = len(east), len(west); v = list(map(F, east)) + list(map(F, west))
    L = math.lcm(*[x.denominator for x in v]); iv = [int(x * L) for x in v]
    dp = [defaultdict(int) for _ in range(m + 1)]; dp[0][0] = 1
    for x in iv:
        for j in range(m - 1, -1, -1):
            for s, c in dp[j].items():
                dp[j + 1][s + x] += c
    n = m + r; T = sum(iv); S = sum(iv[:m]); tot = math.comb(n, m)
    if sum(dp[m].values()) != tot:
        raise RuntimeError("dp total")
    obs = abs(n * S - m * T)                      # D = (n*S - m*T) / (L*m*r)
    cnt = sum(c for s, c in dp[m].items() if abs(n * s - m * T) >= obs)
    return pack(F(n * S - m * T, L * m * r), cnt, tot)


def listing(east, west, tol=1e-9, extra=()):
    """Every assignment is visited (split into two halves, all pairs of half-subsets), floats."""
    m, r = len(east), len(west); v = np.array([float(x) for x in list(east) + list(west)])
    n = m + r; h = n // 2
    def half(u):
        out = defaultdict(list)
        sums = np.zeros(1); pc = np.zeros(1, int)
        for x in u:
            sums = np.concatenate([sums, sums + x]); pc = np.concatenate([pc, pc + 1])
        return {k: sums[pc == k] for k in range(len(u) + 1)}
    A, B = half(v[:h]), half(v[h:]); T = v.sum()
    D = v[:m].mean() - v[m:].mean(); seen = 0; tols = (tol,) + tuple(extra); cnt = [0] * len(tols)
    for j in A:
        if m - j not in B:
            continue
        for a in A[j]:
            s = a + B[m - j]; ds = np.abs(s / m - (T - s) / r); seen += len(s)
            for i, t in enumerate(tols):
                cnt[i] += int((ds >= abs(D) - t).sum())
    if seen != math.comb(n, m):
        raise RuntimeError("listing total")
    return pack(D, cnt[0], seen, other_tol=dict(zip(map(str, extra), cnt[1:])))


def weighted_dp(east, west):
    """Check 8. east, west: lists of (positives, repertoires). States (n reps, n positive)."""
    m = len(east); cl = east + west; dp = [defaultdict(int) for _ in range(m + 1)]; dp[0][0, 0] = 1
    for k, n in cl:
        for j in range(m - 1, -1, -1):
            for (a, b), c in dp[j].items():
                dp[j + 1][a + n, b + k] += c
    N = sum(n for _, n in cl); K = sum(k for k, _ in cl)
    f = lambda a, b: F(b, a) - F(K - b, N - a)
    D = f(sum(n for _, n in east), sum(k for k, _ in east)); tot = math.comb(len(cl), m)
    if sum(dp[m].values()) != tot:
        raise RuntimeError("dp total")
    return pack(D, sum(c for (a, b), c in dp[m].items() if abs(f(a, b)) >= abs(D)), tot)


def mean_exact(ys):
    return sum(map(F, ys), F(0)) / len(ys)


def q_hyper(n, k, d):
    return 1 - F(math.comb(n - k, d), math.comb(n, d))


def save(name, o):
    json.dump(o, open(OUT + name, "w", encoding="utf-8"), indent=1, default=str)
