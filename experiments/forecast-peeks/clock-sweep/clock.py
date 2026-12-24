"""Run a program of this repository on the click table with sw15_091a put on the clock of its depth record.

  python3 clock.py make S06_FOLDER clall.txt TABLE.json      once: the mended rows
  python3 clock.py depth TABLE.json PROGRAM [arguments]      listed depths mended, click times as they are
  python3 clock.py time  TABLE.json PROGRAM [arguments]      click times 11.23 s earlier after the skip, depths read there

It changes what is read from clall.txt line by line. A program that reads the file in blocks, as for a hash, sees it whole.
The last line on stderr says how many rows were mended."""
import builtins, io, json, runpy, sys
from pathlib import Path

TAG, SKIP, LONG = b'"sw15_091a"', 6432.4, 11.23
real = io.open


def make(folder, table, out):
    import numpy as np
    from scipy.io import loadmat
    d = loadmat(str(Path(folder) / "sw15_091aprh10.mat"), variable_names=["p", "fs"], squeeze_me=True)
    p, fs, new = np.asarray(d["p"], float), float(d["fs"]), {}
    for line in real(table, "rb"):
        if TAG in line:
            n, t, tag, z = line.split()
            if float(t) > SKIP and z != b"NA":
                i = round((float(t) - LONG) * fs)
                if i < len(p): new[t.decode()] = [repr(round(float(t) - LONG, 9)), repr(round(float(p[i]), 9))]
    json.dump(new, real(out, "w")); print(len(new), "rows")


class Lines:
    def __init__(self, f): self.f = f
    def __iter__(self): return self
    def __next__(self): return mend(next(self.f))
    def readline(self, *a): return mend(self.f.readline(*a))
    def readlines(self, *a): return [mend(x) for x in self.f.readlines(*a)]
    def __enter__(self): return self
    def __exit__(self, *_): self.f.close()
    def __getattr__(self, name): return getattr(self.f, name)


seen = 0


def mend(line):
    global seen
    raw = isinstance(line, bytes); mark = TAG if raw else TAG.decode()
    if mark not in line: return line
    part = line.split(); t = part[1].decode() if raw else part[1]
    if t not in NEW: return line
    seen += 1; a, z = NEW[t]; a = a if MODE == "time" else t
    text = " ".join([part[0].decode() if raw else part[0], a, TAG.decode(), z]) + "\n"
    return text.encode() if raw else text


def open_(file, mode="r", *a, **k):
    f = real(file, mode, *a, **k); return Lines(f) if str(file).endswith("clall.txt") else f


if __name__ == "__main__":
    if sys.argv[1] == "make": make(*sys.argv[2:5]); sys.exit()
    MODE, NEW = sys.argv[1], json.load(real(sys.argv[2])); builtins.open = io.open = open_; sys.argv = sys.argv[3:]
    sys.path.insert(0, str(Path(sys.argv[0]).resolve().parent))
    try: runpy.run_path(sys.argv[0], run_name="__main__")
    finally: print(f"[clock.py mended {seen} rows]", file=sys.stderr)
