"""Reviewer's check of both pace measures on sound without any rhythm: python3 -I check_noise.py  (numpy, scipy; half a minute)

Short random sounds of 10 to 22 dB at random times in white noise, 150 pieces of 20 s for each rate.
sound.pace and second.repeat are the study's own programs, which are what is tested here."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np                                                              # noqa: E402
import second as Z                                                              # noqa: E402
import sound as S                                                               # noqa: E402

rng = np.random.default_rng(3)
loud = lambda f: np.sqrt(np.convolve(f ** 2, np.ones(30) / 30, "same"))


def piece(rate):
    x = rng.normal(size=20 * S.SR)
    s = np.sqrt(np.median(loud(S.sosfiltfilt(S.SOS, x))[::10] ** 2))
    for t in rng.uniform(0, 19.9, rng.poisson(rate * 20)):
        f = np.zeros(400)
        f[100:160] = rng.normal(size=60) * np.exp(-np.arange(60) / 15)
        f = S.sosfiltfilt(S.SOS, f)
        a = int(t * S.SR)
        x[a:a + 400] += s * 10 ** (rng.uniform(10, 22) / 20) * f / loud(f).max()
    return x


print("random sounds a second | sounds found in 20 s | first measure gives a pace | second: height 6 or more | 10 or more")
for rate in (.7, 1, 1.5, 2, 3, 5):
    X = [piece(rate) for _ in range(150)]
    p = [S.pace(x) for x in X]
    h = np.array([Z.repeat(x)[1] for x in X])
    print(f"{rate:4.1f}  {np.median([q[1] for q in p]):4.0f}  {np.mean([q[0] is not None for q in p]):.2f}  {np.mean(h >= 6):.2f}  {np.mean(h >= 10):.2f}")
