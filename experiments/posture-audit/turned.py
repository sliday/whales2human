"""Run a published program with the posture of 14 S06 tags put right, without changing the program or the files.

  python3 turned.py raw|both|whole|pitch|head PROGRAM [ARGUMENTS ...]     from the top folder of the repository
  python3 turned.py raw|both|whole|pitch|head -m NAME [ARGUMENTS ...]     a program that the pages start as a module

both    pitch and head as put_right() of ../nose-axis/frame.py gives them. Roll, Aw and Mw stay as published.
whole   pitch, roll, head, Aw and Mw together, from the same turn of the tag. For programs that also read roll, Aw or Mw:
        how far a body turns can only be worked out from angles that belong together.
pitch, head   one of the two alone.
raw     nothing is changed. Every mode names on stderr the tags and the fields that the program was handed.

both+cut, whole+cut   the same, but NaN in the first sample of a repaired stay and in the first one after it. The new posture
        jumps there, and a program that asks for complete windows then drops those that cross the jump.

What a program starts with sys.executable, the workers of a pool too, goes through this file as well and is handed the same angles.

The heading of 106b and 114b keeps the wrong sign of T-1613 in every mode, and 115b has no repair.
Needs NumPy and SciPy, and stays.csv in ../nose-axis.
"""
import atexit
import contextlib
import io
import os
import runpy
import shlex
import shutil
import sys
import tempfile
from pathlib import Path

import numpy as np
import scipy.io
import scipy.io.matlab

TAGS = "sw14_106b sw14_114b sw15_061b sw15_061c sw15_090a sw15_090b sw15_090c sw15_091a sw15_100a sw16_103a sw16_115a sw16_133a sw16_133b sw16_134a".split()
FIELDS = "pitch head roll Aw Mw".split()
CHANGED = {"raw": [], "both": FIELDS[:2], "whole": FIELDS, "pitch": FIELDS[:1], "head": FIELDS[1:2]}
real, done, cut = scipy.io.loadmat, {}, False


def right(file, tag, whole):
    """The five fields of a record after put_right, worked out once per tag."""
    if (tag, whole) not in done:
        if hasattr(file, "seek"):
            file.seek(0)
        d = real(file)
        with contextlib.redirect_stderr(io.StringIO()):
            new = put_right(d, tag, whole=whole)
        if cut:
            t = np.arange(len(d["A"])) / float(np.asarray(d["fs"]).item())
            for i in {int(np.searchsorted(t, x)) for start, end, _ in read(tag, False) for x in (start, end)}:
                for k in CHANGED[mode] if 0 < i < len(t) else ():
                    new[k][i] = np.nan
        done[tag, whole] = {k: new[k] for k in FIELDS}
    return done[tag, whole]


def loadmat(file, *args, **options):
    found = real(file, *args, **options)
    name = Path(str(getattr(file, "name", file))).name
    have = [k for k in FIELDS if k in found]
    if name[:9] in TAGS and "prh" in name and have:
        print("handed", name[:9], ",".join(have), file=sys.stderr)
        for k in have:
            if k in CHANGED[mode]:
                new = right(file, name[:9], mode == "whole")[k]
                found[k] = new.reshape(np.shape(found[k])).astype(np.asarray(found[k]).dtype)
    return found


STAND_IN = """#!/bin/sh
keep=
while :; do
  case "$1" in
    -O|-S) keep="$keep $1"; shift;;
    -W|-X) shift 2;;
    -m|-c|-) break;;
    -*) shift;;
    *) break;;
  esac
done
case "$1 $2" in "-c "*resource_tracker*) exec PYTHON "$@";; esac
exec PYTHON $keep THIS MODE "$@"
"""


def stand_in(folder):
    """a file that a program under test can start as if it were Python; of Python's own options it keeps -O and -S"""
    file = Path(folder, "python")
    file.write_text(STAND_IN.replace("PYTHON", shlex.quote(sys.executable)).replace("THIS", shlex.quote(os.path.abspath(__file__))).replace("MODE", mode + "+cut" * cut))
    file.chmod(0o755)
    return str(file)


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1].removesuffix("+cut") not in CHANGED:
        sys.exit(__doc__)
    mode, program = sys.argv[1:3]
    mode, cut = mode.removesuffix("+cut"), mode.endswith("+cut")
    folder = tempfile.mkdtemp()
    atexit.register(shutil.rmtree, folder, ignore_errors=True)
    sys.executable = stand_in(folder)
    here = Path(__file__).resolve().parent
    keep = list(sys.path)
    sys.path[:0] = [str(here.parent / "nose-axis"), str(here.parent / "compass-repair")]
    from frame import put_right, read  # noqa: E402
    for name in "frame axis slide repair faults".split():        # a program under test may have modules of these names
        sys.modules.pop(name, None)
    sys.path[:] = keep
    scipy.io.loadmat = scipy.io.matlab.loadmat = loadmat
    if program == "-m":
        sys.argv, sys.path[0] = sys.argv[3:], os.getcwd()
        runpy.run_module(sys.argv[0], run_name="__main__", alter_sys=True)
    elif program == "-c":
        code, sys.argv, sys.path[0] = sys.argv[3], ["-c", *sys.argv[4:]], os.getcwd()
        exec(compile(code, "<string>", "exec"), {"__name__": "__main__"})
    else:
        sys.argv = sys.argv[2:]
        sys.path[0] = os.path.dirname(os.path.abspath(program))
        runpy.run_path(program, run_name="__main__")
