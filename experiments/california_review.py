"""Usage: python3 -s -E experiments/california_review.py DATA_DIR PART [--score]   or   --test

Draws every likely coda of california_codas.py for a review by eye, shuffled with as many planted codas and as many runs
that only failed the rhythm rule, under numbers alone. The sheets go to DATA_DIR/PART-review/, the key stays in key.csv
beside them. Write marks.csv (number, mark: coda, unsure or no), then --score opens the key, prints the review and
one line per encounter. Both steps refuse a part of which a listed file is missing. Needs numpy, scipy and matplotlib.
"""

import argparse
import csv
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

import california_clans as cc
import california_codas as ca

PER = 10  # clips per sheet
CONTROLS = 70  # at most so many planted codas, and so many rhythm failures
ENOUGH = 4  # clips marked coda that make an encounter one with codas


def gather(data, part):
    """Likely codas, planted codas and rhythm failures as (kind, file, row, clip, first click s, last click s in clip)."""
    likely, planted, failed = [], [], []
    for path in ca.tables(data, part):
        with np.load(path) as z:
            for i, q in enumerate(z["codas"]):
                item = (path.stem, i, z[f"clip{i}"], min(q[0], ca.CLIP), min(q[0], ca.CLIP) + q[1] - q[0])
                if q[12]:
                    likely.append(("likely", *item))
                elif q[6] >= ca.ALIKE and q[7] <= ca.LEVEL_ONE and q[8] <= ca.LOW and q[11] and not q[10]:
                    failed.append(("failed", *item))
            if "planted_clip" in z:
                t = z["planted"][int(z["planted_row"])]
                planted.append(("planted", path.stem, -1, z["planted_clip"], ca.CLIP, ca.CLIP + t[4] - t[3]))
    rng = np.random.default_rng(cc.SEED)
    for some in (planted, failed):
        rng.shuffle(some)
    n = max(10, min(CONTROLS, len(likely)))
    mixed = likely + planted[:n] + failed[:n]
    return [mixed[i] for i in rng.permutation(len(mixed))]


def draw(items, out):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from scipy.signal import spectrogram

    for s in range(0, len(items), PER):
        fig, axes = plt.subplots(PER, 2, figsize=(20, 2.3 * PER), gridspec_kw={"width_ratios": [1.2, 1]})
        for k, (row, (_, _, _, clip, a, b)) in enumerate(zip(axes, items[s : s + PER])):
            x = clip.astype(np.float32)
            f, t, p = spectrogram(x[0], ca.FS, nperseg=256, noverlap=128)
            p = 10 * np.log10(p + 1e-6)
            row[0].pcolormesh(t, f / 1000, p - np.median(p, 1, keepdims=True), vmin=0, vmax=25, cmap="magma")
            c, _ = ca.clicks(x)
            row[1].scatter(c[:, 0], c[:, 2], s=3 * np.maximum(c[:, 1] - 5, 1), c=c[:, 3], vmin=0, vmax=0.4)
            row[1].set_ylim(-6.6, 6.6)
            for panel in row:
                panel.axvline(a, color="cyan", lw=1)
                panel.axvline(b, color="cyan", lw=1)
                panel.set_xlim(0, x.shape[1] / ca.FS)
                panel.set_title(f"{s + k + 1}", fontsize=10)
        fig.tight_layout()
        fig.savefig(out / f"sheet{s // PER + 1:02d}.png", dpi=55)
        plt.close(fig)


def usable(key, marks):
    """The plan's test: at least 80% of the planted codas and at most 5% of the rhythm failures are marked coda."""
    n, hit = (Counter(r["kind"] for i, r in key.items() if i in marks and (every or marks[i] == "coda")) for every in (1, 0))
    return 100 * hit["planted"] >= 80 * n["planted"] and 100 * hit["failed"] <= 5 * n["failed"]


def score(data, part, out):
    paths = ca.tables(data, part)
    key = {r["number"]: r for r in csv.DictReader((out / "key.csv").open())}
    marks = {r["number"]: r["mark"] for r in csv.DictReader((out / "marks.csv").open())}
    if set(key) != set(marks):
        raise SystemExit("every number needs one mark")
    for (kind, mark), n in sorted(Counter((key[n]["kind"], m) for n, m in marks.items()).items()):
        print(kind, mark, n)
    good = usable(key, marks)
    if not good:
        print("review unusable by the plan: no encounter qualifies")
    given = {(key[n]["file"], int(key[n]["row"])): m for n, m in marks.items() if key[n]["kind"] == "likely"}
    rows, trials = defaultdict(Counter), []
    for path in paths:
        with np.load(path) as z:
            row = rows[int(path.stem[:2])]
            row["files"] += 1
            row["minutes"] += float(z["seconds"]) / 60
            row["planted"] += len(z["planted"])
            row["planted_likely"] += int((z["planted"][:, 5] == 3).sum())
            trials.append(z["planted"])
            for i, q in enumerate(z["codas"]):
                if q[12]:
                    mark = given[path.stem, i]
                    row["likely"] += 1
                    row[mark] += 1
                    if mark != "no":
                        print(mark, path.stem, f"{q[0]:.2f} s, {q[3]:.2f} ms, {q[4]:.1f} dB, gaps", z["gaps"][i])
    trials = np.concatenate(trials)
    for low, high in ((9, 12), (12, 15), (15, 18), (18, 22)):
        some = trials[(trials[:, 1] >= low) & (trials[:, 1] < high), 5]
        print(f"planted at {low}-{high} dB: {len(some)}, whole {np.mean(some >= 2):.2f}, likely {np.mean(some == 3):.2f}")
    print("encounter files minutes likely coda unsure planted planted_likely")
    for k, r in sorted(rows.items()):
        shown = [r[c] for c in ("likely", "coda", "unsure", "planted", "planted_likely")]
        print(k, r["files"], f"{r['minutes']:.0f}", *shown, "CODAS" if good and r["coda"] >= ENOUGH else "")
    print("all", *(round(sum(r[c] for r in rows.values())) for c in ("files", "minutes", "likely", "coda", "unsure")))


def self_test():
    kinds = ["planted"] * 10 + ["failed"] * 20
    key = {i: {"kind": k} for i, k in enumerate(kinds)}
    for planted, failed, good in ((8, 1, True), (7, 1, False), (8, 2, False)):
        marks = {i: "coda" if i < planted or 10 <= i < 10 + failed else "no" for i in key}
        assert usable(key, marks) == good
    with tempfile.TemporaryDirectory() as folder:  # an empty folder: 621 and 997 listed files are missing
        for part, n in (("development", 621), ("held-out", 997)):
            for step in ((gather, Path(folder), part), (score, Path(folder), part, Path(folder))):
                assert ca.refusal(*step).startswith(f"{n} of {n} {part} files are missing")
    print("self-test passed")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data", type=Path, nargs="?")
    ap.add_argument("part", nargs="?")
    ap.add_argument("--score", action="store_true")
    ap.add_argument("--test", action="store_true")
    args = ap.parse_args()
    if args.test:
        return self_test()
    if not args.part:
        ap.error("DATA_DIR and PART are needed")
    out = args.data / f"{args.part}-review"
    if args.score:
        score(args.data, args.part, out)
        return
    items = gather(args.data, args.part)
    out.mkdir(exist_ok=True)
    with (out / "key.csv").open("w", newline="") as f:
        rows = csv.writer(f, lineterminator="\n")
        rows.writerow(["number", "kind", "file", "row"])
        rows.writerows([i + 1, *q[:3]] for i, q in enumerate(items))
    draw(items, out)
    print(len(items), "clips")


if __name__ == "__main__":
    main()
