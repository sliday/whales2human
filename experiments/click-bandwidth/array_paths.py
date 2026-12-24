"""Lock a four-hydrophone path audit without reading any reduced-band results."""
import argparse
from collections import Counter
import csv
from pathlib import Path
import sys

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from array_inputs import FILES, PREVIOUS, RATE, SECONDS, names, verify
from pair import HALF, PIECE, RADIUS, SHIFT, delay, match, snippet
import score

EDGE = .38
DEPTH = 19.4
LAST = 2800
STAGES = ("all", "direction", "path", "nominal")
FIELDS = ("date", "sample", "top", "side", "a", "b", "c", "repeat", "a2", "b2", "c2",
          "stage", "echo", "score", "common", "nominal")


def pieces(directory, previous=False):
    for filename, start in (PREVIOUS if previous else FILES).items():
        sensors = [np.memmap(verify(directory / k), dtype="<f4", mode="r") for k in names(filename)]
        for offset in range(0, RATE * SECONDS, PIECE):
            part = [np.array(y[offset:offset + PIECE], dtype=float) for y in sensors]
            for i, y in enumerate(part):
                if (not np.isfinite(y).all() or np.ptp(y) == 0
                        or any(np.array_equal(y, x) for x in part[:i])):
                    raise ValueError(f"Invalid channel {i} in {filename} at {offset}")
            yield filename[:10], start * RATE + offset, part


def rising(delays):
    x = np.array([0, *delays])
    transit = np.sqrt(2) * np.linalg.norm(x - x.mean())
    return 22 <= transit <= 36 and np.mean(delays) <= -3


def clear(traces, centers, first):
    for trace, main, t in zip(traces, centers, first):
        if t + LAST + 100 >= len(trace) or t < 800:
            return False
        if np.max(abs(trace[t - 800:t - 49])) >= .5 * np.max(abs(snippet(trace, main))):
            return False
    return True


def inverted(trace, t, direct):
    """Signed cosine against the inverted first pulse at every later sample."""
    pulse = -snippet(trace, t)
    strip = trace[t - HALF:t + LAST + 65 + HALF + 1]
    if direct:
        windows = sliding_window_view(strip, pulse.size)
        products = windows @ pulse
        norms = np.linalg.norm(windows, axis=1)
    else:
        products = np.correlate(strip, pulse, mode="valid")
        norms = np.sqrt(np.convolve(strip * strip, np.ones(pulse.size), mode="valid"))
    scale = np.linalg.norm(pulse)
    valid = (scale > 0) & (norms >= .2 * scale)
    return np.divide(products, norms * scale, where=valid, out=np.full(len(norms), -1.))


def reflection(curves, delays, spacing, edge=EDGE):
    # Each lower channel can refine its own prediction by two samples.
    gaps = np.arange(max(200, spacing + 100), LAST + 1)
    extra = gaps * edge * np.sqrt(2 / 3) / DEPTH
    use = abs(extra + 2 * np.mean(delays)) <= 6
    if not use.any():
        return None, -1., -1.
    gaps = gaps[use]
    predicted = gaps + np.rint(extra[use]).astype(int)
    sides = np.minimum.reduce([sliding_window_view(v, 5).max(axis=1) for v in curves[1:]])
    image = np.minimum(curves[0][gaps], sides[predicted - 2])
    common = np.minimum(curves[0][gaps], sides[gaps - 2])
    best = int(np.argmax(image))
    return int(gaps[best]), image[best], common.max()


def passes(result):
    _, image, common = result
    return image >= .60 and image - common >= .10


def path(traces, first, spacing, direct):
    delays = [t - first[0] for t in first[1:]]
    curves = [inverted(y, t, direct) for y, t in zip(traces, first)]
    return reflection(curves, delays, spacing), reflection(curves, delays, spacing, .50)


def examine(traces, raw, center, ref, counts, direct, shifted=False):
    top = traces[0]
    offsets = []
    for i in range(1, 4):
        offset, _ = match(top, traces[i], raw[0], raw[i], center)
        offsets.append(offset)
    a, b, c = offsets
    if a is None:
        return None
    centers = [center + (x or 0) for x in (0, a, b, c)]
    four = b is not None and c is not None
    single = None
    if four and not shifted:
        counts["four_triggers"] += 1
        if rising(offsets) and clear(traces, centers, centers):
            counts["rising_first"] += 1
            observed, _ = path(traces, centers, 0, direct)
            if passes(observed):
                counts["single"] += 1
                single = [center, *offsets, *observed]
    if ref is None:
        return None, single
    counts["all"] += 1
    side = score.lag(snippet(traces[1], centers[1], RADIUS), RATE, reference=True, direct=direct)
    counts["agree"] += int(score.hit(ref, side, RATE))
    counts["missing"] += int(side is None)
    row = dict(top=ref, side=side, a=a, b=b, c=c)
    if not four:
        return dict(row, stage="other_sensor"), single
    mate = max((center - ref, center + ref), key=lambda t: abs(top[t]))
    row["repeat"] = mate - center
    if abs(top[mate]) < .25 * abs(top[center]):
        return dict(row, stage="faint"), single
    others = [delay(top, y, mate) for y in traces[1:]]
    row.update(zip(("a2", "b2", "c2"), others))
    if any(o is None or abs(o - m) > 3 for o, m in zip(others, offsets)):
        return dict(row, stage="second"), single
    first = centers if mate > center else [mate + x for x in (0, *others)]
    if not clear(traces, centers, first):
        return dict(row, stage="earlier_or_edge"), single
    if not rising(offsets) or not rising(others):
        return dict(row, stage="geometry"), single
    counts["direction"] += 1
    result, nominal = path(traces, first, ref, direct)
    g, image, common = result
    row.update(echo=g, score=round(float(image), 6), common=round(float(common), 6),
               nominal=int(passes(nominal)))
    counts["path"] += int(passes(result))
    counts["nominal"] += int(passes(nominal))
    return dict(row, stage="path" if passes(result) else "reflection"), single


def process(raw, base, date, counts, direct, matches, singles):
    traces = [score.band(x, RATE, 15_000) for x in raw]
    fake = [traces[0], np.roll(traces[1], -SHIFT), *traces[2:]]
    fake_raw = [raw[0], np.roll(raw[1], -SHIFT), *raw[2:]]
    screen, decoys = Counter(), Counter()
    for center in score.candidate_centers(traces[0], RATE, "S09", screen, base):
        ref = score.lag(snippet(traces[0], center, RADIUS), RATE, reference=True, direct=direct)
        if ref is None:
            counts["no_ref"] += 1
        else:
            examine(fake, fake_raw, center, ref, decoys, direct, shifted=True)
        decision = examine(traces, raw, center, ref, counts, direct)
        if decision is None:
            counts["no_a"] += int(ref is not None)
            continue
        row, single = decision
        if single:
            t, a, b, c, gap, image, common = single
            singles.writerow([date, base + t, a, b, c, gap, f"{image:.6f}", f"{common:.6f}"])
        if row:
            if row["stage"] != "path":
                counts[row["stage"]] += 1
            matches.writerow(dict(row, date=date, sample=base + center))
    counts.update(screen)
    counts.update({f"shift_{k}": decoys[k] for k in STAGES})


def lock(directory, target, direct, previous):
    target.mkdir(parents=True, exist_ok=True)
    totals = {}
    with (target / "arrivals.csv").open("w", newline="") as m, (target / "singles.csv").open("w", newline="") as s:
        matches = csv.DictWriter(m, fieldnames=FIELDS, lineterminator="\n")
        matches.writeheader()
        singles = csv.writer(s, lineterminator="\n")
        singles.writerow(["date", "sample", "a", "b", "c", "echo", "score", "common"])
        for date, base, raw in pieces(directory, previous):
            counts = totals.setdefault(date, Counter())
            process(raw, base, date, counts, direct, matches, singles)
    exclusions = ("other_sensor", "faint", "second", "earlier_or_edge", "geometry", "reflection")
    columns = ("blocks", "level", "edge", "local", "no_ref", "no_a", "all", "agree", "missing",
               *exclusions, "direction", "path", "nominal", "four_triggers", "rising_first", "single",
               *("shift_" + k for k in STAGES))
    with (target / "array-screens.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["date", *columns])
        for date, counts in totals.items():
            if (counts["blocks"] != sum(counts[k] for k in columns[1:7])
                    or counts["all"] != sum(counts[k] for k in exclusions) + counts["path"]):
                raise ValueError(f"Missing screen decision on {date}")
            writer.writerow([date, *(counts[k] for k in columns)])
            print(date, *(f"{k}={counts[k]}" for k in (*STAGES, "single")), flush=True)


def planted():
    base = np.arange(25000) - 10000
    pulse = np.exp(-(base / 7) ** 2) * np.cos(2 * np.pi * .065 * base)
    for direct in (False, True):
        for increase in (20, 0):
            raw = [np.roll(pulse + .8 * np.roll(pulse, 400)
                           - .7 * np.roll(pulse, 1250 + (increase if i else 0)), dt)
                   for i, dt in enumerate([0, -25, -4, -1])]
            traces = [score.band(x, RATE, 15_000) for x in raw]
            ref = score.lag(snippet(traces[0], 10000, RADIUS), RATE, reference=True, direct=direct)
            row, single = examine(traces, raw, 10000, ref, Counter(), direct)
            assert ref == 400 and (row["stage"] == "path") == bool(increase), row
            assert bool(single) == bool(increase)
            if increase:
                assert row["echo"] == 1250
            else:
                assert row["stage"] == "reflection" and row["common"] > .99
    print("4 ms pair and 12.5 ms reflection recovered. Equal-delay copy rejected.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--direct", action="store_true")
    parser.add_argument("--previous", action="store_true")
    parser.add_argument("--planted", action="store_true")
    parser.add_argument("directory", type=Path, nargs="?")
    parser.add_argument("target", type=Path, nargs="?")
    args = parser.parse_args()
    if args.planted:
        planted()
    elif args.directory is not None and args.target is not None:
        lock(args.directory, args.target, args.direct, args.previous)
    else:
        parser.error("specify input and output directories")
