"""The four large click tables as text, and the codas the scorer takes from all 46.

python3 -I experiments/coda-hush/tables.py D            clicks/*.txt to D/S08K/*.npy, each checked against its SHA-256
python3 -I experiments/coda-hush/tables.py D --write    the text and codas.csv from the tables in D/S08K and D/coda

First line of a table: name, number of clicks, SHA-256 of its rows as little-endian 32-bit integers. Then for each click
the time since the last one (10 us) and the delay between the two ends of the array (0.1 us), joined by a slash, 500 to a
line. A table longer than 80,000 clicks goes on in the next file. Same coding as hawaii-coda-effect-clicks.txt (#1415).
"""

import csv
import hashlib
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TEXT, LINE, FILE = HERE / "clicks", 500, 160        # clicks in a line, lines in a file


def digest(x):
    return hashlib.sha256(x.astype("<i4").tobytes()).hexdigest()


def unpack(folder):
    folder.mkdir(parents=True, exist_ok=True)
    names, clicks = sorted({p.stem[:10] for p in TEXT.glob("20*.txt")}), 0
    for name in names:
        lines = [line for p in sorted(TEXT.glob(f"{name}-*.txt")) for line in p.read_text().splitlines()]
        same, n, sha = lines[0].split()
        x = np.array([q.split("/") for line in lines[1:] for q in line.split()], int)
        x[:, 0] = np.cumsum(x[:, 0])
        if same != name or len(x) != int(n) or digest(x) != sha:
            raise SystemExit(f"{name}: the text does not give the table it names")
        np.save(folder / f"{name}.npy", x.astype("<i4"))
        clicks += len(x)
    print(f"{len(names)} tables, {clicks} clicks, all hashes match")


def write(D):
    import score                                    # needs scipy

    TEXT.mkdir(exist_ok=True)
    for path in sorted((D / "S08K").glob("20*.npy")):
        x = np.load(path, allow_pickle=False)
        q = [f"{s}/{z}" for s, z in zip(np.diff(x[:, 0], prepend=0), x[:, 1], strict=True)]
        lines = [" ".join(q[i : i + LINE]) for i in range(0, len(q), LINE)]
        for k, i in enumerate(range(0, len(lines), FILE)):
            head = [f"{path.stem} {len(x)} {digest(x)}"] if not i else []
            (TEXT / f"{path.stem}-{k + 1}.txt").write_text("\n".join(head + lines[i : i + FILE]) + "\n")
    with open(HERE / "codas.csv", "w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["table", "encounter", "first_click_s", "last_click_s", "direction_ms", "pairs", "pauses"])
        for r in score.load(D):
            for e in r["calls"]:
                pause, _, pairs, _ = score.count(r, [e])
                out.writerow([r["name"], r["enc"], f"{e[0]:.5f}", f"{e[1]:.5f}", f"{e[2]:.4f}", pairs, pause])


if __name__ == "__main__":
    sys.path.insert(0, str(HERE))
    D = Path(sys.argv[1]).resolve()
    write(D) if "--write" in sys.argv else unpack(D / "S08K")
