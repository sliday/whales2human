"""Made-up tracks in the format of section 1. No real data goes in.
python made_up.py OUT.txt SEED N1 N2 N3 [coarse] [short]
short: tracks a fifth as long, spread over 3 hours, for timing at the size of the real file.
coarse: clicks on a 5 ms grid and directions on a 0.05 ms grid, so that exact ties are common."""
import sys

import numpy as np


def make(path, seed, sizes, coarse=False, hours=0.7, scale=1.0):
    rng = np.random.default_rng(seed)
    grid, dgrid = (500, 1000) if coarse else (1, 1)
    with open(path, "w") as fh:
        for day, n in zip(("20170716", "20170918", "20171028"), sizes):
            for j in range(n):
                length = scale * float(rng.choice([20, 60, 200, 500, 900])) * rng.uniform(0.5, 1.5)
                t0 = rng.uniform(0, hours * 3600)
                pace, slow = rng.uniform(0.35, 1.3), rng.uniform(0, 7)
                noise = rng.choice([0.002, 0.01, 0.03, 0.08])
                t, ticks = t0, [round(t0 * 1e5 / grid) * grid]
                while t < t0 + length:
                    step = pace * (1 + 0.15 * np.sin(t / 25 + slow)) * np.exp(noise * rng.normal())
                    q = rng.random()
                    if q < 0.05:
                        step *= rng.integers(2, 8)          # missed clicks
                    elif q < 0.07:
                        step *= rng.uniform(0.3, 1.7)
                    t += step
                    ticks.append(max(round(t * 1e5 / grid) * grid, ticks[-1] + grid))
                steps = [ticks[0]] + list(np.diff(ticks))
                b0 = int(ticks[0] // 1_000_000)
                nb = int(ticks[-1] // 1_000_000) - b0 + 1
                way = np.cumsum(rng.normal(0, 0.15, nb)) + rng.uniform(-3, 3)
                dirs = ["-" if rng.random() < 0.2 else str(int(round(z * 20000 / dgrid) * dgrid)) for z in way]
                print(day, j + 1, *map(int, steps), "|", b0, *dirs, file=fh)


if __name__ == "__main__":
    size = {"hours": 3.0, "scale": 0.2} if "short" in sys.argv[6:] else {}
    make(sys.argv[1], int(sys.argv[2]), [int(q) for q in sys.argv[3:6]], "coarse" in sys.argv[6:], **size)
