"""Checks chosen after the score.  python3 -I experiments/coda-hush/after.py D

1. Pauses cut into the click tables themselves, then tracker, scorer and moves again: would we have seen a reaction?
2. Moved codas may land near real ones. Leave such comparison pairs out.
3. Does the listener make a coda of its own in the 12 s after the call?
"""
import multiprocessing
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as S  # noqa: E402
import hawaii_coda_effect as hc  # noqa: E402

FORK = multiprocessing.get_context("fork")
D = Path(sys.argv[1])
RECS = S.load(D)
PATHS = {p.stem: p for d in ("S08K", "coda") for p in (D / d).glob("20*.npy")}


def pairs(r, move):
    for a, b, way in r["calls"]:
        a, b = a + move, b + move
        if b + S.AFTER + 12 > r["end"]:
            continue
        for k in np.flatnonzero((r["lo"] <= a - S.BEFORE) & (r["hi"] >= a - 4)):
            w = S.outcome(r["tracks"][k], a, b, way)
            if w:
                yield a, b, r["tracks"][k], w


def planted(job):
    """Every recording's codas moved once. A share of the listeners is silenced 0.3 to 2 s after the coda for 4.5 to 8 s."""
    share, seed = job
    rng, out = np.random.default_rng((S.SEED, 99, seed)), []
    for r in RECS:
        move = rng.uniform(*S.MOVE) * rng.choice([-1, 1])
        time, delay = hc.read(PATHS[r["name"]])
        keep = np.ones(len(time), bool)
        for a, b, B, w in pairs(r, move):
            if rng.random() < share:
                lo = b + rng.uniform(0.3, 2)
                hi = lo + rng.uniform(4.5, 8)
                for t in B.t[(B.t > lo) & (B.t < hi)]:
                    keep[np.abs(time - t) < 1e-7] = False
        T = hc.tracks(time[keep], delay[keep])
        new = dict(r, tracks=T, lo=np.array([x.t[0] for x in T]), hi=np.array([x.t[-1] for x in T]))
        out.append(S.count(new, r["calls"], move))
    enc = sorted({r["enc"] for r in RECS})
    return np.array([np.sum([o for o, r in zip(out, RECS) if r["enc"] == e], 0) for e in enc], float)


def clean(seed):
    """Comparison pairs with no real coda from 15 s before to 6 s after the moved one."""
    rng, out = np.random.default_rng((S.SEED, max(seed, 0))), []
    for r in RECS:
        move = 0.0 if seed < 0 else rng.uniform(*S.MOVE) * rng.choice([-1, 1])
        at, n = np.array([c[0] for c in r["calls"]]), [0, 0, 0, 0]
        for a, b, B, w in pairs(r, move):
            if seed >= 0 and ((at > a - 15) & (at < b + 6)).any():
                continue
            n[0] += w == "pause"
            n[1] += w == "loss"
            n[2] += 1
        out.append(n)
    enc = sorted({r["enc"] for r in RECS})
    return np.array([np.sum([o for o, r in zip(out, RECS) if r["enc"] == e], 0) for e in enc], float)


if __name__ == "__main__":
    with FORK.Pool(4) as pool:
        _, null = S.run(RECS, "calls", range(999), 4)
        print("1. pauses cut into the click tables, 24 trials each")
        for share in (0.0, 0.05, 0.1, 0.2):
            got = [S.verdict(x, null) for x in pool.map(planted, [(share, k) for k in range(24)], chunksize=1)]
            x = np.array([v["x"] for v in got])
            print(f"   {share:.0%} of listeners silenced: excess {x.mean():+.3f} (SD {x.std():.3f}); p <= .05 upwards in "
                  f"{sum(v['p'] <= .05 and v['x'] > 0 for v in got)} of 24; interval above zero in {sum(v['half'] < v['x'] for v in got)}", flush=True)
        raw = np.array(pool.map(clean, range(-1, 999), chunksize=8))
    v = S.verdict(raw[0], raw[1:])
    print(f"2. without comparison moments near a real coda: {raw[1:, :, 2].sum(1).mean():.0f} pairs per move, expected "
          f"{v['base']:.4f}, excess {v['x']:+.4f} ± {v['half']:.4f}, p {v['p']:.3f}")
    own = lambda r, a, b, B: any(b < c[0] < b + 12 and abs(c[2] - np.median(B.z[(B.t > a - 15) & (B.t < a)])) < 0.5 for c in r["calls"])
    rows = [(w, own(r, a, b, B)) for r in RECS for a, b, B, w in pairs(r, 0.0)]
    for w in S.KINDS:
        print(f"3. {w}: a coda from the listener's own direction (0.5 ms) within 12 s in {sum(o for k, o in rows if k == w)} of {sum(k == w for k, o in rows)}")
