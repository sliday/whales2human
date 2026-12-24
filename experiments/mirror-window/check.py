"""Recount with a separate computation. Same input parser and eligibility."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run import main


def verify(depth, gaps, length):
    # Solve for the receiver depths permitted by each observed gap.
    lo = (1450*(gaps-.002)-4)/2
    hi = (1550*(gaps+.002)+2*length+4)/2
    outcomes = []
    for k in range(len(depth)):
        shifted = np.roll(depth, k, axis=0)
        outcomes.append((shifted >= lo) & (shifted <= hi))
    first = outcomes[0][:, 0]
    pair = outcomes[0].all(axis=1).astype(int)
    null = np.mean([v.all(axis=1) for v in outcomes[1:]], axis=0)
    return np.stack([first, pair, null, pair-null], axis=1)


if __name__ == "__main__":
    main(Path(sys.argv[1]), verify)
