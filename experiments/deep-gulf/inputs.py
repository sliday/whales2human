"""Inventory of the recordings from the public archive: names, sizes and MD5 as Google Storage gives them. No audio is read.

    python3 inputs.py > inputs.csv

The last column is the SHA-256 of the lines "name md5 size", sorted by name, of one deployment. The program read the first 10 or 40 MB of every file."""
import base64
import csv
import hashlib
import json
import sys
import urllib.parse
import urllib.request

from pace import DEVELOPMENT, SUMMER, TEST

BUCKET, ROOT = "noaa-passive-bioacoustic", "boem/audio/boem_ngomexpam/rockhopper"


def listed(prefix):
    token = ""
    while True:
        q = {"prefix": prefix, "maxResults": 1000, "fields": "nextPageToken,items(name,size,md5Hash)", **({"pageToken": token} if token else {})}
        d = json.load(urllib.request.urlopen(f"https://storage.googleapis.com/storage/v1/b/{BUCKET}/o?{urllib.parse.urlencode(q)}", timeout=120))
        yield from d.get("items", [])
        token = d.get("nextPageToken")
        if not token:
            return


w = csv.writer(sys.stdout, lineterminator="\n")
w.writerow("deployment part folder files bytes first last sha256_of_name_md5_size".split())
for part, names in (("development", DEVELOPMENT), ("test", TEST), ("summer, no vote", SUMMER)):
    for d in names:
        F = sorted((x["name"].split("/")[-1], base64.b64decode(x["md5Hash"]).hex() if "md5Hash" in x else "none", int(x["size"])) for x in listed(f"{ROOT}/{d}/audio/") if x["name"].endswith(".flac"))
        text = "".join(f"{n} {m} {s}\n" for n, m, s in F)
        w.writerow([d, part, f"{ROOT}/{d}/audio", len(F), sum(f[2] for f in F), F[0][0].split("_")[-2], F[-1][0].split("_")[-2], hashlib.sha256(text.encode()).hexdigest()])
