"""Do sperm whale clans avoid a neighbour's identity codas where they meet? See identity-near-plan.md.

  python -I identity_near.py pacific_coda_data.csv Figure4_Data.RData --reading | --control-pairs | --control-places | --score

Both files are in the archive of Hersh et al. 2022, osf.io/ae6pd. Needs numpy and rdata.
"""
import csv
import itertools
import math
import sys
from collections import Counter, defaultdict

import numpy as np

SEED = 20261223
CLANS = ["FP", "RI", "PALI", "PO", "REG", "SH", "SI"]
# The archive's identity rule at the level of the seven clans, completed with the counts of Leitao et al., Table S1.
IDENTITY = {"FP": "611 614", "PALI": "102 411 412 711 73 94 95 48 82", "PO": "515 613 68 712 89 79",
            "REG": "51 512 62 71 74 81 92 96 108", "RI": "45 715", "SH": "313", "SI": "39 413 69"}
IDENTITY = {k: v.split() for k, v in IDENTITY.items()}
MARKS = {t for v in IDENTITY.values() for t in v}
ORDER = np.array(list(itertools.permutations(range(7))))
I, J = np.triu_indices(7, 1)


def read(path):
    """Repertoires: clan, place, position and the share of each coda type among the typed codas."""
    count, where, home = defaultdict(Counter), defaultdict(list), {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["clan_name"] in CLANS and r["coda_type"] not in ("#N/A", ""):
                count[r["grpvar"]][r["coda_type"]] += 1
                where[r["grpvar"]].append((float(r["latitude"]), float(r["longitude"])))
                home[r["grpvar"]] = r["clan_name"], r["loc"]
    kinds = sorted({k for c in count.values() for k in c})
    reps = sorted(count)
    use = np.array([[count[r][k] for k in kinds] for r in reps], float)
    return dict(kinds=kinds, clan=np.array([home[r][0] for r in reps]), place=np.array([home[r][1] for r in reps]),
                at=np.array([np.mean(where[r], 0) for r in reps]), n=use.sum(1), use=use / use.sum(1, keepdims=True))


def km(p, q):
    p, q = np.radians(p)[:, None], np.radians(q)[None]
    h = np.sin((p[..., 0] - q[..., 0]) / 2) ** 2 + np.cos(p[..., 0]) * np.cos(q[..., 0]) * np.sin((p[..., 1] - q[..., 1]) / 2) ** 2
    return 12742 * np.arcsin(np.minimum(1, np.sqrt(h)))


def near(d, radius=1000):
    """near[repertoire, clan]: within the radius of a repertoire of that clan?"""
    far = km(d["at"], d["at"])
    return np.array([(far[:, d["clan"] == c] <= radius).any(1) for c in CLANS]).T


def clan_pairs(d):
    """Similarity of the clans' mean use of identity and of other types, and their directed overlap."""
    mean = np.array([d["use"][d["clan"] == c].mean(0) for c in CLANS])
    mark = np.array([k in MARKS for k in d["kinds"]])
    n = near(d)
    share = np.array([n[d["clan"] == c].mean(0) for c in CLANS])
    return np.corrcoef(mean[:, mark]), np.corrcoef(mean[:, ~mark]), share


def published(path):
    """The authors' own similarity and mean overlap for the 21 pairs. They sum type probabilities, the CSV has final labels."""
    import warnings
    import rdata
    warnings.simplefilter("ignore")
    tables, out = rdata.read_rda(path), []
    for name in ("IDmean", "nonIDmean"):
        s, o = np.eye(7), np.eye(7)
        for _, row in tables[name].iterrows():
            i, j = (CLANS.index(str(v).replace("PAL", "PALI")) for v in (row.Var1, row.Var2))
            s[i, j] = s[j, i] = row.acsim
            o[i, j] = o[j, i] = row.geov
        out.append(s)
    return out[0], out[1], o


def relabel(x, y):
    """r over the 21 pairs for all 5,040 ways to relabel the clans of y. Row 0 is the real one."""
    a = x[I, J] - x[I, J].mean()
    b = y[ORDER[:, I], ORDER[:, J]]
    b = b - b.mean(1, keepdims=True)
    return b @ a / np.sqrt((a @ a) * (b * b).sum(1))


def lower(r):
    return np.mean(r <= r[0] + 1e-12)


def both(r):
    return np.mean(np.abs(r) >= abs(r[0]) - 1e-12)


def by_place(d, radius=1000):
    """Per clan: places, how much each uses every clan's identity types, and which clans are near."""
    n, out = near(d, radius), {}
    column = [[d["kinds"].index(t) for t in IDENTITY[c]] for c in CLANS]
    for a, c in enumerate(CLANS):
        names = sorted(set(d["place"][d["clan"] == c]))
        rows = [(d["clan"] == c) & (d["place"] == p) for p in names]
        use = np.array([[d["use"][r][:, col].sum(1).mean() for col in column] for r in rows])
        close = np.array([n[r].mean(0) >= .5 for r in rows])
        out[a] = use, close, np.array([d["at"][r].mean(0) for r in rows])
    return out


def meeting(world, rng, draws, own=False):
    """Share of codas that are a given other clan's identity types, at places near that clan and far from it.

    Averaged over ordered clan pairs with at least one near and two far places. Draw 0 is real, the others
    deal the neighbourhoods out among the places of a clan. With own, the clan's own identity types instead. Returns near, far (draws + 1 each) and the real pairs.
    """
    top, bottom, pairs = np.zeros(draws + 1), np.zeros(draws + 1), []
    for a, (use, close, _) in world.items():
        m = len(use)
        deal = np.array([np.arange(m)] + [rng.permutation(m) for _ in range(draws)])
        for b in range(7):
            k = close[:, b].sum()
            if a == b or k < 1 or m - k < 2:
                continue
            w = close[deal, b]
            u = use[:, a if own else b]
            x, y = w @ u / k, (~w) @ u / (m - k)
            top, bottom = top + x, bottom + y
            pairs.append((CLANS[a], CLANS[b], int(k), int(m - k), x[0], y[0]))
    return top / len(pairs), bottom / len(pairs), pairs


def main():
    d = read(sys.argv[1])
    rng = np.random.default_rng(SEED)
    label_mark, label_other, share = clan_pairs(d)
    mark, other, mean = published(sys.argv[2])
    world = by_place(d)
    if "--reading" in sys.argv:
        print("repertoires", len(d["n"]), "codas", int(d["n"].sum()), "types", len(d["kinds"]), "identity types", len(MARKS))
        print("identity codas: r %.3f one-sided p %.3f (published -0.499, 0.041)" % ((r := relabel(mean, mark))[0], lower(r)))
        print("other codas:    r %.3f one-sided p %.3f (published -0.076, 0.411)" % ((r := relabel(mean, other))[0], lower(r)))
        print("largest difference between their overlap and ours %.4f" % np.abs((share + share.T) / 2 - mean).max())
        for name, x in (("identity", label_mark), ("other", label_other)):
            print("   from the CSV labels, %s codas: r %.3f one-sided p %.3f" % (name, (r := relabel(mean, x))[0], lower(r)))
        print("places per clan", {CLANS[a]: len(v[0]) for a, v in world.items()}, "clan pairs with near and far places", len(meeting(world, rng, 1)[2]))
    if "--control-pairs" in sys.argv:
        for b in (0, .5, 1, 2):
            hit = np.zeros(3)
            for _ in range(400):
                fake = []
                for effect in (b, 0):
                    at = rng.normal(size=(7, 3))
                    s = -np.linalg.norm(at[:, None] - at[None], axis=2)
                    e = rng.normal(size=(7, 7)) * .5
                    s = s / s[I, J].std() + e + e.T
                    fake.append(s - effect * mean / mean[I, J].std())
                p, q = relabel(mean, fake[0]), relabel(mean, fake[1])
                hit += lower(p) <= .05, lower(p) <= .05 < lower(q), lower(p - q) <= .05
            print("planted link of %.1f sd for identity codas only: found %.0f%% | 'one significant, the other not' %.0f%% | difference found %.0f%%" % (b, *hit / 4))
    if "--control-places" in sys.argv:
        for drop, drift in ((0, 0), (0, 1), (.25, 0), (.5, 0), (.5, 1), (.75, 0)):
            found, ratio = 0, []
            for _ in range(300):
                fake = {}
                for a, (use, close, at) in world.items():
                    v = use[rng.permutation(len(use))].copy()       # real spread between places, no link to neighbours
                    if drift:                                         # smooth change over about 3,000 km
                        cover = np.exp(-km(at, at) / 3000) + 1e-9 * np.eye(len(at))
                        v = v * np.exp(drift * (np.linalg.cholesky(cover) @ rng.normal(size=v.shape)))
                    fake[a] = np.where(close, v * (1 - drop), v), close, at
                x, y, _ = meeting(fake, rng, 400)
                found += lower(x - y) <= .05
                ratio.append(x[0] / y[0])
            print("neighbour's marks used %.0f%% less nearby, drift %d: near/far %.2f, found in %.0f%% of 300" % (100 * drop, drift, np.median(ratio), found / 3))
    if "--score" in sys.argv:
        for name, o in (("mean", mean), ("smaller", np.minimum(share, share.T)), ("larger", np.maximum(share, share.T))):
            p, q = relabel(o, mark), relabel(o, other)
            print("%s overlap: identity r %.3f, one-sided %.4f, two-sided %.4f | other r %.3f, one-sided %.4f | difference %.3f, one-sided %.4f, two-sided %.4f"
                  % (name, p[0], lower(p), both(p), q[0], lower(q), p[0] - q[0], lower(p - q), both(p - q)))
        for i, c in enumerate(CLANS):
            k = np.array([a != i and b != i for a, b in zip(I, J)])
            print("   without %-4s identity r %+.3f, other r %+.3f" % (c, *(np.corrcoef(mean[I, J][k], v[I, J][k])[0, 1] for v in (mark, other))))
        x, y, pairs = meeting(world, rng, 100000)
        print("neighbour's identity codas: %.2f%% of codas near that clan, %.2f%% far from it, %d clan pairs; fewer nearby one-sided p %.4f, more nearby %.4f"
              % (100 * x[0], 100 * y[0], len(pairs), lower(x - y), np.mean((x - y) >= (x - y)[0] - 1e-12)))
        print("   dealt-out worlds: difference %+.2f to %+.2f points" % tuple(100 * np.quantile((x - y)[1:], (.025, .975))))
        for p in pairs:
            print("   %-4s near %-4s %d near, %d far: %.2f%% and %.2f%%" % (*p[:4], 100 * p[4], 100 * p[5]))
        x, y, _ = meeting(world, rng, 100000, own=True)
        print("the clan's own identity codas: %.1f%% near another clan, %.1f%% far from it, more nearby one-sided p %.4f"
              % (100 * x[0], 100 * y[0], np.mean((x - y) >= (x - y)[0] - 1e-12)))


if __name__ == "__main__":
    main()
