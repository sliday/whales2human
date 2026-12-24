"""After the score, not planned: attempts to break it. after.py CLALL TAGS SIZES"""
import importlib.util, sys
from itertools import combinations
from pathlib import Path
import numpy as np
spec = importlib.util.spec_from_file_location("same_hunt", Path(__file__).with_name("same_hunt.py")); h = importlib.util.module_from_spec(spec); spec.loader.exec_module(h); d = h.d


def joint(rows, clicks_near=None, clock=False, elapsed=False, first=0):
    """Hunts of two whales that overlap: middle time, pace of one, pace of the other. As same_hunt.pairs, with more taken out."""
    who = np.array([r[0] for r in rows]); y, x, t = (np.array([r[i] for r in rows]) for i in (2, 3, 4)); hunt = np.array([f"{r[0]}/{r[1]}" for r in rows])
    begin = {k: t[hunt == k].min() for k in np.unique(hunt)}; e = (t - np.array([begin[k] for k in hunt])) / 60
    X = [x - 6, (x - 6) ** 2] + ([np.minimum(e, 40), np.minimum(e, 40) ** 2] if elapsed else []) + ([t / 3600 * (who == k) for k in np.unique(who)] if clock else [])
    X = np.array(X).T; tags = np.unique(who); at = np.searchsorted(tags, who); m = lambda V: V - np.array([V[at == i].mean(0) for i in range(len(tags))])[at]
    r = y - X @ np.linalg.lstsq(m(X), m(y), rcond=None)[0]; own = {}
    for i, k in enumerate(who):
        own.setdefault(k, {}).setdefault(rows[i][1], []).append((t[i], r[i]))
    out = []
    for g in h.CLOCK:
        for a, b in combinations(g, 2):
            got = []
            for p in own.get(a, {}).values():
                for q in own.get(b, {}).values():
                    p2, q2 = np.array(p) + [g[a], 0], np.array(q) + [g[b], 0]
                    if clicks_near is not None:
                        near = clicks_near.get((a, b), np.array([])); far = lambda s: np.array([not len(near) or np.abs(near - v).min() > 300 for v in s[:, 0]], bool)
                        p2, q2 = p2[far(p2)], q2[far(q2)]
                        if len(p2) < 8 or len(q2) < 8: continue
                    lo, hi = max(p2[0, 0], q2[0, 0]), min(p2[-1, 0], q2[-1, 0])
                    if hi - lo >= 600:
                        u, w = (s[(s[:, 0] >= lo - 30) & (s[:, 0] <= hi + 30)] for s in (p2, q2))
                        if len(u) >= 8 and len(w) >= 8:
                            got.append(((lo + hi) / 2, u[:, 1].mean(), w[:, 1].mean(), u, w))
            if len(got) >= 4:
                out.append((a, b, sorted(got, key=lambda s: s[0])))
    return out


def flat(J, by=None):
    P = []
    for a, b, g in J:
        v = np.array([s[:3] for s in g])
        if by == "time":
            T = np.c_[np.ones(len(v)), v[:, 0] - v[:, 0].mean()]; v[:, 1:] -= T @ np.linalg.lstsq(T, v[:, 1:], rcond=None)[0]
        if by == "steps":
            v = np.c_[v[1:, 0], np.diff(v[:, 1]), np.diff(v[:, 2])]
        P.append((a, b, v[:, 1:]))
    return P


def show(name, P):
    r, p = h.test(P, np.random.default_rng(5), 4999); print(f"{name}: r {r:+.2f}, p {p:.4f}, {len(P)} pairs, {sum(len(v) for *_, v in P)} hunts, above zero in {sum(np.corrcoef(v.T)[0, 1] > 0 for *_, v in P if len(v) > 2)}", flush=True)


if __name__ == "__main__":
    rows, place = d.minutes(*sys.argv[1:3]); rng = np.random.default_rng(6); J = joint(rows)
    show("as scored", flat(J))
    for i in range(len(J)): show(f"   without {J[i][0]}/{J[i][1][-1]}", flat(J[:i] + J[i + 1:]))
    show("straight trend over the day taken from both", flat(J, "time")); show("steps from one shared hunt to the next", flat(J, "steps"))
    show("minutes into the hunt held", flat(joint(rows, elapsed=True)))
    # the hunt before or after in place of the shared one
    for k in (1, 2):
        P = [(a, b, np.r_[np.c_[v[k:, 0], v[:-k, 1]], np.c_[v[:-k, 0], v[k:, 1]]]) for a, b, v in flat(J)]; show(f"one whale's pace against the other's {k} hunt(s) apart", P)
    # clicks that both tags hold
    T = {}
    want = {t for g in h.CLOCK for t in g}
    for l in open(sys.argv[1]):
        p = l.split()
        if p[2].strip('"') in want: T.setdefault(p[2].strip('"'), []).append(float(p[1]))
    near = {}
    for g in h.CLOCK:
        for a, b in combinations(g, 2):
            x, y = np.unique(T[a]) + g[a], np.unique(T[b]) + g[b]; i = np.clip(np.searchsorted(y, x), 1, len(y) - 1); lag = np.where(np.abs(y[i] - x) < np.abs(y[i - 1] - x), y[i] - x, y[i - 1] - x)
            # a copied click keeps its lag: the next click of the same tag has the same one within 5 ms, four times running
            same = np.abs(np.diff(lag)) < .005; run = np.convolve(same, np.ones(4), "valid") == 4; at = x[:len(run)][run]; near[a, b] = at
            if (a, b) in {(j[0], j[1]) for j in J}: print(f"   {a}/{b[-1]}: runs of clicks held by both tags {len(at)} of {len(x)}")
    show("five minutes round every shared click left out", flat(joint(rows, near)))
    # minute by minute inside a shared hunt
    n = []; nul = []
    for a, b, g in J:
        for _, _, _, u, w in g:
            i = np.round(np.interp(u[:, 0], w[:, 0], np.arange(len(w)))).astype(int); q = w[i, 1]; u1, q1 = u[:, 1] - u[:, 1].mean(), q - q.mean(); n.append((u1 @ q1, u1 @ u1, q1 @ q1)); nul.append((u1, q1))
    s = np.array(n).sum(0); r = s[0] / np.sqrt(s[1] * s[2]); z = [sum(u @ np.roll(q, rng.integers(3, max(len(q) - 3, 4))) for u, q in nul) / np.sqrt(s[1] * s[2]) for _ in range(1999)]
    print(f"minute by minute inside a shared hunt: r {r:+.2f}, p {(1 + np.sum(np.array(z) >= r)) / 2000:.3f}")
    # the likeness of a day
    tags, sea, day, plain, equal, deep = d.table(rows, place); year = np.array([k[2:4] for k in tags]); L = d.lengths(sys.argv[3])
    for name, k in (("without 2003", year != "03"), ("2003 alone", year == "03"), ("Dominica", np.array([place[t][:4] == "Domi" for t in tags])), ("the rest", np.array([place[t][:4] != "Domi" for t in tags]))):
        s2, d2 = (np.unique(q[k], return_inverse=True)[1] for q in (sea, day)); W = d.weights(d2, "pair"); g, p, _ = d.test(d.even(d.without(equal[k], deep[k], s2), s2), W, s2, rng); print(f"likeness of a day, {name}: {g:+.2f}, p {p:.4f}, {int((W > 0).sum())} pairs")
    k = np.array([t in L for t in tags]); s2, d2 = (np.unique(q[k], return_inverse=True)[1] for q in (sea, day)); W = d.weights(d2, "pair"); g, p, _ = d.test(d.even(np.log([L[t] for t in np.array(tags)[k]]), s2), W, s2, rng); print(f"body length itself, alike on one day: {g:+.2f}, p {p:.4f}, {int((W > 0).sum())} pairs")
