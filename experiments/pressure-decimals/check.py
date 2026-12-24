"""Recount with a separate computation. Same input parser and eligibility."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run import main


def verify(p, t, z):
    grid = np.arange(len(p), dtype=float)
    x = t*10
    left = np.searchsorted(grid, x, side="right")-1
    right = left+1
    values = (np.interp(x, grid, p), p[left],
              np.where(x-left < right-x, p[left], p[right]),
              np.interp(x-1, grid, p))
    return [sum(np.isclose(z, y, rtol=0, atol=1e-6)) for y in values]


if __name__ == "__main__":
    main(Path(sys.argv[1]), verify)
