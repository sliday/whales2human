"""Run any program that reads clall.txt line by line, with the lines of the exposed tags left out.

without.py program.py [its arguments]

It filters what is read line by line. A program that reads the table in one piece, for example with pandas, gets all lines, and the last
line on stderr then says that nothing was left out. For pandas see pandas_without.py.

The file on disk is not changed, and a check of its hash still sees the whole file. One difference to recheck.py: a tag whose
only companion of the date was exposed now looks like the only tag of its date. The names of such tags are in the output of --new.
"""
import builtins
import io
import runpy
import sys
from collections import defaultdict
from pathlib import Path

EXPOSED = set((Path(__file__).resolve().parent / "exposed.txt").read_text().split())
real = io.open


class Lines:
    """the table read line by line, as text or bytes, without the lines of exposed tags; read in blocks, as for a hash, it is whole"""

    dropped = set()

    def __init__(self, f):
        self.f = f

    def __iter__(self):
        return self

    def __next__(self):
        while True:
            line = next(self.f)
            part = line.split()
            tag = part[-2].strip(b'"' if isinstance(line, bytes) else '"') if len(part) == 4 else ""
            tag = tag.decode() if isinstance(tag, bytes) else tag
            if tag not in EXPOSED:
                return line
            self.dropped.add(tag)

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
    if sys.argv[1] == "--new":
        date = defaultdict(set)
        with real(sys.argv[2]) as f:
            next(f)
            for line in f:
                tag = line.split()[-2].strip('"')
                date[tag[:8]].add(tag)
        for d, tags in sorted(date.items()):
            if len(tags) > 1 and len(tags - EXPOSED) == 1:
                print("alone only without the exposed:", *(tags - EXPOSED))
        sys.exit()
    builtins.open = io.open = open_
    sys.argv = sys.argv[1:]
    sys.path.insert(0, str(Path(sys.argv[0]).resolve().parent))
    try:
        runpy.run_path(sys.argv[0], run_name="__main__")
    finally:
        print(f"[without.py left out {len(Lines.dropped)} of {len(EXPOSED)} exposed tags]", file=sys.stderr)
        if not Lines.dropped:
            sys.exit("[without.py: nothing was left out, so this is not a recount]")
