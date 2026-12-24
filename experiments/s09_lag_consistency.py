"""Compare E ordinal assignments with #68's earlier relative-lag pattern."""

from decimal import Decimal
from itertools import combinations, product
from pathlib import Path
from runpy import run_path


BUOYS = "ABCD"
BUDGET = Decimal("20")
SIGN_GUARD = Decimal("10")


def inputs():
    # Reuse the version check and published-number parser from #1462.
    read_delays = run_path(str(Path(__file__).with_name("s09_travel_bound.py")))["delays"]
    vectors, _ = read_delays()
    return [
        {buoy: vectors[name][buoy][0] for buoy in BUOYS}
        for name in ("earlier reversal", "selected pooled", "next E")
    ]


def cases(kept, earlier, selected, next_e):
    for choices in product((0, 1), repeat=len(kept)):
        labels = "".join(buoy for buoy, choice in zip(kept, choices) if choice)
        differences = [
            (next_e if choice else selected)[buoy] - earlier[buoy]
            for buoy, choice in zip(kept, choices)
        ]
        lower, upper = min(differences), max(differences)
        shift = (lower + upper) / 2
        score = max(abs(value - shift) for value in differences)
        pair_floor = max(abs(left - right) for left, right in combinations(differences, 2)) / 2
        if score != pair_floor:
            raise ValueError("Pairwise residual check disagrees")
        yield labels, shift, score


def guarded_signs(vector):
    return "".join(
        "+" if vector[buoy] > SIGN_GUARD else "-" if vector[buoy] < -SIGN_GUARD else "0"
        for buoy in BUOYS
    )


def main():
    earlier, selected, next_e = inputs()
    print("omitted,next_e_buoys,best_shift_ms,residual_ms,compatible")
    for omitted in ("", *BUOYS):
        kept = BUOYS.replace(omitted, "")
        scores = {}
        for labels, shift, score in cases(kept, earlier, selected, next_e):
            scores[labels] = score
            print(f"{omitted or '-'},{labels or '-'},{shift:.3f},{score:.3f},{int(score <= BUDGET)}")
        mixed = {labels: score for labels, score in scores.items() if labels not in ("", kept)}
        compatible = sum(score <= BUDGET for score in mixed.values())
        first = min(mixed.values())
        closest = "/".join(labels for labels, score in mixed.items() if score == first)
        print(f"# omit={omitted or '-'} uniform={scores['']:.3f}/{scores[kept]:.3f} ms "
              f"mixed_fit={compatible}/{len(mixed)} min_mixed={first:.3f} ms ({closest})")
    print(f"# guarded signs in {BUOYS} order: selected {guarded_signs(selected)}, "
          f"next E {guarded_signs(next_e)}")


if __name__ == "__main__":
    main()
