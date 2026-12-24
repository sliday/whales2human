"""Usage: python3 -s -E experiments/california_leads.py DATA_DIR [--plot FILE.png]

Written after the held-out score. Checks each held-out clip that either blind reader marked coda, in the way the plan fixed:
clicks at the same elevation in the 10 s before and after, and the shape of the clicks. Then compares the two readers, the
marks before three of them were changed, and the count without the four clips that gave the planting away.
Reads DATA_DIR/held-out/*.npz, DATA_DIR/held-out-review/key.csv and the two mark files beside this script.
"""

import argparse
import csv
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

import array_codas as ac
import california_codas as ca
import california_review as cr

SPAN = 10.0  # s before and after, from the plan
SAME = 0.15  # ms; clicks at the elevation of the clip
PULSES = (2.0, 9.0)  # ms; range searched for a second pulse
CHANGED = {"113": "coda", "296": "coda", "385": "unsure"}  # my marks before the second look
SEEN = {"14", "86", "113", "358"}  # clips whose shared background showed the second reader what was planted
HERE = Path(__file__).parent


def read(path, value="mark"):
    with path.open() as f:
        return {r["number"]: r[value] for r in csv.DictReader(f)}


def shape(x, times):
    """Mean click envelope from -1 to 12 ms, peak frequency (kHz), and height and lag (ms) of its best later pulse."""
    y, sums, spectra = ac.bandpass(x)[0], [], []
    for t in times:
        p = int(round(t * ca.FS))
        p += np.argmax(np.abs(y[p - 50 : p + 50])) - 50
        cut = y[p - 50 : p + 600]
        if len(cut) == 650:
            sums.append(np.convolve(cut**2, np.ones(15) / 15, "same") / np.max(cut**2))
            spectra.append(np.abs(np.fft.rfft(x[0, p - 64 : p + 64] * np.hanning(128))) ** 2)
    e = np.sqrt(np.median(sums, 0))
    a, b = (int(50 + v * ca.FS / 1000) for v in PULSES)
    k = a + np.argmax(e[a:b])
    f = np.mean([s / s.sum() for s in spectra], 0)
    f[:3] = 0
    return e / e[:100].max(), np.argmax(f) * ca.FS / 128 / 1000, e[k] / e[:100].max(), (k - 50) / ca.FS * 1000


def around(c, start, end, delay, gaps):
    """Clicks at this elevation before and after the run, and how many would be expected from the other elevations."""
    near = np.abs(c[:, 2] - delay) <= SAME
    before = c[near & (c[:, 0] < start - 0.005) & (c[:, 0] >= start - SPAN), 0]
    after = c[near & (c[:, 0] > end + 0.005) & (c[:, 0] <= end + SPAN), 0]
    usual = np.median(gaps)
    lead = start - before[-1] if len(before) else np.inf
    tail = after[0] - end if len(after) else np.inf
    return len(before), len(after), lead / usual, tail / usual


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data", type=Path)
    ap.add_argument("--plot", type=Path)
    args = ap.parse_args()
    ca.tables(args.data, "held-out")  # stops if a listed file is missing
    review = args.data / "held-out-review"
    with (review / "key.csv").open() as f:
        key = {r["number"]: r for r in csv.DictReader(f)}
    first = read(HERE / "california-codas-held-out-marks.csv")
    second = read(HERE / "california-codas-held-out-marks-2.csv")
    assert set(first) == set(second) == set(key)
    sets = {
        "first reader": first,
        "first reader before the change": first | CHANGED,
        "second reader": second,
        "both": {n: "coda" if first[n] == second[n] == "coda" else "no" for n in key},
        "either": {n: "coda" if "coda" in (first[n], second[n]) else "no" for n in key},
    }
    print("clips seen as related:", {n: (key[n]["kind"], first[n], second[n]) for n in sorted(SEEN, key=int)})
    print("changed marks:", {n: (key[n]["kind"], old, first[n]) for n, old in CHANGED.items()})
    for name, marks in sets.items():
        for left in (set(), SEEN):
            use = [n for n in key if n not in left]
            n = {k: sum(key[i]["kind"] == k for i in use) for k in ("planted", "failed", "likely")}
            hit = {k: sum(key[i]["kind"] == k and marks[i] == "coda" for i in use) for k in n}
            by = Counter(key[i]["file"][:2] for i in use if key[i]["kind"] == "likely" and marks[i] == "coda")
            usable = cr.usable(key, {i: marks[i] for i in use})
            full = sorted(k for k, v in by.items() if usable and v >= cr.ENOUGH)
            shown = ", ".join(f"{k} {hit[k]}/{n[k]}" for k in n)
            print(f"{name}{' without the four clips' if left else ''}: {shown}, usable {usable}, qualify {full},", dict(by))
    for kinds in (("likely", "planted", "failed"), ("likely",)):
        use = [n for n in key if key[n]["kind"] in kinds]
        table = Counter((first[n], second[n]) for n in use)
        same = sum(first[n] == second[n] for n in use) / len(use)
        a, b = (Counter(m[n] for n in use) for m in (first, second))
        chance = sum(a[m] * b[m] for m in a) / len(use) ** 2
        print("+".join(kinds), dict(table), f"same {same:.3f}, kappa {(same - chance) / (1 - chance):.2f}")

    leads = [n for n in key if key[n]["kind"] == "likely" and "coda" in (first[n], second[n])]
    leads.sort(key=lambda n: (key[n]["file"], int(key[n]["row"])))
    print("clip, readers, file, start s, clicks, delay ms, dB, spread ms, >12 kHz, gaps ms")
    print("   same elevation before and after, silence before and after in median gaps, peak kHz, later pulse")
    times, shapes = defaultdict(list), []
    for n in leads:
        with np.load(args.data / "held-out" / f"{key[n]['file']}.npz") as z:
            i = int(key[n]["row"])
            q, gaps, x, c = z["codas"][i], np.array(z["gaps"][i].item().split(), float) / 1000, z[f"clip{i}"], z["c"]
        at = min(q[0], ca.CLIP) + np.concatenate([[0], np.cumsum(gaps)])
        e, peak, high, lag = shape(x.astype(np.float32), at)
        before, after, lead, tail = around(c, q[0], q[1], q[3], gaps)
        shapes.append((n, x, at, e))
        times[key[n]["file"]].append((q[0], q[1], q[3], n))
        print(n, first[n], second[n], key[n]["file"], f"{q[0]:.2f}", int(q[2]), f"{q[3]:.2f} {q[4]:.1f} {q[7]:.3f} {q[8]:.2f}", z_gaps(gaps))
        print(f"   {before} {after}, {lead:.1f} {tail:.1f}, {peak:.1f}, {high:.2f} at {lag:.1f} ms")
    for file, rows in times.items():
        for j, a in enumerate(rows):
            for b in rows[:j]:
                if a[0] <= b[1] and b[0] <= a[1] and abs(a[2] - b[2]) > 0.5:
                    print("overlap", file, a[3], b[3])
    if args.plot:
        plot(args.data, key, leads, shapes, args.plot)


def z_gaps(gaps):
    return " ".join(f"{1000 * g:.0f}" for g in gaps)


def plot(data, key, leads, shapes, out):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(len(leads), 2, figsize=(22, 2.4 * len(leads)), gridspec_kw={"width_ratios": [4, 1]})
    for (n, _, _, e), row in zip(shapes, axes):
        with np.load(data / "held-out" / f"{key[n]['file']}.npz") as z:
            q, c = z["codas"][int(key[n]["row"])], z["c"]
        row[0].scatter(c[:, 0], c[:, 2], s=3 * np.maximum(c[:, 1] - 5, 1), c=c[:, 3], vmin=0, vmax=0.4)
        row[0].set(xlim=(q[0] - SPAN, q[1] + SPAN), ylim=(q[3] - 1.5, q[3] + 1.5), title=f"clip {n}")
        for t in q[:2]:
            row[0].axvline(t, color="cyan")
        row[1].plot((np.arange(len(e)) - 50) / ca.FS * 1000, e)
    fig.tight_layout()
    fig.savefig(out, dpi=50)


if __name__ == "__main__":
    main()
