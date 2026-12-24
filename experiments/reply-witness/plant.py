"""Post hoc toy experiment. Run with python3 -I plant.py (NumPy and SciPy).

A record has windows (0,2], (1,3], (2,4]. The only impossible pattern for
point starts is 010. The third view clears that middle hit, a sensitivity.
The last two views add a known start at 1.5 s to half the X=+1 records.
An unmasked association then need not be a change in random arrivals.
Only the toy has this known exogenous mask and matched record structure.
"""
import numpy as np
from scipy.special import expit, logit
from scipy.stats import binom, binomtest

PAIRS, BATCH, RUNS = 96, 1000, 10
VIEWS = ("timeline", "independent", "cleared", "forced", "masked")


def impossible(y):
    return ~y[..., 0] & y[..., 1] & ~y[..., 2]


def detect(values):
    """Equal record weights. Independent fair signs under pair exchangeability."""
    delta = values[..., 1] - values[..., 0]
    wins = (delta > 0).sum(axis=1)
    decisive = (delta != 0).sum(axis=1)
    return (binom.sf(wins - 1, decisive, .5) <= .05).sum()  # all ties give p=1


def run(b):
    rng = np.random.Generator(np.random.PCG64([429, 2691, b]))
    eta = np.log(2) * b * np.array([-1., 1.])
    p = expit(eta)
    # Each two-cell window is empty with probability exp(-2*rate) = 1-p.
    rate = np.logaddexp(0, eta) / 2
    risks = np.zeros((len(VIEWS), 2))
    detections = np.zeros(len(VIEWS), dtype=int)
    impossible_count = 0
    for _ in range(RUNS):
        cell = rng.poisson(rate[:, None], (BATCH, PAIRS, 2, 4)) > 0
        timeline = cell[..., :-1] | cell[..., 1:]
        assert not impossible(timeline).any()
        separate = rng.random(timeline.shape) < p[:, None]
        bad = impossible(separate)
        impossible_count += bad.sum()
        cleared = separate.copy()
        cleared[..., 1] &= ~bad
        assert not impossible(cleared).any()

        # The witness is fixed independently of random starts. On affected
        # pairs retain only window 3 in BOTH records for the masked contrast.
        forced = timeline.copy()
        forced[:, :PAIRS//2, 1, :2] = True
        assert not impossible(forced).any()
        masked = forced.mean(axis=-1)
        masked[:, :PAIRS//2] = forced[:, :PAIRS//2, :, 2]
        means = [y.mean(axis=-1) for y in (timeline, separate, cleared, forced)]
        for j, values in enumerate([*means, masked]):
            risks[j] += values.mean(axis=(0, 1)) / RUNS
            detections[j] += detect(values)

    n = RUNS * BATCH
    expected = (p * (1 - p)**2).mean()
    print(f"beta={b}*log(2), {n} panels, {PAIRS} pairs each")
    print(f"010: timeline 0, independent {impossible_count}/{2*PAIRS*n} "
          f"(expected fraction {expected:.6f})")
    print("view           risk-   risk+   slope   positive    simultaneous 95% CI")
    for name, risk, hits in zip(VIEWS, risks, detections):
        slope = (logit(risk[1]) - logit(risk[0])) / 2  # pooled risks
        ci = binomtest(hits, n).proportion_ci(1 - .05 / (2 * len(VIEWS)), method="exact")
        print(f"{name:12} {risk[0]:.5f} {risk[1]:.5f} {slope:+.5f} "
              f"{hits:5}/{n}    [{ci.low:.5f}, {ci.high:.5f}]")


if __name__ == "__main__":
    for setting in (0, 1):
        run(setting)
