"""Runs a program of this repository with the pressure of some S06 files smoothed by a running median, and changes nothing else.

clean_pressure.py SECONDS TAGS PROGRAM [ARGUMENTS...]
SECONDS  length of the median, 0 for the pressure as recorded
TAGS     parts of file names joined by commas, such as 133b or 133b,114a, or "all"
Some programs write a table beside themselves (listing-share/measure.py does), so run this on a copy of the repository.
Needs NumPy and SciPy. Page: pressure-fault.md
"""
import runpy
import sys
from pathlib import Path

import numpy as np
import scipy.io
from scipy.ndimage import median_filter

if len(sys.argv) < 4:
    sys.exit(__doc__)
seconds, tags, program = float(sys.argv[1]), sys.argv[2], sys.argv[3]
read = scipy.io.loadmat


def smoothed(file, *args, **options):
    found, name = read(file, *args, **options), Path(str(file)).name
    if seconds and "p" in found and (tags == "all" or any(t in name for t in tags.split(","))):
        p, rate = found["p"], float(np.ravel(found["fs"])[0])
        found["p"] = median_filter(p.ravel().astype(float), int(seconds * rate) | 1, mode="reflect").reshape(p.shape)
    return found


scipy.io.loadmat = smoothed            # before the program imports it
sys.dont_write_bytecode = True
sys.argv = sys.argv[3:]
sys.path.insert(0, str(Path(program).parent))
runpy.run_path(program, run_name="__main__")
