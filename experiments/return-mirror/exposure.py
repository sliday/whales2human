"""Post-score mirror-band exposure check on the frozen S08 prefixes."""

from collections import Counter
from pathlib import Path
import runpy
from statistics import median
import sys


SECOND = 1_000_000


def eligible_prefixes(rows):
    starts = Counter(row["t"] for row in rows)
    for i, (first, second, cue) in enumerate(zip(rows, rows[1:], rows[2:]), 2):
        a3 = cue["m"][2]
        reference = (first["d"], second["d"])
        if any(starts[row["t"]] != 1 for row in (first, second, cue)):
            continue
        if not (0 < second["t"] - first["t"] <= 10 * SECOND
                and 0 < cue["t"] - second["t"] <= 10 * SECOND):
            continue
        if max(first["m"][2] - second["t"], second["m"][2] - cue["t"]) >= 0:
            continue
        if i + 1 < len(rows) and rows[i + 1]["t"] <= a3:
            continue
        if abs(first["d"] - second["d"]) > 150 or min(abs(cue["d"] - delay) for delay in reference) < 1000:
            continue
        if any(abs(left + right) < 2000 for left in reference for right in reference):
            continue
        yield first, second, cue


def main(path):
    # Reuse the independent replay's pinned reader and echo screen.
    checker = runpy.run_path(str(Path(__file__).with_name("check.py")))
    groups = checker["read"](path)
    offsets, opposite = [], []
    totals = Counter()
    for day, raw in groups.items():
        retained = checker["filter_echo"](raw)[0]
        for first, second, cue in eligible_prefixes(retained):
            totals["prefixes"] += 1
            a3 = cue["m"][2]
            mirror = (-first["d"], -second["d"])
            mirror_hits = [row for row in raw if any(abs(row["d"] - d) < 1000 for d in mirror)]
            close = [row for row in mirror_hits if abs(row["t"] - a3) <= 60 * SECOND]
            totals["hits within 60 s"] += len(close)
            totals["windows with exposure"] += bool(close)
            if mirror_hits:
                nearest = min(mirror_hits, key=lambda row: abs(row["t"] - a3))
                offsets.append((abs(nearest["t"] - a3), first["line"], second["line"],
                                cue["line"], nearest["line"]))
            for row in raw:
                if 0 < row["t"] - a3 <= 5 * SECOND and row["d"] * first["d"] < 0:
                    opposite.append((day, cue["line"], row["line"], abs(row["d"] - cue["d"])))

    print("Mirror-band exposure within ±60 s:", totals["hits within 60 s"], "detections in",
          totals["windows with exposure"], "of", totals["prefixes"], "frozen windows")
    if offsets:
        delta, b0, b1, a, hit = min(offsets)
        print(f"Closest detection {delta / SECOND:.3f} s from A3, prefix {b0}/{b1}/{a}, row {hit}")
        print(f"Nearest mirror detection >1000 s away: {sum(row[0] > 1000 * SECOND for row in offsets)}/{len(offsets)}"
              f" finite distances; median {median(row[0] for row in offsets) / SECOND:.3f} s")
    print("Opposite-sign detections in the original five seconds (date, A row, detection row, |delay−A| in µs):")
    for hit in opposite:
        print(*hit)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: exposure.py near-join-calls.csv")
    main(Path(sys.argv[1]))
