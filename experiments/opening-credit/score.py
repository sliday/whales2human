"""Remove recent role and boundary labels from the #1810 comparison."""

import importlib.util
import sys
from bisect import bisect_left
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location(
    "state", HERE.parent / "before-joining/score.py"
)
state = importlib.util.module_from_spec(spec)
spec.loader.exec_module(state)
U = state.U
STEP = U // 5
NAMES = ["G", "P", "J", "K", "R", "earlyJ", "earlyK"]


def window(t, clicks, second, opening, triples, guard=0):
    """The lower edge stays put when the last 200 ms are hidden."""
    cut = t - guard * STEP
    edges = [t - 3 * U, t - 2 * U] + [t - k * STEP for k in range(5, guard - 1, -1)]
    idx = [bisect_left(clicks, e) for e in edges]
    p = [
        *np.log1p(np.diff(idx)),
        int(idx[-1] > idx[2]),
        min(1, (cut - clicks[idx[-1] - 1]) / U) if idx[-1] else 1,
    ]
    lo = t - U

    def count(seq):
        return np.log1p(bisect_left(seq, cut) - bisect_left(seq, lo))

    r = sum(
        lo <= start < cut and third is not None and third < cut
        for start, third in zip(opening, triples, strict=True)
    )
    return p, count(opening), count(second), np.log1p(r)


def assemble(root):
    X, start, dates, lines, origins, _, good, _, _ = state.build(root)
    size = np.diff(np.append(start, len(X)))
    keep = good[start] & (np.add.reduceat(good.astype(int), start) >= 2)
    use = good & np.repeat(keep, size)
    first = np.cumsum(use)[start[keep]] - 1
    base = X[use][:, state.OWN + list(range(10, 19))]
    dates, lines, origins = dates[keep], lines[keep], origins[use]
    assert (len(first), len(base)) == (860, 98058)
    rows, _, _ = state.sc.load(root)
    index = {x["line"]: x for x in rows}
    by_tag = defaultdict(list)
    for row in rows:
        by_tag[row["tag"]].append(row)
    streams = {}
    for tag, group in by_tag.items():
        marks = sorted({c for x in group for c in x["clicks"]})
        trains = sorted(x["clicks"] for x in group if x["focal"] == 0)
        second = sorted(y[1] for y in trains if len(y) > 1)
        openings = [y[0] for y in trains]
        streams[tag] = marks, second, openings, trains
    outside = {
        tag: sorted({u for y in data[3] for u in y}) for tag, data in streams.items()
    }
    features = []
    for i, end in enumerate(np.r_[first[1:], len(base)]):
        a = first[i]
        elapsed = index[lines[i]]["start"] - index[origins[a]]["end"]
        marks, seconds, onsets, trains = streams[index[lines[i]]["tag"]]
        for j in range(a, end):
            t = index[origins[j]]["end"] + elapsed
            left = bisect_left(onsets, t - U)
            starts = onsets[left : bisect_left(onsets, t)]
            thirds = [
                y[2] if len(y) > 2 else None for y in trains[left : left + len(starts)]
            ]
            p, c, d, r = window(t, marks, seconds, starts, thirds)
            early, e, f, _ = window(t, marks, seconds, starts, thirds, 1)
            if j == a:
                for guard, expected in [(0, (p, c, d, r)), (1, (early, e, f, 0))]:
                    cut = t - guard * STEP
                    truncated = [
                        y[: bisect_left(y, cut)] for y in trains if t - U <= y[0] < cut
                    ]
                    test = window(
                        t,
                        marks[: bisect_left(marks, cut)],
                        seconds[: bisect_left(seconds, cut)],
                        [y[0] for y in truncated],
                        [y[2] if len(y) > 2 else None for y in truncated],
                        guard,
                    )
                    assert test[:3] == expected[:3] and (guard or test[3] == r)
            external = window(t, outside[index[lines[i]]["tag"]], [], [], [])[0]
            features.append([*p, c, d, r, *early, e, f, *external])
    z = np.array(features)
    np.testing.assert_allclose(z[:, 9], X[use, state.C], atol=1e-14)
    return base, z, first, dates, lines, origins


def summarize(base, z, first, dates, lines, origins, drop):
    n = np.diff(np.append(first, len(base)))
    take = (dates != "2015-03-02") if drop else np.ones(len(dates), bool)
    sel = np.repeat(take, n)
    first = np.cumsum(sel)[first[take]] - 1
    dates, lines, origins, z = dates[take], lines[take], origins[sel], z[sel]
    # State 0:17, recent clicks 17:26, opening/second/third 26:29,
    # early clicks 29:37, early opening/second 37:39, outside clicks 39:48.
    assert base.shape[1] == 17 and z.shape[1] == 31
    S = list(range(base.shape[1]))
    P = S + list(range(17, 26))
    early = S + list(range(29, 37))
    variants = [
        S,
        S + [26],
        P,
        P + [26],
        P + [27],
        P + [28],
        early,
        early + [37],
        early + [38],
    ]
    model = state.sc.Cox(np.column_stack([base[sel], z]), first, dates)
    scores = np.empty((len(first), len(variants)))
    days = sorted(set(dates))
    for day in days:
        test = dates == day
        for k, cols in enumerate(variants):
            scores[test, k], _ = state.fit(model, cols, ~test, test)
    gains = scores[:, [1, 2, 3, 4, 5, 7, 8]] - scores[:, [0, 0, 2, 2, 2, 6, 6]]
    if not drop:
        assert round(gains[:, 0].mean(), 6) == 0.045874
    c = z[:, 9]
    var = np.maximum.reduceat(c, first) > np.minimum.reduceat(c, first)
    matched = np.zeros(len(first), int)
    for i, (a, b) in enumerate(zip(first, np.r_[first[1:], len(z)])):
        rivals = np.flatnonzero((c[a:b] != c[a]) & (z[a:b, 2:7] == z[a, 2:7]).all(1))
        if len(rivals):
            j = a + rivals[0]
            matched[i] = 1 if c[a] > c[j] else -1
            if not drop:
                print("match", dates[i], lines[i], origins[a], origins[j], matched[i])
        if "--detail" in sys.argv:
            print("return", int(drop), lines[i], b - a, *scores[i])
        if not drop and matched[i] and dates[i] != "2015-03-02":
            print(
                "post pair",
                lines[i],
                origins[a],
                origins[j],
                np.expm1(z[[a, j], 2:7]).round().astype(int).tolist(),
                np.expm1(c[[a, j]]).round().astype(int).tolist(),
            )
    wins = matched > 0
    hits = z[first, 9:12] > 0
    print("drop", drop, "date n varies matched wins C D R", *NAMES)
    daily = []
    for day in days + ["all"]:
        m = dates == day if day != "all" else np.ones(len(first), bool)
        daily.append(gains[m].mean(0))
        print(
            day,
            m.sum(),
            var[m].sum(),
            (matched[m] != 0).sum(),
            wins[m].sum(),
            *hits[m].sum(0),
            *(f"{g:.7f}" for g in daily[-1]),
        )
    print(
        "variation dates, matched dates",
        len(set(dates[var])),
        len(set(dates[matched != 0])),
    )
    print("means", scores.mean(0))
    omit = np.array([gains[dates != day].mean(0) for day in days])
    print(
        "equal", np.mean(daily[:-1], 0), "positive", (np.array(daily[:-1]) > 0).sum(0)
    )
    print("omit", omit.min(0), omit.max(0), flush=True)
    challenge(model, S, P, dates, hits[:, 0], scores)


def challenge(model, S, P, dates, hit, scores):
    """Post hoc comparisons in challenge.md."""
    alt = S + list(range(39, 48))
    muted = np.empty(len(dates))
    external = np.empty((len(dates), 2))
    for day in sorted(set(dates)):
        test = dates == day
        for k, cols in enumerate((alt, alt + [26])):
            external[test, k], _ = state.fit(model, cols, ~test, test)
        cols = P + [26]
        beta = model.fit(cols, ~test)
        beta[-1] = 0
        muted[test] = model.terms(cols, beta)[-1][test]
    diff = scores[:, 3] - muted
    print(
        "post external",
        (external[:, 0] - scores[:, 0]).mean(),
        (external[:, 1] - external[:, 0]).mean(),
    )
    print(
        "post unmute mean and positive dates",
        diff.mean(),
        sum(diff[dates == d].mean() > 0 for d in set(dates)),
    )
    for select in (hit, ~hit):
        print(
            "post actual C",
            bool(hit[select][0]),
            select.sum(),
            diff[select].sum(),
            (diff[select] > 1e-10).sum(),
        )


if __name__ == "__main__":
    data = assemble(Path(sys.argv[1]))
    for drop in (False, True):
        summarize(*data, drop)
