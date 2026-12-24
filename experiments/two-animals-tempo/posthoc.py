"""Checks chosen after the score of score.py. Needs NumPy.

python3 -I posthoc.py S19A.csv
"""

import statistics
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

# -I leaves the script folder off the path
sys.path.insert(0, str(Path(__file__).parent))
import score

MIN_OVERLAPS = (2, 3, 5, 10)
DRAWS = 999


def main(s19a: str) -> None:
    corpus = score.Corpus(score.read(s19a, "S19A"))
    rng = np.random.default_rng(score.SEED)
    print(
        "1. The step by how often the two voices overlap in their exchange. OVERLAP is at least once."
    )
    names = ["OVERLAP"]
    for p in corpus.pairs:
        for k in MIN_OVERLAPS:
            p[f"OVERLAP>={k}"] = p["ALL"] & (p["overlaps"] >= k)
        p["NEVER"] = p["ALL"] & (p["overlaps"] == 0)
    for name in [f"OVERLAP>={k}" for k in MIN_OVERLAPS] + ["NEVER"]:
        score.ARMS[name] = (name, name)
        names.append(name)
    score.report(corpus, tuple(names), rng, 15.0, 0.0)

    print(
        "\n2. The codas that have a SIZE step: their step in each arm, codas counted equally."
    )
    arms = [corpus.arm(n) for n in score.DECIDING]

    def steps(z: np.ndarray) -> np.ndarray:
        """Step of every coda in each arm; zero where it has none."""
        return np.array(
            [
                np.bincount(
                    a.I, weights=a.C * np.abs(z[a.I] - z[a.J]), minlength=len(z)
                )
                for a in arms
            ]
        )

    has_size = np.zeros(len(corpus.z), bool)
    has_size[arms[2].I] = True
    real = steps(corpus.z)
    turned = np.array([steps(corpus.rotate(rng)) for _ in range(DRAWS)])
    print(
        "   day    codas  ALL      OVERLAP  SIZE     SIZE - ALL  sd of that under rotation"
    )
    for d, day in [*enumerate(corpus.days), (None, "all")]:
        m = has_size & ((corpus.day == d) if d is not None else True)
        if m.any():
            a, o, s = real[:, m].mean(1)
            sd = (turned[:, 2, m] - turned[:, 0, m]).mean(1).std()
            print(
                f"   {day:6s} {m.sum():4d}  {a:+.4f}  {o:+.4f}  {s:+.4f}  {s - a:+.4f}     {sd:.4f}"
            )
    good = np.array([r["good"] for r in corpus.rows])
    wearer = np.array([r["focal"] for r in corpus.rows])
    print(
        f"\n3. Codas with pulse intervals that pass the quality limit: wearer {good[wearer].sum()} of {wearer.sum()}, "
        f"other voices {good[~wearer].sum()} of {(~wearer).sum()}"
    )


def centre(rows: list[dict], kind) -> score.Corpus:
    """The same codas with tempo centred within another grouping."""
    groups = defaultdict(list)
    for r in rows:
        groups[kind(r)].append(r["tempo"])
    return score.Corpus(
        [dict(r, z=r["tempo"] - statistics.fmean(groups[kind(r)])) for r in rows]
    )


def long_gaps(middle) -> object:
    """Kind as in the plan, with another middle value for an even number of gaps."""
    return lambda r: (
        len(r["gaps"]),
        tuple(g > 1.5 * middle(r["gaps"]) for g in r["gaps"]),
    )


def groupings(s19a: str) -> None:
    rows = score.read(s19a, "S19A")
    rng = np.random.default_rng(score.SEED)
    print("\n4. The step when tempo is centred within another grouping of codas.")
    for title, kind in (
        (
            "long gaps by the median, mean of the two middle gaps (the plan)",
            long_gaps(statistics.median),
        ),
        ("long gaps by the lower middle gap", long_gaps(statistics.median_low)),
        ("long gaps by the upper middle gap", long_gaps(statistics.median_high)),
        ("coda type given in the table, guy_coda_type", lambda r: r["type"]),
        ("number of clicks", lambda r: len(r["gaps"])),
        ("none, raw tempo", lambda r: 0),
    ):
        corpus = centre(rows, kind)
        print(f"\n   {title}: {len({kind(r) for r in rows})} groups")
        score.report(corpus, score.DECIDING, rng, 15.0, 0.0)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
    groupings(sys.argv[1])
