"""Recount archive dives named in the post-review coverage note."""

import argparse
from collections import Counter
from math import isfinite
from pathlib import Path
from runpy import run_path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", type=Path)
    args = parser.parse_args()

    checker = run_path(str(Path(__file__).with_name("check.py")))
    read = checker["source"]
    whales = read(args.input_dir, "data", "whale",
                  "8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004")
    sensors = read(args.input_dir, "dive", "diving",
                   "64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6")
    counts = Counter(row[0] for row in checker["opportunities"](args.input_dir))

    clock_failures, zero_forecasts = [], []
    for index, (whale, sensor) in enumerate(zip(whales, sensors), 1):
        clicks = [float(t) for t in whale["CLclean"].ravel() if isfinite(t)]
        motion_samples = len(sensor["depth_data"])
        duration = sensor["dive_end"] - sensor["dive_start"]
        clock_ok = (sensor["depth_fs"] == 25 and motion_samples == len(sensor["pitch_data"])
                    and abs(motion_samples - 25 * duration) <= 1.00001
                    and all(a < b for a, b in zip(clicks, clicks[1:])))
        if not clock_ok:
            clock_failures.append(index)
        elif not counts[index]:
            zero_forecasts.append(index)

    assert len(counts) + len(clock_failures) + len(zero_forecasts) == len(whales)
    print(f"{sum(counts.values())} eligible forecasts on {len(counts)}/{len(whales)} dives")
    print("Failed clock screen:", *clock_failures)
    print("Passed clock screen, no eligible forecast:", *zero_forecasts)


if __name__ == "__main__":
    main()
