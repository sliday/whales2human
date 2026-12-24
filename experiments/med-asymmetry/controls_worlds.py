"""World list. Seed of a stream = numpy default_rng(SeedSequence([20261224, world number, stream])).
stream 0 = made-up data, 1 = bootstrap draws (control D), 2 = permutations (extra table)."""
import numpy as np
SEED = 20261224
W = {}
i = 1
for m in (0.10, 0.25, 0.40):
    for r in (0.05, 0.30, 0.60):
        W[f"A{i:02d}"] = dict(no=100 + i, me=m, mw=m, re=r, rw=r); i += 1
W["A10"] = dict(no=110, me=.25, mw=.25, re=.60, rw=.05)
W["A11"] = dict(no=111, me=.25, mw=.25, re=.05, rw=.60)
i = 1
for me, mw in ((.357, .077), (.287, .147)):
    for r in (0.05, 0.30, 0.60):
        W[f"B{i:02d}"] = dict(no=200 + i, me=me, mw=mw, re=r, rw=r); i += 1
W["C01"] = dict(no=301)
W["C02"] = dict(no=302)
W["D01"] = dict(no=401, me=.357, mw=.077, re=.30, rw=.30)
W["D02"] = dict(no=402, me=.287, mw=.147, re=.30, rw=.30)

def rng(world, stream):
    return np.random.default_rng(np.random.SeedSequence([SEED, W[world]["no"], stream]))
