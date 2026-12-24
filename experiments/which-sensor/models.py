"""How much of the odds is the model? Full turns of the three tags under other likelihoods, and each record in two parts. After the score, asked for in review.

Usage: python3 -B experiments/which-sensor/models.py S06_PY S06_DIR      (NumPy, SciPy, under a minute)"""
import re
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.special import betaln
from scipy.stats import norm

sys.argv = [sys.argv[0], *sys.argv[1:3]]
import which_sensor as w                                               # noqa: E402

parts = {}
for f in sorted(Path(sys.argv[2]).glob("sw*prh*.mat")):
    tag = re.match(r"sw(\d\d_\d+[a-d])", f.name)[1]
    if tag != "16_133b":
        parts[tag] = w.runs(f)
events = {t: w.full(p) for t, p in parts.items()}
sound = {t: e for t, e in events.items() if t not in w.THREE and len(e) >= 10}
share = lambda e: 50 + 50 * e.mean()
v, names = np.array([share(e) for e in sound.values()]), [w.WHALE.get(t, t) for t in sound]
m, s, n = v.mean(), v.std(ddof=1), len(v)
left, all_ = np.array([(e > 0).sum() for e in sound.values()]), np.array([len(e) for e in sound.values()])
bb = lambda q, k, N: betaln(k + np.exp(q[0]), N - k + np.exp(q[1])) - betaln(np.exp(q[0]), np.exp(q[1]))
q = minimize(lambda q: -sum(bb(q, k, N) for k, N in zip(left, all_)), [2.5, 2]).x
kernel = lambda x, h: norm.pdf(x, v, h).mean()
within = [v[[i for i, k in enumerate(names) if k == o]] for o in sorted(set(names)) if names.count(o) > 1]
inner = np.sqrt(sum(((g - g.mean()) ** 2).sum() for g in within) / sum(len(g) - 1 for g in within))
print(f"{n} sound tags of {len(set(names))} whales, mean {m:.1f}, spread {s:.1f}; between tags of one whale {inner:.1f} ({len(within)} whales); beta-binomial a {np.exp(q[0]):.1f} b {np.exp(q[1]):.1f}")
rng = np.random.default_rng(2654)
by_number = lambda p: (p[:len(p) // 2], p[len(p) // 2:])


def by_time(p):
    c = int(np.searchsorted(np.cumsum([len(r) for r in p]), sum(map(len, p)) / 2)) + 1
    return p[:c], p[c:]


for t in w.THREE:
    e, x = events[t], share(events[t])
    k, N = (e > 0).sum(), len(e)
    sp = s * np.sqrt(1 + 1 / n)
    own = [y for y, o in zip(v, names) if o == w.WHALE[t]]
    print(f"\n{t}: {x:.1f}% of {N}, accelerometer against magnetometer")
    print(f"   Student's t (planned) {np.exp(w.ratio(100 - x, v, names)):.3g} | normal {norm.pdf(100 - x, m, sp) / norm.pdf(x, m, sp):.3g} | beta-binomial {np.exp(bb(q, N - k, N) - bb(q, k, N)):.3g}"
          f" | kernel of 5 points {kernel(100 - x, 5) / kernel(x, 5):.3g} | of 8 points {kernel(100 - x, 8) / kernel(x, 8):.3g}")
    if own:
        a = np.mean(own)
        for word, h in (("spread within whales", inner), ("the same for a new tag", inner * np.sqrt(1 + 1 / len(own)))):
            print(f"   against the {len(own)} other tags of {w.WHALE[t]} ({', '.join(f'{y:.0f}' for y in own)}), {word}: {norm.pdf(100 - x, a, h) / norm.pdf(x, a, h):.3g}")
    p = parts[t]
    for word, cut in (("halves by number of stretches", by_number), ("halves by hunting time", by_time)):
        out = []
        for k in (0, 1):
            ref = {u: g for u in sound if len(g := w.full(cut(parts[u])[k])) >= 10}
            h = w.full(cut(p)[k])
            o = np.exp(w.ratio(100 - share(h), [share(g) for g in ref.values()], [w.WHALE.get(u, u) for u in ref]))
            out.append(f"{share(h):.0f}% of {len(h)}: " + (f"{o:.3g}" if o >= 1 else f"1/{1 / o:.3g}"))
        print(f"   {word}, each against the same halves of the sound tags: {' | '.join(out)}")
    h = w.full(p, 200)
    ref = np.array([share(w.full(parts[u], 200)) for u in sound])
    print(f"   turns of 200 degrees: {share(h):.0f}% of {len(h)}: {np.exp(w.ratio(100 - share(h), ref, names)):.3g}")
    each = [w.full([r]) for r in p]
    draws = []
    for _ in range(4000):
        z = np.concatenate([each[i] for i in rng.integers(len(p), size=len(p))])
        if len(z):
            draws.append(np.exp(w.ratio(100 - share(z), v, names)))
    print(f"   stretches drawn anew: below 20 to 1 in {np.mean(np.array(draws) < 20):.0%}, middle {np.median(draws):.3g}, nine in ten from {np.quantile(draws, .05):.2g} to {np.quantile(draws, .95):.3g}")
