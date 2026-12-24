"""What was looked at before the plan: counts, and the rule on shuffled starts. No true pair of coda and start is used.

python3 -I blind.py HERE page68.svg clall.txt"""
import sys

sys.path.insert(0, sys.argv[1])
import numpy as np
from descents import score, tail
from drawing import collect
from score import verdict

D = collect(sys.argv[2], sys.argv[3])
rng = np.random.default_rng(20261223)
print(len(D), "descents,", sum(bool(d.codas) for d in D), "with a coda below the surface")
print("codas by depth, 22 50 100 150 200 300 m and deeper:", np.histogram([c for d in D for c in d.codas], [22, 50, 100, 150, 200, 300, 2000])[0])
print("starts of hunting, 10 25 50 75 90%:", np.percentile([d.onset for d in D], [10, 25, 50, 75, 90]).round().astype(int), "without a start:", sum(np.isinf(d.onset) for d in D))


def shuffled():
    """Starts change places among the descents of one whale."""
    out = list(D)
    for w in sorted({d.whale for d in D}):
        i = [j for j, d in enumerate(D) if d.whale == w]
        for a, b in zip(i, rng.permutation(i)):
            out[a] = D[a]._replace(onset=D[b].onset)
    return out


def planted(E, share):
    """In this share of descents with codas the hunt starts 4 to 30 m below the deepest one."""
    return [d._replace(onset=max(d.codas) + rng.uniform(4, 30)) if d.codas and rng.random() < share else d for d in E]


for name, share in (("no tie", 0), ("tie in 1 of 2 descents with codas", .5), ("tie in 2 of 3", 2 / 3), ("tie in 4 of 5", .8)):
    T, V = [], []
    for _ in range(500):
        E = planted(shuffled(), share)
        T.append(tail(score(E))[:2])
        V.append(verdict(E) == "HELD")
    seen, want = np.mean(T, 0)
    print(f"{name}: seen {seen:.1f}, expected {want:.1f}, held in {np.mean(V):.1%} of 500")
