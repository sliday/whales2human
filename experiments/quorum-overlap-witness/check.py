"""Independently recount T-1416 witness marks, anchor counts and donor bottlenecks."""

import argparse
from collections import defaultdict
import csv
from decimal import Decimal as D
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from statistics import median


def source_rows(path):
    assert sha256(path.read_bytes()).hexdigest() == (
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    )
    rows = {}
    groups = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for number, raw in enumerate(csv.DictReader(stream), 2):
            start = D(raw["TsTo"])
            count = int(D(raw["nClicks"])) if raw["nClicks"].strip() else 0
            gaps = [D(raw[f"ICI{i}"] or "NaN") for i in range(1, 41)]
            duration = D(raw["Duration"] or "NaN")
            available = [g for g in gaps if g.is_finite() and g > 0]
            selected = gaps[:count - 1]
            if not 2 <= count <= 41:
                selected = []
            elif not all(g.is_finite() and g > 0 for g in selected):
                selected = available[:count - 1]
                if (len(selected) != count - 1 or not duration.is_finite() or duration <= 0
                        or abs(sum(selected) - duration) > D("0.000001")):
                    selected = []
            marks = [start + sum(selected[:i]) for i in range(len(selected) + 1)] if selected else []
            ipis = [D(raw[f"IPI{i}"] or "NaN") for i in range(1, 41)]
            ipis = sorted(v for v in ipis if v.is_finite() and 0 < v < 65535)
            day, month, year = raw["Date"].strip().split("-")
            month = {"מרץ": "03", "מאי": "05"}.get(month, month)
            tag = raw["Tag"].strip()
            rows[number] = {
                "day": f"{year}-{month}-{day}", "tag": tag, "rec": raw["REC"].strip(),
                "focal": raw["Focal"].strip(), "marks": marks, "gaps": selected,
                "ipi": median(ipis) if ipis else None,
            }
            groups[tag].append(number)
    return rows, groups


def coincident(left, right):
    matched = [
        (i, j) for i, x in enumerate(left) for j, y in enumerate(right)
        if abs(y - x) <= D("0.001")
    ]
    return any(i < k and j < z for (i, j), (k, z) in combinations(matched, 2))


def delay_class(left, right):
    n = min(len(left), len(right))
    if n < 4 or abs(len(left) - len(right)) > 1:
        return 0
    for a in combinations(left, n):
        for b in combinations(right, n):
            increments = [right_mark - left_mark for left_mark, right_mark in zip(a, b)]
            if min(increments) > D("0.001") and max(increments) - min(increments) <= D("0.003"):
                return 1 + (len(left) != len(right))
    return 0


def reciprocal(i, tag, rows, groups):
    """Any equal-size vector with a unique peer on both views."""
    def near(a, b):
        return (
            len(rows[a]["gaps"]) >= 4
            and len(rows[a]["gaps"]) == len(rows[b]["gaps"])
            and max(abs(x - y) for x, y in zip(rows[a]["gaps"], rows[b]["gaps"])) <= D("0.002")
        )

    selected = [j for j in groups[tag] if near(i, j)]
    return len(selected) == 1 and sum(
        near(k, selected[0]) for k in groups[rows[i]["tag"]]
    ) == 1


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--s19a", required=True, type=Path)
    p.add_argument("--locators", required=True, type=Path)
    args = p.parse_args()
    rows, groups = source_rows(args.s19a)
    submitted = json.loads(args.locators.read_text(encoding="utf-8"))
    pair_map = {tuple(pair["rows"]): pair for pair in submitted["pairs"]}
    total = defaultdict(int)
    for (i, j), expected in pair_map.items():
        a, b = rows[i], rows[j]
        decoy = [b["marks"][0] + sum(b["gaps"][::-1][:k]) for k in range(len(b["marks"]))]
        same = a["rec"] and a["rec"] == b["rec"]
        actual = (
            delay_class(a["marks"], b["marks"]),
            delay_class(a["marks"], decoy),
            bool(same and coincident(a["marks"], b["marks"])),
            not same,
        )
        assert actual == tuple(expected[k] for k in ("copy", "decoy", "shared_marks", "different_rec")), (i, j)
        donors = [tag for tag in groups if tag != a["tag"] and rows[groups[tag][0]]["day"] == a["day"]]
        if len(donors) < 2:
            gate = "fewer_than_two_tags"
        else:
            assert not all(any(reciprocal(q, tag, rows, groups) for tag in donors) for q in (i, j)), (i, j)
            gate = "no_unique_link"
        assert gate == expected["credit"], (i, j)
        total["credit_" + gate] += 1
    for anchor in submitted["anchors"]:
        number = int(anchor["anchor_line"])
        row = rows[number]
        end = row["marks"][-1]
        tag_rows = groups[anchor["tag"]]
        wearer = [
            rows[i]["ipi"] for i in tag_rows
            if rows[i]["focal"] == "1.0" and rows[i]["ipi"] is not None
        ]
        ref = median(wearer)
        history = [
            i for i in tag_rows if rows[i]["marks"] and rows[i]["focal"] == "0.0"
            and rows[i]["ipi"] is not None and abs(rows[i]["ipi"] - ref) > D("0.10")
            and end - 300 <= rows[i]["marks"][-1]
            and (rows[i]["marks"][-1], rows[i]["marks"][0], i) <= (end, row["marks"][0], number)
        ]
        assert len(history) == int(anchor["n_nw"]), number
        pairs = set()
        for i, j in combinations(history, 2):
            i, j = sorted((i, j), key=lambda n: (rows[n]["marks"][0], n))
            a, b = rows[i], rows[j]
            if b["marks"][0] < a["marks"][-1] and abs(a["ipi"] - b["ipi"]) > D("0.10"):
                pairs.add((i, j))
        expected = {(i, j): conflict for i, j, conflict in anchor["witnesses"]}
        assert pairs == set(expected), number
        kept = 0
        for i, j in pairs:
            conflict = any(
                rows[k]["focal"] == "1.0" and rows[k]["marks"] and rows[k]["marks"][-1] <= end
                and any(rows[q]["rec"] and rows[q]["rec"] == rows[k]["rec"]
                        and coincident(rows[q]["marks"], rows[k]["marks"]) for q in (i, j))
                for k in tag_rows
            )
            info = pair_map[i, j]
            assert conflict == expected[i, j]
            kept += not (conflict or info["different_rec"] or info["shared_marks"] or info["copy"])
        assert kept == anchor["kept"] and anchor["credited"] == 0, number
        total["anchors"] += 1
        total["positive"] += bool(pairs)
        total["survive"] += bool(kept)
        total["shallow_survive"] += anchor["shallow"] == "1" and bool(kept)
    print(f"Independently checked {len(pair_map)} pairs and {total['anchors']} anchors with zero disagreements.")
    print(dict(total))


if __name__ == "__main__":
    main()
