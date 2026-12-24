"""What was looked at before the plan: counts, and the rule on shuffled codas. No coda is set beside the speed of its own descent.

python3 -I blind.py HERE page68.svg clall.txt"""
import sys

sys.path.insert(0, sys.argv[1])
import numpy as np
from drawing import collect
from score import verdict

D = sorted(collect(sys.argv[2], sys.argv[3]), key=lambda d: (d.whale, d.start))
rng = np.random.default_rng(20261223)
tags = sorted({d.whale for d in D})
print("Descents, and those with a coda above 200 m:", *(f"{w} {len(E)} {sum(d.coda for d in E)}," for w in tags for E in [[d for d in D if d.whale == w]]))


def shuffled(ratio, runs):
    """Codas change places among the descents of one whale, and the speeds after them are multiplied by the ratio, give or take 15%.
    With runs the list of codas is only turned, so codas in a row stay in a row."""
    out = []
    for w in tags:
        E = [d for d in D if d.whale == w]
        x = [d.coda for d in E]
        x = np.roll(x, rng.integers(len(x))) if runs else rng.permutation(x)
        out += [d._replace(coda=bool(c), speed=d.speed * (ratio * np.exp(rng.normal(0, .15)) if c and ratio < 1 else 1)) for d, c in zip(E, x)]
    return out


step = np.concatenate([(lambda v: 100 * np.log(2 * v[1:-1] / (v[:-2] + v[2:])))(np.array([d.speed for d in D if d.whale == w])) for w in tags])
print("Any descent against the one before and the one after it, 25, 50 and 75%, per cent:", np.percentile(step, [25, 50, 75]).round(1))
for runs in (False, True):
    for ratio in (1, .93, .88, .85, .8):
        V = [verdict(shuffled(ratio, runs)) == "HELD" for _ in range(500)]
        print(f"Codas {'turned' if runs else 'dealt'}, speed after a coda times {ratio}: held in {np.mean(V):.1%} of 500", flush=True)
