"""Audit T-2560 C on the pinned public summaries. See plan.md for the rules."""
import argparse
import csv
import gzip
import hashlib
import math
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from statistics import fmean, median
from typing import NamedTuple

import numpy as np

SITES = ("rest2018", "canyon2019", "slope2019")


class Moment(NamedTuple):
    track: tuple
    time: int
    date: str
    block: str
    companions: tuple
    recent: float
    past: float
    age: float
    cue: float
    target: float
    earlier: float
    later: float


def utc(t):
    return datetime.fromtimestamp(t, timezone.utc).isoformat()[:19]


def read_tables(root):
    for line in Path(__file__).with_name("inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        if hashlib.sha256((root / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Wrong input version: {name}")

    def read(kind):
        suffix = ".csv.gz" if kind == "minutes" else ".csv"
        with (gzip.open if kind == "minutes" else open)(
            root / (kind + "-" + site + suffix), "rt", newline=""
        ) as f:
            yield from csv.DictReader(f)

    tracks, pairs, spans = {}, [], defaultdict(list)
    minutes = defaultdict(dict)
    for site in SITES:
        for n, r in enumerate(read("whales")):
            assert n == int(r["whale"])
            first, last = int(r["first"]), int(r["last"])
            tracks[site, n] = first, last, r["file"]
            spans[site, r["file"]].append((first - 30, last + 30))
        for r in read("minutes"):
            key = site, int(r["whale"])
            t, v = int(r["time"]), float(r["interval"])
            assert t not in minutes[key] and (t - tracks[key][0]) % 30 == 0
            if v > .2:
                minutes[key][t] = math.log(v)
        for r in read("pairs"):
            x, y = (site, int(r["whale"])), (site, int(r["other"]))
            assert tracks[x][2] == tracks[y][2]
            pairs.append((x, y, *(float(r[f]) for f in ("seconds", "apart", "repeats", "twin"))))

    # Join files and dates transitively. All records of a day share a block.
    bounds = {k: (min(a for a, b in v), max(b for a, b in v)) for k, v in spans.items()}
    blocks = {}
    for lo, hi in sorted(bounds.values()):
        a, b = utc(lo)[:10], utc(hi)[:10]
        assert hi - lo < 86400
        blocks[a] = blocks[b] = blocks.get(a, a)
    return tracks, minutes, pairs, blocks, bounds


def roster(minutes, mates, t):
    """Historical information only, conditional on the fixed track and pair IDs."""
    result = {}
    for a in sorted(mates):
        v = [x for u, x in minutes[a].items() if t - 240 <= u < t]
        if len(v) >= 5:
            result[a] = fmean(v)
    return result


def history(minutes, b, mates, t):
    past = [x for u, x in minutes[b].items() if u < t]
    own = [x for u, x in minutes[b].items() if t - 240 <= u < t]
    if len(own) >= 5:
        return fmean(own), fmean(past), roster(minutes, mates, t)


def sample(tables, strict=False):
    tracks, minutes, pairs, blocks, bounds = tables
    counts = Counter(tracks=len(tracks), files=len(bounds), pairs=len(pairs))
    valid = {k for k in tracks if len(minutes[k]) >= 8}
    counts["short"] = len(tracks) - len(valid)
    mates = defaultdict(set)
    for a, b, length, apart, repeats, twin in pairs:
        if length < 300 or apart < .04 or repeats > .20 or twin > .25:
            counts["screen_out"] += 1
        elif strict and not (math.isfinite(twin) and twin <= .18):
            counts["strict_out"] += 1
        elif a not in valid or b not in valid:
            counts["short_pair"] += 1
        else:
            mates[a].add(b)
            mates[b].add(a)
            counts["kept_pairs"] += 1
            counts["missing_twin_kept"] += math.isnan(twin)
    counts["paired_tracks"] = len(mates)
    data = []
    for b, peers in sorted(mates.items()):
        first, last, _ = tracks[b]
        day = utc(first)[:10]
        counts["too_brief"] += first + 240 > last - 900
        for t in range(first + 240, last - 900 + 1, 120):
            counts["grid"] += 1
            now = history(minutes, b, peers, t)
            if not now:
                counts["no_B"] += 1
                continue
            own, past, cue = now
            if not cue:
                counts["no_A"] += 1
                continue
            # Recompute independently of all future centers, with a fake cutoff row.
            prefix = {k: {u: v for u, v in minutes[k].items() if u < t} for k in peers | {b}}
            assert history(prefix, b, peers, t) == now
            for times in prefix.values():
                times[t] = 99.
            assert history(prefix, b, peers, t) == now
            counts["prefix_checked"] += 1
            future = [x for u, x in minutes[b].items() if t + 780 <= u < t + 1020]
            if len(future) < 4:
                counts["missing_target"] += 1
                continue
            early = late = np.nan
            old = history(minutes, b, peers, t - 360) if t - 360 >= first + 240 else None
            if old and old[2].keys() == cue.keys():
                early = fmean(old[2].values())
                later = roster(minutes, peers, t + 360)
                if later.keys() == cue.keys():
                    late = fmean(later.values())
            data.append(Moment(
                b, t, day, blocks[day], tuple(cue), own, past, (t - first) / 1800,
                fmean(cue.values()), fmean(future), early, late,
            ))
    if not strict:
        coverage(tracks, minutes, mates)
    print("flow", dict(counts))
    return data


def matrix(rows, tables, replay):
    # Fields: intercept, own recent, own past, age, A, target, earlier A, later A.
    x = np.array([[1., *r[5:]] for r in rows])
    if replay:
        v = {k: median(d.values()) for k, d in tables[1].items() if len(d) >= 8}
        mu = {s: fmean(m for k, m in v.items() if k[0] == s) for s in SITES}
        sd = np.std([m - mu[k[0]] for k, m in v.items()])
        j = [1, 2, 4, 5, 6, 7]
        x[:, j] = (x[:, j] - np.array([mu[r.track[0]] for r in rows])[:, None]) / sd
    return x


def weights(rows):
    n = Counter(r.track for r in rows)
    return np.array([1 / n[r.track] for r in rows])


def fit(x, w, cols):
    a = np.sqrt(w)
    return np.linalg.lstsq(x[:, cols] * a[:, None], x[:, 5] * a, rcond=None)[0]


def predict(x, w, groups, clocks=(4,)):
    """Cross-fit B history, history + each requested A, and save the A slopes."""
    out = np.empty((len(x), 1 + len(clocks)))
    slopes = np.empty(len(x))
    for group in np.unique(groups):
        test = groups == group
        for j, clock in enumerate((None, *clocks)):
            cols = [0, 1, 2, 3] + ([] if clock is None else [clock])
            coef = fit(x[~test], w[~test], cols)
            out[test, j] = x[test][:, cols] @ coef
            if clock == 4:
                slopes[test] = coef[-1]
    return out, slopes


def shifted(rows, x, pred, slopes, same=False, nonzero=False):
    # Every possible clock offset occurs once per moment. Square before averaging.
    index = defaultdict(list)
    for i, r in enumerate(rows):
        index[(r.track, r.companions if same else None)].append(i)
    result = np.full(len(rows), np.nan)
    for ix in index.values():
        if len(ix) == 1 and (same or nonzero):
            continue
        cue = x[ix, 4]
        err = pred[ix, 1] - x[ix, 5]
        loss = (err[:, None] + slopes[ix, None] * (cue[None, :] - cue[:, None])) ** 2
        if nonzero:
            np.fill_diagonal(loss, np.nan)
        result[ix] = np.nanmean(loss, axis=1)
    return result


def gains(loss):
    h, l, r = np.moveaxis(loss, -1, 0)
    return 100 * np.stack([h - l, h - r, r - l], axis=-1) / np.expand_dims(h, -1)


def show(label, rows, loss):
    ids = np.flatnonzero(np.isfinite(loss).all(axis=1))
    subset = [rows[i] for i in ids]
    if not subset:
        print(label, "empty")
        return
    w = weights(subset)
    print(label, len(ids), len({r.track for r in subset}),
          len({r.date if label == "replay" else r.block for r in subset}),
          "gains", gains(w @ loss[ids]), "MSE", w @ loss[ids] / w.sum())


def bracket(rows, x, g):
    keep = np.isfinite(x[:, 7])
    groups = np.unique(g[keep])
    print("bracket moments/tracks/blocks", keep.sum(), len({rows[i].track for i in np.where(keep)[0]}), len(groups))
    if len(groups) < 3:
        return
    def compare(mask):
        w = weights([rows[i] for i in np.where(mask)[0]])
        preds, _ = predict(x[mask], w, g[mask], (6, 4, 7))
        mse = w @ ((preds - x[mask, 5, None]) ** 2) / w.sum()
        return mse, 100 * (mse[[0, 1, 3]] - mse[2]) / mse[0]
    mse, d = compare(keep)
    deleted = np.array([compare(keep & (g != k))[1] for k in groups])
    print("bracket MSE H/early/current/late", mse, "current advantage vs H/early/late", d)
    print("bracket deletion min/max", deleted.min(0), deleted.max(0))


def accounting(rows, x, pred, slopes, loss, w, minutes):
    """Post hoc. Split D without changing any denominator or model."""
    index = defaultdict(list)
    for i, r in enumerate(rows):
        index[r.track].append(i)
    bins = defaultdict(lambda: np.zeros(3))
    future = overlap = observed = 0
    h = w @ loss[:, 0]
    for ix in index.values():
        for i in ix:
            for j in ix:
                dt = rows[j].time - rows[i].time
                future += int(dt > 0)
                # Support of the shifted and target minute centers, including 30 s edges.
                if dt > 750 and dt - 270 < 1020:
                    overlap += 1
                    focal, donor = rows[i], rows[j]
                    target = [u for u in minutes[focal.track]
                              if focal.time + 780 <= u < focal.time + 1020]
                    observed += any(abs(u - v) < 60 for a in donor.companions
                                    for u in minutes[a] if donor.time - 240 <= u < donor.time
                                    for v in target)
                error = pred[i, 1] + slopes[i] * (x[j, 4] - x[i, 4]) - x[i, 5]
                change = 100 * (error**2 - loss[i, 1]) / (len(ix)**2 * h)
                key = (min(abs(dt), 360), "same" if rows[i].companions == rows[j].companions else "changed")
                bins[key] += (1, change, change if rows[i].block == "2018-07-11" else 0.)
    for key, val in sorted(bins.items()):
        print("assignment", ">=360" if key[0] == 360 else key[0], key[1], int(val[0]), "D, July 11 part", val[1:])
    assert np.isclose(sum(v[1] for v in bins.values()), gains(w @ loss)[2])
    print("later, potential overlap, retained overlap", future, overlap, observed)


def coverage(tracks, minutes, mates):
    """Post hoc selection funnel on the longer grid, including span exclusions."""
    obs = []
    for b, peers in mates.items():
        first, last, _ = tracks[b]
        for t in range(first + 240, last + 1, 120):
            now = history(minutes, b, peers, t)
            if now and now[2]:
                span = t <= last - 900
                available = sum(t + 780 <= u < t + 1020 for u in minutes[b]) >= 4
                obs.append((fmean(now[2].values()), span, available))
    for name in ("span", "full"):
        v = np.array([r for r in obs if name == "full" or r[1]])
        cuts = np.quantile(v[:, 0], [1/3, 2/3])
        groups = np.searchsorted(cuts, v[:, 0])
        for k in range(3):
            _, span, available = v[groups == k].T
            print(name, "third", k + 1, "eligible, outside span, missing in span, scored",
                  len(span), int(sum(1 - span)), int(span @ (1 - available)), int(span @ available),
                  "outside with target", int((1 - span) @ available))


def run(rows, tables, replay=False, cases=False, strict=False):
    x = matrix(rows, tables, replay)
    g = np.array([r.date if replay else r.block for r in rows])
    groups = np.unique(g)
    w = weights(rows)
    pred, slopes = predict(x, w, g)
    base = (pred - x[:, 5, None]) ** 2
    loss = np.column_stack([base, shifted(rows, x, pred, slopes)])
    beta = fit(x, w, [0, 1, 2, 3, 4])[-1]
    print("rows/tracks/folds", len(rows), len(set(r.track for r in rows)), len(groups),
          "A slope", round(beta, 6), "persistence MSE", round(w @ (x[:, 1]-x[:, 5])**2 / w.sum(), 8))
    show("replay" if replay else "strict" if strict else "main", rows, loss)
    if replay:
        assert (len(rows), len(set(r.track for r in rows)), len(groups)) == (527, 149, 19)
        assert round(beta, 2) == .30 and round(gains(w @ loss)[0], 1) == 7.5
        return

    # Hold predictions fixed in the bootstrap. Remove a whole block and refit for influence.
    totals = np.array([w[g == k] @ loss[g == k] for k in groups])
    draws = np.random.default_rng(2560).integers(len(groups), size=(10000, len(groups)))
    low, high = np.percentile(gains(totals[draws].sum(axis=1)), [2.5, 97.5], axis=0)
    print("block bootstrap", low, high)
    deleted = []
    for k, sums in zip(groups, totals):
        mask = g != k
        sub = [r for i, r in enumerate(rows) if mask[i]]
        p, s = predict(x[mask], w[mask], g[mask])
        rot = shifted(sub, x[mask], p, s)
        deleted.append(gains(w[mask] @ np.column_stack([(p - x[mask, 5, None])**2, rot])))
        if not strict:
            print("block", k, ",".join(sorted({r.date for r in rows if r.block == k})),
                  (~mask).sum(), round(w[~mask].sum()), gains(sums), "omit", deleted[-1])
    print("refit range", np.min(deleted, 0), np.max(deleted, 0))
    if strict:
        return
    delta = totals[:, [0, 2]] - totals[:, 1, None]
    print("block wins/ties vs H, offsets", (delta > 1e-14).sum(0), (abs(delta) <= 1e-14).sum(0))
    print("moments by deployment", dict(Counter(r.track[0] for r in rows)))
    for label, ctrl in [
        ("all offsets movable", np.where(w < 1, loss[:, 2], np.nan)),
        ("nonzero movable", shifted(rows, x, pred, slopes, nonzero=True)),
        ("fixed roster", shifted(rows, x, pred, slopes, same=True)),
        ("earlier", (pred[:, 1] + slopes * (x[:, 6] - x[:, 4]) - x[:, 5])**2),
    ]:
        show(label, rows, np.column_stack([base, ctrl]))
    bracket(rows, x, g)
    accounting(rows, x, pred, slopes, loss, w, tables[1])
    rev = []
    for (b, t, day, block, peers, *_), (h, l, r), weight in zip(rows, loss, w):
        if (h - l) * (h - r) < 0:
            rev.append((-abs(l - r) * weight, b, t, h, l, r))
        if cases:
            print("case", *b, utc(t), block, ",".join(str(a[1]) for a in peers),
                  f"{h:.9f} {l:.9f} {r:.9f}", "miss" if l >= h else "win")
    print("reversals", len(rev))
    for _, b, t, h, l, r in sorted(rev)[:2]:
        print("reversal", *b, utc(t), f"{h:.9f} {l:.9f} {r:.9f}")
    print("moment wins/losses/ties vs history", (base[:, 1] < base[:, 0]).sum(),
          (base[:, 1] > base[:, 0]).sum(), (base[:, 1] == base[:, 0]).sum())


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("data", type=Path)
    ap.add_argument("--cases", action="store_true")
    ap.add_argument("--inventory", action="store_true")
    args = ap.parse_args()
    np.set_printoptions(precision=7, suppress=True)
    tables = read_tables(args.data)
    if args.inventory:
        for (site, file), (a, b) in sorted(tables[4].items()):
            print(site, file, utc(a), utc(b), tables[3][utc(a)[:10]])
    else:
        rows = sample(tables)
        run(rows, tables, replay=True)
        run(rows, tables, cases=args.cases)
        run(sample(tables, strict=True), tables, strict=True)
