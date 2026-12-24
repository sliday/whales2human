"""Post hoc Monte Carlo precision check for the four registered S243C plants."""
import argparse
import os

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"
import numpy as np


SEED = 20261224
CASES = ("unchanged", "delete", "add", "alternating")
REGISTERED_SCORES = (-.0085, .0245, -.0180, 1.)
X = np.linspace(-1, 1, 40)
TREND = .040 * np.exp(.30 * X + .15 * X ** 2)
INDEX = np.arange(40)
# The linear fit is an orthogonal projection. Remove it from the parity
# weights rather than each window, keeping the same even-minus-odd contrast.
CENTERED = np.arange(16) - 7.5
PARITY = np.tile([1., -1.], 8) / 8
WEIGHTS = PARITY - CENTERED * ((PARITY @ CENTERED) / (CENTERED @ CENTERED))


def sequence(case, rng):
    if case == "alternating":
        gaps = TREND * np.exp(.12 * (-1) ** (INDEX + rng.integers(2)))
    else:
        gaps = TREND
    times = np.r_[0., np.cumsum(gaps)] + rng.uniform(-.001, .001, 41)
    index = rng.integers(7, 26)
    if case == "delete":
        times = np.delete(times, index)
    elif case == "add":
        time = times[index] + .4 * (times[index + 1] - times[index])
        times = np.insert(times, index + 1, time)
    return np.diff(times[:34])


def signs(gaps):
    log_gaps = np.log(gaps)
    first = log_gaps[:, :16] @ WEIGHTS
    second = -(log_gaps[:, 17:] @ WEIGHTS)
    return np.where(abs(first) <= .005, 0, np.sign(first)) * np.where(abs(second) <= .005, 0, np.sign(second))


def simulate(trials):
    rng = np.random.default_rng(SEED)
    for case in CASES:
        counts = np.zeros(3, dtype=int)
        for offset in range(0, trials, 4000):
            gaps = np.array([sequence(case, rng) for _ in range(min(4000, trials - offset))])
            accepted = gaps[np.all((gaps >= .012) & (gaps <= .100), axis=1)]
            scores = signs(accepted)
            counts += np.bincount(scores.astype(int) + 1, minlength=3)
        n = counts.sum()
        mean = (counts[2] - counts[0]) / n
        variance = ((counts[0] + counts[2]) / n - mean ** 2) * n / (n - 1)
        se = np.sqrt(variance / n)
        yield case, n, counts, mean, se


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registered-size", action="store_true", help="reproduce the four original calibration means")
    args = parser.parse_args()
    trials = 2000 if args.registered_size else 100_000
    print(f"trials per case={trials}; seed={SEED}")
    for (case, n, counts, mean, se), old in zip(simulate(trials), REGISTERED_SCORES):
        if args.registered_size and (n != trials or mean != old):
            raise ValueError(f"Original calibration did not reproduce: {case}")
        print(f"{case:11} accepted={n} switch/tie/match={tuple(map(int,counts))} "
              f"mean={mean:+.5f} mc_se={se:.5f} mc95=[{mean-1.96*se:+.5f},{mean+1.96*se:+.5f}]")


if __name__ == "__main__":
    main()
