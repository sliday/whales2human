"""Is the pile of dives 5 to 10 min after the last coda more than two quiet edges? Prompted by @abarsegov's comment on #1606.

quiet_edges.py S06 retag.csv   the codas of a rest keep their order and gaps and slide as one block, with no turning round"""
import sys

import numpy as np

import deaf_minute as m

D = m.load(sys.argv[1], sys.argv[2])
R = m.build(D, "another whale")
hit = lambda r, last: (r.size - last > 300) & (r.size - last <= 600)
print("12 of 19 rests ended 5 to 10 min after the last coda:", sum(bool(hit(r, r.when.max())) for r in R), "of", len(R))
for clock in ("by listing", "every second equal"):
    free, edge, forced, never = [], [], 0, 0
    for r in R:
        h, s = r.clock[clock]
        x = np.interp(r.when, s, h)
        u = np.linspace(-x.min(), h[-1] - x.max(), 20001)
        first, last = np.interp(x.min() + u, h, s), np.interp(x.max() + u, h, s)
        same = ((first < 300) == (r.when.min() < 300)) & ((r.size - last <= 300) == (r.size - r.when.max() <= 300))
        free.append(hit(r, last).mean())
        q = hit(r, last)[same].mean() if same.any() else float(hit(r, r.when.max()))
        edge.append(q)
        forced, never = forced + (q == 1), never + (q == 0)

    def upper(p, k=12):
        d = np.ones(1)
        for q in p:
            d = np.convolve(d, [1 - q, q])
        return d[k:].sum()
    print(f"{clock}: block slides freely {sum(free):.2f} expected, p {upper(free):.4f}; quiet first and last five minutes kept as they are {sum(edge):.2f}, p {upper(edge):.2f} ({forced} rests certain, {never} impossible)")
