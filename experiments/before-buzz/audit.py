"""T-2082. Rebuild the T-2061 subset, then test a history-only forecast.

Only derived summaries go to stdout. See plan.md for definitions.
"""
import argparse
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
import rdata

OFFSETS = {"sw18_140a": 0., "sw18_140b": 2093.46,
           "sw19_241a": 1567067565.2, "sw19_241b": 1567071795.2}
WRONG = (61, -61, 307, -307, 911, -911)
TIMING = ["before", "by_issue", "by_end", "later"]
REFERENCE = {"140": (404, 12, 11), "241": (4638, 102, 62)}


def read(root):
    for line in Path(__file__).parents[1].joinpath("pressure-time.sha256").read_text().splitlines():
        digest, name = line.split()
        with (root / Path(name).name).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError("Check release of " + name)
    print("Both source digests verified")
    data = rdata.read_rda(root / "Supplementary_data.Rdata")
    table = data["mtab"]
    rows = {tag: [] for tag in OFFSETS}
    with (root / "clall.txt").open("rb") as f:
        if next(f).split() != [b'"sss"', b'"tag"', b'"z"']:
            raise ValueError("Unknown header")
        for line in f:
            _, t, key, z = line.split()
            tag = key[1:-1].decode()
            if tag in rows:
                rows[tag].append((float(t), float(z)))
    out = {}
    for tag, values in rows.items():
        t, z = np.array(sorted(values)).T
        if not np.isfinite(z).all():
            raise ValueError("Missing depth in " + tag)
        base = None
        if tag.startswith("sw19"):
            use = (table.ind.astype(str) == tag).to_numpy()
            base = table.datetime.to_numpy(float)[use], np.asarray(data["fitBool_baseline"], bool)[use]
            if not (np.diff(base[0]) > 0).all():
                raise ValueError("Unordered mask")
        out[tag] = t, z, base
    return out


def buzzes(t):
    # A run of L short gaps spans L+1 clicks, including the right endpoint.
    edges = np.flatnonzero(np.diff(np.r_[False, np.diff(t) < .1, False]))
    starts, ends = edges[::2], edges[1::2]
    long = ends - starts >= 10
    left, right = t[starts[long]], t[ends[long]]
    if not len(left):
        return left, right
    split = left[1:] - right[:-1] > 1
    return left[np.r_[True, split]], right[np.r_[split, True]]


class Tag:
    def __init__(self, name, raw, shift):
        elapsed, self.z, self.base = raw
        self.name = name[-4:]
        self.offset = OFFSETS[name] + (shift if name.endswith("b") else 0)
        self.t = elapsed + self.offset
        self.starts, self.ends = buzzes(self.t)
        edges = np.r_[0, np.flatnonzero(np.diff(self.t) >= 480) + 1, len(elapsed)]
        self.blocks = self.t[edges[:-1]]
        hunts = [(self.t[i], self.t[j-1]) for i, j in zip(edges[:-1], edges[1:])
                 if self.t[j-1] - self.t[i] >= 600 and np.median(self.z[i:j]) >= 200]
        self.begin, self.end = np.array(hunts).T
        self.usual = np.median(self.z[self.z >= 200])
        self.elapsed = elapsed
        self.ordinary = self.filter_clicks(len(elapsed))

    def filter_clicks(self, n):
        gap = np.diff(self.elapsed[:n]) > .2
        return self.t[:n][np.r_[True, gap] & np.r_[gap, True]]

    def baseline(self, q):
        if self.base is None:
            return np.ones_like(q, bool)
        t, keep = self.base
        i = t.searchsorted(q, "right") - 1
        return (i >= 0) & keep[i] & (q - t[i] < 60)

    def hunt(self, q):
        i = self.begin.searchsorted(q, "right") - 1
        ok = (i >= 0) & (q <= self.end[i]) & self.baseline(q)
        return np.where(ok, self.begin[i], np.nan)

    def depth(self, q, *, prior=False):
        if prior:
            i = self.t.searchsorted(q, "right") - 1
            return np.where((i >= 0) & (q - self.t[i] <= 10), self.z[i], np.nan)
        i = self.t.searchsorted(q).clip(1, len(self.t)-1)
        close = np.minimum(abs(q-self.t[i-1]), abs(q-self.t[i])) <= 10
        return np.where(close, np.interp(q, self.t, self.z), np.nan)

    def history(self, g):
        z = self.depth(g)
        d = (z - self.usual) / 100
        with np.errstate(divide="ignore"):
            h = np.log((g - self.hunt(g)) / 60)
        return np.c_[np.ones(len(g)), z-self.depth(g-60), z-self.depth(g-20), d, d*d, h, h*h]

    def retrospective_fit(self):
        g = np.concatenate([np.arange(i + 60, j - 60, 5) for i, j in zip(self.begin, self.end)])
        x = self.history(g)
        y = self.depth(g+60) - self.depth(g)
        keep = (self.depth(g) >= 200) & np.isfinite(x).all(1) & np.isfinite(y)
        return np.linalg.lstsq(x[keep], y[keep], rcond=None)[0]


def marks(x, y, gaps, since=-np.inf):
    """Return query-side marks and time both final clicks are isolated."""
    i = np.arange(max(0, x.searchsorted(since) - gaps), len(x) - gaps)
    center = y.searchsorted(x[i])
    windows = []
    for k in range(-9, 10):
        j = center + k
        keep = (j >= 0) & (j + gaps < len(y))
        a, b = i[keep], j[keep]
        near = abs(x[a] - y[b]) < 2.5
        a, b = a[near], b[near]
        for d in range(gaps):
            agree = abs((x[a+d+1]-x[a+d]) - (y[b+d+1]-y[b+d])) < .002
            a, b = a[agree], b[agree]
        end = np.maximum(x[a+gaps], y[b+gaps]) + .2
        windows.extend(np.c_[x[a+d], end] for d in range(gaps+1))
    return np.concatenate(windows)


class Matches:
    def __init__(self, a, b, gaps=4, wrong=0, cutoff=None):
        since = -np.inf
        if cutoff is None:
            x, y = a.ordinary, b.ordinary + wrong
            cover = min(a.t[-1], b.t[-1]+wrong)
        else:
            # Include all starts that could put at least one mark in the window.
            since = cutoff - 300
            x, y = (w.filter_clicks(w.t.searchsorted(cutoff, "right")) for w in (a, b))
            cover = cutoff
        sides = marks(x, y, gaps, since), marks(y, x, gaps, since)
        self.count = sum(len(np.unique(side[:, 0])) for side in sides)
        hits = np.vstack(sides)
        self.t, indices = np.unique(hits[:, 0], return_inverse=True)
        self.ready = np.full(len(self.t), np.inf)
        np.minimum.at(self.ready, indices, np.where(hits[:, 1] < cover, hits[:, 1], np.inf))

    def times(self, g):
        lo, hi = self.t.searchsorted(g-300), self.t.searchsorted(g+300, "right")
        first = np.r_[self.t, np.inf][lo]
        done = np.array([self.ready[i:j].min(initial=np.inf) for i, j in zip(lo, hi)])
        return np.where(lo < hi, first, np.inf), done


def replay(a, b, matched, longer, decoys):
    """Reproduce the original grid and split. Return per-buzz residuals and shifts."""
    g = np.arange(max(a.t[0], b.t[0])+70, min(a.t[-1], b.t[-1])-130, 5)
    z, w = a.depth(g-5), b.depth(g)
    sign = np.sign(z-w)
    score = sign * (b.depth(g+60) - w - b.history(g) @ b.retrospective_fit())
    good = (np.isfinite(a.hunt(g-5)) & (b.hunt(g) == b.hunt(g+60)) & (g-b.hunt(g) >= 60)
            & (z >= 200) & (w >= 200) & (abs(z-w) >= 30) & np.isfinite(score))
    print(a.name, "parent ticks, eligible, buzzes", len(g), good.sum(), len(a.ends))
    g, score = g[good], score[good]
    first, ready = matched.times(g)
    included = np.isfinite(first)
    frames = []
    for near in [True, False]:
        select = included == near
        q, r = g[select], score[select]
        pos = q.searchsorted(a.ends + 5)
        take = (pos < len(q)) & (np.r_[q, np.inf][pos] < a.ends+10)
        idx, onset = pos[take], a.starts[take]
        n = len(q)
        # All legal rotations of a given index, averaged exactly.
        expected = np.array([r[(i + np.arange(24, n-24)) % n].mean() for i in idx])
        issues = q[idx]
        block = b.blocks.searchsorted(issues, "right")
        rows = pd.DataFrame(dict(sender=a.name, hunt=np.char.add(b.name+"-", block.astype(str)),
                                 observed=r[idx], shifted=expected, delta=r[idx]-expected))
        rows["timing"] = "outside"
        if near:
            rotations = r, idx
            when = ready[select][idx]
            rows["timing"] = np.select([when < onset, when < issues, when < issues+60],
                                       TIMING[:3], default=TIMING[3])
            rows["later_g"] = first[select][idx] > issues
            rows["later_end"] = first[select][idx] > issues+60
            rows["eight"] = longer.times(issues)[1] < onset
            for off, m in decoys.items():
                rows[str(off)] = m.times(issues)[1] < onset
        frames.append(rows)
    return pd.concat(frames, ignore_index=True), rotations


def deletions(rows, column):
    sums = rows.groupby("hunt")[column].agg(["sum", "count"])
    loss = (rows[column].sum()-sums["sum"]) / (len(rows)-sums["count"])
    return len(sums), loss.min(), loss.max()


def audit(tags):
    frames = []
    trials = np.zeros(4999)
    rng = np.random.default_rng(241140)
    # T-2061 draws one integer for each of the four directions per trial.
    states = []
    for a, b in tags:
        link = Matches(a, b)
        longer = Matches(a, b, gaps=8)
        decoys = {k: Matches(a, b, wrong=k) for k in WRONG}
        wrong = [d.count for d in decoys.values()]
        key = a.name[:3]
        print(key, "five, nine, wrong clocks", link.count, longer.count, wrong)
        if link.count <= 10*max(1, max(wrong)):
            raise ValueError("Failed pair screen")
        counts = [link.count]
        for source, target in [(a, b), (b, a)]:
            frame, rotation = replay(source, target, link, longer, decoys)
            frames.append(frame)
            counts.append((frame.timing != "outside").sum())
            states.append(rotation)
        if tuple(counts) != REFERENCE[key]:
            raise ValueError(f"Check event reconstruction {counts}")
    for i in range(len(trials)):
        for r, idx in states:
            trials[i] += r[(idx + rng.integers(24, len(r)-24)) % len(r)].sum()
    rows = pd.concat(frames, ignore_index=True)
    near = rows[rows.timing != "outside"]
    print("original observations, shifted means and exact differences")
    print(rows.groupby(["sender", rows.timing != "outside"]).agg(
        n=("delta", "size"), observed=("observed", "mean"), shifted=("shifted", "mean"),
        delta=("delta", "mean")))
    print(rows.groupby(rows.timing != "outside").delta.agg(["size", "mean"]))
    print("shift replay", near.observed.mean() - trials.mean()/len(near),
          near.observed.mean() - np.quantile(trials/len(near), [.975, .025]))
    print(pd.crosstab(near.sender, near.timing).reindex(columns=TIMING, fill_value=0))
    print(near.groupby("sender")[["later_g", "later_end", "eight", *map(str, WRONG)]].sum())
    print("n, mean, contribution to total, hunts, deletion range")
    for label in TIMING + ["not_before", "eight", "all"]:
        if label in TIMING:
            d = near[near.timing == label]
        elif label == "not_before":
            d = near[near.timing != "before"]
        elif label == "eight":
            d = near[near.eight.astype(bool)]
        else:
            d = near
        print(label, len(d), d.delta.mean(), d.delta.sum()/len(near), *deletions(d, "delta"))
    print(near.groupby(["sender", near.timing == "before"]).delta.agg(["size", "mean"]))
    prior = near[near.timing == "before"]
    print(prior.groupby(prior.sender.str[:3]).delta.agg(["size", "mean"]))


def context(a, b, g):
    """Input features at issue. No interpolated depth, hunt filter or full-series fit."""
    z, old = (a.depth(g-t, prior=True) for t in (5, 65))
    w, prev, short = (b.depth(g-t, prior=True) for t in (0, 60, 20))
    model = np.c_[np.ones(len(g)), z, w, z-old, w-prev, w-short, np.sign(z-w)]
    valid = (a.baseline(g-5) & b.baseline(g) & (z >= 200) & (w >= 200)
             & (abs(z-w) >= 30) & np.isfinite(model).all(1))
    return model, valid


def response(b, g, model):
    change = b.depth(g+60, prior=True) - model[:, 2]
    return np.where(b.baseline(g+60), change, np.nan)


def check_prefix(a, b, g, onset, fired):
    # Removing all later detections must leave the buzz and decision unchanged.
    begin, end = buzzes(a.t[:a.t.searchsorted(g, "right")])
    i = end.searchsorted(g-5, "right") - 1
    known = Matches(a, b, cutoff=g).times(np.array([g]))[1][0]
    if i < 0 or end[i] <= g-10 or begin[i] != onset or (known < onset) != fired:
        raise ValueError("Decision uses later clicks")


def issues(a, b, matched, shift):
    g = np.arange(max(a.t[0], b.t[0])+70, min(a.t[-1], b.t[-1])+1, 5)
    g = g[g <= min(a.t[-1], b.t[-1])]
    x, valid = context(a, b, g)
    i = a.ends.searchsorted(g-5, "right") - 1
    buzz = (i >= 0) & (a.ends[i] > g-10)
    onset = a.starts[i]
    ready = matched.times(g)[1]
    fired = valid & buzz & (ready < onset)
    for k in np.flatnonzero(valid & buzz):
        check_prefix(a, b, g[k], onset[k], fired[k])
    y = response(b, g, x)
    keep = valid & np.isfinite(y)
    print(shift, a.name, "ticks/valid/train/buzz ticks/valid buzzes/pre-match/issues scored",
          len(g), valid.sum(), keep.sum(), buzz.sum(), (valid & buzz).sum(),
          fired.sum(), (fired & keep).sum())
    use = keep & (ready < g)
    pre = onset[use] - 61
    xp, prev = context(a, b, pre)
    yp = response(b, pre, xp)
    yp[~prev] = np.nan
    hunts = b.blocks.searchsorted(g[use], "right")
    # Match decisions across clocks by the original burst's final row, never by g.
    keys = a.t.searchsorted(a.ends[i[fired & keep]])
    return (x[keep], y[keep]), (a.name, x[use], y[use], fired[use], hunts, xp, yp, keys)


def compare(test, beta):
    sender, x, y, fired, hunts, xp, yp, keys = test
    # Signed residual is positive toward A. A withdrawal moves the prediction by -5.
    error = x[:, -1] * (y - x @ beta)
    cost = np.abs(error)
    gain = cost - abs(error+5)
    back = xp[:, -1] * (yp - xp @ beta)
    print("opportunities", sender, len(error), "triggers", fired.sum())
    # Each 1 visits every *other* tick exactly once over all nonzero rotations.
    decoy = (gain.sum() - gain[fired]) / (len(gain)-1) if len(gain) > 1 else np.nan
    return pd.DataFrame(dict(
        sender=sender, key=keys, hunt=np.char.add(sender[:3]+("b-" if sender.endswith("a") else "a-"),
                                      hunts[fired].astype(str)),
        ordinal=np.flatnonzero(fired)+1, error=error[fired], base=cost[fired],
        away=abs(error[fired]+5), toward=abs(error[fired]-5), gain=gain[fired],
        earlier=(abs(back)-abs(back+5))[fired], decoy=decoy,
        repeat_sign=(x[:, -1]*(y-x[:, 4]) >= 0)[fired]))


def forecast(tags, shift, details):
    data = []
    for a, b in tags:
        matched = Matches(a, b)
        data.append([issues(a, b, matched, shift), issues(b, a, matched, shift)])
    tests = []
    for train, test in (data, data[::-1]):
        x, y = (np.concatenate([left[k] for left, _ in train]) for k in (0, 1))
        beta, _, rank, _ = np.linalg.lstsq(x, y, rcond=None)
        if rank != x.shape[1]:
            raise ValueError("Singular training fold")
        tests.extend(compare(right, beta) for _, right in test)
    rows = pd.concat(tests, ignore_index=True)
    rows["pair"] = rows.sender.str[:3]
    # A different expression for absolute error improvement, capped at +/-5.
    np.testing.assert_allclose(rows.gain, np.clip(-2*rows.error-5, -5, 5), atol=1e-10)
    if details:
        print(rows.drop(columns=["key", "repeat_sign"]).to_string(index=False))
    rows["win"] = rows.gain > 0
    rows["miss"] = rows.gain < 0
    for field in (["pair", "sender", "hunt"] if details else ["pair", "sender"]):
        print(rows.groupby(field).agg(n=("gain", "size"), base=("base", "mean"),
              away=("away", "mean"), toward=("toward", "mean"), gain=("gain", "mean"),
              win=("win", "sum"), miss=("miss", "sum"), decoy=("decoy", "mean")))
    print("paired before/after", rows.dropna(subset=["earlier"]).groupby("pair").agg(
        n=("earlier", "size"), before=("earlier", "mean"), after=("gain", "mean")))
    for key, group in [("all", rows), *rows.groupby("pair")]:
        print("gain/hunts/deletion range", key, group.gain.mean(), *deletions(group, "gain"))
    print("joint MAE", rows[["base", "away", "toward"]].mean().to_dict())
    if shift == 0:
        print("repeat residual toward or zero", rows.groupby("pair").repeat_sign.sum())
    return rows.set_index(["sender", "key"], verify_integrity=True)[["ordinal", "gain"]]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    pd.set_option("display.width", 150)
    pd.set_option("display.max_columns", 20)
    raw = read(args.data)
    for shift in (0, -1, 1):
        a, b, c, d = [Tag(name, values, shift) for name, values in raw.items()]
        pairs = [(a, b), (c, d)]
        if not shift:
            for tag in (a, b, c, d):
                print(tag.name, "marks/ordinary/buzzes/hunts/span s",
                      len(tag.t), len(tag.ordinary), len(tag.ends), len(tag.begin),
                      round(tag.t[-1]-tag.t[0]))
            audit(pairs)
        outcomes = forecast(pairs, shift, args.details)
        if not shift:
            nominal = outcomes
        else:
            same = nominal.join(outcomes, how="inner", rsuffix="_stress")
            changed = same[same.gain * same.gain_stress < 0]
            print("common / lost / new / reversed wins", len(same), len(nominal)-len(same),
                  len(outcomes)-len(same), len(changed))
            if args.details:
                print(changed.reset_index().drop(columns="key").to_string(index=False))


if __name__ == "__main__":
    main()
