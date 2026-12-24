"""T-1606 scored again: does its result depend on turning codas round inside a rest? Outcomes known before, so exploratory.

python3 -I rests.py S19A DIVES      needs numpy. DIVES is experiments/labels-use/dives.csv in this repository
"""
import csv, sys
from collections import defaultdict
import numpy as np

WINDOWS = ((0, 60), (60, 300))


def rests(codas, dives):
    """Time between two dives below 200 m on one tag, with at least one listed coda of another whale: (length, seconds of the codas)."""
    D, C, R = defaultdict(list), defaultdict(list), []
    for r in csv.DictReader(open(dives)):
        if float(r["max_depth_m"]) > 200:
            D["sw" + r["tag"].split("_")[1]].append((float(r["start_s"]), float(r["end_s"])))
    for r in csv.DictReader(open(codas, encoding="utf-8-sig")):
        if r["Focal"] in ("0", "0.0"):
            C[r["Tag"]].append(float(r["TsTo"]))
    for t in sorted(D):
        d, c = sorted(D[t]), np.sort(C[t])
        for (_, a), (b, _) in zip(d, d[1:]):
            k = c[(c >= a) & (c <= b)] - a
            if b - a > 60 and len(k):
                R.append((b - a, k))
    return R


def score(R, lo, hi, n, rng):
    """Rests with a coda lo to hi seconds before the end. By chance: codas turned round inside the rest, and earlier moments of the rest."""
    inside = lambda x: ((x > lo) & (x <= hi)).any(-1); seen, turned, earlier = 0, np.zeros(n), np.zeros(n)
    for L, k in R:
        seen += ((L - k >= lo) & (L - k <= hi)).any()
        turned += inside(L - (k + rng.uniform(0, L, (n, 1))) % L); earlier += inside(rng.uniform(hi, L, (n, 1)) - k)
    return seen, [(x.mean(), (1 + (x <= seen).sum()) / (n + 1)) for x in (turned, earlier)]


def bouts(L, rng):
    """Made-up codas in bouts that have nothing to do with the end of the rest, as in check.py."""
    while True:
        b = rng.uniform(-2400, L, rng.poisson((L + 2400) / 1500))
        k = np.concatenate([x + np.cumsum(rng.exponential(12, rng.poisson(15) + 1)) for x in b]) if len(b) else np.zeros(0)
        k = k[(k > 0) & (k <= L)]
        if len(k):
            return k


R, rng = rests(*sys.argv[1:3]), np.random.default_rng(1606); L = sorted(r[0] / 60 for r in R)
print(f"{len(R)} rests, {L[0]:.0f} to {L[-1]:.0f} minutes long, median {np.median(L):.0f}\n\nseconds before leaving   rests with a coda   turned: by chance, p   earlier moments: by chance, p")
for lo, hi in WINDOWS:
    s, ((a, p), (b, q)) = score(R, lo, hi, 5000, rng); print(f"{hi:3d} to {lo:2d} {s:26d} {a:18.2f} {p:.3f} {b:22.2f} {q:.3f}")
since = lambda e, k: ((e[:, None] - k >= 0) & (e[:, None] - k <= 300)).any(1)        # a coda in the 5 minutes before second e of the rest
q = np.array([since(np.arange(300, L, 1.), k).mean() for L, k in R]); h = np.array([since(np.array([L]), k)[0] for L, k in R])
rate = np.geomspace(.001, 3, 4000); near = q * rate[:, None] / (q * rate[:, None] + 1 - q); like = np.where(h, np.log(near), np.log(1 - near)).sum(1); ok = rate[like > like.max() - 1.92]
print(f"\nwhole last 5 minutes: {h.sum()} rests with a coda, {q.sum():.2f} by chance, a ratio of counts of {h.sum() / q.sum():.2f}")
print(f"the rate of leaving within 5 minutes of a coda, against later, that fits best: {rate[like.argmax()]:.3f} (95% {ok[0]:.3f} to {ok[-1]:.3f})")
print("rests with a coda expected if that rate is " + ", ".join(f"{x}: {(q * x / (q * x + 1 - q)).sum():.2f}" for x in (.115, .28, .5)))
tries, yes = 1000, np.zeros((3, 2))
for _ in range(tries):
    M = [(L, bouts(L, rng)) for L, _ in R]; y = np.array([[p <= .05 for _, p in score(M, *w, 200, rng)[1]] for w in WINDOWS]); yes += np.vstack([y, y.all(0)])
print(f"\nMade-up codas in rests of these lengths, no effect. Found by mistake in {tries} studies (5% is right): turned, earlier moments")
for name, y in zip([f"{hi} to {lo} s" for lo, hi in WINDOWS] + ["both, the claim of T-1606"], yes / tries):
    print(f"{name:26s} {y[0]:.3f} {y[1]:.3f}")
