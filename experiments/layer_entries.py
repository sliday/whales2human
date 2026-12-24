"""Reconstruct T-481 runs. Did B enter the current band in its last step?"""
import argparse
from collections import Counter
from dataclasses import replace
import math
from pathlib import Path
import runpy

import numpy as np


clock = runpy.run_path(str(Path(__file__).with_name("layer_clocks.py")))
PAIRS = clock["PAIRS"]
MINUTE = clock["MINUTE"]
EXTRA = {"bd": ("255b", "255d"), "cd": ("255c", "255d")}
SHIFTS = (0, -20000, -16900, -16800, -16700, -100, 100, 20000)


def shorter(track, minutes):
    last = np.flatnonzero(track.valid)[-1] - minutes
    valid = track.valid.copy()
    valid[last+1:] = False
    return replace(track, valid=valid, history={i: v for i, v in track.history.items() if i <= last})


def geometry(a, b, row, shift, previous):
    """All four gaps use depths available by this decision."""
    i = int(np.flatnonzero(b.labels == row.b)[0])
    j = int(np.flatnonzero(a.labels == row.a)[0])+1
    if not MINUTE <= b.start+i*MINUTE-a.start-j*MINUTE-shift < 2*MINUTE:
        raise ValueError("Check lag")
    old = (a.depth[j-2]+a.depth[j-1])/2
    x, now = b.depth[i-1:i+1]
    prior = abs(x-old) <= 75
    entry = abs(x-row.center) > 75
    moved = abs(now-old) <= 75
    # At t-60 the follow-up uses t and t+60, covered at every scored t.
    history = i-1 in b.history and j-1 in a.history
    enough = min(x, old) >= 100
    if previous != (history and enough and prior):
        raise ValueError("Run start disagrees with prefix")
    if previous:
        reason = "later"
    elif prior:
        reason = "depth" if history else "history"
    elif entry:
        reason = "recipient" if moved else "both"
    else:
        reason = "either" if moved else "center"
    return reason, int(entry), (x-old, now-old, x-row.center, now-row.center)


def cases(tracks, pair, shift):
    rows, counts = [], Counter()
    for caller, recipient, delta in ((*pair, -shift), (*pair[::-1], shift)):
        a, b = tracks[caller], tracks[recipient]
        view, flow = clock["direction"](a, b, delta)
        counts.update(flow)
        times = {v.time for v in view.values()}
        for r in sorted(view.values(), key=lambda v: v.time):
            reason, entry, gaps = geometry(a, b, r, delta, r.time-MINUTE in times)
            rows.append((recipient, r, reason, entry, gaps))
    return rows, counts


def losses(train, test):
    x = np.array([r.x for r in train])
    z = np.array([r.x for _, r, *_ in test])
    h, cue = (clock["fit"](x, np.array([getattr(r, label) for r in train]), z)
              for label in ("stay", "mark"))
    m = np.array([r.mark for _, r, *_ in test])
    y = np.array([r.stay for _, r, *_ in test])
    change = math.log(1.5)*(m-np.exp(-np.logaddexp(0., -cue)))
    return np.logaddexp(0., (1-2*y)*np.array([h, h+change])).T


def summarize(label, rows, loss, ref, details):
    first = np.array([k != "later" for _, _, k, _, _ in rows])
    enters = np.array([bool(v) for _, _, _, v, _ in rows])
    runs = first.cumsum()
    gain = loss[:, 0]-loss[:, 1]
    per_run = np.bincount(runs, gain)[1:]/np.bincount(runs)[1:]
    keys = {r.b for _, r, k, v, _ in rows if k != "later" and v}
    print("runs", *label, len(per_run), f"{per_run.mean():+.9f}", len(ref-keys), len(keys-ref))
    if details:
        for n, (b, r, kind, v, gaps) in enumerate(rows):
            print("row", *label, b, r.b, r.a, r.mark, r.stay, runs[n], kind, v,
                  *(f"{x:.9f}" for x in (*gaps, *loss[n])))

    def show(name, mask):
        take = [r for ok, (_, r, *_) in zip(mask, rows) if ok]
        values = gain[mask]
        leave = (values.sum()-values)/(len(values)-1) if len(values) > 1 else []
        scores = [f"{z:.9f}" for z in (*loss[mask].mean(axis=0), values.mean())] if take else ["NA"]*3
        limits = [f"{z:+.9f}" for z in (min(leave), max(leave))] if len(leave) else ["NA"]*2
        print("part", *label, name, len(take), sum(r.mark for r in take), sum(r.stay for r in take),
              *scores, *limits)

    show("all", np.ones(len(rows), dtype=bool))
    show("first", first)
    show("entered", first & enters)
    show("inside", first & ~enters)
    show("later-entry", ~first & enters)
    if label[1:] == (0, 0):
        for reason in ("history", "depth", "recipient", "center", "either", "both"):
            show(reason, np.array([k == reason for _, _, k, _, _ in rows]))
        for b in sorted({b for b, *_ in rows}):
            show("to-"+b, first & enters & np.array([tag == b for tag, *_ in rows]))
    return gain.mean(), per_run.mean(), gain[first].mean()


def approach(name, rows, loss, tracks, details):
    """Use one fixed reference for the entire four-minute look back."""
    split = {"entries": [], "prior": [], "remaining": []}
    if name == "bd":
        split["omit-stays"] = []
    for (b, r, reason, entry, _), (before, after) in zip(rows, loss, strict=True):
        if reason == "later" or not entry:
            continue
        i = (r.time-tracks[b].start)//MINUTE
        gaps = tracks[b].depth[i-4:i+1]-r.center
        same = np.all(gaps[:4] > 75) or np.all(gaps[:4] < -75)
        prior = same and np.all(np.diff(abs(gaps[:4])) < 0)
        if details:
            print("path", name, b, r.b, int(prior), *(f"{v:.9f}" for v in gaps))
        item = r.mark, r.stay, before-after
        split["entries"].append(item)
        split["prior" if prior else "remaining"].append(item)
        if name == "bd" and r.b not in (41923, 42006):
            split["omit-stays"].append(item)
    means = {}
    for kind, group in split.items():
        if group:
            means[kind] = np.mean([s for _, _, s in group])
        print("approach", name, kind, len(group), sum(m for m, _, _ in group),
              sum(y for _, y, _ in group), f"{means[kind]:+.9f}" if group else "NA")
    return means


def run(path, details, check_approach):
    tracks = clock["load"](path, ("255d",))
    regular = {g: cases(tracks, pair, 0) for g, pair in PAIRS.items()}
    if [len(v[0]) for v in regular.values()] != [226, 26, 23, 84]:
        raise ValueError("Recheck original four pairs")
    checks = {"bd": (29, .009451, -.010249, .014009), "cd": (16, -.016251, -.015276, -.016510)}
    average = {}
    for name in (*PAIRS, *EXTRA):
        group = 8 if name in EXTRA else name
        train = [r for g, (block, _) in regular.items() if g != group for _, r, *_ in block]
        for trim in ((0, 30, 60) if name in EXTRA else (0,)):
            data = {**tracks, "255d": shorter(tracks["255d"], trim)}
            for shift in (SHIFTS if name in EXTRA else (0,)):
                rows, counts = cases(data, EXTRA[name], shift) if name in EXTRA else regular[name]
                label = (name, trim, shift)
                print("flow", *label, len(train), *(counts[k] for k in
                      ("B", "A", "shallow", "outside", "future", "keep")))
                if not rows:
                    raise ValueError("No forecasts in a planned comparison")
                if not shift:
                    ref = {r.b for _, r, k, v, _ in rows if k != "later" and v}
                loss = losses(train, rows)
                scores = summarize(label, rows, loss, ref, details)
                if name in checks and not trim and not shift:
                    size, *expected = checks[name]
                    if len(rows) != size or max(abs(v-w) for v, w in zip(scores, expected)) > 1e-6:
                        raise ValueError("Check T-481 extra pair results")
                if check_approach and not trim and not shift:
                    average[name] = approach(name, rows, loss, tracks, details)
    if check_approach:
        for kind in ("entries", "remaining"):
            for drop in (0, *PAIRS):
                group = [g for g in PAIRS if g != drop and kind in average[g]]
                gain = np.mean([average[g][kind] for g in group]) if group else None
                print("equal", kind, drop, ",".join(map(str, group)) or "-",
                      f"{gain:+.9f}" if group else "NA")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("supplement", type=Path)
    cli.add_argument("--details", action="store_true")
    cli.add_argument("--approach", action="store_true")
    args = cli.parse_args()
    run(args.supplement, args.details, args.approach)
