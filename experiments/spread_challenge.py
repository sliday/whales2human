"""Post-score checks. Run on the new windows only."""
from pathlib import Path
from statistics import median, mean
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import spread

TARGET = {5614129, 5671571, 10393838, 10452471}


def nodes(rec, pulse, offset, speed):
    wanted = np.array([pulse.x, pulse.y, offset])*speed/100000
    out = []
    grid = np.arange(-4000, 4001, 5)
    for z in (-20, -100, -250):
        for band in np.array_split(grid, 16):
            x, y = np.meshgrid(grid, band)
            radius = np.sqrt(x*x+y*y+z*z)
            ok = np.ones(x.shape, dtype=bool)
            for (a, b, c), d in zip(rec[1:], wanted):
                residual = np.sqrt((x-a)**2+(y-b)**2+(z-c)**2)-radius-d
                ok &= abs(residual) <= .005*speed
            out.append(np.column_stack((x[ok], y[ok], np.full(ok.sum(), z))))
    return np.concatenate(out)


def challenge(a, b, speed):
    if b.t not in TARGET:
        return
    x, y = a.sites, b.sites
    # A farther from Rec-B and B closer to it favor earlier arrival.
    rx, ry = np.linalg.norm(x, axis=1), np.linalg.norm(y, axis=1)
    lead = (b.t-a.t)/100000
    best = -np.inf
    for i in np.argsort(-rx):
        margins = lead+(rx[i]-ry-np.linalg.norm(y-x[i], axis=1))/speed
        best = max(best, margins.max(initial=-np.inf))
        if best > 0:
            break
    print("grid", b.t, speed, len(x), len(y), "example or best", best)


def probe(day, pos, a, b, p, check, limit):
    if p.t not in TARGET:
        return
    from types import SimpleNamespace
    w = spread.lead.fourth(a, check, limit)
    v = spread.lead.fourth(b, check, limit)
    offset = spread.lead.window(check, p.t+v, 400)[0]-p.t
    rec = pos[:, :, p.t//100000]
    for speed in (1450, 1500):
        pair = [SimpleNamespace(t=q.t, sites=nodes(rec, q, shift, speed))
                for q, shift in [(a[-1], w), (p, offset)]]
        challenge(*pair, speed)


slopes = []
for line in Path(sys.argv[2]).read_text().splitlines():
    if line.startswith("trial "):
        i, j, k, s, t, u, v, w = map(int, line.split()[2:10])
        error = w-v-(median([t-s, u-t, v-u])+v-u)/2
        change = (k-2*j+i)/4
        slopes.append((abs(change) if not error else -np.sign(error)*change)/100)
print("slope at zero per planned step", mean(slopes))
spread.geometry = probe
day = "2023-12-15"
spread.analyze(day, *spread.load(Path(sys.argv[1]), day))
