"""Which files were read: number, bytes and one digest for each recorder, from the MD5 sums that the NOAA bucket keeps itself

    python3 inputs.py write NAME WORK [NAME WORK ...]     to inputs.csv and inputs-recordings.txt.gz, from the clicks
    python3 inputs.py check                               asks the bucket again and compares with inputs.csv"""
import csv
import gzip
import hashlib
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent


def listing(prefix):
    page, out = "", {}
    while page is not None:
        q = dict(prefix=prefix, fields="nextPageToken,items(name,md5Hash,size)", maxResults=1000, **({"pageToken": page} if page else {}))
        r = json.load(urllib.request.urlopen("https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?" + urllib.parse.urlencode(q), timeout=120))
        for i in r.get("items", []):
            f = re.match(r"(AMAR\d+)\..*?(\d{8}T\d{6}Z)", i["name"].split("/")[-1])
            out.setdefault(".".join(f.groups()) if f else i["name"], []).append((i["name"], i.get("md5Hash"), int(i["size"])))
        page = r.get("nextPageToken")
    return out


def digest(folders, wanted):
    """In 2017 and 2018 every hydrophone has a folder of its own"""
    every = {}
    for folder in folders.split("|"):
        for k, v in listing(folder).items():
            every.setdefault(k, []).extend(v)
    use = sorted(x for w in wanted for x in every.get(w, []))
    missing = sum(w not in every for w in wanted)
    return len(use), sum(x[2] for x in use), hashlib.sha256("\n".join(f"{n} {m} {s}" for n, m, s in use).encode()).hexdigest(), missing


if __name__ == "__main__":
    if sys.argv[1] == "write":
        a, names = sys.argv[2:], {}
        with open(HERE / "inputs.csv", "w") as f:
            f.write("recorder,folder,recordings,files,bytes,sha256_of_name_md5_size\n")
            for name, work in zip(a[::2], a[1::2]):
                files = [q[2] if len(q) > 2 else [q[0]] for q in json.load(open(Path(work) / "index.json"))["files"]]
                folder = "|".join(sorted({n[:n.rindex("/") + 1] for q in files for n in q}))
                names[name] = sorted(q.stem for q in Path(work).glob("clicks/*.npz"))
                n, size, h, missing = digest(folder, names[name])
                print(name, folder, len(names[name]), n, size, "missing", missing, flush=True)
                f.write(f"{name},{folder},{len(names[name])},{n},{size},{h}\n")
        with gzip.GzipFile(HERE / "inputs-recordings.txt.gz", "wb", mtime=0) as f:
            f.write("".join(f"{n} {r}\n" for n, v in names.items() for r in v).encode())
    else:
        names = {}
        for x in gzip.open(HERE / "inputs-recordings.txt.gz", "rt"):
            names.setdefault(x.split()[0], []).append(x.split()[1])
        for r in csv.DictReader(open(HERE / "inputs.csv")):
            n, size, h, _ = digest(r["folder"], names[r["recorder"]])
            print(r["recorder"], "same" if (str(n), str(size), h) == (r["files"], r["bytes"], r["sha256_of_name_md5_size"]) else "DIFFERENT")
