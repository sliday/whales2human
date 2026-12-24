"""Second count, written from plan.md without importing the scoring program. Blocks and runs are built anew
from the two label files; the main number is worked out pair by pair; then with a plainer learner.
usage: recount.py DATA_DIR SELECTION.csv FEATURES.npz
"""
import csv, sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from itertools import combinations
import numpy as np

D, SEL, NPZ = sys.argv[1:]
info = {}
with open(D + "/FileInfo.csv") as fh:
    for row in csv.reader(fh):
        if row[0] != "FileID" and row[1] in ("16", "17", "18", "19", "20"): info[row[0]] = row
labels = [r for r in csv.DictReader(open(D + "/Annotations.csv"))]; times = Counter(r["FileID"] for r in labels)
calls = []
for r in labels:
    f = info.get(r["FileID"]); a, p, s = int(r["Emitter"]), int(r["Addressee"]), int(r["Context"])
    if f and a > 0 and p > 0 and a != p and s not in (0, 6, 9) and times[r["FileID"]] == 1 and len([x for x in f[6:] if x.strip()]) > 1:
        t = datetime.strptime(f[5], "%Y-%m-%d %H:%M:%S"); calls.append(dict(id=int(r["FileID"]), a=a, p=p, t=t, cell=(a, f[1], s, (t - timedelta(hours=12)).date(), f[4]), night=str((t - timedelta(hours=12)).date())))
while True:
    cell = defaultdict(list)
    for c in calls: cell[c["cell"]].append(c)
    blocks = []
    for v in cell.values():
        v.sort(key=lambda c: (c["t"], c["id"])); cur = []
        for c in v:
            if cur and (c["t"] - cur[-1]["t"] > timedelta(minutes=10) or c["t"] - cur[0]["t"] > timedelta(minutes=60)): blocks.append(cur); cur = []
            cur.append(c)
        blocks.append(cur)
    blocks = [b for b in blocks if len({c["p"] for c in b}) > 1]; n = Counter()
    for b in blocks:
        for i, c in enumerate(b): n[c["a"], c["p"]] += i == 0 or b[i - 1]["p"] != c["p"]
    rest = [c for c in calls if n[c["a"], c["p"]] >= 10]
    if len(rest) == len(calls): break
    calls = rest
print("calls left", len(calls), "in blocks", sum(map(len, blocks)))
sel = {int(r["file_id"]): r for r in csv.DictReader(open(SEL))}; z = np.load(NPZ); at = np.r_[0, np.cumsum(z["nv"])]; X = {}
for k, i in enumerate(z["file_id"]):
    q = z["V"][at[k]:at[k + 1], 1:41]; X[int(i)] = np.concatenate([q.mean(0), np.log(q.std(0) + 1)])
nights = {r["night"] for r in sel.values() if r["caller"] == "215"}; use = []
for b in blocks:
    if b[0]["a"] == 215 and b[0]["night"] not in nights: continue
    k = -1; m = 0; keep = []
    for i, c in enumerate(b):
        if i == 0 or b[i - 1]["p"] != c["p"]: k += 1; m = 0
        m += 1
        if m <= 2: keep.append(dict(c, run=k))
    use.append((keep, k + 1))
ids = [c["id"] for b, _ in use for c in b]; print("blocks", len(use), "runs", sum(k for _, k in use), "calls", len(ids), "same calls as the selection", set(ids) == set(sel) == set(X))
for b, _ in use:                                               # difference from the block mean
    m = np.mean([X[c["id"]] for c in b], 0)
    for c in b: c["x"] = X[c["id"]] - m
A = np.array([c["x"] for b, _ in use for c in b]); s = A.std(0); C = np.cov((A / s).T, bias=True); w, U = np.linalg.eigh(C); T = U / np.sqrt(w + .05 * w.max())
allnights = sorted({b[0]["night"] for b, _ in use})
for b, _ in use:
    for c in b: c["x"] = c["x"] / s @ T


def share(kind, seed, deal=None):
    fold = {n: int(k) % 10 for n, k in zip(allnights, np.random.default_rng(seed).permutation(len(allnights)))}; out = {}
    for q in sorted({b[0]["a"] for b, _ in use}):
        mine = [(b, k) for b, k in use if b[0]["a"] == q]; P = {}
        for b, k in mine:                                       # partners, dealt again by run if asked
            r = {c["run"]: c["p"] for c in b}
            if deal is not None: v = list(r.values()); deal.shuffle(v); r = dict(zip(r, v))
            for c in b: P[c["id"]] = r[c["run"]]
        num = den = 0
        for f in range(10):
            tr = [(b, k) for b, k in mine if fold[b[0]["night"]] != f]; te = [(b, k) for b, k in mine if fold[b[0]["night"]] == f]; W = {}
            xs = np.array([c["x"] for b, _ in tr for c in b]); I = np.linalg.inv(xs.T @ xs + (80 if kind == "ridge" else 1e9) * np.eye(80)) * (1 if kind == "ridge" else 1e9)
            for p in set(P.values()):                            # share of p in the block taken off, then the slope
                y = np.concatenate([(lambda u: u - u.mean())(np.array([float(P[c["id"]] == p) for c in b])) for b, _ in tr]); W[p] = I @ (xs.T @ y)
            for b, k in te:
                good = tot = 0
                for c, e in combinations(b, 2):
                    if c["run"] != e["run"] and P[c["id"]] != P[e["id"]]: good += (c["x"] - e["x"]) @ (W[P[c["id"]]] - W[P[e["id"]]]) > 0; tot += 1
                if tot: num += (k - 1) * good / tot; den += k - 1
        out[q] = num / den
    return out


a = share("ridge", 1); print("strict test", round(float(np.mean(list(a.values()))), 4), {k: round(float(v), 3) for k, v in a.items()})
rng = np.random.default_rng(99)
for kind in ("ridge", "plain means"):
    t = np.mean(list(share(kind, 1).values())); N = [np.mean(list(share(kind, 1, rng).values())) for _ in range(99)]
    print("%-12s share %.4f, dealt again %.4f (sd %.4f), p %.2f" % (kind, t, np.mean(N), np.std(N), (1 + sum(x >= t for x in N)) / 100), flush=True)
