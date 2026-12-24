"""SHA-256 of some of the archive files behind pieces.csv, asked for by @DenisSergeevitch in review.

    python3 -I sha_sample.py        from this folder; streams about 3 GB, keeps nothing

For Wake, Saipan and Pearl and Hermes Reef it takes the two files that hold the most measured paces (ties by name). Each file is
read once from start to end. Its MD5 must be the one the archive gives (files.csv); then its SHA-256 is written with the number of paces."""
import base64
import collections
import csv
import hashlib
import pathlib
import urllib.parse
import urllib.request

HERE = pathlib.Path(__file__).parent
URL = "https://storage.googleapis.com/noaa-passive-bioacoustic/"
files = {r["name"].rsplit("/", 1)[1]: r for r in csv.DictReader(open(HERE / "files.csv"))}
paces = collections.Counter(r["file"] for r in csv.DictReader(open(HERE / "pieces.csv")) if r["pace"])
with open(HERE / "sha256-sample.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["name", "bytes", "sha256", "paces_in_pieces_csv"])
    for place in ("wake", "saipan", "phr"):
        mine = sorted((x for x in paces if f"/pipan_10/{place}" in files[x]["name"]), key=lambda x: (-paces[x], x))[:2]
        for x in mine:
            sha, md5, n = hashlib.sha256(), hashlib.md5(), 0
            with urllib.request.urlopen(URL + urllib.parse.quote(files[x]["name"]), timeout=120) as r:
                while b := r.read(1 << 20):
                    sha.update(b)
                    md5.update(b)
                    n += len(b)
            assert base64.b64encode(md5.digest()).decode() == files[x]["md5_base64"] and n == int(files[x]["bytes"]), x
            w.writerow([files[x]["name"], n, sha.hexdigest(), paces[x]])
            f.flush()
            print(place, x, n, "MD5 as listed", flush=True)
