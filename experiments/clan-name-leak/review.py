"""Reviewer's recount of plan.md, written from the plan's text. Shares no code with run.py, check.py or after.py.

Usage: python3 -I experiments/clan-name-leak/review.py pacific_coda_data.csv [starts]
k-means is not fully described in the plan (starts, stopping), so the planned number is shown for many starts:
one start each, and the best (lowest cost) of 60 starts, which is what "sorted by k-means" would mean without a seed.
Needs NumPy.
"""
import csv
import itertools
import sys
from collections import defaultdict

import numpy as np

LENGTHS = list(range(4, 11))


def table(path):
    days = defaultdict(lambda: defaultdict(list))
    clan, group = {}, defaultdict(set)
    for r in csv.DictReader(open(path, encoding="utf-8-sig")):
        n = int(r["nclicks"])
        if len(r["date"]) != 10 or r["clan_name"] == "#N/A" or n not in LENGTHS:
            continue
        gaps = [float(r["ICI%d" % i]) for i in range(1, n)]
        if min(gaps) <= 0:
            continue
        d = r["loc"], r["date"]
        assert clan.setdefault(d, r["clan_name"]) == r["clan_name"]
        days[d][n].append(gaps)
        group[r["grpvar"]].add(d)
    return days, clan, group


def sort_shapes(z, w, k, rng, starts):
    """Lloyd's algorithm, k-means++ starts, run until nothing moves."""
    best = (np.inf, None)
    for _ in range(starts):
        c = [z[rng.choice(len(z), p=w / w.sum())]]
        while len(c) < k:
            d = np.min([((z - q) ** 2).sum(1) for q in c], 0) * w
            c.append(z[rng.choice(len(z), p=d / d.sum())])
        c, old = np.array(c), None
        for _ in range(500):
            d = (z ** 2).sum(1)[:, None] - 2 * z @ c.T + (c ** 2).sum(1)
            lab = d.argmin(1)
            if old is not None and (lab == old).all():
                break
            old = lab
            for j in range(k):
                if (lab == j).any():
                    c[j] = w[lab == j] @ z[lab == j] / w[lab == j].sum()
        cost = w @ np.maximum(d[np.arange(len(z)), lab], 0)
        if cost < best[0]:
            best = cost, lab
    return best[1]


def measure(days, order, k, rng, starts):
    """share of kinds per day; mean speed and mean speed-given-rhythm per day and length (three calls or more)."""
    count = np.zeros((len(order), len(LENGTHS), k))
    plain = np.full((len(order), len(LENGTHS)), np.nan)
    given = plain.copy()
    for a, n in enumerate(LENGTHS):
        who = np.array([i for i, d in enumerate(order) for _ in days[d].get(n, [])])
        x = np.array([g for d in order for g in days[d].get(n, [])])
        speed, logs = np.log(x.mean(1)), np.log(x)
        z = logs - logs.mean(1)[:, None]
        w = 1 / np.bincount(who)[who]
        lab = sort_shapes(z, w, k, rng, starts)
        s, zz = speed.copy(), z.copy()
        for j in range(k):                                   # inside a kind: take the kind's level out of both
            m = lab == j
            if m.any():
                s[m] -= w[m] @ speed[m] / w[m].sum()
                zz[m] -= w[m] @ z[m] / w[m].sum()
        root = np.sqrt(w)
        slope = np.linalg.lstsq(zz * root[:, None], s * root, rcond=1e-8)[0]
        rest = s - zz @ slope
        for i in np.unique(who):
            m = who == i
            count[i, a] = np.bincount(lab[m], minlength=k)
            if m.sum() >= 3:
                plain[i, a], given[i, a] = speed[m].mean(), rest[m].mean()
    count = count.reshape(len(order), -1)
    return count / count.sum(1)[:, None], plain, given


def by_rhythm(share, name, year):
    new = []
    for i in range(len(name)):
        fit = {}
        for g in sorted(set(name)):
            m = (name == g) & (year != year[i])
            if m.sum() >= 3:
                p = share[m].mean(0) + .01
                fit[g] = share[i] @ np.log(p / p.sum())
        new.append(max(fit, key=fit.get))
    return np.array(new)


def score(v, name, block, year, rng, splits=40):
    seen = np.isfinite(v).any(1)
    groups = [g for g in sorted(set(name)) if (seen & (name == g)).sum() >= 5 and len(set(year[seen & (name == g)])) >= 2]
    G, L = len(groups), len(LENGTHS)
    perms = np.array(list(itertools.permutations(range(G))))
    total = np.zeros(len(perms))
    off = ~np.eye(L, dtype=bool)
    for _ in range(splits):
        half = np.full((2, G, L), np.nan)
        for i, g in enumerate(groups):
            b = rng.permutation(sorted(set(block[name == g])))
            for h in (0, 1):
                q = v[(name == g) & np.isin(block, b[h::2])]
                for a in range(L):
                    c = q[np.isfinite(q[:, a]), a]
                    if len(c):
                        half[h, i, a] = c.mean()
        for h in (0, 1):
            half[h] -= np.nanmean(half[h], 0)
        A, B = np.nan_to_num(half[0]), np.nan_to_num(half[1])
        fa, fb = np.isfinite(half[0]) * 1., np.isfinite(half[1]) * 1.
        xy, xx, yy = A @ off @ B.T, A ** 2 @ off @ fb.T, fa @ off @ (B ** 2).T
        r = np.arange(G)
        total += xy[r, perms].sum(1) / np.sqrt(xx[r, perms].sum(1) * yy[r, perms].sum(1))
    total /= splits
    return total[0], np.mean(total >= total[0] - 1e-12), np.quantile(total, .95) - total.mean(), G


def main():
    days, clan, group = table(sys.argv[1])
    order = sorted(days)
    name = np.array([clan[d] for d in order])
    year = np.array([d[1][:4] for d in order])
    single = np.arange(len(order))
    starts = int(sys.argv[2]) if len(sys.argv) > 2 else 60
    print("calls", sum(len(c) for d in days.values() for c in d.values()), "| days", len(order), "| days with three calls at some length",
          sum(any(len(c) >= 3 for c in d.values()) for d in days.values()))
    many = [g for g in group.values() if len(g) > 1]
    print("repertoires named by the authors (column grpvar)", len(group), "| of these, made of several days", len(many), "holding", sum(map(len, many)), "days")
    print("days per clan", {str(g): int((name == g).sum()) for g in sorted(set(name))})

    def one(k, seed, tries):
        rng = np.random.default_rng(seed)
        share, plain, given = measure(days, order, k, rng, tries)
        new = by_rhythm(share, name, year)
        a, b = score(given, name, year, year, rng), score(given, new, year, year, rng)
        eq = np.mean([np.mean(new[name == g] == g) for g in sorted(set(name))])
        ok = "stands" if b[1] < .05 and b[0] >= 2 / 3 * a[0] else ("falls" if b[1] >= .05 and b[0] + b[2] < a[0] / 2 and eq >= .5 else "undecided")
        return share, plain, given, new, a, b, eq, ok

    say = lambda t: "r %+.2f  p %.4f  reach %.2f  groups %d" % t
    share, plain, given, new, a, b, eq, ok = one(5, 11, 60)
    rng = np.random.default_rng(12)
    print("\nT-1709 as it was (plain speed, halves by day):", say(score(plain, name, single, year, rng)))
    print("PLANNED COMPARISON, five kinds, lowest cost of 60 starts")
    print("  published names  ", say(a))
    print("  names from rhythm", say(b), "| kept %.2f of the link" % (b[0] / a[0]))
    print("  agreement, clans equal %.2f, all days alike %.2f | verdict by the rule: %s" % (eq, np.mean(new == name), ok))
    t = np.array([np.nanmean(q) if np.isfinite(q).any() else np.nan for q in given - np.nanmean(given, 0)])
    print("  spread (sd) of the speed of a day given rhythm, all days %.3f, inside published clans %.3f"
          % (np.nanstd(t), np.nanstd(np.concatenate([t[name == g] - np.nanmean(t[name == g]) for g in set(name)]))))

    print("\nHow much hangs on the random start and the number of kinds? %d seeds each, single start / best of 60" % starts)
    for k in (3, 4, 5, 6, 7, 8, 10, 12):
        for tries, seeds in ((1, starts), (60, 5)):
            q = [one(k, 100 + s, tries) for s in range(seeds)]
            r = np.array([u[5][0] for u in q])
            says = [u[7] for u in q]
            print("  kinds %2d, %2d start(s), %2d seeds: published r %+.2f | from rhythm r median %+.2f, range %+.2f to %+.2f | p<.05 in %3.0f%% | stands %3.0f%% undecided %3.0f%% falls %3.0f%%"
                  % (k, tries, seeds, np.median([u[4][0] for u in q]), np.median(r), r.min(), r.max(), 100 * np.mean([u[5][1] < .05 for u in q]),
                     *(100 * np.mean([s == w for s in says]) for w in ("stands", "undecided", "falls"))), flush=True)


if __name__ == "__main__":
    main()
