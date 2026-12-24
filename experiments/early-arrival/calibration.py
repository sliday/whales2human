"""Decompose the full update and ask whether a common smaller step could suffice."""

import numpy as np
from scipy.special import expit


def decomposition(data):
    ans = {}
    for day in np.unique(data["dates"]):
        rows = data["dates"] == day
        y = data["ym"][rows]
        p = expit(data["may_before"][rows])
        q = expit(data["may_after"][rows])
        g = (p - y) ** 2 - (q - y) ** 2
        m = data["test"][rows, -1] == 1
        error = y[m] - p[m]
        step = q[m] - p[m]
        constant = (2 * step.mean() * error.mean() - step.mean() ** 2) * m.mean()
        z = step - step.mean()
        centered = np.sum(2 * z * (error - error.mean()) - z * z) / len(p)
        other = g[~m].sum() / len(p)
        assert abs(constant + centered + other - g.mean()) < 1e-12
        ans[day] = dict(
            n=len(y),
            exposed=int(m.sum()),
            hits=int(y[m].sum()),
            mean_before=p[m].mean(),
            mean_after=q[m].mean(),
            rate=y[m].mean(),
            mean_term=constant,
            centered=centered,
            unexposed=other,
            full=g.mean(),
            linear=2 * (q - p) @ (y - p) / len(y),
            quadratic=np.mean((q - p) ** 2),
        )
    return ans


def shrink(rows):
    # A and B are sums, so a change in a clip's eligible ticks does not
    # change the sign test. A/B is the positive zero, not the optimum.
    assert sum(r[:, 5].min() for r in rows) > 0

    def choose(lam):
        data = np.array([r[np.argmin(r[:, 4] - lam * r[:, 5])] for r in rows])
        return data[:, 4:6].sum(axis=0)

    a, b = choose(0)
    slope = a
    for _ in range(50):
        c = a / b
        a, b = choose(c)
        if abs(a - c * b) < 1e-10:
            break
    assert abs(a - c * b) < 1e-10
    # Fewest additions admitting a nonpositive slope, keeping their role counts.
    dp = {0: (0.0, 0, 0)}
    for r in rows:
        nxt = {}
        for k, (prev, na, nb) in dp.items():
            for v in r:
                key = k + int(v[6] + v[7])
                choice = (prev + v[4], na + int(v[6]), nb + int(v[7]))
                if key not in nxt or choice < nxt[key]:
                    nxt[key] = choice
        dp = nxt
    assert abs(min(v[0] for v in dp.values()) - slope) < 1e-10
    failed = [k for k, v in dp.items() if v[0] <= 0]
    result = dict(
        min_linear_sum=slope, min_zero=c, fails_all_positive_steps=bool(slope <= 0)
    )
    if failed:
        k = min(failed)
        v, na, nb = dp[k]
        result["witness"] = dict(additions=k, A=na, B=nb, linear_sum=v)
    return result
