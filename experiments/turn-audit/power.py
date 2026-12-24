"""Conditional synthetic test of the primary screen in forecast.md."""
import numpy as np
from scipy.stats import t

rng = np.random.default_rng(1916)
reps = 1000


def simulate(n, beta, degraded, common):
    def field():
        return (np.sqrt(.3)*rng.normal(size=(reps, n+60, 1))
                + np.sqrt(.7)*rng.normal(size=(reps, n+60, 12)))

    x = field()
    y = beta*x + field()
    if common:
        driver = .7*field()
        x += driver
        y += driver
    if degraded:
        x += field()
        observed = rng.random(x.shape) < .5
    else:
        observed = np.ones_like(x, dtype=bool)
    counts = observed.sum(axis=2)
    weights = observed / np.maximum(1, counts[:, :, None])

    def grouped(z):
        return (weights*z).sum(axis=2)

    xx, xy, yy = grouped(x*x), grouped(x*y), grouped(y*y)
    train = (counts[:, :60] > 0).sum(axis=1)
    # Centered residuals, unit of slope is one training SD.
    sd = np.sqrt(xx[:, :60].sum(axis=1)/train)
    slope = xy[:, :60].sum(axis=1)/(train*sd**2*1.01)
    b = slope[:, None]
    delta = (2*b*xy-b*b*xx)[:, 60:]
    size = (counts[:, 60:] > 0).sum(axis=1)
    mean = delta.sum(axis=1)/np.maximum(size, 1)
    se = np.sqrt(np.maximum(0, (delta**2).sum(axis=1) - size*mean**2)
                 / np.maximum(size*(size-1), 1))
    gain = delta.sum(axis=1)/np.maximum(yy[:, 60:].sum(axis=1), 1e-12)
    passed = (size >= 2) & (slope > 0) & (gain >= .02) & (mean > t.ppf(.975, size-1)*se)
    return passed.sum()


if __name__ == '__main__':
    for degraded in (False, True):
        print('measurement noise + loss' if degraded else 'ideal', 'passes per 1000')
        print('groups   zero  1/7  .30  common only')
        for n in (20, 60, 120):
            print(n, *(simulate(n, b, degraded, False) for b in (0., 1/7, .30)),
                  simulate(n, 0., degraded, True))
