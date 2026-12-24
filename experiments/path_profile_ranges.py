"""Build T-834 review locators from full S09 FLACs and the two --details logs."""
from collections import defaultdict
import csv
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from path_profile_rows import EXTRA, TABLE, read_trials


def window(r):
    # Ticks from file start. Include noise, filter lead, and the possible return.
    start = min(min(r["ticks"][0])-80000, r["t"]-175000)
    stop = r["t"]+120000
    if (r["file"], r["t"]) in EXTRA:
        # Include the wider fourth-receiver alignment and displaced probes.
        start = min(start, r["ticks"][0][4]-250000)
        stop += 200000
    return max(0, start), min(30000000, stop)


def joined(rows):
    windows = []
    for start, stop in sorted(map(window, rows)):
        if windows and start <= windows[-1][1]:
            windows[-1][1] = max(windows[-1][1], stop)
        else:
            windows.append([start, stop])
    return windows


def ranges(file, rows, digest):
    data = file.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(file.name)

    # These recordings use fixed 4096-sample FLAC frames at 200 kHz.
    # Locate the release-specific frame header, including the coded ordinal.
    def frame(n):
        if n >= 120000000 // 4096:
            return len(data)
        prefix = b"\xff\xf8\xcc\x68" + chr(n).encode("utf-8") + b"\xc8"
        if data.count(prefix) != 1:
            raise ValueError((file.name, n))
        return data.index(prefix)

    def row(lo, hi, first, end):
        return file.name, lo, hi, first, end-1, hashlib.sha256(data[first:end]).hexdigest()

    yield row(0, 0, 0, frame(0))  # STREAMINFO and comment
    for lo, hi in joined(rows):
        yield row(lo, hi, frame(lo//1024), frame((hi+1023)//1024))


def build(root, dev, reserve, out):
    out.mkdir(exist_ok=True)
    trials = read_trials(dev, 3) + read_trials(reserve, 19)
    with TABLE.open(newline="") as f:
        keys = [(r["file"], int(r["a1_b"])) for r in csv.DictReader(f)]
    if keys != [(r["file"], r["t"]) for r in trials]:
        raise ValueError("Log and case table disagree")
    groups = defaultdict(list)
    with (out/"path-profile-marks.jsonl").open("w", newline="\n") as f:
        for r in trials:
            groups[r["file"]].append(r)
            fields = ("file", "t", "ticks", "follow", "busy", "weak", "repeat")
            loc = {k: r[k] for k in fields if k in r}
            print(json.dumps(loc, separators=(",", ":")), file=f)
    pins = {}
    for name in ("bottom-pressure.sha256", "path-profile.sha256"):
        for line in (HERE/name).read_text().splitlines():
            digest, key = line.split()
            if pins.setdefault(key, digest) != digest:
                raise ValueError(key)
    with (out/"path-profile-ranges.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(("file", "start", "stop", "first_byte", "last_byte", "sha256"))
        for key, rows in groups.items():
            writer.writerows(ranges(root/key, rows, pins[key]))
    with (out/"path-profile-review.sha256").open("w", newline="\n") as f:
        for path in (TABLE, out/"path-profile-marks.jsonl", out/"path-profile-ranges.csv"):
            print(hashlib.sha256(path.read_bytes()).hexdigest(), path.name, sep="  ", file=f)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
