"""Fetch only the five parent tables and the 90 original NOAA objects. No credentials."""
import csv
import hashlib
import shutil
import sys
from pathlib import Path
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
PARENT = ("https://raw.githubusercontent.com/abarsegov/whales2human/"
          "3d66ba7b632cdf8edec0ebebfaef5a85e1ab4c07/experiments/start-stop/")
NOAA = "https://storage.googleapis.com/noaa-passive-bioacoustic/"


def get(url, path, digest):
    if not path.is_file():
        tmp = path.with_suffix(path.suffix + ".part")
        with urlopen(url, timeout=180) as stream, tmp.open("xb") as f:
            shutil.copyfileobj(stream, f)
    else:
        tmp = path
    with tmp.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != digest:
            raise ValueError(f"wrong digest for {tmp.name}")
    if tmp != path:
        tmp.rename(path)


def fetch(root):
    (root / "audio").mkdir(exist_ok=True, parents=True)
    for row in (HERE / "inputs.sha256").read_text().splitlines():
        digest, name = row.split()
        get(PARENT + name, root / Path(name).name, digest)
    with (HERE / "audio.csv").open(newline="") as f:
        for i, row in enumerate(csv.DictReader(f), 1):
            key = row["object"]
            get(NOAA + key + "?generation=" + row["generation"],
                root / "audio" / Path(key).name, row["sha256"])
            if i % 10 == 0:
                print("verified", i, "objects", flush=True)


if __name__ == "__main__":
    fetch(Path(sys.argv[1]))
