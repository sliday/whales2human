"""Usage: python3 -I experiments/near_join_checks.py DATA_DIR [--mix | --plant] [--procs N]

Two checks of the calls in near-join-calls.csv, made before scoring. Neither prints a lag between recorded calls.

--mix adds each encounter's clicks to themselves some minutes later and counts calls that neither scene held: runs that
independent whales make by chance. A scene of n whales holds half as many chance meetings as the sum of two.
--plant hides pairs of artificial codas from two directions in the first 20 minutes of 28 October (DATA_DIR/S08C, from
beat_clicks.py --fetch --only 2017-10-28 --minutes 20) and asks whether both come back, and whether anything else does.
Needs numpy, scipy and the flac command.
"""

import argparse
import multiprocessing
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import array_codas as ac
import near_join as nj
from beat_clicks import WIRING, manifest

DAY, WIRE = "2017-10-28", WIRING["2017-10-28"]
ac.wiring = lambda stem: WIRE  # array_codas.py only knows the recordings of 19 July


def calls(c):
    return [r for r in ac.table(c) if r[5] in ("coda", "three") and r[6] <= nj.STRAY]


def mix(job):
    data, day, minutes = job
    k = np.load(data / "S08K" / f"{day}.npy", allow_pickle=False)
    zero = np.zeros(len(k))
    c = np.column_stack([k[:, 0] / 1e5, zero, k[:, 1] / 1e4, zero])
    b = c.copy()
    b[:, 0] = (b[:, 0] + 60 * minutes) % (c[-1, 0] + 1)
    name = lambda r: (round(r[0], 4), r[2])
    sort = lambda x: x[np.argsort(x[:, 0], kind="stable")]
    real = calls(c)
    old = {name(r) for r in real} | {name(r) for r in calls(sort(b))}
    new = [r[2] for r in calls(sort(np.vstack([c, b]))) if name(r) not in old]
    return len(real), sum(r[2] > 3 for r in real), len(new) / 2, sum(n > 3 for n in new) / 2


def plant(job):
    """Nine pairs in one minute, three at a time. Returns (lag, found, found) per pair, and calls that belong to nothing."""
    data, k, wave, stem, before, after = job
    rng = np.random.default_rng([k, 20261222])
    quiet = ac.audio(data, stem, before, after)
    base, out, stray = calls(ac.clicks(quiet.copy(), WIRE)[0]), [], 0
    for _ in range(3):
        x, true = quiet.copy(), []
        for t in (12, 30, 48 - 6 * rng.random()):
            lag = rng.uniform(*(nj.JOIN, nj.WAIT, nj.LATER)[rng.integers(3)])
            true.append([ac.plant(x, WIRE, wave, rng, [u])[0] for u in (t, t + lag)])
        found = calls(ac.clicks(x, WIRE)[0])
        for a, b in true:
            if abs(a[3] - b[3]) >= nj.APART:
                back = [any(abs(r[0] - q[0]) < 0.02 and abs(r[3] - q[3]) < 0.3 for r in found) for q in (a, b)]
                out.append((b[0] - a[0], *back))
        near = lambda r, q, s: abs(r[3] - q[3]) < 0.3 and r[0] < q[1] + s and r[1] > q[0] - s
        planted = [q for pair in true for q in pair]
        stray += sum(not any(near(r, q, 0.05) for q in planted) and not any(near(r, q, 0.3) for q in base) for r in found)
    return out, stray


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data", type=Path)
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--mix", action="store_true")
    mode.add_argument("--plant", action="store_true")
    ap.add_argument("--procs", type=int, default=1)
    args = ap.parse_args()
    with multiprocessing.get_context("fork").Pool(args.procs) as pool:
        if args.mix:
            for day in nj.DAYS:
                got = np.array(pool.map(mix, [(args.data, day, m) for m in (4, 7, 12, 20, 35)], chunksize=1))
                n, long, some, longer = got.mean(0)
                print(f"{day}: chance runs {some:.1f} of {n:.0f} calls ({some / n:.1%}), {longer:.1f} of {long:.0f} with four clicks or more")
            return
        stems = [stem for stem, *_ in manifest()[DAY][:20]]
        wave = next(w for w in pool.starmap(ac.template, [(args.data, s) for s in stems[:16]]) if w is not None)
        jobs = [(args.data, k, wave, *x) for k, x in enumerate(ac.neighbours(stems))]
        done = pool.map(plant, jobs, chunksize=1)
    rows = np.array([r for out, _ in done for r in out], float)
    print(f"{2 * len(rows)} planted calls, {rows[:, 1:].mean():.1%} found; calls that belong to nothing: {sum(s for _, s in done)}")
    for lo, hi in (nj.JOIN, nj.WAIT, nj.LATER):
        m = (rows[:, 0] >= lo) & (rows[:, 0] < hi)
        print(f"  {lo:g}-{hi:g} s apart: both found in {rows[m, 1:].all(1).mean():.1%} of {m.sum()} pairs")


if __name__ == "__main__":
    main()
