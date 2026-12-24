"""Does a late click come before a pause in a new sperm whale and in two other kinds of whale? See plan-2.md.

Usage: python3 -I experiments/late-click/species.py sw17_196a_data.mat Grampus.xlsx mb_data.zip --count | --real [clall.txt]
Needs NumPy, pandas, SciPy and openpyxl.
"""
import hashlib
import io
import sys
import zipfile

import numpy as np
import pandas as pd
import scipy.io

SHA = ["8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004", "780b6f6aad0d5de3b8dd3c961b84641af075170ad631a896631773637c6c7a21", "9c12a02e27bebe04d5c5c135ac6bd5370147b19e8947bdc171b2abdc8857c23e"]
FLOOR = {"sperm whale": .2, "Risso's dolphin": .02, "Sowerby's beaked whale": .06}  # below this a gap belongs to a buzz
FACTOR = 6  # a pause is this many usual gaps; 3 s for a sperm whale that clicks twice a second


def read(paths):
    """Species, tag, and unbroken stretches of gaps in order."""
    for p, want in zip(paths, SHA):
        with open(p, "rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != want:
                sys.exit(f"unexpected version of {p}")
    out = [("sperm whale", "sw17_196a", [np.diff(np.sort(np.atleast_1d(r["CLclean"]).astype(float))) for r in scipy.io.loadmat(paths[0], squeeze_me=True)["whale"]])]
    d = pd.read_excel(paths[1], sheet_name="Click_classification").iloc[:, :2].apply(pd.to_numeric, errors="coerce")
    d.columns = ["tag", "gap"]
    d = d[d.tag.notna()]
    for tag, q in d.groupby("tag"):
        if tag == 14:  # the record of tag 13 with 60 more rows, see plan-2.md
            continue
        # a missing or impossible gap breaks the stretch
        v = q.gap.values
        cut = np.flatnonzero(~(v > 0))
        out.append(("Risso's dolphin", f"gg{int(tag)}", [x[x > 0] for x in np.split(v, cut)]))
    with zipfile.ZipFile(paths[2]) as z:
        for name in sorted(z.namelist()):
            if name.endswith("echolocation.txt"):
                q = pd.read_csv(io.BytesIO(z.read(name)))
                t = q[q.iloc[:, 2] == "click"].iloc[:, 0].values
                buzz = q[q.iloc[:, 2] != "click"].iloc[:, 0].values
                t = np.sort(t)
                g = np.diff(t)
                # a gap that holds a buzz is no pause: the whale went on clicking
                holds = np.searchsorted(buzz, t[1:]) > np.searchsorted(buzz, t[:-1])
                g = np.where(holds, np.nan, g)
                out.append(("Sowerby's beaked whale", name.split("/")[-1][:9], [x[~np.isnan(x)] for x in np.split(g, np.flatnonzero(holds))]))
    return out


def rows(species, stretches):
    """For every click with 20 usual gaps behind it: latest gap over the median of five before it, and is a pause next?"""
    floor = FLOOR[species]
    every = np.concatenate(stretches)
    m = np.median(every[every >= floor])
    ratio, stop, part, ends, middle = [], [], [], [], []
    for k, g in enumerate(stretches):
        n = len(g)
        if n < 22:
            continue
        ok = (g >= max(floor, .4 * m)) & (g <= (2.5 if species == "sperm whale" else 5 * m))
        run = np.arange(n) - np.maximum.accumulate(np.where(ok, -1, np.arange(n)))
        limit = 3 if species == "sperm whale" else FACTOR * m
        at = np.flatnonzero((run >= 21) & ok)
        at = at[at + 1 < n]
        after = g[at + 1]
        keep = (after >= limit) | ok[at + 1]
        at, after = at[keep], after[keep]
        w = np.lib.stride_tricks.sliding_window_view(g, 6)
        r = lambda i: w[i - 5, 5] / np.median(w[i - 5, :5], 1)
        ratio.append(r(at))
        stop.append(after >= limit)
        part.append(np.full(len(at), k))
        e = at[after >= limit]
        ends.append(r(e))
        middle.append(r(e - 10))
    if not ratio:
        return None
    return m, np.concatenate(ratio), np.concatenate(stop), np.concatenate(part), np.concatenate(ends), np.concatenate(middle)


def risk(ratio, stop):
    late, even = (ratio >= 1.05) & (ratio < 1.4), (ratio >= .98) & (ratio < 1.02)
    return stop[late].mean() / stop[even].mean() if stop[even].any() and late.any() else np.nan


def main():
    data = read(sys.argv[1:4])
    if "--real" in sys.argv and sys.argv[-1] != "--real":
        d = pd.read_csv(sys.argv[-1], sep=" ", usecols=["sss", "tag"], index_col=None)
        data += [("sperm whale", "seen " + t, [np.diff(np.sort(q.values))]) for t, q in d.groupby("tag").sss]
    rng, summary = np.random.default_rng(1), {}
    for species, tag, stretches in data:
        got = rows(species, stretches)
        if got is None or got[2].sum() < 10:
            if not tag.startswith("seen"):
                print(f"{species:23} {tag:10} fewer than 10 pauses, not used")
            continue
        m, ratio, stop, part, ends, middle = got
        kind = species + (" (seen before)" if tag.startswith("seen") else "")
        if "--count" in sys.argv:
            print(f"{species:23} {tag:10} usual gap {m:.3f} s, clicks {len(stop):6}, pauses {stop.sum():5}")
            continue
        clean = lambda v: np.log(v[(v > .6) & (v < 1.67)])
        now = (risk(ratio, stop), np.exp(clean(ends).mean() - clean(middle).mean()) - 1)
        summary.setdefault(kind, []).append(now)
        if kind == "sperm whale (seen before)":
            continue
        # blocks of a tag: dives where they are known, else stretches of 300 clicks
        block = part if len(np.unique(part)) > 5 else np.arange(len(stop)) // 300
        ids = pd.factorize(block)[0]
        draws = []
        for _ in range(2000):
            w = np.bincount(rng.integers(ids.max() + 1, size=ids.max() + 1), minlength=ids.max() + 1)[ids]
            late, even = w * ((ratio >= 1.05) & (ratio < 1.4)), w * ((ratio >= .98) & (ratio < 1.02))
            a, b = (late * stop).sum() / max(late.sum(), 1), (even * stop).sum() / max(even.sum(), 1)
            draws.append(a / b if b else np.inf)
        lo, hi = np.quantile(draws, [.025, .975], method="nearest")
        print(f"{species:23} {tag:10} usual gap {m:.3f} s, pauses {stop.sum():5} | after 5 to 40% late against within 2%: {now[0]:5.2f} times ({lo:.2f} to {hi:.2f}) | last gap, end minus middle {100 * now[1]:+.1f}%")
    for kind, v in summary.items():
        v = np.array(v)
        x = np.log(np.clip(v[:, 0], .05, 20))
        x = x[np.isfinite(x)]
        boot = np.exp([rng.choice(x, len(x)).mean() for _ in range(4000)]) if len(x) > 2 else [np.nan]
        print(f"{kind}: tags {len(v)}, geometric mean {np.exp(x.mean()):.2f} times ({np.quantile(boot, .025):.2f} to {np.quantile(boot, .975):.2f}), at least 2 in {(v[:, 0] >= 2).sum()}, above 1 in {(v[:, 0] > 1).sum()}; last gap longer in {(v[:, 1] > 0).sum()}, mean {100 * v[:, 1].mean():+.1f}%")


if __name__ == "__main__":
    main()
