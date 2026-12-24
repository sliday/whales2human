"""Audit disjoint W04 matches over all eligible peers from the pinned S28V workbook."""
import argparse
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

# Support the same isolated invocation as the published scorers.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from w04_disjoint_peers import build_graph, exact_bounds, read_rows
from w04_transfer import check, match, vachon


def eligible(sharp, mild):
    return all(max(a, b) / min(a, b) <= 1.15 for a, b in zip(sharp["gaps"][:2], mild["gaps"][:2]))


def replay(path, show_candidates):
    check("vachon", path)
    groups, _, _ = vachon(path)
    published, _ = build_graph(read_rows("cases"))
    if {key for key, rows in groups.items() if any(row["kind"] == "sharp" for row in rows)} != published.keys():
        raise ValueError("The workbook and published case table disagree on sharp date keys")

    summaries = {}
    mild_ids = set()
    mild_hits = set()
    expected = Fraction(0)
    for key, cases in sorted(published.items()):
        rows = groups[key]
        sharp = [row for row in rows if row["kind"] == "sharp"]
        mild = [row for row in rows if row["kind"] == "mild"]
        ranked = match(sharp, mild)
        workbook = [
            (row["id"], row["rec"], row["seven"], [mild[j]["id"] for j in ranked.get(i, [])])
            for i, row in enumerate(sharp)
        ]
        if workbook != cases:
            raise ValueError(f"The workbook and published top three differ on {key}")

        sharp_lengths = {row["id"]: row["clicks"] for row in sharp}
        reverse = defaultdict(list)
        for i, case in enumerate(sharp):
            candidates = [peer for peer in mild if eligible(case, peer)]
            if bool(candidates) != bool(ranked.get(i)):
                raise ValueError(f"Match support differs on {key} / {case['id']}")
            if candidates:
                expected += Fraction(sum(peer["seven"] for peer in candidates), len(candidates))
            if show_candidates:
                print(*key, case["id"], *(peer["id"] for peer in candidates))
            for peer in candidates:
                reverse[peer["id"]].append(case["id"])

        peers = [peer for peer in mild if peer["id"] in reverse]
        if len(peers) != len(reverse) or mild_ids.intersection(reverse):
            raise ValueError(f"Ambiguous mild ID on {key}")
        mild_ids.update(reverse)
        mild_hits.update(peer["id"] for peer in peers if peer["seven"])
        # Reverse the graph for enumeration so state sets contain only sharp cases.
        size, low, high = exact_bounds(
            [(peer["id"], peer["rec"], peer["seven"], reverse[peer["id"]]) for peer in peers],
            sharp_lengths,
        )
        summaries[key] = size, -high, -low
        print(*key, f"{len(peers)} candidates; {size} pairs [{-high:+}, {-low:+}]")

    size, low, high = map(sum, zip(*summaries.values()))
    print(f"{len(mild_ids)} distinct eligible peers; {len(mild_hits)} reach seven: {' '.join(sorted(mild_hits))}")
    print(f"Expected mild hits by averaging each sharp coda's eligible peers: {float(expected):.4f}/{size}")
    print(f"Full graph: {size} pairs [{low:+}, {high:+}]")
    for date in sorted({key[0] for key, summary in summaries.items() if summary[0]}):
        size, low, high = map(sum, zip(*(s for key, s in summaries.items() if key[0] != date)))
        print(f"Without {date}: {size} pairs [{low:+}, {high:+}]")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path)
    parser.add_argument("--candidates", action="store_true", help="print every candidate ID per sharp coda")
    args = parser.parse_args()
    replay(args.workbook, args.candidates)
