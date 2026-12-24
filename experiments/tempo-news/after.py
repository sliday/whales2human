"""Attacks chosen after the score of tempo-news. None has a vote. Needs NumPy.

python3 -I experiments/tempo-news/after.py S19A.csv
"""
import importlib.util, sys
from pathlib import Path
import numpy as np

spec = importlib.util.spec_from_file_location("score", Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
_, rows, _ = s.load(sys.argv[1])
ps, _ = s.pairs(rows)
rng = np.random.default_rng(s.SEED)
cols = lambda q: (np.array([[1, p["b"]["prev"]["z"], p["a"]["prev"]["z"]] for p in q]),
                  np.array([p["a"]["z"] for p in q]), np.array([p["b"]["z"] for p in q]), np.array([p["date"] for p in q]))
fit = lambda X, y: np.linalg.lstsq(X, y, rcond=None)[0]

print("1. News of A shuffled within date, 4,999 times")
for arm in ("heard", "partly", "deaf"):
    H, a, b, d = cols([p for p in ps if p["arm"] == arm])
    news, rest = a - H @ fit(H, a), b - H @ fit(H, b)
    k = news @ rest / (news @ news)
    groups = [np.flatnonzero(d == e) for e in sorted(set(d))]
    null = []
    for _ in range(4999):
        m = news.copy()
        for g in groups:
            m[g] = news[rng.permutation(g)]
        null.append(m @ rest / (m @ m))
    print(f"   {arm:7s} k {k:+.3f}  shuffled mean {np.mean(null):+.3f}  one-sided p {(1 + sum(v >= k for v in null)) / 5000:.4f}")

print("2. Does A's coda improve a forecast of B's tempo on a date left out? Squared error, dates pooled")
for arm in ("heard", "partly", "deaf"):
    H, a, b, d = cols([p for p in ps if p["arm"] == arm])
    F, e0, e1 = np.column_stack([H, a]), np.zeros(len(b)), np.zeros(len(b))
    for e in set(d):
        t, o = d == e, d != e
        e0[t], e1[t] = (b[t] - H[t] @ fit(H[o], b[o])) ** 2, (b[t] - F[t] @ fit(F[o], b[o])) ** 2
    wins = sum(e1[d == e].mean() < e0[d == e].mean() for e in set(d))
    print(f"   {arm:7s} without A {e0.mean():.5f}  with A {e1.mean():.5f}  change {100 * (e1.mean() / e0.mean() - 1):+.1f}%  better on {wins}/{len(set(d))} dates")

print("3. Deaf arm and verdict without each date")
for e in sorted({p["date"] for p in ps}):
    q = [p for p in ps if p["date"] != e]
    r = s.score(q, draws=1999)
    print(f"   {e}  deaf {r['kd']:+.3f} [{r['cd'][0]:+.3f}, {r['cd'][1]:+.3f}]  D {r['D']:+.3f} [{r['cD'][0]:+.3f}, {r['cD'][1]:+.3f}]  {s.verdict(r)}")

print("4. The five deaf pairs that move k most (rows of the table)")
q = [p for p in ps if p["arm"] == "deaf"]
H, a, b, d = cols(q)
F = np.column_stack([H, a])
k = fit(F, b)[3]
move = [k - fit(np.delete(F, i, 0), np.delete(b, i))[3] for i in range(len(q))]
order = np.argsort(-np.abs(move))
for i in order[:5]:
    p = q[i]
    print(f"   A {p['a']['line']} B {p['b']['line']} date {p['date']} apart {1000 * (p['b']['t'] - p['a']['t']):.0f} ms  moves k by {move[i]:+.3f}")
drop = [p for i, p in enumerate(q) if i not in set(order[:5])]
r = s.score([p for p in ps if p["arm"] != "deaf"] + drop, draws=1999)
print(f"   without them deaf {r['kd']:+.3f} [{r['cd'][0]:+.3f}, {r['cd'][1]:+.3f}]  D {r['D']:+.3f} [{r['cD'][0]:+.3f}, {r['cD'][1]:+.3f}]  {s.verdict(r)}")
