"""Post-score sensitivity check. No sound saved. See decisions.md."""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import extract
import run
import summary

FS = extract.FS
STARTS = (15.4, 35.4, 55.4)  # relative to p-70
TAPER = (1 - np.cos(np.linspace(0, np.pi, 16))) / 2
WINDOW = np.r_[TAPER, np.ones(96), TAPER[::-1]].astype("f4")


def template(strong, b):
    chosen = []
    for row in strong:
        t, az, _, _ = row
        if (b.time <= t < b.time + 120 and abs(run.wrap(az-b.az)) < 6
                and (not chosen or t - chosen[-1][0] >= .25)):
            chosen.append(row)
            if len(chosen) == 4:
                return chosen
    return []


def insert(x, p, four, noise, times, target):
    y = x[:, (p-70)*FS:p*FS].copy()
    for (u, _, _, snr), v in zip(four, times):
        gain = 10 ** ((noise[p-70+int(v)] + target - noise[int(u)] - snr) / 20)
        i, j = round(u*FS), round(v*FS)
        y[:, j-48:j+80] += gain * x[:, i-48:i+80] * WINDOW
    return y


def trial(y, cal, low, b, times):
    strong, _ = extract.localize(y, cal, low, False)
    trace = []
    relaxed, _ = extract.localize(y, cal, low, True, trace)
    mark = run.in_sector(strong, b.az)
    visible = np.any((mark >= 5) & (mark < 65))
    trains = [g[:, 0] for g, veto in run.trains(relaxed, 70, b.az, b.height) if not veto]
    recovered = bool(times.size) and any(np.max(np.abs(g-times)) <= .004 for g in trains)
    flags = tuple(map(int, (visible, bool(trains), recovered, np.any(np.abs(y) >= .999))))
    hits = [sum(np.any(abs(stage - t) <= .004) for t in times) for stage in trace]
    return *flags, *hits


def level_error(y, cut, times, local_noise, low, level):
    """Check power of the added waveform alone at each destination sample."""
    sos = extract.lander.LOW if low else extract.lander.SOS
    errors = []
    for v in times:
        j = round(v*FS)
        sl = slice(j-640, j+640)
        delta = y[:, sl] - cut[:, sl]
        band = np.stack([extract.lander._band(h, sos) for h in delta])
        power = extract.lander._energy(band, 8)[640]
        errors.append(abs(10*np.log10(power) - local_noise[int(v)] - level))
    return max(errors)


def generate(root):
    paths, targets = extract.inputs(root)
    calibrations = extract.calibration(root)
    first = {(r["line"], r["A"], r["B"], r["p"], r["q"]): r
             for r in extract.rows(HERE / "cases.csv") if int(r["lag"]) > 0}
    for line, row in enumerate(extract.rows(root / "hunts.csv"), 2):
        use = [(a, b) for a, b in run.pairs(row) if b.time > a.time]
        if not use:
            continue
        name = row["recording"]
        cal, low = calibrations[targets[name]], len(paths[name]) == 4
        x = extract.sound(paths[name])
        with np.load(root / "arrivals" / (name + ".npz"), allow_pickle=False) as z:
            strong, noise = z["strong"], z["noise"]
        for a, b in use:
            key = tuple(map(str, (line, a.index, b.index, a.time, b.time)))
            expected = first.pop(key)
            four = template(strong, b)
            cut = x[:, (a.time-70)*FS:a.time*FS]
            check = trial(cut, cal, low, b, np.array([]))
            if check[:4] != (0, int(expected["prior"]), 0, 0):
                raise ValueError(f"unmodified cut disagrees for {key}")
            if not four:
                print("abstain", key)
                continue
            for level in (10, 16):
                for start in STARTS:
                    times = start + .75 * np.arange(4)
                    y = insert(x, a.time, four, noise, times, level)
                    err = level_error(y, cut, times, noise[a.time-70:a.time], low, level)
                    yield (*key, level, start, *trial(y, cal, low, b, times), f"{err:.6f}")
    if first:
        raise ValueError("missing forward cases")


if __name__ == "__main__":
    root = Path(sys.argv[1])
    path = root / "implants.csv"
    with path.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(("line A B p q level placement visible flagged recovered clipped "
                    "picked usable error_dB").split())
        for i, case in enumerate(generate(root), 1):
            w.writerow(case)
            if i % 60 == 0:
                print(i, "placements", file=sys.stderr, flush=True)
    summary.implants(path)
