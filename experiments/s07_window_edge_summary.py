"""Aggregate the per-component S07 edge-padding replay without source locators."""
import argparse
import csv
import statistics
from collections import defaultdict
from pathlib import Path


def summarize(path):
    groups = defaultdict(dict)
    component_pairs = defaultdict(dict)
    with path.open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            condition = (row["side"], row["padding"], int(row["kept_samples"]))
            component = int(row["component"])
            if component in groups[condition]:
                raise ValueError("duplicate component-condition row")
            groups[condition][component] = {
                "change": float(row["change"]),
                "abs": float(row["absolute_change"]),
                "flip": int(row["sign_flip"]),
                "reference": float(row["reference_contrast"]),
            }
            component_pairs[condition][component] = int(row["pairs"])
    expected = {(side, pad, kept) for side in ("left", "right")
                for pad in ("zero", "reflect") for kept in (2, 15, 30, 45, 60)}
    if set(groups) != expected or any(len(values) != 76 for values in groups.values()):
        raise ValueError("expected 20 complete conditions and 76 components per condition")
    records = []
    for condition in sorted(groups, key=lambda key: (key[2], key[0], key[1])):
        side, pad, kept = condition
        values = groups[condition]
        if sum(component_pairs[condition].values()) != 289:
            raise ValueError(f"pair total changed for {condition}")
        changes = {group: values[group]["change"] for group in values}
        flips = sum(values[group]["flip"] for group in values)
        median_signed = statistics.median(changes.values())
        median_absolute = statistics.median(abs(value) for value in changes.values())
        sensitive = median_absolute >= 0.02 or flips >= 8
        drop = max(changes, key=lambda group: abs(changes[group]))
        leave = {group: value for group, value in changes.items() if group != drop}
        leave_abs = statistics.median(abs(value) for value in leave.values())
        leave_flips = sum(values[group]["flip"] for group in leave)
        leave_sensitive = leave_abs >= 0.02 or leave_flips >= 8
        records.append({
            "side": side,
            "padding": pad,
            "kept_samples": kept,
            "edge_distance_us": f"{kept / 120000 * 1e6:.6f}",
            "pairs": 289,
            "components": 76,
            "median_signed_component_change": f"{median_signed:.12g}",
            "median_absolute_component_change": f"{median_absolute:.12g}",
            "sign_reversals": flips,
            "nonzero_reference_components": sum(values[g]["reference"] != 0 for g in values),
            "edge_sensitive": str(sensitive).lower(),
            "leave_largest_median_absolute_change": f"{leave_abs:.12g}",
            "leave_largest_sign_reversals": leave_flips,
            "leave_largest_edge_sensitive": str(leave_sensitive).lower(),
        })
    return records


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("result", type=Path)
    args = parser.parse_args()
    rows = summarize(args.result)
    fields = tuple(rows[0])
    writer = csv.DictWriter(__import__("sys").stdout, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)


if __name__ == "__main__":
    main()
