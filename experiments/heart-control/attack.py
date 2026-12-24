"""After the vote. Usage: python3 -I attack.py bw180905_53_400hz.rda bw180905_53_10hz.rda bw180905_53_elg.rda S06_DIR

1. Luck: the true rates dealt anew among the stretches. 2. How strong is the push against its surroundings, here and in resting sperm whales?
3. Noise of a sperm whale tag that floats up alone is added to the blue whale, sample by sample. 4. The same noise by itself.
"""
import contextlib
import io
import pathlib
import runpy
import sys

import numpy as np

here = pathlib.Path(__file__).resolve().parent
argv, folder = sys.argv[:], sys.argv[4]
sys.argv = [*argv[:4], "--truth"]
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(str(here / "score.py"))
heart, slow, parts, truth = (g[k] for k in ("heart", "slow", "parts", "truth"))
off = g["imp"](here.parent / "sleeping-heart" / "offwhale.py", "offwhale")
rng = np.random.default_rng(2)
s0 = slow["dt"][0]
B = np.nan_to_num(np.asarray(slow["aw"]).reshape(3, -1).T)
X = [B[int((a - s0) * 10):int((b - s0) * 10)] for a, b in parts]
ok = np.isfinite(truth[:, 0])
rate = 60 / truth[ok, 0]
X = [x for x, k in zip(X, ok) if k]
read = lambda x: 60 / heart.beat(heart.envelope(heart.band(x, 10.), 10.), 10.)[1]
r = np.array([read(x) for x in X])
hit = lambda a, b: np.mean(np.abs((60 / a) / (60 / b) - 1) < .1)
null = np.array([hit(r, rng.permutation(rate)) for _ in range(20000)])
ranks = lambda v: np.argsort(np.argsort(v))
print(f"1. within 10% {100 * hit(r, rate):.0f}%; with the true rates dealt anew {100 * null.mean():.0f}% (highest of 20,000 {100 * null.max():.0f}%), p {(1 + (null >= hit(r, rate)).sum()) / 20001:.5f}; rank correlation of the two rates {np.corrcoef(ranks(r), ranks(rate))[0, 1]:+.2f}")
size = lambda x: 1000 * np.median(np.linalg.norm(heart.band(x, 10.), axis=1))
top = lambda x: 1000 * np.quantile(np.linalg.norm(heart.band(x, 10.), axis=1), .95)
print(f"2. blue whale: usual movement 1 to 4.6 Hz {np.median([size(x) for x in X]):.2f} thousandths of g, strongest 5% {np.median([top(x) for x in X]):.2f}")
for tag, rests in {**heart.SEEN, **heart.HELD}.items():
    fs, A, _ = heart.load(folder, tag)
    q = [A[int((a + 60) * fs):int((a + d - 60) * fs)] for a, d in rests]
    print(f"      {tag} at rest: {np.median([size(x) for x in q]):.2f}, {np.median([top(x) for x in q]):.2f}")
noise = []
for f in sorted(pathlib.Path(folder).glob("sw*prh10.mat")):
    tag = f.name[:9]
    fs, A, p = heart.load(folder, tag)
    rise = off.final_rise(p, A, fs)
    if rise:
        noise.append(A[int((rise[0] + 120) * fs):int((rise[1] - 120) * fs)])
draw = lambda n: (lambda z, i: z[i:i + n])(*(lambda z: (z, rng.integers(len(z) - n)))(noise[rng.integers(len(noise))]))
unit = np.median([size(z) for z in noise])
print(f"3. {len(noise)} bare tags, usual movement {unit:.2f}")
for level in (.25, .5, 1, 2):
    v = [hit(np.array([read(x + level / unit * draw(len(x))) for x in X]), rate) for _ in range(10)]
    print(f"      noise of {level} thousandths of g added: within 10% in {100 * np.mean(v):.0f}% of the stretches")
v = [hit(np.array([read(draw(len(x))) for x in X]), rate) for _ in range(20)]
print(f"4. the noise by itself: within 10% of the true rate in {100 * np.mean(v):.0f}%")
