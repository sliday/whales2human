"""Post hoc finite-depth check on the frozen nominal audit cohort."""
import argparse
from collections import Counter
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import PAIRS, pp, read_table, select, sequences, weighted


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    series = sequences(read_table(parser.parse_args().input))
    records, _ = select(series, 0)
    indices = {tag: {row: i for i, row in enumerate(data["row"])}
               for tag, data in series.items()}
    exclusions = Counter()
    for row in records:
        if row["future"] == "gap":
            exclusions["gap", row["tag"], row["cue"]] += 1
            continue
        if row["future"] != "mask":
            continue
        tag = row["tag"]
        data = series[tag]
        i = indices[tag][row["b_id"]]
        depth, following = data["depth_first"][i:i + 2]
        mask = data["baseline"][i + 1]
        exclusions["mask", int(mask), bool(np.isfinite(following))] += 1
        if np.isfinite(following):
            row["future"] = "available"
            row["moved"] = int(row["cell"][-1] * (following - depth) >= 20)
    print("Primary exclusions by gap/tag/cue or mask/value/finite-depth:", dict(exclusions))

    groups = [[row for row in records if row["cue"] == cue] for cue in (0, 1)]
    total = [len(group) for group in groups]
    observed = [sum(row["future"] == "available" for row in group) for group in groups]
    hits = [sum(row["moved"] == 1 for row in group) for group in groups]
    print("Depth available (marked start, explicit zero):", list(zip(observed[::-1], total[::-1])))
    print("Movement successes (marked start, explicit zero):", hits[::-1])
    lower = hits[1] / total[1] - (hits[0] + total[0] - observed[0]) / total[0]
    upper = (hits[1] + total[1] - observed[1]) / total[1] - hits[0] / total[0]
    print("Movement bounds pp:", pp(lower), pp(upper))
    effects = []
    for pair in PAIRS:
        weight, contrast, _ = weighted([row for row in records if row["pair"] == pair])
        if weight >= 20:
            effects.append(contrast[0])
    print("Equal-pair contrast pp:", pp(np.mean(effects)))


if __name__ == "__main__":
    main()
