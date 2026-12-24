"""Check 8 of plan.md: does leaving out the ends in rising noise lower the excess more than leaving out as many ends at random?

    python3 atrandom.py DATA noise.csv SITE [SITE ...]"""
import csv
import sys

import numpy as np

import joint_silence as js

DRAWS, DEALS = 1000, 400


def tracks(F, noise):
    """one entry for each row of noise.csv, which keeps the order of the tracks: (file, track), end, day, near end, noise up by 3 dB"""
    rows, out = list(csv.DictReader(open(noise))), []
    for f, (day, x, y, z) in enumerate(F):
        i, j = np.triu_indices(len(x), 1)
        ok = (abs(z[i] - z[j]) >= js.APART) & (np.minimum(y[i], y[j]) - np.maximum(x[i], x[j]) >= js.SHARED)
        near = ok & (abs(y[i] - y[j]) <= js.NEAR)
        for k in sorted(set(i[ok]) | set(j[ok])):
            q, n = rows[len(out)], k in set(i[near]) | set(j[near])
            assert abs(js.start(q["file"][5:-5]) + float(q["end"]) - y[k]) < 1 and q["day"] == day and (q["near"] == "1") == n
            out.append(((f, k), y[k], day, n, float(q["after"]) - float(q["before"]) >= 3))
    assert len(out) == len(rows)
    return out


def without(F, gone, deals):
    G = []
    for f, (day, x, y, z) in enumerate(F):
        k = np.array([(f, v) not in gone for v in range(len(x))])
        if k.sum() > 1:
            G.append((day, x[k], y[k], z[k]))
    return js.result(*js.tables(G, [f[2] for f in G], deals=deals)[1:], draws=2)[0]


def main(data, noise, sites):
    F, _ = js.load(data, sites)
    Q = tracks(F, noise)
    near, other, loud = [q[0] for q in Q if q[3]], [q[0] for q in Q if not q[3]], [q for q in Q if q[4]]
    a, b = sum(q[3] for q in loud), sum(not q[3] for q in loud)
    t = sorted(q[1] for q in loud)
    print(f"{len(loud)} ends in rising noise, {a} of them with a near end: {1 + sum(v - u > js.NEAR for u, v in zip(t, t[1:]))} moments more than 5 minutes apart, {len({q[2] for q in loud})} days")
    real = without(F, {q[0] for q in loud}, js.DEALS)
    print(f"nothing left out: {without(F, set(), js.DEALS):+.1f} in 100")
    print(f"these {len(loud)} left out: {real:+.1f} in 100")
    rng = np.random.default_rng(1)
    pick = lambda T, k: {T[i] for i in rng.choice(len(T), k, replace=False)}
    E = np.array([without(F, pick(near, a) | pick(other, b), DEALS) for _ in range(DRAWS)])
    lo, mid, hi = np.percentile(E, [2.5, 50, 97.5])
    print(f"{a} random ends with a near end and {b} random others left out, {DRAWS} times: middle {mid:+.1f}, 95% {lo:+.1f} to {hi:+.1f}, at or below the real one in {np.mean(E <= real):.0%}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
