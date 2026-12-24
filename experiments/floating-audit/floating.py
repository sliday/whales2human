"""Run a program of this repository with the S06 records cut where the tag came off the whale.

  python3 floating.py run PROGRAM [arguments]    records cut
  python3 floating.py raw PROGRAM [arguments]    as they are

Start it in the root of the repository. Only scipy.io.loadmat is changed: for the sixteen tags of #1953 (@boris-timofeenko) every
array of a `prh` file ends at that moment. If MENDED_LOG names a file, each S06 file opened is noted there, with 1 if it is cut.
It takes the place of mended.py beside audit.py of #2032 (@sergey-nechaev), which runs all published commands this way.
"""
import os
import re
import runpy
import sys
from pathlib import Path

OFF = {"sw14_106a": 30625, "sw14_106b": 32120, "sw14_114b": 23360, "sw14_119a": 33440, "sw14_119b": 31580, "sw15_061b": 26800,
       "sw15_061c": 21860, "sw15_078a": 35570, "sw15_085a": 34230, "sw15_090b": 32480, "sw15_090c": 30140, "sw15_091a": 31520,
       "sw15_091b": 29540, "sw15_097a": 23060, "sw15_100b": 33920, "sw16_133a": 22280}


def patch(change):
    import numpy as np
    import scipy.io
    real = scipy.io.loadmat

    def loadmat(file, *args, **options):
        found, name = real(file, *args, **options), Path(str(getattr(file, "name", file))).name
        if "prh" not in name:
            return found
        tag = re.search(r"sw\d\d_\d{3}[a-z]", name)
        cut = tag and tag[0] in OFF
        if os.environ.get("MENDED_LOG"):
            with open(os.environ["MENDED_LOG"], "a") as log:
                print(name, int(bool(cut)), file=log)
        if cut and change:
            fs = found["fs"] if "fs" in found else real(file, variable_names=["fs"])["fs"]
            n, long = int(OFF[tag[0]] * float(np.ravel(fs)[0])), [v for v in found.values() if hasattr(v, "shape") and np.ndim(v) and max(v.shape) > 1000]
            whole = max((max(v.shape) for v in long), default=0)
            for k, v in found.items():
                if hasattr(v, "shape") and np.ndim(v) and whole and max(v.shape) == whole:
                    found[k] = v[:n] if v.shape[0] == whole else v[:, :n]
        return found
    scipy.io.loadmat = scipy.io.matlab.loadmat = loadmat


if __name__ == "__main__":
    mode, rest = (sys.argv[1:2] or [""])[0], sys.argv[2:]
    if mode not in ("raw", "run") or not rest:
        sys.exit(__doc__)
    patch(mode == "run")
    sys.argv = rest
    sys.path.insert(0, str(Path(rest[0]).resolve().parent))
    runpy.run_path(rest[0], run_name="__main__")
