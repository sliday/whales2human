"""Reconstruct paired ranges and test the registered 20 m approach forecast."""
import argparse
import hashlib
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from io import BytesIO
from itertools import permutations
from pathlib import Path

import numpy as np
from PIL import Image
from pypdf import PdfReader

LATTE = "764f42ccabc5e98badad5d228d0218704b97c6f7f75de16ca23ab0a7522da963"
SWSS = "d63abe59950191c69c88b3d9500b35614ffcc755d3626155e0e7b362204ed8e3"
PAIRS = ("AB", "BC", "AC")
MINUTES = np.arange(675, 931)
FIRST = 2450
STEP = 3


def object_data(path, digest, page, key):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
            raise ValueError(f"Check the release of {path.name}")
        return PdfReader(stream).pages[page]["/Resources"]["/XObject"][key].get_data()


def tracks(root):
    # Each filled rectangle is one sample in LATTE Figure 1. B has the complete time axis.
    raw = object_data(root / "latte.pdf", LATTE, 378, "/Fm0")
    series = []
    for block in re.findall(rb"(?:(?:[\d.]+ ){4}re\nf\n)+", raw):
        dots = {}
        for line in block.split(b" re\nf\n")[:-1]:
            x, y, _, height = map(float, line.split())
            dots[x] = y + height/2
        series.append(dots)
    if list(map(len, series)) != [13739, 13749, 13743, 6958, 7527, 7041]:
        raise ValueError("Unexpected LATTE rectangle counts")
    grid = sorted(series[1])
    pixels = np.array([[line.get(x, np.nan) for x in grid] for line in series])
    z = (1829.88-pixels[:3]) * 800/(1829.88-1029.55)
    r = (pixels[3:]-276.293) * 3000/(914.719-276.293)
    gaps = abs(z - np.roll(z, -1, axis=0))
    r[~np.isfinite(gaps) | (gaps > r+20)] = np.nan
    bad = 2*r.max(axis=0) > r.sum(axis=0)+20
    print("complete triangles", np.isfinite(r).all(axis=0).sum(), "rejected", bad.sum())
    r[:, bad] = np.nan
    return z, r


def panels(root):
    raw = object_data(root / "swss.pdf", SWSS, 127, "/Im12")
    image = Image.open(BytesIO(raw))
    rgb = np.asarray(image.convert("RGB"), dtype=int)
    ink = np.asarray(image.convert("L")) < 45
    # Count the dark pixels shared with the first symbol at each possible centre.
    score = np.zeros(ink.shape, dtype=np.uint8)
    for y, x in zip(*np.nonzero(ink[164:176, 247:262])):
        score += np.roll(ink, (6-y, 7-x), axis=(0, 1))
    cols = np.rint(249+(MINUTES-660)*717/240).astype(int)
    profiles = np.full((3, len(cols)), np.nan)
    marks = [Counter() for _ in range(3)]
    for panel, zero in enumerate((68, 334, 600)):
        strength = score[zero+20:zero+185].max(axis=0)
        # Restrict symbol centres to the time axis, excluding lettering outside the plot.
        for x in np.flatnonzero(strength[157:1086] >= 31) + 157:
            minute = 660 + (int(x)-249)*240//717
            marks[panel][minute] = max(marks[panel][minute], int(strength[x]))
        for k, x in enumerate(cols):
            strip = rgb[zero-2:zero+185, x]
            red, green, blue = strip.T
            ys = np.flatnonzero((np.ptp(strip, axis=1) > 55) & (green <= np.maximum(red, blue)+55))
            if len(ys):
                profiles[panel, k] = 4*(np.median(ys)-2)
    return profiles, marks


def clock(z, profiles):
    slots = (MINUTES-MINUTES[0])*60//STEP
    starts = np.arange(z.shape[1]-slots[-1])
    indices = starts[:, None] + slots
    train = MINUTES <= 795
    costs = np.empty((3, 3, len(starts)))
    for panel in range(3):
        for tag in range(3):
            costs[panel, tag] = np.nanmean(abs(z[tag, indices[:, train]]-profiles[panel, train]), axis=1)
    orders = list(permutations(range(3)))
    loss = np.array([costs[range(3), order].mean(axis=0) for order in orders])

    def best():
        perm, start = np.unravel_index(loss.argmin(), loss.shape)
        order = orders[perm]
        offset = int(MINUTES[0]*60-FIRST-start*STEP)
        check = abs(z[list(order)][:, indices[start, ~train]]-profiles[:, ~train])
        error = np.nanmean(check)
        print("alignment", order, offset, "later error", error)
        loss[perm, abs(starts-start)*STEP < 300] = np.inf
        return order, offset, error

    order, offset, error = best()
    _, _, rival = best()
    if not (order == (1, 2, 0) and offset == 37732 and error < 25 and rival-error >= 20):
        raise ValueError("Depth-only alignment failed")
    return order, offset


@dataclass
class Decision:
    minute: int
    source: str
    past: np.ndarray
    current: np.ndarray
    horizontal: np.ndarray
    vertical: np.ndarray
    outcome: np.ndarray

    def forecast(self, toward="", amount=20):
        shift = np.array([amount if any(k in edge for k in toward) else 0 for edge in PAIRS])
        return np.hypot(np.maximum(0, self.horizontal-shift), self.vertical)


def select(z, r, marks, offset, window, threshold=31, deep=True, quiet=False):
    cuts, rows = Counter(), []
    for minute in window:
        tags = [k for k in "ABC" if marks[k][minute-2] >= threshold]
        if len(tags) != 1:
            cuts["no mark" if not tags else "multiple"] += 1
            continue
        i = (minute*60-offset-FIRST)//STEP
        past = [i-120//STEP, i]
        end = i+120//STEP
        if past[0] < 0 or not np.isfinite(r[:, past]).all():
            cuts["history"] += 1
            continue
        if deep and z[:, i].min() < 50:
            cuts["shallow"] += 1
            continue
        if end >= r.shape[1] or not np.isfinite(r[:, end]).all():
            cuts["outcome"] += 1
            continue
        depth = z[:, past]
        vertical = depth - np.roll(depth, -1, axis=0)
        horizontal = np.sqrt(np.maximum(0, r[:, past]**2 - vertical**2))
        predicted = np.maximum(0, 1.5*depth[:, 1] - .5*depth[:, 0])
        rows.append(Decision(minute, tags[0], r[:, past[0]], r[:, i], 1.5*horizontal[:, 1] - .5*horizontal[:, 0],
                             predicted - np.roll(predicted, -1), r[:, end]))
    if not quiet:
        print("selection", len(window), dict(cuts), "scored", len(rows))
    return rows


def errors(row, amount=20):
    edges = [i for i, pair in enumerate(PAIRS) if row.source in pair]
    keep = abs(row.current-row.outcome)
    base = abs(row.forecast()-row.outcome)
    cue = abs(row.forecast(row.source, amount)-row.outcome)
    wrong = [abs(row.forecast(k, amount)-row.outcome).mean() for k in "ABC" if k != row.source]
    all_pairs = abs(row.forecast("ABC", amount)-row.outcome)
    return [keep[edges].mean(), base[edges].mean(), cue[edges].mean(), base.mean(),
            cue.mean(), np.mean(wrong), all_pairs.mean()]


def report(label, rows, details=False):
    if not rows:
        print(label, "no cases")
        return
    scores = np.array([errors(row) for row in rows])
    gains = scores[:, 1]-scores[:, 2]
    print(label, len(rows), "errors", *scores.mean(axis=0), "gain", gains.mean(),
          "wins losses ties", sum(gains > 1e-9), sum(gains < -1e-9), sum(abs(gains) <= 1e-9))
    if not details:
        return
    for row, values, gain in zip(rows, scores, gains):
        print("case", row.minute, row.source, *values, gain)
    for key, groups in (("source", [row.source for row in rows]),
                        ("block", [(row.minute-796)//20 for row in rows])):
        for group in sorted(set(groups)):
            mask = np.array(groups) == group
            print(key, group, mask.sum(), "gain", gains[mask].mean(),
                  "omit", gains[~mask].mean() if not mask.all() else None)
    costs = [np.mean([errors(row, d)[2] for row in rows]) for d in range(101)]
    print("best grid reduction", np.argmin(costs), "error", min(costs))


def closing(row, before=False):
    drop = row.past-row.current if before else row.current-row.outcome
    involved = [row.source in pair for pair in PAIRS]
    return int(sum(drop[involved] > 20)), int(drop[involved.index(False)] > 20)


def grid(rows):
    # One common correction for both source distances at every minute.
    h, v, target = np.array([(row.horizontal[i], row.vertical[i], row.outcome[i])
                             for row in rows for i, pair in enumerate(PAIRS) if row.source in pair]).T
    steps = np.arange(1001) / 10
    forecasts = np.hypot(np.maximum(0, h[:, None]-steps), v[:, None])
    cost = abs(forecasts-target[:, None]).mean(axis=0)
    return steps[cost.argmin()], cost.min(), cost.min()-.05


def episodes(trials, minutes, ranges, offset):
    # Descriptive checks on the two-distance decreases, including a window before the cue minute.
    for minute in sorted(minutes):
        examples = [row for rows in trials.values() for row in rows if row.minute == minute]
        center = next(row for row in trials[0] if row.minute == minute)
        i = (minute*60-offset-FIRST)//STEP
        drops = np.array([c.current-c.outcome for c in examples])
        print("episode", minute, center.source, "pre-cue", *(ranges[:, i-240//STEP]-center.past),
              "prior", *(center.past-center.current), "after", *(center.current-center.outcome),
              "minimum", *drops.min(axis=0), "over20", *(drops > 20).sum(axis=0))


def clock_check(z, r, marks, offset, window):
    trials = {lag: select(z, r, marks, offset+lag, window, quiet=True)
              for lag in range(-30, 31, STEP)}
    shared = set.intersection(*({row.minute for row in rows} for rows in trials.values()))
    print("common minutes", len(shared), *sorted(shared))
    for before in (True, False):
        drops = [closing(row, before) for row in trials[0]]
        print("before" if before else "after", dict(Counter(d[0] for d in drops)),
              "other edge", sum(d[1] for d in drops))
    both = [{row.minute for row in rows if closing(row)[0] == 2} for rows in trials.values()]
    stable = set.intersection(*both)
    print("both on shared minutes", sorted(shared & both[len(both)//2]), "every offset", sorted(stable))
    episodes(trials, stable, r, offset)
    for lag, rows in trials.items():
        for label, sample in (("available", rows), ("common", [c for c in rows if c.minute in shared])):
            if not sample:
                continue
            scores = np.mean([errors(c) for c in sample], axis=0)
            step, minimum, lower = grid(sample)
            print("clock", lag, label, len(sample), *scores[1:6], step, minimum, lower,
                  "gain ceiling %", 100*(1-lower/scores[1]))


def describe_reversal(z, r, minute, source, times):
    """Positive values mean the tags drew nearer. Peak times are relative to the decision."""
    i = times[len(times)//2]
    for k, edge in enumerate(PAIRS):
        if source not in edge:
            continue
        x, y = map("ABC".index, edge)
        distance = r[k]
        vertical = abs(z[x]-z[y])
        knots = i + np.arange(-4, 3)*60//STEP
        print("reversal", minute, source, edge, "minute drops", *-np.diff(distance[knots]))
        for label, pair in (("before", knots[[0, 2]]), ("after", knots[[4, 6]])):
            lengths, heights = distance[pair], vertical[pair]
            if np.any(heights > lengths):
                print(label, "inconsistent geometry")
                continue
            horizontal = np.sqrt(lengths**2-heights**2)
            mixed = np.hypot(horizontal, heights[::-1])
            drop = lengths[0]-lengths[1]
            height_effect = (drop+mixed[1]-mixed[0])/2
            print(label, "vertical horizontal", height_effect, drop-height_effect)
        peaks = []
        for index in times:
            segment = distance[index-240//STEP:index+120//STEP+1]
            if np.isfinite(segment).all() and (segment == segment.max()).sum() == 1:
                peaks.append(int(segment.argmax())*STEP-240)
        if peaks:
            print("peak seconds", min(peaks), max(peaks), "after earliest cue",
                  sum(t > -120 for t in peaks), "unresolved", len(times)-len(peaks))
        else:
            print("unresolved peaks", len(times))


def reversals(z, r, marks, offset, window):
    counts = defaultdict(Counter)
    eligible, observed = [], []
    for minute in window:
        tags = [k for k in "ABC" if marks[k][minute-2] >= 31]
        stats = counts[min(len(tags), 2)]
        times = (minute*60-offset-FIRST-np.arange(-30, 31, STEP)) // STEP
        if not np.isfinite(r[:, times[:, None]+np.array([-40, 0, 40])]).all():
            stats["missing forecast ranges"] += 1
            continue
        if z[:, times].min() < 50:
            stats["shallow"] += 1
            continue
        if not np.isfinite(r[:, times-80]).all():
            stats["missing earlier history"] += 1
            continue
        stats["minutes"] += 1
        eligible.append(minute)
        outward = r[:, times-40] - r[:, times-80]
        inward = r[:, times] - r[:, times+40]
        for source in "ABC":
            sides = [k for k, edge in enumerate(PAIRS) if source in edge]
            passed = (outward[sides] > 20).all() and (inward[sides] > 20).all()
            role = "marked" if source in tags else "other"
            stats[(role, bool(passed))] += 1
            if passed:
                observed.append((len(eligible)-1, source))
                print("survivor", minute, source, "flags", "".join(tags) or "none",
                      "minimum increases", *outward[sides].min(axis=1),
                      "minimum decreases", *inward[sides].min(axis=1))
                describe_reversal(z, r, minute, source, times)
    for n, stats in sorted(counts.items()):
        print("reversal counts", n, dict(stats))
    print("eligible", window.start, len(eligible), "reversals", len(observed))
    if not observed:
        return
    hits = [sum(marks[k][eligible[(j+shift) % len(eligible)]-2] >= 31 for j, k in observed)
            for shift in range(len(eligible))]
    print("marked reversals", hits[0], "as many", sum(h >= hits[0] for h in hits), "of", len(hits))
    for lag in (-2, -1, 0, 1, 2):
        flags = [int(marks[k][eligible[j]-2+lag] >= 31) for j, k in observed]
        print("mark offset", lag, "hits", sum(flags), "flags", *flags)


def main(root):
    z, r = tracks(root)
    profiles, panels_by_minute = panels(root)
    order, offset = clock(z, profiles)
    marks = {"ABC"[tag]: panel for tag, panel in zip(order, panels_by_minute)}
    print("marked minutes", {tag: len(panel) for tag, panel in marks.items()})
    window = range(796, 929)
    primary = select(z, r, marks, offset, window)
    report("primary", primary, True)
    thinned = []
    for row in primary:
        if not thinned or row.minute-thinned[-1].minute >= 2:
            thinned.append(row)
    report("thinned", thinned)
    for shift in (-30, 30):
        report(f"offset{shift:+}", select(z, r, marks, offset+shift, window))
    report("all depths", select(z, r, marks, offset, window, deep=False))
    report("template32", select(z, r, marks, offset, window, threshold=32))
    report("early", select(z, r, marks, offset, range(675, 796)))
    clock_check(z, r, marks, offset, window)
    reversals(z, r, marks, offset, window)
    reversals(z, r, marks, offset, range(675, 790))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    main(parser.parse_args().root)
