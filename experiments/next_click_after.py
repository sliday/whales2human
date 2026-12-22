"""Checks made after the scores of next_click.py. None has a vote.

  next_click_after.py clall.txt clocks   clocks between tags of one day from runs of identical gaps
  next_click_after.py clall.txt shared   minutes in which both lists hold the same clicks
  next_click_after.py clall.txt level    agreement of pace at growing clock errors, with depth taken out
  next_click_after.py clall.txt shapes   two preferred positions, and the strongest minutes only
  next_click_after.py clall.txt power 3  how often a planted shift of 3 ms passes every part of the frozen timing rule
  next_click_after.py clall.txt power 3 known               the same on the stretches with a measured clock
  next_click_after.py clall.txt power 3 known sw18_140 ...  the same if the clocks of those dates were 11.23 s off
  next_click_after.py clall.txt drift 3 known sw18_140      what is left of 3 ms on one date when its clock is off
"""
import itertools
import sys

import numpy as np

import next_click as n

GROUPS = {"sw14_119": "ab", "sw15_061": "abc", "sw15_078": "abcd", "sw15_090": "abc", "sw15_091": "ab",
          "sw18_140": "ab", "sw19_241": "ab", "sw19_248": "ab", "sw21_215": "ab"}


def clocks(clicks, run=8):
    """Match every run of eight gaps to its nearest twin on the other tag, then count equal offsets."""
    from scipy.spatial import cKDTree

    def runs(t):
        g = np.diff(t)
        v = np.stack([g[i:len(g) - run + 1 + i] for i in range(run)], 1)
        ok = ((v > .2) & (v < 3)).all(1) & (v.std(1) > .004)
        return v[ok], t[:len(v)][ok]
    twin = {k: runs(t) for k, t in clicks.items()}
    for day, tags in GROUPS.items():
        for a, b in itertools.combinations(tags, 2):
            (va, ta), (vb, tb) = twin[day + a], twin[day + b]
            d, j = cKDTree(vb).query(va, distance_upper_bound=.004, p=np.inf)
            off = np.sort(ta[np.isfinite(d)] - tb[j[np.isfinite(d)]])
            count = np.searchsorted(off, off + 4) - np.arange(len(off))
            i = count.argmax()
            best = off[i:i + count[i]]
            other = off[np.abs(off - np.median(best)) > 10]
            rest = (np.searchsorted(other, other + 4) - np.arange(len(other))).max() if len(other) else 0
            print(f"{day}{a}/{b}: {np.median(best):.2f} s ({best[0]:.2f} to {best[-1]:.2f}) from {len(best)} runs, "
                  f"next best offset {rest}")


def share(x, y):
    """Largest share of clicks x that have a click y at one delay to within 3 ms."""
    d = np.subtract.outer(x, y).ravel()
    d = np.sort(d[np.abs(d) < 4])
    return (np.searchsorted(d, d + .006, "right") - np.arange(len(d))).max() / len(x) if len(d) else 0


def same(clicks):
    for (a, b), off in n.EXACT.items():
        x, out = clicks[a], []
        for wrong in (0, 300):
            y = clicks[b] + off + wrong
            minutes = [(x[(x >= m) & (x < m + 60)], y[(y >= m - 4) & (y < m + 64)])
                       for m in np.arange(max(x[0], y[0]), min(x[-1], y[-1]) - 60, 60)]
            out.append(np.array([share(u, v) for u, v in minutes if min(len(u), len(v)) >= 30]))
        t = x[n.shared(x, clicks[b] + off)]
        spans = [s for s in np.split(t, np.flatnonzero(np.diff(t) > 20) + 1) if len(s) >= 10]
        print(f"{a}/{b[-1]}: {len(out[0])} minutes, above 90% {(out[0] > .9).sum()}, above 30% {(out[0] > .3).sum()}, "
              f"wrong clock at most {out[1].max():.2f}. Shared stretches {sum(s[-1] - s[0] for s in spans):.0f} s")


def level(clicks, depth, ear):
    def without(y, x):
        i = np.clip(np.searchsorted(np.quantile(x, np.linspace(0, 1, 13)), x) - 1, 0, 11)
        return y - (np.bincount(i, y, 12) / np.maximum(np.bincount(i, minlength=12), 1))[i]
    for (a, b), off in n.EXACT.items():
        raw, x, y = [n.pace(clicks[k], level=True) for k in (a, b)], ear[a][6], ear[b][6]
        fade = [np.mean([n.follow(x, y, off + s, 0), n.follow(x, y, off - s, 0)]) for s in (0, 60, 120, 240)]
        k = np.round(np.arange(len(x)) - off / 5).astype(int)
        m = (k >= 0) & (k < len(y))
        m[m] &= np.isfinite(x[m]) & np.isfinite(y[k[m]])
        da = np.interp(np.flatnonzero(m) * 5., *depth[a])
        db = np.interp(k[m] * 5., *depth[b])
        r = np.corrcoef(without(x[m], da), without(y[k[m]], db))[0, 1]
        print(f"{a}/{b[-1]}: r at a clock error of 0, 60, 120, 240 s {np.round(fade, 2)}, own depth taken out {r:.2f}, "
              f"with the shared clicks {n.follow(*raw, off + .7, 0):.2f}")


def shapes(pairs, ear, wrong=n.WRONG[::6] + n.WRONG[1::6]):
    def value(d, s, turns, place, top):
        b, a, off = pairs[d]
        (t, change), (sent, gap, ok), out = ear[b][0], ear[a][3], []
        for lag in range(-1, 3):
            x = t - off - s - lag
            k = np.searchsorted(sent, x, "right") - 1
            m = (k > 0) & ok[k] & (x - sent[k] < 1.5)
            i, z = (t[m] // 60).astype(int), np.exp(2j * np.pi * turns * (x - sent[k])[m] / gap[k[m]])
            count = np.bincount(i)
            e = np.ones(m.sum()) if place else change[m] - (np.bincount(i, change[m]) / np.maximum(count, 1))[i]
            own = np.bincount(i, e ** 2)[count >= 20]
            both = (np.bincount(i, e * z.real) ** 2 + np.bincount(i, e * z.imag) ** 2)[count >= 20] - own
            out.append(np.sort(both / own)[-max(1, len(own) // 50):].mean() if top
                       else both.sum() / np.sqrt((own ** 2).sum()))
        return np.mean(out)
    for name, how in (("two positions", (2, False)), ("strongest 2% of minutes", (1, True))):
        for place in (False, True):
            f = [[value(d, s, how[0], place, how[1]) for s in [0] + wrong] for d in range(len(pairs))]
            f = np.array(f)
            z = n.pool((f - f[:, 1:].mean(1)[:, None]) / f[:, 1:].std(1)[:, None], pairs)
            print(f"{name}, {'position' if place else 'timing'}: score {z[0]:+.2f}, wrong clocks at most {z[1:].max():.2f}, "
                  f"p {(1 + (z[1:] >= z[0]).sum()) / len(z):.3f}")


def scored(pairs, ear, clicks):
    """Hours of gaps that enter the timing score."""
    hours = 0
    for b, a, off in pairs:
        (t, _), (sent, _, ok) = ear[b][0], ear[a][3]
        k = np.searchsorted(sent, t - off, "right") - 1
        m = (k > 0) & ok[k] & (t - off - sent[k] < 1.5)
        hours += np.diff(clicks[b])[np.searchsorted(clicks[b], t[m])].sum() / 3600
    return hours


def drift(pairs, ear, clicks, ms, day, tries=12):
    pairs, lags = [p for p in pairs if p[0][:8] == day], np.arange(-2., 5)
    _, mu, sd = n.null(lambda d, s: n.timing(ear[pairs[d][0]][0], ear[pairs[d][1]][3], pairs[d][2] + s, lags), pairs)
    left = []
    for wrong in (0, 2, 5, 9, 11.23, 17):
        z = []
        for seed in range(tries):
            rng = np.random.default_rng([200, seed, ms])
            for d, (b, a, off) in enumerate(pairs):
                s = rng.choice([-1, 1]) * rng.uniform(130, 1100)
                t = n.plant(clicks[b], ear[a][3], off + s + wrong, ms / 1000, rng.uniform(0, 6.28), rng)
                z.append((n.timing(n.listener(t), ear[a][3], off + s, lags) - mu[d]) / sd[d])
        left.append(f"{wrong} s {np.mean(z):+.2f}")
    print(f"{day}, {scored(pairs, ear, clicks):.1f} h scored, planted {ms} ms, clock off by: " + ", ".join(left))


def power(pairs, ear, clicks, ms, off_dates=(), tries=40):
    lags = np.arange(-2., 5)
    v, mu, sd = n.null(lambda d, s: n.timing(ear[pairs[d][0]][0], ear[pairs[d][1]][3], pairs[d][2] + s, lags), pairs)
    w = (v - mu[:, None]) / sd[:, None]
    days = sorted({p[0][:8] for p in pairs})
    got, hours = [], scored(pairs, ear, clicks)
    print(f"gaps scored add up to {hours:.1f} h of listening, of "
          f"{sum(min(clicks[b][-1], clicks[a][-1] + o) - max(clicks[b][0], clicks[a][0] + o) for b, a, o in pairs) / 3600:.0f} h")
    for seed in range(tries):
        rng, z = np.random.default_rng([100, seed, ms]), []
        for d, (b, a, off) in enumerate(pairs):
            s = rng.choice([-1, 1]) * rng.uniform(130, 1100)
            true = off + s + 11.23 * (b[:8] in off_dates)
            t = n.plant(clicks[b], ear[a][3], true, ms / 1000, rng.uniform(0, 6.28), rng)
            z.append((n.timing(n.listener(t), ear[a][3], off + s, lags) - mu[d]) / sd[d])
        z = np.array(z)[:, None]

        def p(**which):
            return (1 + (n.pool(w, pairs, **which) >= n.pool(z, pairs, **which)[0]).sum()) / (1 + w.shape[1])
        got.append((p() <= .01, max(p(leave=d) for d in days) <= .05, p(only=n.NEW) <= .05))
    got = np.array(got)
    print(f"planted {ms} ms, {tries} tries: p <= .01 in {got[:, 0].mean():.0%}, also without any one date "
          f"{got[:, :2].all(1).mean():.0%}, also on the new dates alone {got.all(1).mean():.0%}")


def main(path, what, ms=3, which="exact", *off_dates):
    tags = {d + x for d, w in GROUPS.items() for x in w}
    if what == "level":
        rows = {t: [] for t in tags}
        with open(path) as f:
            next(f)
            for line in f:
                _, t, tag, z = line.split()
                if tag.strip('"') in rows:
                    rows[tag.strip('"')].append((float(t), float(z)))
        depth = {k: np.array(sorted(v)).T for k, v in rows.items()}
        clicks = {k: n.usual(np.unique(v[0])) for k, v in depth.items()}
    else:
        clicks = {k: n.usual(t) for k, t in n.read(path, tags).items()}
    pairs, clicks = n.known(clicks) if which == "known" else (n.EXACT, clicks)
    used = {k: clicks[k] for p in pairs for k in p}
    if what == "clocks":
        clocks(clicks)
    elif what == "shared":
        same(clicks)
    elif what == "level":
        level(clicks, depth, n.setup(n.EXACT, used, True)[1])
    elif what == "power":
        power(*n.setup(pairs, used, True), used, int(ms), off_dates)
    elif what == "drift":
        drift(*n.setup(pairs, used, True), used, int(ms), *off_dates)
    else:
        shapes(*n.setup(n.EXACT, used, True))


if __name__ == "__main__":
    main(*sys.argv[1:])
