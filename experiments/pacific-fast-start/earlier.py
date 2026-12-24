#!/usr/bin/env python3
"""Does a caller have an earlier echo than the one that was counted? Asked by the review, after both counts.

scan.py leaves out what comes at the same time as another click of similar level, because a whale's next click is no
echo. So it also passes over an echo that is nearly as loud as its click, and may follow a later one that touched the
seabed first. Here nothing is left out. Two things tell an echo from the rhythm of the clicks: it comes after its click
and not before, and it has no line at twice the delay.

For every call of the first test that could be read, from the minute after it:
  earlier   the strongest line from 30 ms on that stays at least 40 ms earlier than the counted one through the minute,
            scores 6 or more (scan.py's limit) and 3 or more above the same line before the clicks. It is the caller's own echo if the clicks of the call
            show it too, with 3.5 or more (scan.py's limit). There the delays at which the call's other clicks come are
            left out
  beat      a time of 30 to 400 ms that returns at one, two and three times its length, each time with 6 or more both
            before and after the clicks (all clicks from 60 s before the call to 60 s after it). If the counted delay
            lies within 4 ms of a multiple and its line is weaker than the first of the beat, it is no echo. If not,
            an earlier echo may still hide in the beat

Then it plants an earlier echo in the sound of the calls with a late one and counts how many it finds.

    python3 earlier.py DIRECTORY_WITH_TABLES DIRECTORY_WITH_SAVED_SOUND earlier.csv > earlier.txt
    python3 earlier.py picture DIRECTORY_WITH_TABLES DIRECTORY_WITH_SAVED_SOUND rising-caller.png     the call at Pearl and Hermes
"""
import csv, os, sys
from multiprocessing import Pool
import numpy as np
import scan as m
import score as count
from cards import load

LINE, OWN, MORE, LESS, BESIDE = 6.0, 3.5, 3.0, 40, 30         # the last two in ms
NONE = np.zeros(0)
FIELDS = ["recorder", "file", "at_s", "opening_ms", "vote", "echo_ms", "v", "earlier_ms", "earlier_v", "earlier_z", "earlier_backwards_z", "earlier_own_z", "beat_ms", "reading"]


def top(J):
    i, j = np.unravel_index(np.nanargmax(J), J.shape); return i, j


def around(J, i, j):
    """The same line on the other side of the click, one step of change and two bins of delay either way."""
    a = J[max(0, i - 1):i + 2, max(0, j - 2):j + 3]; return float(np.nanmax(a)) if np.isfinite(a).any() else 0.0


def at(S, ms):
    """The highest of the three bins at this delay."""
    j = int(round(ms / 2)); a = S[max(m.FIRST, j - 1):j + 2]; return np.nanmax(a) if len(a) and np.isfinite(a).any() else 0.0


def beat(A, B, T):
    """The time that returns at one, two and three times its length on both sides of the clicks (change 0), then to 0.1 ms from the clicks themselves."""
    best = (0.0, 0.0)
    for P in np.arange(30.0, 400.0, .2):
        z = [min(at(A, k * P), at(B, k * P)) for k in (1, 2, 3)]
        if min(z) >= LINE and sum(z) > best[0]: best = sum(z), P
    if not best[0]: return 0.0
    P, D = best[1], 1e3 * np.concatenate([T[i + 1:np.searchsorted(T, T[i] + 1.2)] - T[i] for i in range(len(T))])
    for k in range(1, int(1190 / P) + 1):
        near = D[np.abs(D - k * P) <= 3]; P = float(np.median(near)) / k if len(near) >= 10 else P
    return P


def ears(x, c0):
    """The clicks that are the loudest within 30 ms, the clicks of the call, and the level in bins of 2 ms."""
    y = m.sosfilt(m.BAND, x).astype("f4"); t, s = m.clicks(y); near = np.array([s[i] >= m.FOLLOW_DB and s[i] >= s[np.searchsorted(t, t[i] - .03):np.searchsorted(t, t[i] + .03)].max() for i in range(len(t))])
    C, Q = min(m.codas(t, s), key=lambda c: abs(c[0][0] - c0), default=(NONE, NONE))
    if not len(C) or abs(C[0] - c0) > .05: k = (t > c0 - .02) & (t < c0 + 1.5) & (s >= m.LOW_DB); C, Q = t[k], s[k]
    return t[near], s[near], C, Q, m.levels(y)


def read(T, S, C, Q, L, d0, v0):
    q, tc = {}, C.mean(); k = np.flatnonzero((T - tc >= m.WINDOW[0]) & (T - tc <= m.WINDOW[1])); k = k if len(k) <= m.MAX_FOLLOW else k[np.linspace(0, len(k) - 1, m.MAX_FOLLOW).astype(int)]
    A, B = (m.score(m.rows(L, T[k], S[k], NONE, NONE, side), T[k] - tc, m.SPEEDS, .3) for side in (1, -1)); z = m.score(m.rows(L, C, Q, C, Q, 1), C - tc, np.zeros(1), .4)[0]
    J = np.where((2 * np.arange(m.LAGS)[None] <= d0 - LESS) & (2 * np.arange(m.LAGS)[None] + m.WINDOW[1] * m.SPEEDS[:, None] <= d0 + m.WINDOW[1] * v0 - LESS), A, np.nan)
    while np.isfinite(J).any() and np.nanmax(J) >= LINE:
        i, j = top(J); w = around(B, i, j)
        if A[i, j] - w >= MORE: q.update(earlier_ms=2 * j, earlier_v=m.SPEEDS[i], earlier_z=round(float(A[i, j]), 1), earlier_backwards_z=round(w, 1), earlier_own_z=round(around(z[None], 0, j), 1)); break
        J[:, max(0, j - BESIDE // 2):j + BESIDE // 2 + 1] = np.nan
    k = np.flatnonzero(np.abs(T - tc) <= m.WINDOW[1]); k = k if len(k) <= 2 * m.MAX_FOLLOW else k[np.linspace(0, len(k) - 1, 2 * m.MAX_FOLLOW).astype(int)]
    A, B = (m.score(m.rows(L, T[k], S[k], NONE, NONE, side), T[k] - tc, np.zeros(1), .3)[0] for side in (1, -1)); P = beat(A, B, T[np.abs(T - tc) <= m.WINDOW[1]])
    if P: q["beat_ms"] = round(P, 1)
    q["reading"] = ("a beat" if round(d0 / P) and abs(d0 - P * round(d0 / P)) <= 4 and (at(A, d0) < at(A, P) or round(d0 / P) == 1) else "amid a beat") if P else "earlier echo" if q.get("earlier_own_z", 0) >= OWN else "no earlier echo"
    return q


def one(job):
    r, sound = job; return dict(recorder=r["recorder"], file=r["file"], at_s=r["at_s"], opening_ms=r["opening_ms"], echo_ms=r["after_delay_ms"], v=r["after_v"], **read(*ears(*load(r, sound)), float(r["after_delay_ms"]), float(r["after_v"])))


def planted(job):
    """The same sound with one more echo of every click: its own first 8.5 ms, turned over and fainter, on a made-up line."""
    r, sound, seed = job; g = np.random.default_rng(seed); x, c0 = load(r, sound); T, S, C, Q, L = ears(x, c0); d0, tc = float(r["after_delay_ms"]), C.mean(); X = x.copy(); db = (-6, -10, -14, -18)[seed % 4]; d, v = g.uniform(100, d0 - 60), g.uniform(-1, 1); v = min(v, float(r["after_v"]) + (d0 - d - 50) / m.WINDOW[1])
    for u in np.unique(np.r_[C, T[(T > tc) & (T < tc + 62)]]):
        a = int(round((u - .0025) * m.FS)); w = x[a:a + 85]; k = a + int(round((d + v * max(u - tc, 0)) * m.FS / 1e3))
        if len(w) == 85 and k + 85 < len(X): X[k:k + 85] -= (10 ** (db / 20) * (w - w.mean()) * np.hanning(85) ** .3).astype("f4")
    T, S, *_, L = ears(X, c0); q = read(T, S, C, Q, L, d0, float(r["after_v"])); hit = "earlier_ms" in q and abs(q["earlier_ms"] - d) <= 8 and abs(q["earlier_v"] - v) <= .25; return db, hit, hit and q["reading"] == "earlier echo"


def main(tables, sound, out):
    S = [r for r in csv.DictReader(open(os.path.join(tables, "calls.csv"))) if count.readable(r) and int(r["near"]) >= count.BOUT]; F = count.firsts(count.encounters(S)); votes = {(r["file"], r["at_s"]) for k in F for r in F[k]}
    with Pool(int(os.environ.get("PROCESSES", 4))) as p:
        W = p.map(one, [(r, sound) for r in S], chunksize=4); late = [r for r in S if float(r["after_delay_ms"]) > 300]; P = p.map(planted, [(r, sound, 16 * i + k) for i, r in enumerate(late) for k in range(16)], chunksize=4)
    for q in W: q["vote"] = "yes" if (q["file"], q["at_s"]) in votes else ""
    with open(out, "w", newline="") as f: w = csv.DictWriter(f, FIELDS, restval="", lineterminator="\n"); w.writeheader(); w.writerows(W)
    for name, R in (("calls that could be read", W), ("of them votes", [q for q in W if q["vote"]]), ("votes with an echo later than 300 ms", [q for q in W if q["vote"] and float(q["echo_ms"]) > 300])):
        print(f"{name}: {len(R)}, an earlier echo {sum(q['reading'] == 'earlier echo' for q in R)}, a beat {sum(q['reading'] == 'a beat' for q in R)}, amid a beat {sum(q['reading'] == 'amid a beat' for q in R)}")
    print(f"\nmade-up earlier echoes in the sound of the {len(late)} calls with an echo later than 300 ms\necho against click   line found   and in the call's own clicks")
    for db in (-6, -10, -14, -18): q = [p for p in P if p[0] == db]; print(f"  {db:4d} dB  of {len(q)}      {sum(p[1] for p in q) / len(q):4.0%}        {sum(p[2] for p in q) / len(q):4.0%}")


def picture(tables, sound, out, call=("PHR_B_09_160706_073000", "218.863"), step=2.0):
    """Both echoes of the caller that came up while its second bounce came later and later."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    r = next(r for r in csv.DictReader(open(os.path.join(tables, "calls.csv"))) if (r["file"], r["at_s"]) == call); x, c0 = load(r, sound); T, S, C, Q, L = ears(x, c0); edge = np.arange(-60, 74 + step, step); G = np.full((len(edge) - 1, m.LAGS), np.nan)
    for i in range(len(edge) - 1):
        k = (T - c0 >= edge[i]) & (T - c0 < edge[i + 1])
        if k.any(): G[i, m.FIRST:] = np.nanmean(m.rows(L, T[k], S[k], NONE, NONE, 1)[:, m.FIRST:], 0)
    fig, q = plt.subplots(figsize=(10, 5.2)); q.imshow(G.T, origin="lower", aspect="auto", extent=[edge[0], edge[-1], 0, 2 * m.LAGS], cmap="Greys", vmin=0, vmax=8, interpolation="nearest"); q.set_ylim(1100, 0); q.set_xlim(-60, 74)
    for d, v, colour, text, y in ((233, -.33, "#c2410c", "First echo, off the surface: it comes sooner and sooner, so the whale comes up", 160), (991, .29, "#1d5fb4", "Second bounce, off the seabed and then the surface: later and later. We had counted this one as a dive", 925)):
        for a in (-14, 14): q.plot([3, 60], [d + 3 * v + a, d + 60 * v + a], color=colour, lw=1.4)
        q.text(-58, y, text, color=colour, fontsize=10.5, bbox=dict(facecolor="white", edgecolor="none", pad=2, alpha=.85))
    q.axvline(0, color="#444444", lw=1, ls=":"); q.text(.8, 1080, "the call", fontsize=9.5, color="#444444"); q.set_xlabel("seconds from the call"); q.set_ylabel("ms after each click"); [q.spines[a].set_visible(False) for a in ("top", "right")]
    fig.tight_layout(); fig.savefig(out, dpi=110); plt.close(fig)


if __name__ == "__main__":
    m.warm(); picture(*sys.argv[2:5]) if sys.argv[1] == "picture" else main(*sys.argv[1:4])
