"""Save the S06 records with every known repair for tools/rerun.py: all.py S06.PY S06 OUT. S06.PY is tools/s06.py of #2428."""
import importlib.util
import sys
from pathlib import Path

import numpy as np
from scipy.io import loadmat, savemat

spec = importlib.util.spec_from_file_location("s06", sys.argv[1])
s06 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s06)
out = Path(sys.argv[3]) / "S06"
out.mkdir(parents=True, exist_ok=True)
for f in sorted(Path(sys.argv[2]).glob("sw*prh*.mat")):
    old, new = loadmat(f), s06.loadmat(f)
    print(f.name, *s06.notes(new), sep=" | ")
    new = {k: np.asarray(v) for k, v in new.items() if not k.startswith("__")}
    if any(not np.array_equal(old[k], v, equal_nan=True) for k, v in new.items()):
        savemat(out / f.name, new, do_compression=True)
