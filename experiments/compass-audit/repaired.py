"""Run a published program with the compass of three S06 tags repaired, without changing the program or the files.

  python3 repaired.py mag|acc|mixed PROGRAM [ARGUMENTS ...]     from the top folder of the repository

scipy.io.loadmat then returns M, Mw and head of sw14_106b, sw14_114b and sw14_119b after repair() of
../compass-repair/repair.py. With "acc", which blames the accelerometer, A, Aw and roll change too (the whale is
mirrored). "mixed" blames the accelerometer on 106b and 114b and the magnetometer on 119b, as the placement of the tags suggests.
A program that repairs the files itself must not be run this way. Needs NumPy and SciPy.
"""
import os
import runpy
import sys
from pathlib import Path

import numpy as np
import scipy.io
import scipy.io.matlab

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "compass-repair"))
import repair

KEYS = ("M", "Mw", "head"), ("M", "Mw", "head", "A", "Aw", "roll")
real, done = scipy.io.loadmat, {}


def way(name):
    return axis if axis != "mixed" else "mag" if name.startswith("sw14_119b") else "acc"


def loadmat(file, *args, **options):
    found = real(file, *args, **options)
    name = Path(str(getattr(file, "name", file))).name
    if name[:9] in repair.BROKEN and "prh" in name and any(k in found for k in KEYS[way(name) == "acc"]):
        if name not in done:
            if hasattr(file, "seek"):
                file.seek(0)
            whole = real(file)
            repair.repair(whole, way(name))
            done[name] = {k: whole[k] for k in KEYS[1]}
        for k in KEYS[way(name) == "acc"]:
            if k in found:
                found[k] = done[name][k].reshape(np.shape(found[k])).astype(np.asarray(found[k]).dtype)
        print("repaired", name[:9], file=sys.stderr)
    return found


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("mag", "acc", "mixed"):
        sys.exit(__doc__)
    axis, program = sys.argv[1:3]
    scipy.io.loadmat = scipy.io.matlab.loadmat = loadmat
    sys.argv = sys.argv[2:]
    sys.path[0] = os.path.dirname(os.path.abspath(program))
    runpy.run_path(program, run_name="__main__")
