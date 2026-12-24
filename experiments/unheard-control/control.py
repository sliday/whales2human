"""How often does the control of T-1369 turn away whales that do listen? Made-up depths on its real timetable.

    python3 control.py ten.csv

For each listener's hunt it takes the companion's latest hunt and the next one, not begun when the listener left, and compares
their slopes after the listener's own last hunt and mean of its last three (T-1369's regression, each date weighing the same)."""
import sys

import numpy as np

import model as m

T = m.ten(sys.argv[1])
WORLDS, BOOT = 400, 300


def pairs():
    """[(hunt, own last, own last three, companion's latest, companion's next)], averaged over companions as in T-1369."""
    out = []
    for i in range(len(T.y)):
        own = np.flatnonzero((T.who == T.who[i]) & (T.leaves < T.leaves[i]))
        if not len(own):
            continue
        last, nxt = [], []
        for a in np.unique(T.who[(T.day == T.day[i]) & (T.who != T.who[i])]):
            k = np.flatnonzero((T.who == a) & (T.back - T.leaves >= 900))
            k = k[np.argsort(T.leaves[k])]
            old = k[T.leaves[k] + 900 <= T.leaves[i]]
            if len(old) and T.leaves[i] - T.back[old[-1]] <= 3600:
                last.append(old[-1])
                after = k[k > old[-1]]
                if len(after) and T.leaves[after[0]] > T.leaves[i]:
                    nxt.append(after[0])
        if last and nxt:
            out.append((i, own[-1], own[-3:], last, nxt))
    return out


P = pairs()
DAY = T.day[[p[0] for p in P]]
OF = [np.flatnonzero(DAY == d) for d in np.unique(DAY)]


def slopes(y, idx=None, w=None):
    v = np.array([[y[i], 1, y[o], y[t].mean(), y[a].mean(), y[n].mean()] for i, o, t, a, n in P]) if idx is None else y[idx]
    if w is None:
        w = np.array([1 / (DAY == d).sum() for d in DAY])
    s = np.sqrt(w)[:, None]
    return [np.linalg.lstsq(np.delete(v, [0, 9 - c], 1) * s, v[:, 0] * s[:, 0], rcond=None)[0][-1] for c in (4, 5)], v


(last, nxt), _ = slopes(T.y)
GAP = nxt - last


def judged(job):
    """Slopes of latest and next, and whether the 95% range of latest minus next over dates lies below zero."""
    p, b, seed = job
    rng = np.random.default_rng(seed)
    y = T.made(p, b, rng) + 500
    (last, nxt), v = slopes(y)
    d = []
    for _ in range(BOOT):
        pick = [OF[k] for k in rng.integers(len(OF), size=len(OF))]
        (a, n), _ = slopes(v, np.concatenate(pick), np.concatenate([np.full(len(k), 1 / len(k)) for k in pick]))
        d.append(a - n)
    return last, nxt, np.percentile(d, 97.5) < 0, nxt - last >= GAP


if __name__ == "__main__":
    print(f"real depths, already published: {len(P)} hunts, latest {last:+.2f}, next {nxt:+.2f} (T-1369: 90, -0.01, +0.47)")
    sd = 90
    print("shared part | pull | latest | next | next beats latest | and 95% range below zero | gap as large as the real one")
    with m.mp.get_context("fork").Pool(4) as pool:
        for shared in 0, .3, .6:
            for b in 0, .2, .4, .6:
                p = np.log([max(sd * shared ** .5, .1), 6, sd * (.7 * (1 - shared)) ** .5, 6, sd * (.3 * (1 - shared)) ** .5])
                r = np.array(pool.map(judged, [(p, b, (7, int(shared * 10), int(b * 10), k)) for k in range(WORLDS)], chunksize=5))
                print(f"{shared:11.0%} | {b:4.1f} | {r[:, 0].mean():+6.2f} | {r[:, 1].mean():+5.2f} | {(r[:, 1] > r[:, 0]).mean():17.0%} | {r[:, 2].mean():24.0%} | {r[:, 3].mean():.0%}", flush=True)
