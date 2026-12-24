"""After the vote: how does the rate move through a breath hold, in the resting blue whale and in resting sperm whales?

Usage: python3 -I course.py bw180905_53_400hz.rda bw180905_53_10hz.rda bw180905_53_elg.rda S06_DIR
Blue whale: the true rates of the still stretches of each dive, first against last. Sperm whales: the method of T-1773 on the first and the last
quarter of each long rest, without the first and last minute.
"""
import contextlib
import io
import pathlib
import runpy
import sys

import numpy as np

here = pathlib.Path(__file__).resolve().parent
folder = sys.argv[4]
sys.argv = [*sys.argv[:4], "--truth"]
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(str(here / "score.py"))
heart, calm, truth, parts = (g[k] for k in ("heart", "calm", "truth", "parts"))
rng = np.random.default_rng(1)
dive = {a: int(d) for a, d in zip(calm["start"], calm["dive"])}
D = {}
for (a, b), (gap, _) in zip(parts, truth):
    if np.isfinite(gap):
        D.setdefault(dive[a], []).append((a, 60 / gap))
r = []
for d, v in sorted(D.items()):
    if len(v) >= 2:
        r.append(np.log(v[-1][1] / v[0][1]))
        print(f"blue whale, dive {d}: " + " ".join(f"{x:.1f}" for _, x in v))
r = np.array(r)
z = r[rng.integers(len(r), size=(4000, len(r)))].mean(1)
print(f"blue whale: last stretch against the first x{np.exp(r.mean()):.2f} (95% over dives x{np.exp(np.quantile(z, .025)):.2f} to x{np.exp(np.quantile(z, .975)):.2f}), faster in {(r > 0).sum()} of {len(r)} dives")
v = {}
for tag, rests in {**heart.SEEN, **heart.HELD}.items():
    fs, A, _ = heart.load(folder, tag)
    for a, d in rests:
        x = A[int((a + 60) * fs):int((a + d - 60) * fs)]
        n = len(x) // 4
        p, q = (60 / heart.beat(heart.envelope(heart.band(y, fs), fs), fs)[1] for y in (x[:n], x[-n:]))
        v.setdefault(tag, []).append(np.log(q / p))  # every rest counts: a first version left out changes beyond x1.43, where the blue whale lies
spent = {k: x for k, x in v.items() if not k.startswith("sw15_100")}
for word, u in (("", v), (", without 10 April 2015, a date already scored in this project", spent)):
    m = np.concatenate(list(u.values()))
    t = np.array([np.mean(x) for x in u.values()])
    z = t[rng.integers(len(t), size=(4000, len(t)))].mean(1)
    print(f"sperm whales{word}: last quarter of a rest against the first x{np.exp(t.mean()):.2f} (95% over tags x{np.exp(np.quantile(z, .025)):.2f} to x{np.exp(np.quantile(z, .975)):.2f}), faster in {(m > 0).sum()} of {len(m)} rests")
