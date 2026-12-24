"""Recount with a separate computation. Same input parser and eligibility."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run import main


def verify(a):
    # Squared singular values partition energy without forming D-transpose D.
    x = a[1:]-a[:-1]
    energy = np.linalg.svd(x, compute_uv=False)**2
    total = energy.sum()
    return (max(energy)/total if total > 0 else np.nan), total


if __name__ == "__main__":
    main(Path(sys.argv[1]), verify)
