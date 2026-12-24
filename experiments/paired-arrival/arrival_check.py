"""T-2608. Recheck the six T-2126 matches with disjoint clock references. See arrival-plan.md."""

import argparse
import sys
from bisect import bisect_left
from collections import Counter
from itertools import chain
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from marks import CASES, CONTROL, U, matches, read, runs
from arrival import assess, event_order


def signatures(t):
    # Seven gaps in integer microseconds. Compare variance without square roots.
    if len(t) < 8:
        return np.array([], int), np.empty((0, 7))
    gaps = np.lib.stride_tricks.sliding_window_view(np.diff(t), 7)
    ids = np.flatnonzero((gaps.min(1) >= 200_000) & (gaps.max(1) <= 3 * U))
    g = gaps[ids]
    keep = 7 * (g * g).sum(1) - g.sum(1) ** 2 > (7 * 25_000) ** 2
    return ids[keep], g[keep]


def reciprocal(left, right):
    i, a = signatures(left)
    j, b = signatures(right)
    near = cKDTree(a).query_ball_tree(cKDTree(b), 2000, p=np.inf)
    uses = Counter(chain.from_iterable(near))
    return [(int(i[k]), int(j[x[0]])) for k, x in enumerate(near) if len(x) == 1 and uses[x[0]] == 1]


def references(a, b, start, first):
    left = a.t[: bisect_left(a.t, start)]
    right = b.t[: bisect_left(b.t, first - 300 * U)]
    matches = reciprocal(left, right)
    times = sorted({(left[i + k], right[j + k]) for i, j in matches for k in range(8)})
    bouts = []
    last = None
    for u, v in times:
        if last is None or u - last > 60 * U:
            bouts.append([])
        bouts[-1].append((u / U, v / U))
        last = u
    return len(matches), bouts


def data(a, b, pairs):
    return [(a.t[i] / U, b.t[j] / U, abs(a.z[a.t[i]] - b.z[b.t[j]]) / 1600) for i, j in pairs]


def nominal(run, shift, cap):
    return assess(run, clock=(shift, shift), error=0, ppm=0, cap=cap)


def control(tracks):
    a, b = (tracks[tag] for tag in CONTROL)
    pairs = reciprocal(a.t, b.t)
    nearby = [(i, j) for i, j in pairs if abs(b.t[j] + 6586 * U - a.t[i]) <= 2_500_000]
    for step in (7, 5):
        groups = runs(nearby, 8, step)
        print(
            "one animal: max step, unique, near, runs, distinct paired marks",
            step, len(pairs), len(nearby), len(groups), len(set(chain.from_iterable(groups))),
        )
        for cap in [1.0, 2.5]:
            counts = Counter()
            for group in groups:
                obs = data(a, b, group)
                fit = nominal(obs, 6586, cap)
                key = "early" if max(obs[-1][0], obs[-1][1] + 6586) < 36900 else "other"
                counts[key, fit.first, fit.paths] += 1
            print("point order, paths", cap, dict(counts))


def relative(dt):
    return event_order((dt - 20000, dt + 20000), (0, 0))


def inspect(a, b, start, onset, offset, starts, history):
    groups = runs(starts, 6)
    pairs = set(chain.from_iterable(groups))
    reused = [sum(n > 1 for n in Counter(p[k] for p in pairs).values()) for k in (0, 1)]
    clean = not any(reused)
    first = b.t[min(j for i, j in pairs)]
    refs, bouts = references(a, b, start, first)
    print(
        a.tag, b.tag,
        "starts/runs/pairs",
        len(starts),
        len(groups),
        len(pairs),
        "competing",
        not clean,
        "earlier starts/bouts",
        refs,
        len(bouts),
    )
    passed = clean and len(bouts) >= 2
    earlier = list(chain.from_iterable(bouts))
    if clean:
        for cap in [1.0, 2.5]:
            all_marks = data(a, b, sorted(pairs))
            result = assess(all_marks, earlier, cap=cap, error=0, ppm=0)
            print(
                "  joint",
                cap,
                "changes to B in ms",
                {
                    k: tuple(round((end - offset / U) * 1000, 3) for end in bounds)
                    for k, bounds in result.offsets.items()
                },
            )
    else:
        print("  reused marks A, B", *reused)
    for group in groups:
        obs = data(a, b, group)
        times = [b.t[group[k][1]] for k in [0, -1]]
        beat = not history and any(120 * U < a.t[i] - start <= 180 * U for i, j in group[1:])
        print(
            "  marks",
            len(group),
            "beat",
            beat,
            "vs start/decision",
            *[relative(t - onset) for t in times],
            relative(times[-1] - onset - 180 * U),
            "B span s",
            *(round((t - onset) / U, 3) for t in times),
        )
        for cap in [1.0, 2.5]:
            point = nominal(obs, offset / U, cap)
            fit = assess(obs, earlier, cap=cap)
            witness = assess(obs, earlier, cap=cap, error=0, ppm=0)
            fits = [fit] + [
                assess(obs, chain.from_iterable(bouts[:k] + bouts[k + 1 :]), cap=cap) for k in range(len(bouts))
            ]
            passed &= all(r.first == "A" and "A" in r.paths for r in fits)
            print(
                "  cap",
                cap,
                "point",
                point.first,
                point.paths,
                "prior",
                fit.first,
                fit.paths,
                "exact",
                witness.paths,
                "lag s",
                *(round(x, 6) for x in fit.delay),
                "drop",
                dict(Counter((r.first, r.paths) for r in fits[1:])),
            )
    print("  robust A", passed)
    return passed


def cases(tracks, may, march):
    passed = 0
    for atag, i, btag, j, offset, history in CASES:
        a, b = tracks[atag], tracks[btag]
        start, onset = a.openings[i - 1], b.openings[j - 1]
        hits = matches(a, b, start, onset, offset, history)
        shifted = [len(matches(a, b, start, onset, offset, history, dt)) for dt in (-60, 60)]
        print("openings", i, j, "shifted starts", shifted)
        if not hits:
            raise ValueError(f"No match at {atag} {i}, {btag} {j}")
        # Rebuild both prefixes independently, including the opening selection.
        cutoff = onset + 180 * U
        left, right = a.prefix(cutoff + offset), b.prefix(cutoff)
        first = min(b.t[v] for u, v in hits)
        assert (left.openings[i - 1], right.openings[j - 1]) == (start, onset)
        assert matches(left, right, start, onset, offset, history) == hits
        assert references(left, right, start, first) == references(a, b, start, first)
        passed += inspect(a, b, start, onset, offset, hits, history)
        if atag == "sw18_140a":
            for u, v in hits:
                may.add((tuple(t / U for t in a.t[u : u + 6]), tuple(t / U for t in b.t[v : v + 6])))
        if atag.startswith("sw15_061"):
            march[atag[-1]] = [
                tuple(t / U for t in (a.t[u : u + 6] if atag.endswith("b") else b.t[v : v + 6]))
                for u, v in hits
            ]
    print("robust A leads", passed, "of", len(CASES))


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("clall", type=Path)
    args.add_argument("may_audio", type=Path, nargs="?", help="S04 folder for 20 May audio and annotations")
    args.add_argument("--stereo", type=Path, help="root with S07 and S19A for the March coverage check")
    opts = args.parse_args()
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    tracks = read(opts.clall)
    may, march = set(), {}
    cases(tracks, may, march)
    control(tracks)
    if opts.stereo:
        from clip_check import check_stereo

        check_stereo(opts.stereo, march)
    if opts.may_audio:
        from clip_check import check_audio

        check_audio(opts.may_audio, sorted(may))
