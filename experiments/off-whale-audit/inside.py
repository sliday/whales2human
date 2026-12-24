"""A second way to leave out the hours after a tag had come off, to check a result of cut.py.

  python3 inside.py PROGRAM [arguments]

The program runs on the inputs as they are. When it loads a record of S06, every array that is as long as the record ends at the off
time. All tables stay whole, so calls and clicks after that time are still listed. A record is known by its number of samples, not by
the name of its file. The times are those of cut.py, written here again in samples, 10 a second and on 133b and 134a 12.5 a second.
"""
import multiprocessing
import runpy
import sys
from pathlib import Path

import scipy.io

# tag: (samples in the file, samples until the tag came off). 061a and 078b end on the whale.
RECORDS = {"106a": (329232, 305980), "106b": (394074, 321170), "114a": (408756, 279880), "114b": (410724, 233390),
           "119a": (413790, 333630), "119b": (408090, 315720), "061b": (350694, 267380), "061c": (242212, 217430),
           "078a": (436158, 355380), "078c": (438062, 361430), "085a": (379118, 341530), "090a": (397958, 368510),
           "090b": (361218, 324230), "090c": (378378, 301240), "091a": (403041, 315040), "091b": (356556, 295000),
           "097a": (265737, 230600), "100a": (210494, 205100), "100b": (382230, 339170), "103a": (446952, 221180),
           "115a": (372462, 167760), "115b": (94948, 32200), "133a": (299658, 222220), "133b": (411041, 203250),
           "134a": (327187, 168875)}
END = dict(RECORDS.values())
real = scipy.io.loadmat


def loadmat(*a, **k):
    m = real(*a, **k)
    for name, v in m.items():
        for axis, n in enumerate(getattr(v, "shape", ())):
            if n in END:
                m[name] = v[:END[n]] if axis == 0 else v[:, :END[n]]
    return m


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        sys.exit(__doc__)
    if "fork" in multiprocessing.get_all_start_methods():
        multiprocessing.set_start_method("fork")                   # or the workers of a process pool load the whole records
    scipy.io.loadmat = scipy.io.matlab.loadmat = loadmat
    sys.argv = sys.argv[1:]
    sys.path.insert(0, str(Path(sys.argv[0]).resolve().parent))
    runpy.run_path(sys.argv[0], run_name="__main__")
