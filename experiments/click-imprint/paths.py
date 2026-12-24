"""Two producer histories for the same S429C arrival pairs. See paths-plan.md."""

import hashlib
import sys
from collections import Counter
from pathlib import Path

import numpy as np

maker_dir = Path(__file__).resolve().parents[1] / "click-maker"
if not __debug__ or hashlib.sha256(
    (maker_dir / "click_maker.py").read_bytes()
).hexdigest() != ("1ff333b88ec549818d28f7851844977b204e38efd28d469a57858a02b2a2760c"):
    raise RuntimeError("Need the pinned #1338 code and assertions enabled")
sys.path.insert(0, str(maker_dir))
import click_maker as maker  # noqa: E402


def limits(x, y):
    print(f"elapsed seconds A {x:.6f} B {y:.6f}")
    for error, rate in [(0.005, 1e-4), (0.010, 2e-4)]:
        lo = (y - 2 * error) / (1 + rate) - (x + 2 * error) / (1 - rate)
        total = (x + y + 4 * error) / (1 - rate)
        speed = (1400 * lo - 30) / total
        print(
            f"ms {error * 1000:g} ppm {rate * 1e6:g} min increase {lo:.9f} s same wearer needs >= {speed:.9f} m/s",
            "forces b-a at 5,15:",
            *[bool(lo > 30 / 1400 and speed > v) for v in (5, 15)],
        )


def outsider(x, y):
    for e, rate in [(0.005, 1e-4), (0.010, 2e-4)]:
        a, b = (x + 2 * e) / (1 - rate), (y - 2 * e) / (1 + rate)
        for v in (2, 2.5, 3, 5):
            lo, hi = (1400 - v) * b, (1400 + v) * a
            w = max(0, 1400 * (lo - hi) / (lo + hi))
            print(
                f"ms {1000 * e:g} ppm {rate * 1e6:g} tag cap {v} one source needs >= {w:.9f} m/s"
            )


def norm(v):
    return np.linalg.norm(v, axis=-1)


def speed(t, pos):
    return max(norm(np.diff(pos, axis=0)) / np.diff(t))


def fill(t, z, idx, paired, points, cap):
    """Insert all intermediate depths without changing the paired positions."""
    sl = slice(idx[0], idx[-1] + 1)
    clock = t[sl].copy()
    depth = z[sl]
    k = idx - idx[0]
    clock[k] = paired
    dt, dz = np.diff(clock), np.diff(depth)
    if np.any(dt <= 0):
        raise ValueError("nonincreasing clock")
    vertical = abs(dz) / dt
    room = np.sqrt(np.maximum(0, (cap * dt) ** 2 - dz**2))
    x = np.empty(len(clock))
    x[k] = points[:, 0]
    short = 0
    for i, j in zip(k[:-1], k[1:]):
        total = room[i:j].sum()
        dx = x[j] - x[i]
        short += abs(dx) > total + 1e-8 * (clock[j] - clock[i])
        if j - i > 1:
            x[i + 1 : j] = x[i]
            if total:
                x[i + 1 : j] += dx * np.cumsum(room[i : j - 1]) / total
    return (
        (clock, np.column_stack([x, np.zeros_like(x), depth])),
        int(sum(vertical > cap + 1e-8)),
        int(short),
        max(vertical),
    )


def interpolate(points, t, pos):
    return np.column_stack([np.interp(points, t, v) for v in pos.T])


def continuous(tracks, times, own, local, third, c, report):
    emit = times[np.arange(len(own)), own] - 5 / c
    peak = []
    for k, (clock, rec) in enumerate(tracks):
        t, pos = emit[own == k], local[own == k]
        knots = np.union1d(t, clock[(t[0] < clock) & (clock < t[-1])])
        peak.append(
            max(norm(interpolate(knots, t, pos) - interpolate(knots, clock, rec)))
        )
    floor = min(third[:, 1])
    report(
        f"continuous near max {max(peak):.6f} third lower bound {floor:.6f} m",
        "PASS distance" if max(peak) <= 15 < floor else "FAIL distance",
    )
    return max(peak) <= 15 < floor


def check(mode, tracks, times, rec, own, sources, c, p, fails, report, cap, split):
    row = np.arange(len(own))
    maxima = [speed(t, w) for t, w in tracks]
    errors = []
    for source, d in zip(sources, (5, p)):
        emit = times[row, own] - d / c
        if np.any(np.diff(emit) <= 0):
            raise ValueError("emissions out of order")
        errors.append(
            abs(emit[:, None] + norm(rec - source[:, None]) / c - times).max()
        )
        at_emit = np.stack(
            [interpolate(emit, t, pos) for t, pos in tracks],
            axis=1,
        )
        dist = norm(at_emit - source[:, None])
        if d == 5:
            for who in [1, 0]:
                mask = own == who
                maxima.append(speed(emit[mask], source[mask]))
            home = dist[row, own].max()
        else:
            if split:
                maxima.append(
                    max(speed(emit[own == k], source[own == k]) for k in (0, 1))
                )
            else:
                maxima.append(speed(emit, source))
            other = dist.min()
    zmin = min(pos[..., 2].min() for pos in [*sources, *(w for t, w in tracks)])
    bad = fails + [
        name
        for name, v in zip(["tagA", "tagB", "sourceB", "sourceA", "third"], maxima)
        if v > cap + 1e-8
    ]
    if home > 15 or other <= 15 or max(errors) > 1e-6 or zmin < 0:
        bad.append("geometry")
    report(
        mode,
        "max m/s",
        " ".join(f"{v:.6f}" for v in maxima),
        f"home max {home:.4f} third min {other:.4f} err ns {1e9 * max(errors):.4f}",
        "FAIL " + ",".join(bad) if bad else "PASS",
    )
    return bad


def model(raw, idx, n, exact, c, p, report=print, split=False):
    cap = 2.0 if split else 5.0
    times = np.column_stack([t[k] for (t, z), k in zip(raw, idx)])
    lag = times[:, 1] - times[:, 0]
    own = (np.arange(len(lag)) < n).astype(int)
    if np.any(np.sign(lag) != 1 - 2 * own):
        return ["lag"]
    gap = abs(lag)
    if not exact:
        gap[:] = (gap.min() + gap.max()) / 2
    adjust = (lag - (1 - 2 * own) * gap) / 2
    times += adjust[:, None] * np.array([1, -1])
    assert abs(adjust).max() <= 0.005 and np.all(np.diff(times, axis=0) > 0)
    D = c * gap
    R = D + 10
    za, zb = [z[k] for (t, z), k in zip(raw, idx)]
    if np.any(R < abs(za - zb)):
        return ["depth"]
    half = np.sqrt(R**2 - (za - zb) ** 2) / 2
    zero = np.zeros_like(half)
    rec = np.stack(
        [np.column_stack([-half, zero, za]), np.column_stack([half, zero, zb])], axis=1
    )
    row = np.arange(len(lag))
    near = rec[row, own]
    f = (rec[row, 1 - own] - near) / R[:, None]
    h = (R**2 + p**2 - (p + D) ** 2) / (2 * R)
    local = near + 5 * f
    third = near + h[:, None] * f + np.column_stack([zero, np.sqrt(p**2 - h**2), zero])
    translation = 0.0 if split else (third[n - 1, 0] - third[n, 0]) / 2
    for w in rec, local, third:
        w[n:, ..., 0] += translation
    report(
        f"c {c} p {p} max shift ms {1000 * abs(adjust).max():.6f} translation {translation:.6f}"
    )
    tracks = [(times[:, k], rec[:, k]) for k in range(2)]
    check(
        "paired", tracks, times, rec, own, (local, third), c, p, [], report, cap, split
    )
    fails = []
    for k in range(2):
        tracks[k], vertical, short, peak = fill(*raw[k], idx[k], *tracks[k], cap)
        if vertical:
            fails.append(f"vertical-{k}={vertical}")
        if short:
            fails.append(f"capacity-{k}={short}")
        if p == 30 and c == 1400:
            report(
                f"receiver {k} extra depths {len(tracks[k][0]) - len(lag)} peak vertical {peak:.6f} m/s"
            )
    bad = check(
        "all   ",
        tracks,
        times,
        rec,
        own,
        (local, third),
        c,
        p,
        fails,
        report,
        cap,
        split,
    )
    if not continuous(tracks, times, own, local, third, c, report):
        bad.append("distance")
    return bad


def clocks(a, b, chains):
    labels = [maker.maker(a, b, s) for s in chains]
    told = np.array([name is not None for name in labels])
    sign = np.array([1 if name == "a" else -1 for name in labels])[told]
    t, lag = np.array([np.median(s, 0) for s in chains])[told].T
    mid = (t.min() + t.max()) / 2
    grid = [
        (o, q) for o in np.arange(-1, 1.001, 0.02) for q in np.arange(-50, 51, 5) * 1e-6
    ]
    winners = np.all(maker.signs(t, lag) == sign, axis=1)
    assert len(t) == 45 and sum(winners) == 27
    return mid, np.array(grid)[winners]


def main(path):
    np.seterr(invalid="raise", divide="raise")
    data = maker.read(path)
    (a, za), (b, zb) = (data[tag] for tag in maker.TEST[:2])
    b = b + 4230
    chains = maker.bouts(a, b)
    first, second = chains[29:31]
    names = [maker.maker(a, b, s) for s in (first, second)]
    n = len(first)
    print("chains", len(chains), "lengths", n, len(second), "edge names", *names)
    assert (len(chains), n, len(second), names) == (50, 12, 61, ["b", "a"])
    t, lag = np.vstack([first, second]).T
    i = np.searchsorted(a, t)
    j = np.array([np.argmin(abs(b - u - d)) for u, d in zip(t, lag)])
    assert np.array_equal(b[j] - a[i], lag) and np.all(np.diff([i, j]) > 0)
    limits(a[i[n]] - a[i[n - 1]], b[j[n]] - b[j[n - 1]])
    print("max speed order: tag A, tag B, source B, source A, third")
    for exact in (False, True):
        for c in (1400, 1500):
            for p in (30, 20, 50):
                bad = model([(a, za), (b + 0.543427083, zb)], (i, j), n, exact, c, p)
                assert "lag" not in bad and "depth" not in bad
    mid, grid = clocks(a, b, chains)
    for split in (False, True):
        if split:
            outsider(a[i[n]] - a[i[n - 1]], b[j[n]] - b[j[n - 1]])
            print("Two outside sources, max speed 2, last column uses faster of two")
            for c in (1400, 1500):
                model(
                    [(a, za), (b + 0.543427083, zb)], (i, j), n, True, c, 30, split=True
                )
        for c in (1400, 1500):
            results = Counter()
            for o, q in grid:
                aligned = mid + (b - mid - o) / (1 + q)
                detail = []
                bad = model(
                    [(a, za), (aligned, zb)],
                    (i, j),
                    n,
                    True,
                    c,
                    30,
                    lambda *args: detail.append(" ".join(args)),
                    split,
                )
                status = ",".join(bad) if bad else "PASS"
                if not bad:
                    print(f"c {c} exact p 30 PASS o {o:.2f} q {q * 1e6:.0f} ppm")
                    print(
                        *(s for s in detail if s.startswith(("all ", "continuous"))),
                        sep="\n",
                    )
                results[status] += 1
            print(f"c {c} exact p 30 clocks {len(grid)}", dict(results))


if __name__ == "__main__":
    main(sys.argv[1])
