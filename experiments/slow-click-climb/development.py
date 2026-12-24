"""Where the rule was chosen: the 16 whole-record pages of 2016 and 2017.

python3 -I development.py HERE FOLDER_WITH_SVG"""
import sys

sys.path.insert(0, sys.argv[1])
import numpy as np
from plots import read
from rule import DEEP, SPEED, cases, hunts, report, score, seconds, state

PAGES = dict(zip("sw16_126a sw16_130a sw16_131a sw16_134a sw16_134b sw16_135a sw16_136a sw17_179a sw17_180a sw17_182a sw17_182b sw17_184a sw17_186a sw17_186b sw17_188a sw17_191a".split(),
                 (2, 12, 22, 28, 34, 46, 58, 70, 80, 92, 108, 120, 130, 146, 158, 172)))


def climbs(page):
    """Seconds of each dive at which a slow click would count."""
    (t, z, k, hole), rise = seconds(page), state(page)[0]
    every = [np.arange(c + 1, b) for a, b, c, own in hunts(page)]
    return [t[m] for m in (m[(z[m] >= DEEP) & (rise[m] >= SPEED)] for m in every) if len(m)]


if __name__ == "__main__":
    pages = {w: read(f"{sys.argv[2]}/{n}.svg") for w, n in PAGES.items()}
    C, s = report(pages)
    rng, own, low = np.random.default_rng(1), {w: sum(c.whale == w for c in C) for w in pages}, []
    M = {w: climbs(p) for w, p in pages.items()}
    for i in range(500):
        fake = []
        for w, p in pages.items():
            x = sorted(rng.choice(M[w][j]) for j in rng.choice(len(M[w]), own[w], replace=False))
            fake += cases(w, dict(p, marks=dict(p["marks"], slow=np.array([(y, 0) for y in x]).reshape(-1, 2))))
        low.append(score(fake, draws=2000, seed=i)["p"] < .05)
    print(f"\nrandom moments of random climbs in place of the slow clicks: chance below .05 in {np.mean(low):.1%} of 500 runs")
    effect = s["seen"] - s["others"]
    for part in (1, .7, .5):
        won = []
        for i in range(500):
            D = [c._replace(whale=n, seen=c.seen - [(1 - part) * effect, 0, 0]) for n, w in enumerate(rng.choice(list(pages), 13)) for c in C if c.whale == w]
            r = score(D, draws=2000, seed=i)
            won.append(bool(r) and r["cases"] >= 10 and r["whales"] >= 3 and r["p"] < .05 and r["without"] > 0)
        print(f"13 whales drawn from these 16, {part:.0%} of the difference: the rule holds in {np.mean(won):.0%} of 500 runs")
