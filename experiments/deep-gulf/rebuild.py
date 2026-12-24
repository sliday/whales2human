"""Trains again from the public sound, for files drawn at random, against the published table.   python3 rebuild.py [FILES] [SEED]

Needs scipy, numba and ffmpeg. About 40 MB of traffic and ten seconds for each file."""
import csv
import gzip
import json
import re
import sys
import urllib.parse
import urllib.request

import numpy as np

import rock
from pace import HERE, REPEATS, TEST, spacing

ROOT, BUCKET = "boem/audio/boem_ngomexpam/rockhopper", "https://storage.googleapis.com"
many, seed = (int(x) for x in (sys.argv[1:] + ["20", "1"][len(sys.argv) - 1:])[:2])
T = {}
for r in csv.DictReader(gzip.open(HERE / "trains.csv.gz", "rt")):
    if r["recorder"] in TEST and not (r["recorder"] == REPEATS[0] and r["file"] >= REPEATS[1]):
        T.setdefault((r["recorder"], r["file"]), []).append(r)
rng = np.random.default_rng(seed)
keys = sorted(T)
same = total = 0
for k in rng.choice(len(keys), many, replace=False):
    d, f = keys[k]
    m = re.match(r"(\d{8})_", f)[1]
    q = urllib.parse.urlencode({"prefix": f"{ROOT}/{d}/audio/", "matchGlob": f"**{f}.flac", "fields": "items(name)"})
    n = json.load(urllib.request.urlopen(f"{BUCKET}/storage/v1/b/noaa-passive-bioacoustic/o?{q}", timeout=60))["items"][0]["name"]
    b = urllib.request.urlopen(urllib.request.Request(f"{BUCKET}/noaa-passive-bioacoustic/{n}", headers={"Range": "bytes=0-39999999"}), timeout=300).read()
    K = {}
    R, clicks, _ = rock.trains(rock.decode(b), keep=K)
    new = [(f"{r[0]:.1f}", str(r[2]), f"{r[3]:.4f}", f"{r[4]:.4f}", f"{spacing(s)[0]:.3f}") for r, s in zip(R, K["stacks"]) if r[2] >= 25]
    old = [tuple(r[c] for c in ("start", "clicks", "pace", "jitter", "spacing")) for r in T[d, f]]
    hit = sum(x in new for x in old)
    same, total = same + hit, total + len(old)
    print(f"{d} {f}: {clicks} clicks, {len(new)} trains, {hit} of {len(old)} in the table the same in start, clicks, pace, evenness and spacing", flush=True)
print(f"{same} of {total} trains the same")
