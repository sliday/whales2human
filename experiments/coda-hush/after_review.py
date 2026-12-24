"""Checks asked for in review, chosen after the score.  python3 -I experiments/coda-hush/after_review.py D

D as for score.py; the added recordings (S08K/mix) are not needed. Every line repeats the primary score, 999 moves.
1. "Regular" judged without any click after t0. score.py takes the flag from #1171's tracker, whose median window of
   eleven intervals reaches up to five intervals past t0. cut: the same window without the intervals that end after t0.
   trailing: the median of an interval and the five before it.
2. Tracks of fewer than 18 clicks are dropped by the tracker, and that count includes clicks after t0. Here 9 are enough.
3. One move for all recordings of an encounter, instead of one for each recording.
4. Which encounters carry the interval.
5. Listeners that may be an echo: at least 80% of the clicks in their last 15 s repeat another track at one lag. The
   screen is tried on made-up echoes: each listener's own clicks 0.4 s later, 0.3 ms of jitter, one in ten missing.
6. The controls and the forecast, with the flags of "cut". The added recordings are not repeated.
"""
import multiprocessing
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as S  # noqa: E402
import beat_pace as bp  # noqa: E402
import hawaii_coda_effect as hc  # noqa: E402

FORK = multiprocessing.get_context("fork")
D, MOVES = Path(sys.argv[1]), 999


def flags(B, a, i, how):
    """Regular intervals among B.x[a : i - 1], all of which end before click i."""
    if how == "trailing":
        if not hasattr(B, "past"):
            m = np.array([np.median(B.x[max(0, k - 5) : k + 1]) for k in range(len(B.x))])
            B.past = regular(B.x, m)
        return B.past[a : i - 1]
    ok = B.ok[a : i - 1].copy()  # only the last five windows reach past t0
    late = np.arange(max(a, i - 6), i - 1)
    ok[late - a] = regular(B.x[late], np.array([np.median(B.x[max(0, k - 5) : min(k + 6, i - 1)]) for k in late]))
    return ok


def regular(x, m):
    return (np.abs(x / m - 1) < bp.REGULAR) & (m > bp.PACE[0]) & (m < bp.PACE[1])


def outcome(B, t0, t1, way, how):
    """score.outcome with the flags taken from intervals that end before t0. The history reaches back past the 15 s."""
    if how is None:
        return S.outcome(B, t0, t1, way)
    i, a = np.searchsorted(B.t, t0), np.searchsorted(B.t, t0 - S.BEFORE)
    if i - a < S.LEAST + 1 or B.t[0] > t0 - S.BEFORE:
        return None
    x, ok = B.x[a : i - 1], flags(B, a, i, how)
    if ok.sum() < S.LEAST:
        return None
    m = np.median(x[ok])
    long = max(S.GAP, S.TIMES * m)
    if x.max() >= long or t0 - B.t[i - 1] > 2 * m or abs(np.median(B.z[a:i]) - way) < S.APART:
        return None
    for k in range(i - 1, len(B.t)):
        if B.t[k] > t1 + S.AFTER:
            return "none"
        if k == len(B.t) - 1:
            return "loss"
        if B.x[k] >= long:
            return "pause"
    return "none"


def echo(r, k, t0):
    """Do at least 80% of the clicks of track k in the 15 s before t0 repeat another track at one lag of up to 2 s?"""
    B = r["tracks"][k]
    b = B.t[(B.t >= t0 - S.BEFORE) & (B.t < t0)]
    for c in np.flatnonzero((r["lo"] < t0) & (r["hi"] > t0 - S.BEFORE)):
        if c != k:
            u = r["tracks"][c].t
            u = u[(u > t0 - S.BEFORE - 2) & (u < t0 + 2)]
            lag = np.sort((b[:, None] - u[None, :]).ravel())
            lag = lag[np.abs(lag) < 2]
            if len(lag) and (np.searchsorted(lag, lag + 0.003, "right") - np.arange(len(lag))).max() >= 0.8 * len(b):
                return True
    return False


def history(B, t0):
    """score.history with the flags of "cut"."""
    i, a = np.searchsorted(B.t, t0), np.searchsorted(B.t, t0 - S.BEFORE)
    x, ok = B.x[a : i - 1], flags(B, a, i, "cut")
    m = np.median(x[ok])
    return [np.log(m), np.log(np.median(x[-3:]) / m), 1 - ok.mean(), np.log(x[ok] / m).std()]


def rows(r, move, how, events="calls"):
    for t0, t1, way in r[events]:
        t0, t1 = t0 + move, t1 + move
        if t1 + S.AFTER + 12 > r["end"]:
            continue
        for k in np.flatnonzero((r["lo"] <= t0 - S.BEFORE) & (r["hi"] >= t0 - 4)):
            w = outcome(r["tracks"][k], t0, t1, way, how)
            if w:
                yield t0, k, w


def one(job):
    seed, name, how, common, screen, events, shift = job
    rng, table = np.random.default_rng((S.SEED, max(seed, 0))), {}
    for r in SETS[name]:
        move = 0.0 if seed < 0 else rng.uniform(*S.MOVE) * rng.choice([-1, 1])
        if common and seed >= 0:  # one move per encounter, another random stream
            move = np.random.default_rng((S.SEED, 5, seed, ENC.index(r["enc"])))
            move = move.uniform(*S.MOVE) * move.choice([-1, 1])
        c, used = table.setdefault(r["enc"], [0, 0, 0, 0]), set()
        for t0, k, w in rows(r, move + shift, how, events):
            if screen and echo(r, k, t0):
                continue
            c[0] += w == "pause"
            c[1] += w == "loss"
            c[2] += 1
            used.add(t0)
        c[3] += len(used)
    return [table[e] for e in ENC]


def ask(label, name="plain", how=None, common=False, screen=False, moves=MOVES, events="calls", shift=0.0):
    raw = np.array(POOL.map(one, [(s, name, how, common, screen, events, shift) for s in range(-1, moves)], chunksize=8), float)
    S.show(label, raw[0], raw[1:])
    S.show("      lost tracks", raw[0], raw[1:], 1)
    return raw


def planted(r):
    """Pairs of one recording, and how many made-up echoes the screen finds."""
    rng, n, hit = np.random.default_rng((S.SEED, 11)), 0, 0
    for t0, k, _ in rows(r, 0.0, "cut"):
        t = r["tracks"][k].t
        e = SimpleNamespace(t=np.sort(t[rng.random(len(t)) < 0.9] + 0.4))
        e.t = np.sort(e.t + rng.normal(0, 0.0003, len(e.t)))
        more = dict(r, tracks=[*r["tracks"], e], lo=np.append(r["lo"], e.t[0]), hi=np.append(r["hi"], e.t[-1]))
        n, hit = n + 1, hit + echo(more, k, t0)
    return n, hit


def loose(r):
    """The same recording, tracks of nine or more clicks."""
    time, delay = hc.read(PATHS[r["name"]])
    bp.LEAST = 9
    T = hc.tracks(time, delay)
    return dict(r, tracks=T, lo=np.array([x.t[0] for x in T]), hi=np.array([x.t[-1] for x in T]))


if __name__ == "__main__":
    PATHS = {p.stem: p for d in ("S08K", "coda") for p in (D / d).glob("20*.npy")}
    plain = S.load(D)
    ENC = sorted({r["enc"] for r in plain})
    with FORK.Pool(4) as pool:
        SETS = {"plain": plain, "loose": pool.map(loose, plain, chunksize=1)}
    with FORK.Pool(4) as POOL:
        raw = ask("0. as scored")
        for how in ("cut", "trailing"):
            new = ask(f"1. regular from the past only, {how}", how=how)
            key = lambda h: {(r["name"], t, k): w for r in plain for t, k, w in rows(r, 0.0, h)}
            a, b = key(None), key(how)
            gone, came = [a[q] for q in a if q not in b], [b[q] for q in b if q not in a]
            print("      pairs dropped: " + ", ".join(f"{gone.count(w)} {w}" for w in S.KINDS)
                  + "; pairs added: " + ", ".join(f"{came.count(w)} {w}" for w in S.KINDS)
                  + f"; same outcome in the rest: {all(a[q] == b[q] for q in a if q in b)}")
            S.show("      without encounters of fewer than 20 pairs", *(lambda z: (z[0], z[1:]))(new[:, new[0, :, 2] >= 20]))
        ask("2. tracks of nine or more clicks, cut", "loose", "cut")
        ask("3. one move per encounter", common=True)
        ask("3. one move per encounter, cut", how="cut", common=True)
        for least in (20, 50):
            keep = raw[0, :, 2] >= least
            S.show(f"4. the {keep.sum()} encounters with {least} pairs or more", raw[0][keep], raw[1:][:, keep])
        ask("5. without possible echoes, cut", how="cut", screen=True, moves=199)
        n, hit = np.sum(POOL.map(planted, plain, chunksize=1), 0)
        print(f"      made-up echoes found: {hit} of {n}")
        ask("6. just before the coda, cut", how="cut", shift=S.EARLY)
        ask("6. after ordinary clicks, cut", how="cut", events="clicks")
        ask("6. after a burst, cut", how="cut", events="bursts")
        S.outcome, S.history = (lambda B, t0, t1, way: outcome(B, t0, t1, way, "cut")), history
        print("6. forecast, cut")
        S.forecast(plain)
