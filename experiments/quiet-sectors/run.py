"""T-2121. Audit the 20–55 s pairs in the original recordings. See plan.md."""
import argparse
import csv
import sys
from collections import namedtuple
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import extract
import summary

Event = namedtuple("Event", "index az kind time height")
TESTS = ("prior", "earlier", "no_veto", "outside")


def wrap(a):
    return (a + 180) % 360 - 180


def pairs(row):
    events = [Event(int(i), int(az), kind, 5 * int(t), int(h))
              for i, az, kind, t, h, _ in (s.split(":") for s in row["events"].split())
              if float(h) < 45]
    for a in events:
        for b in events:
            if (a.kind == "stop" and b.kind == "start" and a.index != b.index
                    and abs(wrap(a.az - b.az)) >= 90 and 20 <= abs(b.time - a.time) <= 55):
                yield a, b


def in_sector(strong, center):
    return strong[np.abs(wrap(strong[:, 1] - center)) < 6, 0]


def empty(strong, center, start):
    t = in_sector(strong, center)
    return not np.any((t >= start) & (t < start + 120))


def reproduces(strong, event):
    t = in_sector(strong, event.az)
    counts = np.diff(np.searchsorted(t, event.time + 5 * np.arange(-24, 25)))
    if event.kind == "stop":
        counts = counts[::-1]
    return not counts[:24].any() and counts[24] >= 2 and (counts[24:] >= 2).sum() >= 10


def possible_copy(group, all_peaks):
    """At least three peaks have earlier, stronger arrivals at a common delay."""
    lags = []
    for i, (t, az, _, level) in enumerate(group):
        dt = t - all_peaks[:, 0]
        mask = ((dt >= .008) & (dt <= 1.25) & (all_peaks[:, 3] > level)
                & (np.abs(wrap(all_peaks[:, 1] - az)) >= 12))
        lags.extend((d, i) for d in dt[mask])
    lags.sort()
    for j, (start, _) in enumerate(lags):
        which = set()
        for k in range(j, len(lags)):
            d, i = lags[k]
            if d - start > .010:
                break
            which.add(i)
            if len(which) >= 3:
                return True
    return False


def trains(relaxed, stop, center, height, outside=False):
    """Same blind search for both orders and all azimuths. No B start time."""
    t, az, el = relaxed[:, :3].T
    offset = np.abs(wrap(az - center))
    sector = (offset >= 6) & (offset < 12) if outside else offset < 6
    chosen = relaxed[(t >= stop - 65) & (t < stop - 5) & sector & (np.abs(el - height) <= 8)]
    kept = []
    for row in chosen:
        if not kept or row[0] - kept[-1][0] >= .25:
            kept.append(row)
    for j in range(len(kept) - 3):
        group = np.array(kept[j:j + 4])
        gaps = np.diff(group[:, 0])
        if (np.all((gaps > .25) & (gaps < 1.6))
                and np.ptp(wrap(group[:, 1] - center)) <= 4 and np.ptp(group[:, 2]) <= 6):
            yield group, possible_copy(group, relaxed)


def search(relaxed, stop, center, height):
    candidates = list(trains(relaxed, stop, center, height))
    first = next((g for g, veto in candidates if not veto), None)
    edge = next((g for g, veto in trains(relaxed, stop, center, height, True) if not veto), None)
    flags = (first is not None, first is not None and first[-1, 0] < stop - 10,
             bool(candidates), edge is not None)
    return tuple(int(b) for b in flags), sum(v for _, v in candidates), first


def background(noise, p, q):
    left, right = sorted((p, q))
    length = right - left
    if not np.isfinite(noise[left-length:right+length]).all():
        raise ValueError("non-finite noise in a comparison")
    flanks = np.median(noise[left-length:left]) + np.median(noise[right:right+length])
    return np.median(noise[left:right]) - flanks / 2


def audit(line, r, a, b, data):
    p, q = a.time, b.time
    clip, strong, relaxed = data["clip"], data["strong"], data["relaxed"]
    start, end = min(p, q) - 120, max(p, q) + 120
    issues = []
    if start < 0 or end > data["seconds"]:
        issues.append("edge")
    if np.any((clip >= start) & (clip < end)):
        issues.append("clip")
    if not reproduces(strong, a):
        issues.append("A")
    if not reproduces(strong, b):
        issues.append("B")
    result = dict(line=line, A=a.index, B=b.index, p=p, q=q, recording=r["recording"],
                  deployment=r["recorder"], lag=q-p, audit="+".join(issues) or "ok",
                  controls="", prior="", earlier="", no_veto="", outside="",
                  rotated="", vetoes="", noise_dB="", lead_s="")
    if issues:
        return result, None
    observed, vetoes, first = search(relaxed, p, b.az, b.height)
    control = []
    for center in range(b.az + 15, b.az + 360, 15):
        if abs(wrap(center - a.az)) >= 90 and empty(strong, center, q - 120):
            flags, _, _ = search(relaxed, p, center, b.height)
            control.append("".join(map(str, flags)))
        else:
            control.append("-")
    result.update(zip(TESTS, observed))
    result.update(controls=23 - control.count("-"), rotated=" ".join(control),
                  vetoes=vetoes, noise_dB=f"{background(data['noise'], p, q):.6f}",
                  lead_s="" if first is None else f"{p-first[-1, 0]:.6f}")
    return result, first


def score(root):
    declared = {int(r["hunts_line"]): r["recording"] for r in extract.rows(HERE / "recordings.csv")}
    actual, cases = {}, []
    with (root / "witnesses.csv").open("w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["line", "A", "B", "p", "q", "t", "az", "el", "snr"])
        for line, r in enumerate(extract.rows(root / "hunts.csv"), 2):
            use = list(pairs(r))
            if not use:
                continue
            name = actual[line] = r["recording"]
            with np.load(root / "arrivals" / (name + ".npz"), allow_pickle=False) as cache:
                data = dict(cache)
            for a, b in use:
                result, first = audit(line, r, a, b, data)
                cases.append(result)
                if first is not None:
                    out.writerows([line, a.index, b.index, a.time, b.time, *v] for v in first)
    if declared != actual:
        raise ValueError("selection disagrees with the pre-score inventory")
    with (root / "cases.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(cases[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(cases)
    summary.report(root / "cases.csv")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--reuse", action="store_true", help="use arrivals just written by extract.py")
    args = parser.parse_args()
    if args.reuse:
        extract.inputs(args.root)
    else:
        extract.extract(args.root)
    score(args.root)
