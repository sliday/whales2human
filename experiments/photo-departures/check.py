"""Second count for sizing.py, written apart from it: events by day, the main power cell, and the ring fault on made-up calls.

python3 -I check.py PHOTOGRAPHS S19A DIVES DEPLOYMENTS      needs numpy, pandas, openpyxl
"""
import sys
import numpy as np, pandas as pd

START = {"106a": "10:50:17", "106b": "14:25:14", "114a": "12:00:31", "114b": "13:11:59", "119a": "10:09:06", "119b": "10:40:15", "061b": "11:19:46", "078a": "8:47:19", "078b": "9:07:43", "078c": "9:28:26", "085a": "8:52:24",
         "090a": "8:54:07", "090b": "9:18:17", "091a": "9:33:56", "091b": "10:07:26", "097a": "11:56:33", "100a": "8:08:32", "100b": "8:54:24", "133a": "9:46:51", "133b": "9:48:40", "134a": "12:00:44"}
start = {k: pd.Timedelta(v).total_seconds() for k, v in START.items()}
date = lambda k: str((pd.Timestamp({"0": "2015", "1": "2015" if k[:3] < "106" and k[:3] >= "100" else "2014"}[k[0]] if k[:3] < "133" else "2016") + pd.Timedelta(days=int(k[:3]) - 1)).date())
other = {"2015-03-02": 149, "2015-03-19": 155, "2015-03-26": 155}
codes = "F NNF ESCF FF ESF SLOWF NN1F NN2F FFF NNFFCF".split() + ["NNF FCF"]

P = pd.read_excel(sys.argv[1]); C = pd.read_csv(sys.argv[2], encoding="utf-8-sig"); V = pd.read_csv(sys.argv[3]); O = pd.read_csv(sys.argv[4])
P["sec"] = (pd.to_datetime(P["DateTime"]).dt.round("s") if P["DateTime"].dtype.kind == "M" else (pd.Timestamp("1899-12-30") + pd.to_timedelta((P["DateTime"].astype(float) * 86400).round(), unit="s")))
P["d"] = P.sec.dt.strftime("%Y-%m-%d"); P["t"] = (P.sec - P.sec.dt.normalize()).dt.total_seconds()
P["who"] = P["IDN"].map(lambda v: str(int(v)) if isinstance(v, (int, float)) and v == v else str(v))
P = P[P.Part.astype(str).str.upper().isin(codes) & P.Class.astype(str).str.upper().isin(["A", "AA"]) & ~P.who.isin(["nan", "0", ""])]
C["k"] = C.Tag.str[2:]; C = C[C.k.isin(start)].copy(); C["t"] = C.TsTo + C.k.map(start); C["d"] = C.k.map(date)
for T in (V, O):
    T["k"] = T.tag.str.split("_").str[1]
V, O = V[V.k.isin(start)].copy(), O[O.k.isin(start)].copy()
V["t"], V["d"] = V.start_s + V.k.map(start), V.k.map(date); O["a"], O["b"], O["d"] = O.on_whale_s + O.k.map(start), O.off_whale_s + O.k.map(start), O.k.map(date)
E = []
for d in sorted(C.d.unique()):
    tagged = {str(int(C[(C.k == k) & (C.Focal == 1)].IDN.mode()[0])) for k in C[C.d == d].k.unique() if (C[C.k == k].Focal == 1).any()}
    dv, sp, g, X = V[V.d == d].t.to_numpy(), O[O.d == d][["a", "b"]].to_numpy(), other.get(d), []
    for w, q in P[P.d == d].groupby("who"):
        t = np.sort(q.t.to_numpy())
        for part in np.split(t, np.flatnonzero(np.diff(t) > 20) + 1):
            X.append([w, part[0], q[q.t == part[0]].Cluster.iloc[0], ""])
    if g:
        hit = lambda s: ((s - dv >= 0) & (s - dv <= 10)).any()
        for x in X:
            if x[0] in tagged and hit(x[1]) != hit(x[1] + g): x[3] = "B" if hit(x[1]) else "A"
        pair = [(x, y) for x in X for y in X if x[0] == y[0] and abs(y[1] - x[1] - g) <= 6]
        for x, y in pair: x[3], y[3] = "A", "B"
        fixed = [x for x in X if x[3]]
        found = {id(x): {y[3] for y in fixed if y[2] == x[2] and abs(y[1] - x[1]) <= 60} for x in X if not x[3]}
        for x in X:
            if len(found.get(id(x), ())) == 1: x[3] = min(found[id(x)])
        X = [x for x in X if not any(x is a for a, _ in pair)]
    Y = sorted(((x[1] + g,) if x[3] == "A" else (x[1],) if x[3] == "B" or not g else (x[1], x[1] + g) for x in X if x[0] not in tagged), key=lambda t: t[0])
    first = []
    for t in Y:
        if not first or t[0] - first[-1][0] > 120: first.append(t)
    for t in first:
        if all(((sp[:, 0] + 900 <= s) & (s <= sp[:, 1])).any() for s in t):
            E.append((d, len(t), any((abs(dv - s) <= 120).any() for s in t)))
E = pd.DataFrame(E, columns=["day", "times", "joint"])
print(E.groupby("day").agg(events=("joint", "size"), joint=("joint", "sum"), two_times=("times", lambda v: (v == 2).sum())).to_string()); new = E[~E.joint]; print(f"events {len(E)}, new {len(new)}, of these with one time {(new.times == 1).sum()}\n")

rng = np.random.default_rng(77); codas = {d: np.sort(q.t.to_numpy()) for d, q in C.groupby("d")}; span = {d: q[["a", "b"]].to_numpy() for d, q in O.groupby("d")}


def share(keep, tries=1000, places=300):
    """New events, any whale's coda in the last 5 minutes, against windows that end up to 10 minutes earlier."""
    yes = 0
    for _ in range(tries):
        got, chance = 0., np.zeros(places)
        for d, n in zip(new.day, new.times):
            c = codas[d]; near = lambda s: np.searchsorted(c, s, "right") > np.searchsorted(c, s - 300, "right")
            while True:
                z = rng.uniform(0, 1e5) ; ok = [(a, b) for a, b in span[d] if b - a > 900]
                q = np.cumsum([b - a - 900 for a, b in ok]); z = rng.uniform(0, q[-1]); i = np.searchsorted(q, z); s = ok[i][1] - (q[i] - z)
                if not near(s) or rng.random() < keep: break
            for v in ([s] if n == 1 else [s, s + rng.choice([-1, 1]) * other[d]]):
                got += near(v) / n; chance += near(v - rng.uniform(0, 600, places) * 1.) / n
        yes += (1 + (chance <= got + 1e-9).sum()) / (places + 1) <= .05
    return yes / tries


for k in (1, .5, .28):
    print(f"new events, 5 min against earlier moments, leaving x{k} as often: found in {share(k):.2f}", flush=True)


def ring(n, window, tries=1000, places=200):
    """Made-up calls in bouts, with no link to leaving and no drift. Share with p up to .05: codas turned in a ring of 15 minutes, and earlier moments."""
    yes = np.zeros(2)
    for _ in range(tries):
        got, turned, earlier = 0, np.zeros(places), np.zeros(places); m = 0
        while m < n:
            bouts = rng.uniform(-2400, 900, rng.poisson(3300 / 1500)); k = np.concatenate([b + np.cumsum(rng.exponential(12, rng.poisson(15) + 1)) for b in bouts]) if len(bouts) else np.zeros(0)
            k = k[(k > 0) & (k <= 900)]
            if not len(k): continue
            m += 1; got += (k > 900 - window).any(); turned += (((k[:, None] + rng.uniform(0, 900, places)) % 900) > 900 - window).any(0)
            e = rng.uniform(window, 900, places); earlier += ((k[:, None] > e - window) & (k[:, None] <= e)).any(0)
        yes += [(1 + (x <= got).sum()) / (places + 1) <= .05 for x in (turned, earlier)]
    return yes / tries


print("\nMade-up calls in bouts, no effect. Found by mistake (5% is right): turned in a ring, against earlier moments")
for w in (60, 300):
    for n in (20, 50, 100, 200):
        a, b = ring(n, w); print(f"last {w // 60} of 15 min, {n:3d} departures: {a:.3f}  {b:.3f}", flush=True)

rng = np.random.default_rng(78); print()
for k in (.115, .017, .457):
    print(f"new events, 5 min against earlier moments, leaving x{k} as often: found in {share(k):.2f}", flush=True)
