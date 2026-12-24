"""Check that the scripted-download host for S06 v2 serves the pinned files.

data.mendeley.com answers scripted file downloads with a browser check.
Elsevier's Digital Commons Data host serves the same deposit (msvscjgtfp,
version 2) without one. This script:

1. reads that host's catalogue for version 2 and compares every file's
   `sha256_hash` with each SHA-256 pinned for the same file name in this
   repository's text files;
2. optionally downloads named files from the host, hashes the bytes and
   writes a file to --out (a folder outside the repository) only when its
   SHA-256 equals both the catalogue hash and the pin here.

Exits with an error if any pin differs from the catalogue or any download
differs. Standard library only.

    python3 experiments/s06_host_check.py
    python3 experiments/s06_host_check.py --out ../s06 --download sw15_061cprh10.mat sw16_115aprh10.mat
"""

import argparse
import json
import re
import subprocess
from hashlib import sha256
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent.parent
HOST = "https://elsevier.digitalcommonsdata.com"
CATALOG = HOST + "/public-api/datasets/msvscjgtfp/files?folder_id=root&version=2"
FILE = HOST + "/public-files/datasets/msvscjgtfp/files/{}/file_downloaded"
HEX = re.compile(r"\b[0-9a-f]{64}\b")


def get(url):
    with urlopen(Request(url, headers={"User-Agent": "s06-host-check"}), timeout=300) as r:
        return r.status, r.read()


def pins(names):
    """Map file name -> set of SHA-256 values pinned for it in tracked text files.

    On each line, every SHA-256 is assigned to the nearest catalogue file name
    on that line (manifests have one name and one hash per line; prose lines
    may name several files, each next to its own hash). A hash more than 200
    characters from any catalogue name is ignored: on long rows it belongs to
    another source.
    """
    found = {n: set() for n in names}
    name_re = re.compile("|".join(re.escape(n) for n in sorted(names, key=len, reverse=True)))
    files = subprocess.run(
        ["git", "-C", str(ROOT), "ls-files"], capture_output=True, text=True, check=True
    ).stdout.splitlines()
    for f in files:
        p = ROOT / f
        if p.suffix not in {".md", ".sha256", ".py", ".txt", ".csv", ".tsv", ".json"}:
            continue
        try:
            text = p.read_text(errors="ignore")
        except OSError:
            continue
        for line in text.splitlines():
            hashes = [(m.start(), m.group()) for m in HEX.finditer(line)]
            if not hashes:
                continue
            hits = [(m.start(), m.end(), m.group()) for m in name_re.finditer(line)]
            if not hits:
                continue
            for pos, h in hashes:
                dist = lambda t: min(abs(pos - t[0]), abs(pos - t[1]))
                near = min(hits, key=dist)
                if dist(near) <= 200:
                    found[near[2]].add(h)
    return found


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--download", nargs="*", default=[], metavar="NAME")
    ap.add_argument("--out", type=Path, help="folder for downloaded files, outside the repository")
    a = ap.parse_args()
    if a.download:
        if a.out is None:
            ap.error("--download needs --out DIR")
        out = a.out.resolve()
        if out.is_relative_to(ROOT):
            ap.error("Choose an output folder outside the repository.")
        out.mkdir(parents=True, exist_ok=True)

    status, body = get(CATALOG)
    cat = {x["filename"]: x for x in json.loads(body)}
    print(f"catalogue: HTTP {status}, {len(cat)} files")
    repo = pins(list(cat))
    pinned = [n for n in cat if repo[n]]
    agree = [n for n in pinned if repo[n] == {cat[n]["content_details"]["sha256_hash"]}]
    print(f"pinned in this repository: {len(pinned)}; every pin equals the catalogue hash: {len(agree)}")
    bad = False
    for n in sorted(set(pinned) - set(agree)):
        print("  differs:", n, sorted(repo[n]), cat[n]["content_details"]["sha256_hash"])
        bad = True
    for n in sorted(set(cat) - set(pinned)):
        print("  not pinned here:", n)

    for n in a.download:
        x = cat[n]
        status, data = get(FILE.format(x["id"]))
        h = sha256(data).hexdigest()
        want = x["content_details"]["sha256_hash"]
        ok = h == want and repo[n] == {h}
        print(f"{n}: HTTP {status}, {len(data):,} bytes, sha256 {h}, "
              f"catalogue {'match' if h == want else 'MISMATCH'}, pin {'match' if repo[n] == {h} else 'MISMATCH'}")
        if ok:
            (out / n).write_bytes(data)
        else:
            print(f"  not written: {n}")
            bad = True
    if bad:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
