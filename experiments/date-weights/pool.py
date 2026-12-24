"""Put dates together by how much each of them can tell.

  pool.py TABLE.csv     columns date, estimate, se. Prints the equal mean, the weighted one and each date
  pool.py --self-check  needs no data

Every date has its own true effect, drawn around a common mean with spread tau, and a known standard error.
A date weighs 1 / (se^2 + tau^2). If the dates agree, a date with many cases counts more. If they truly
differ, tau grows and the weights become equal. This is the usual random-effects model: tau by restricted
maximum likelihood, the interval by Hartung and Knapp, never narrower than the plain one. With seven very unequal
dates the 95% interval holds the truth in 99% of tries if the dates agree and in 92% if they differ. Needs numpy, scipy.
"""
import csv
import sys

import numpy as np
from scipy.stats import t as student


def pool(estimate, se):
    """Over the last axis: mean, its standard error, tau and the share of weight of each date."""
    g, v = np.broadcast_arrays(np.asarray(estimate, float), np.asarray(se, float) ** 2)
    k = g.shape[-1]

    def at(tau2):
        """Weights, their sum, the mean, and whether the restricted likelihood still rises with tau^2."""
        w = 1 / (v + tau2)
        total = w.sum(-1, keepdims=True)
        mean = (w * g).sum(-1, keepdims=True) / total
        return w, total, mean, (w ** 2 * ((g - mean) ** 2 + 1 / total)).sum(-1, keepdims=True) > total

    top, tau2, ratio = 3 * ((g - g.mean(-1, keepdims=True)) ** 2).sum(-1, keepdims=True), 0., 1.8
    for power in range(24, -1, -1):                 # the largest step at which it still rises, else tau is 0
        here = top * ratio ** -power
        tau2 = np.where(at(here)[3], here, tau2)
    for power in range(1, 31):                      # then halve the last step
        here = tau2 * ratio ** (.5 ** power)
        tau2 = np.where(at(here)[3], here, tau2)
    w, total, mean, _ = at(tau2)
    spread = np.maximum((w * (g - mean) ** 2).sum(-1) / (k - 1), 1)
    return mean[..., 0], np.sqrt(spread / total[..., 0]), np.sqrt(tau2[..., 0]), w / total


def interval(mean, se, k, level=.95):
    half = student.ppf((1 + level) / 2, k - 1) * se
    return mean - half, mean + half


def shrunk(estimate, se, mean, tau):
    """Best guess for each date: its own value pulled towards the common mean, more so if it is uncertain."""
    pull = se ** 2 / (se ** 2 + tau ** 2)
    return pull * mean + (1 - pull) * estimate


def by_kind(cells):
    """Reactions to several kinds of coda. cells: for each kind its dates, how much each date can tell, the estimates
    (dates x draws x measures, the real one first, then draws with the link broken) and the spread of the outcome.
    Returns the standard errors, with one factor for all dates and kinds, so that a small date cannot look certain by luck,
    and, for equal and for weighted dates, the sum over kinds of squared z for each draw and measure."""
    factor = sum((r[:, None] ** 2 * b[:, 1:].var(1) / v).sum(0) for _, r, b, v in cells.values()) / sum(r.sum() for _, r, _, _ in cells.values())
    cells, out = {q: (d, b, np.sqrt(factor * v / r[:, None])) for q, (d, r, b, v) in cells.items()}, []
    for weighted in (False, True):
        total = 0
        for _, b, se in cells.values():
            b = np.moveaxis(b, 0, -1)
            m = pool(b, se.T)[0] if weighted else b.mean(-1)
            total = total + ((m - m[1:].mean(0)) / m[1:].std(0)) ** 2
        out.append(total)
    return cells, out


def report(dates, g, se, unit="", form="{:+.4f}"):
    g, se = np.asarray(g, float), np.asarray(se, float)
    mean, err, tau, share = pool(g, se)
    lo, hi = interval(mean, err, len(g))
    f = form.format
    print(f"  equal dates {f(g.mean())}, weighted {f(mean)} (95% {f(lo)} to {f(hi)}){unit}; dates differ by SD {tau:.4f}")
    for d, a, b, c, q in zip(dates, g, se, share, shrunk(g, se, mean, tau)):
        rest = np.array([x != d for x in dates])
        print(f"    {d}  {f(a)} ± {b:.4f}  weight {c:4.0%}  pulled to {f(q)}  without it {f(pool(g[rest], se[rest])[0])}")
    return mean, lo, hi, tau


def self_check():
    rng = np.random.default_rng(0)
    m, e, tau, share = pool([1., 2., 3.], [.5, .5, .5])
    assert np.isclose(m, 2) and np.allclose(share, 1 / 3)                       # equal errors, equal weights
    m, e, tau, share = pool([1., 1.1, .9, 5.], [.01, .01, .01, 100.])
    assert share[3] < 1e-3 and abs(m - 1) < .06                                 # a date that knows nothing is ignored
    se = np.array([.1, .15, .2, .3, .5, .7, 1.])
    for tau in (0., .3):                                                       # known truth: right on average, right coverage
        g = 1 + tau * rng.normal(size=(20000, 7)) + se * rng.normal(size=(20000, 7))
        m, e, got, _ = pool(g, se)
        lo, hi = interval(m, e, 7)
        hit = np.mean((lo < 1) & (hi > 1))
        print(f"  true spread {tau}: mean {m.mean():.3f}, SD {m.std():.3f} against {g.mean(1).std():.3f} for equal dates, "
              f"the 95% interval holds the truth in {hit:.1%}")
        assert abs(m.mean() - 1) < .01 and m.std() < g.mean(1).std() and hit > .9
    print("self-check passed")


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] == "--help":
        print(__doc__)
        sys.exit("--help" not in sys.argv)
    if sys.argv[1:] == ["--self-check"]:
        self_check()
    else:
        with open(sys.argv[1], encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
        report([r["date"] for r in rows], *(np.array([float(r[c]) for r in rows]) for c in ("estimate", "se")))
