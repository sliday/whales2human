"""The four click tables as text, without loss.

tables.py FOLDER            clicks/*.txt to FOLDER/DATE.npy, each file checked against tables.sha256
tables.py FOLDER --write    the text from the tables in FOLDER

One click is time/delay/level: time since the click before it (10 us; the first counts from the first minute), delay between
the two ends of the array (0.1 us) and level over the noise (0.01 dB). 500 clicks to a line, 80 lines to a file. A longer
table goes on in the next file.
"""
import hashlib
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TEXT, LINE, FILE = HERE / "clicks", 500, 80


def unpack(folder):
    folder.mkdir(parents=True, exist_ok=True)
    clicks = 0
    known = [q.split() for q in (HERE / "tables.sha256").read_text().splitlines()]
    for sha, name in known:
        parts = sorted(TEXT.glob(f"{name[:10]}-*.txt"))
        x = np.array([q.split("/") for p in parts for q in p.read_text().split()], dtype=np.int64)
        x[:, 0] = np.cumsum(x[:, 0])
        np.save(folder / name, x / [1, 1, 100])
        if hashlib.sha256((folder / name).read_bytes()).hexdigest() != sha:
            raise SystemExit(f"{name} differs from tables.sha256")
        clicks += len(x)
        print(f"{name} {len(x)} clicks, SHA-256 matches")
    print(f"{len(known)} tables, {clicks} clicks")


def write(folder):
    TEXT.mkdir(exist_ok=True)
    for path in sorted(folder.glob("20*.npy")):
        x = np.rint(np.load(path, allow_pickle=False) * [1, 1, 100]).astype(np.int64)
        x[:, 0] = np.diff(x[:, 0], prepend=0)
        q = ["/".join(map(str, r)) for r in x.tolist()]
        lines = [" ".join(q[i : i + LINE]) for i in range(0, len(q), LINE)]
        for k in range(0, len(lines), FILE):
            (TEXT / f"{path.stem}-{k // FILE + 1}.txt").write_text("\n".join(lines[k : k + FILE]) + "\n")


if __name__ == "__main__":
    (write if "--write" in sys.argv else unpack)(Path(sys.argv[1]))
