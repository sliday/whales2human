"""Recount with a separate computation. Same input parser and eligibility."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run import main


def verify(first, second):
    # Reorder by each acceleration measure and tally the two possible discordances.
    signed = []
    for k in (0, 1):
        slow, fast = sorted((first, second), key=lambda call: call[k])
        signed.append({(0, 0): 0, (1, 1): 0, (0, 1): 1, (1, 0): -1}[slow[2], fast[2]])
    return signed


if __name__ == "__main__":
    main(Path(sys.argv[1]), verify)
