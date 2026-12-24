"""Which files were used: name, size, MD5 and date of the last change of every long recording, as NOAA's archive lists them. No sound is fetched.

python3 listing.py OUT.csv.gz [TABLES], a few minutes. With the tables of a scan it checks that they hold exactly these recordings.
"""

import base64
import csv
import gzip
import hashlib
import io
import json
import sys
import urllib.parse
import urllib.request

import air_gun_pause as g


def objects(folder):
    """Everything the archive says about the files of a folder."""
    page = ""
    while page is not None:
        ask = {"prefix": folder, "maxResults": 1000, "fields": "nextPageToken,items(name,size,md5Hash,updated)"} | ({"pageToken": page} if page else {})
        url = f"https://storage.googleapis.com/storage/v1/b/{g.a.BUCKET}/o?" + urllib.parse.urlencode(ask)
        with urllib.request.urlopen(url, timeout=90) as r:
            got = json.load(r)
        yield from got.get("items", [])
        page = got.get("nextPageToken")


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    text = io.StringIO()
    out = csv.writer(text, lineterminator="\n")
    out.writerow(("part", "station", "day", "file", "bytes", "md5", "changed"))
    for part in ("test", "development"):
        jobs = sorted(g.choose(part), key=lambda j: j[2])
        about = {o["name"]: o for folder in sorted({j[2].rsplit("/", 1)[0] for j in jobs}) for o in objects(folder + "/")}
        rows = [(part, s, day, name, about[name]["size"], base64.b64decode(about[name]["md5Hash"]).hex(), about[name]["updated"][:10]) for s, day, name in jobs]
        out.writerows(rows)
        print(f"{part}: {len(rows)} recordings, {sum(int(r[4]) for r in rows) / 1e9:.0f} GB, last changed in the archive on {max(r[6] for r in rows)}")
        print(f"  SHA-256 of all names and MD5: {hashlib.sha256(''.join(f'{r[3]} {r[5]}\n' for r in rows).encode()).hexdigest()}")
        if part == "test" and len(sys.argv) == 3:
            print("  the same recordings as in the tables:", sorted(r["file"] for r in g.lines(sys.argv[2])) == [r[3] for r in rows])
    with open(sys.argv[1], "wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0, filename="") as z:
        z.write(text.getvalue().encode())
