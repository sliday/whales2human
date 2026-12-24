"""T-2126. Rebuild the screen and losses independently, then try to change the future."""

import hashlib
import math
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

U = 1_000_000


def rebuild(path, expected_tags):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != (
            "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
        ):
            raise ValueError("unexpected input")
    selected = {tag: [] for tag in expected_tags}
    with path.open(encoding="ascii") as f:
        next(f)
        for line in f:
            _, t, key, z = line.split()
            key = key.strip('"')
            if key in selected and "NA" not in (t, z) and math.isfinite(float(t)):
                # Preserve half-microsecond ties before conversion to binary floating point.
                selected[key].append((round(Fraction(t) * U) / U, float(z)))
    return {key: parse(np.array(data)) for key, data in selected.items()}


def parse(data):
    data = data[np.isfinite(data).all(axis=1)]
    t, keep = np.unique(np.rint(data[:, 0] * U).astype(np.int64), return_index=True)
    z = data[keep, 1]
    starts = np.flatnonzero(np.r_[True, np.diff(t) >= 300 * U])
    events = []
    for k, stop in zip(starts, np.r_[starts[1:], len(t)]):
        age = t[k:stop] - t[k]
        first = np.count_nonzero(age <= 180 * U)
        d = np.diff(age[:first])
        ok = (d >= U // 5) & (d <= 3 * U)
        late = age[:first] > 120 * U
        g = d[ok & late[1:]]
        if ok.sum() < 30 or len(g) < 10:
            continue
        slope = np.polyfit(age[:first][late] / U, z[k : k + first][late], 1)[0]
        if slope < 0.5:
            continue
        bins = age // (60 * U)
        means = [np.mean(z[k:stop][bins == m]) for m in range(10, 20) if (bins == m).sum() >= 10]
        y = np.median(means) if len(means) >= 8 else np.nan
        events.append((t[k : k + first], np.median(g) / U, z[k + first - 1] + 60 * slope, y))
    return t, events


def flag(marks, other, gap_limit=2000):
    near = other[(other >= marks[0] - 2_500_000) & (other <= marks[-1] + 2_508_000)]
    if len(near) < 5:
        return False
    diff = marks[:, None] - near
    shared = np.abs(diff[:-4, :-4]) <= 2_500_000
    for k in range(4):
        n, m = shared.shape
        shared &= np.abs(diff[k : k + n, k : k + m] - diff[k + 1 : k + 1 + n, k + 1 : k + 1 + m]) <= gap_limit
    return shared.any()


def direct(data, a, b, shift, *, gap_limit=2000):
    ta, left = data[a]
    tb, right = data[b]
    shift = int(np.rint(shift * U))
    for j, (mb, gb, vb, y) in enumerate(right):
        start = mb[0]
        pairs = [(i, op) for i, op in enumerate(left) if start - 3600 * U <= op[0][0] + shift <= start - 120 * U]
        if not pairs or not j or pairs[-1][0] == 0:
            continue
        i, (ma, ga, va, _) = pairs[-1]
        cut = start + 180 * U
        prev, old_g, old_v, last = right[j - 1]
        prior, earlier_g, earlier_v, _ = left[i - 1]
        if not np.isfinite(last) or prev[0] + 1200 * U > cut:
            continue
        if any(flag(x + shift, tb[tb <= cut], gap_limit) for x in (ma, prior)):
            continue
        if any(flag(x, ta[ta + shift <= cut] + shift, gap_limit) for x in (mb, prev)):
            continue
        known = [
            depth for marks, _, _, depth in left if marks[0] + shift + 1320 * U <= cut and np.isfinite(depth)
        ]
        estimate = (
            0.75 * last
            + 0.25 * (known or [last])[-1]
            + (vb - old_v) / 4
            + (va - earlier_v) / 8
            + (gb - old_g) * 100
        )
        yield (b, j), (i, y, estimate, ga - earlier_g)


def linear_program(points):
    # Split absolute residuals into positive and negative parts. One variable per unique cue.
    x, residual, w = np.array(points).T
    distinct, groups = np.unique(x, return_inverse=True)
    n, m = len(x), len(distinct)
    signs = [(0, None) if a > 0 else (None, 0) if a < 0 else (0, 0) for a in distinct]
    increasing = np.column_stack((-np.diff(np.eye(m), axis=0), np.zeros((m - 1, 2 * n))))
    fit = linprog(
        np.r_[np.zeros(m), w, w],
        A_ub=increasing,
        b_ub=np.zeros(m - 1),
        A_eq=np.column_stack((np.eye(m)[groups], np.eye(n), -np.eye(n))),
        b_eq=residual,
        bounds=signs + [(0, None)] * (2 * n),
        method="highs",
    )
    assert fit.success
    # L1 line through zero: weighted median of residual / cue with weight proportional to |cue|.
    k = x != 0
    ratios, weights = residual[k] / x[k], w[k] * np.abs(x[k])
    order = ratios.argsort()
    slope = max(0, ratios[order][weights[order].cumsum().searchsorted(weights.sum() / 2)])
    return w @ np.abs(residual - slope * x), fit.fun


def main():
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    # Independent clock transcription from the plan.
    pairs = {
        "pm10_222": 960,
        "pm10_228": 6600,
        "sw14_119": 1870.17,
        "sw15_061": 3833.84,
        "sw15_078": 1224.22,
        "sw15_090": 1449.72,
        "sw15_091": 2011.47,
        "sw18_140": 2093.46,
        "sw21_215": 13570.05,
    }
    directions = {}
    for key, shift in pairs.items():
        x, y = (key + k for k in ("bc" if key == "sw15_061" else "ab"))
        directions[x], directions[y] = (y, shift), (x, -shift)
    path = Path(sys.argv[1])
    alt = rebuild(path, directions)
    cases = dict(r for b, (a, shift) in directions.items() for r in direct(alt, a, b, shift))
    per_day = {}
    for (b, j), (_, y, base, cue) in cases.items():
        if np.isfinite(y):
            per_day.setdefault(b[:8], []).append((cue, y - base))
    points = [(x, y, 1 / len(v) / len(per_day)) for v in per_day.values() for x, y in v]
    err = [sum(w * abs(y - c * x) for x, y, w in points) for c in [0, 50]]
    best = linear_program(points)
    print("independent issued, scored, days, errors, hindsight", len(cases), len(points), len(per_day), err, best)
    gains = np.array([np.mean([abs(y) - abs(y - 50 * x) for x, y in pairs]) for pairs in per_day.values()])
    deleted = (gains.sum() - gains) / (len(gains) - 1)
    print(
        "independent wins, misses, deletion range",
        sum(abs(y - 50 * x) < abs(y) for x, y, _ in points),
        sum(abs(y - 50 * x) > abs(y) for x, y, _ in points),
        deleted.min(),
        deleted.max(),
    )

    # Now compare against the main implementation. Cut or replace everything after every decision.
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import score

    tracks = score.read(path)
    all_b = score.forecasts(tracks)
    assert {k for k, f in all_b.items() if isinstance(f, score.Forecast)} == cases.keys()
    common = []
    for key, (i, y, base, cue) in cases.items():
        f = all_b[key]
        tr = tracks[f.b]
        val = tr.target(tr.opens[f.j])
        assert f.i == i
        np.testing.assert_allclose(
            [float("nan") if val is None else val, f.base, f.cue], [y, base, cue], rtol=0, atol=1e-8
        )
        if val is not None:
            common.append(score.Trial(f, val))
    np.testing.assert_allclose(score.hindsight(common)[1:], best, rtol=0, atol=1e-8)
    check_gains = [np.mean([r.gain for r in g]) for g in score.by_day(common).values()]
    np.testing.assert_allclose(sorted(check_gains), sorted(gains), rtol=0, atol=1e-8)

    def prefix(tag, end):
        tr = tracks[tag]
        rows = {t: tr.z[t] for t in tr.t if t <= end}
        # A burst of spurious later marks must not affect any decision.
        rows.update({end + u * U: -123.0 for u in range(1, 401)})
        return score.Track(tag, rows)

    for (b, j), original in all_b.items():
        a, shift = directions[b]
        offset = round(shift * U)
        day = next(d for d, pair in score.PAIRS.items() if b in pair[:2])
        cut = tracks[b].opens[j].start + 180 * U
        assert score.issue(day, prefix(a, cut - offset), prefix(b, cut), j, offset) == original
    print("all issued cases agree, later marks replaced at", len(all_b), "decisions")


if __name__ == "__main__":
    main()
