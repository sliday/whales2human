"""Recount with a separate computation. Same input parser and eligibility."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run import main


def verify(a, m):
    scores = []
    for lag in (0, -1, 1, -5, 5):
        u = a[:, 5:-5]
        v = np.roll(m, -lag, axis=1)[:, 5:-5]
        sin = np.linalg.norm(np.cross(u, v), axis=2)
        cos = np.einsum("ijk,ijk->ij", u, v)
        theta = 90-np.rad2deg(np.arctan2(sin, cos))
        result = [np.median(abs(x-np.median(x))) for x in theta]
        scores.append(np.median(result))
    return scores


if __name__ == "__main__":
    main(Path(sys.argv[1]), verify)
