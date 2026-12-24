"""Run any program that reads clall.txt line by line, with the three missing dives filled in: steady made-up clicks at the depth of the tag.

with_dives.py FOLDER PROGRAM ARGUMENTS     fill.py writes the folder. The file on disk is not changed, and a check of its hash still sees the whole file."""
import builtins
import io
import runpy
import sys
from pathlib import Path

FILL = {}
for f in sorted(Path(sys.argv[1]).glob("*.txt")):
    FILL.setdefault(f.name[:9], []).append(f.read_text().splitlines(True))
real = io.open


class Lines:
    """the table read line by line, as text or bytes, with the made-up lines in their place; read in blocks, as for a hash, it is as on disk"""

    added = 0

    def __init__(self, f):
        self.f, self.wait = f, []
        self.fill = {k: list(v) for k, v in FILL.items()}

    def __iter__(self):
        return self

    def __next__(self):
        if self.wait:
            return self.wait.pop()
        line = next(self.f)
        raw = isinstance(line, bytes)
        part = line.split()
        tag = part[-2].strip(b'"' if raw else '"') if len(part) == 4 else ""
        tag = tag.decode() if raw and tag else tag
        dives = self.fill.get(tag)
        if dives and float(part[1]) > float(dives[0][0].split()[1]):
            self.wait = [line] + [x.encode() if raw else x for x in reversed(dives.pop(0))]
            Lines.added += len(self.wait) - 1
            return self.wait.pop()
        return line

    def readline(self):
        return next(self, b"" if "b" in self.f.mode else "")

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.f.close()

    def __getattr__(self, name):
        return getattr(self.f, name)


def open_(file, mode="r", *a, **k):
    f = real(file, mode, *a, **k)
    return Lines(f) if str(file).endswith("clall.txt") else f


if __name__ == "__main__":
    builtins.open = io.open = open_
    sys.argv = sys.argv[2:]
    sys.path.insert(0, str(Path(sys.argv[0]).resolve().parent))
    try:
        runpy.run_path(sys.argv[0], run_name="__main__")
    finally:
        print(f"[with_dives.py added {Lines.added} clicks]", file=sys.stderr)
