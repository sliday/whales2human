"""Remeasure T-834 from small, hashed ranges of Rychen et al.'s S09 FLACs."""
import argparse
from collections import defaultdict
import csv
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
from urllib.request import Request, urlopen

import numpy as np
from scipy.signal import butter, lfilter
import soundfile as sf

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from path_profile_check import check_row, local_peaks
from path_profile_rows import TABLE, replay

BASE = "https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/BottomHydrophones/"
LAYOUT = "3b9e4a5b7bb103950e2899683c5d6cd2cb69a518d9dfeb36ef705570c1d82744"
EXAMPLE = ("2023-12-19--22-00-00.flac", 28286776)


def cases():
    need = (TABLE.name, "path-profile-marks.jsonl", "path-profile-ranges.csv")
    pins = (HERE/"path-profile-review.sha256").read_text().splitlines()
    for line, expected in zip(pins, need, strict=True):
        digest, name = line.split()
        if name != expected or sha256((HERE/name).read_bytes()).hexdigest() != digest:
            raise ValueError("Check " + name)
    with TABLE.open(newline="") as f:
        rows = list(csv.DictReader(f))
    marks = (HERE/"path-profile-marks.jsonl").read_text().splitlines()
    if len(rows) != 105:
        raise ValueError("Expected all 105 pairs")
    for row, line in zip(rows, marks, strict=True):
        r = json.loads(line)
        assert (r["file"], r["t"]) == (row["file"], int(row["a1_b"]))
        assert r["ticks"][0][3] == int(row["a1_a"])
        assert sum(r["repeat"]) == int(row["repeated"])
        for k in "profile level combined within local third third_db flag own loud base".split():
            r[k] = float(row[k])
        r.update(status=row["status"], gap=int(row["gap"] or 0),
                 m=int(row["median"]), alternative=int(row["alternative"] or 0))
        yield row, r


def block(root, line, download):
    name = line["file"]
    lo, hi = int(line["first_byte"]), int(line["last_byte"])
    original = root/name
    cache = root/f"{name}.{lo}-{hi}"
    if original.exists():
        with original.open("rb") as f:
            f.seek(lo)
            data = f.read(hi-lo+1)
    elif cache.exists():
        data = cache.read_bytes()
    elif download:
        req = Request(BASE+"flac/"+name, headers={"Range": f"bytes={lo}-{hi}"})
        with urlopen(req, timeout=120) as stream:
            if stream.status != 206 or not stream.headers.get("Content-Range", "").startswith(
                    f"bytes {lo}-{hi}/"):
                raise ValueError(f"Expected range {lo}-{hi} for {name}")
            data = stream.read(hi-lo+1)
    else:
        raise FileNotFoundError(f"Need {original} or {cache}. Use --download to fetch ranges.")
    if len(data) != hi-lo+1 or sha256(data).hexdigest() != line["sha256"]:
        raise ValueError(f"Wrong bytes {lo}-{hi} of {name}")
    if not original.exists() and not cache.exists():
        cache.write_bytes(data)
    return data


def returns(f, r):
    """Locate the reported extension and test the Dec 19 competition independently."""
    example = (r["file"], r["t"]) == EXAMPLE
    end = np.array(r["follow"])
    start = (r["t"]-70000)//5000*5000
    f.seek(start*4)
    samples = f.read(4*(max(end)+5000-start))
    b, a = butter(4, [4000, 20000], fs=200000, btype="band")
    strong = []
    for ch, tick in enumerate(end):
        y = lfilter(b, a, samples[:, ch])[::4]
        rms = np.sqrt(np.convolve(y*y, np.full(25, .04), "same"))
        peaks = local_peaks(rms, start, 2501, 2.8)
        assert tick in peaks, (r["file"], tick)
        if example:
            strong.append(peaks)
            if ch == 1:
                short = local_peaks(rms, start, 301, 2.8)
                a2 = rms
    if not example:
        return

    def next_triple(channels, column):
        last = np.array(r["ticks"])[:, column]
        for t in channels[0]:
            if not r["t"] < t <= last[0]+100000:
                continue
            others = [v[abs(v-t-d) <= 150] for v, d in zip(channels[1:], last[1:]-last[0])]
            if all(len(v) == 1 for v in others):
                return np.array([t, others[0][0], others[1][0]])
        raise ValueError("Missing local continuation")

    other = next_triple(strong, 3)
    np.testing.assert_array_equal(next_triple(strong, 7), end)
    # Challenge the suppression on A2 only. Retain both outside receivers.
    earlier = next_triple([strong[0], short, strong[2]], 7)
    assert earlier[1] not in strong[1]
    j = earlier[1]-start
    assert np.argmax(a2[j-1250:j+1251])-1250 == other[1]-earlier[1]
    print("A2 peak ratio, strong/weak", round(float(a2[other[1]-start]/a2[j]), 4))
    restored = [strong[0], np.sort(np.append(strong[1], earlier[1])), strong[2]]
    np.testing.assert_array_equal(next_triple(restored, 7), earlier)
    np.testing.assert_array_equal(next_triple(restored, 3), other)
    assert earlier[0]-r["t"] == r["alternative"]
    print("next A", other, "earlier B", earlier, "later B", end)
    print("separation ms", (other-earlier)/50)
    print("B gaps before and after ms", r["gap"]/50, r["alternative"]/50)


def review(root, panel, download):
    if not __debug__:
        raise RuntimeError("Run without -O to enable all checks")
    if download:
        if root.resolve().is_relative_to(HERE.parent):
            raise ValueError("Cache the recordings outside the checkout")
        root.mkdir(exist_ok=True, parents=True)
    if panel != "reserve":
        layout = root/"channels.yaml"
        if not layout.exists() and download:
            with urlopen(BASE+layout.name, timeout=120) as stream:
                raw = stream.read(10000)
            if sha256(raw).hexdigest() != LAYOUT:
                raise ValueError("Wrong channel layout")
            layout.write_bytes(raw)
        if sha256(layout.read_bytes()).hexdigest() != LAYOUT:
            raise ValueError("Check channels.yaml for the extra receiver tests")
    pending = defaultdict(dict)
    for row, r in cases():
        key = r["file"], r["t"]
        if panel in ("all", row["split"]) or (panel == "example" and key == EXAMPLE):
            if r["t"] in pending[r["file"]]:
                raise ValueError(key)
            pending[r["file"]][r["t"]] = row, r

    # Retain the frame ordinals in the original file. libsndfile can seek
    # directly to these absolute samples using the original FLAC header.
    headers, checked = {}, defaultdict(list)
    size = 0
    with (HERE/"path-profile-ranges.csv").open(newline="") as f:
        for line in csv.DictReader(f):
            name = line["file"]
            if name not in pending:
                continue
            if line["start"] == line["stop"] == "0":
                headers[name] = block(root, line, download)
                size += len(headers[name])
                continue
            ticks = [t for t in pending[name] if int(line["start"]) <= t < int(line["stop"])]
            if not ticks:
                continue
            chunk = block(root, line, download)
            size += len(chunk)
            with sf.SoundFile(BytesIO(headers[name]+chunk)) as sound:
                if (sound.samplerate, sound.channels) != (200000, 7):
                    raise ValueError(name)
                for t in ticks:
                    row, r = pending[name].pop(t)
                    check_row(sound, r, root if row["split"] == "dev" else None)
                    if "follow" in r:
                        returns(sound, r)
                    checked[row["split"]].append(row)
            print(name, len(ticks), "pairs verified", flush=True)
    count = sum(map(len, checked.values()))
    if any(pending.values()) or count != {"example": 1, "dev": 64, "reserve": 41, "all": 105}[panel]:
        raise ValueError("Incomplete coverage")
    print("verified", count, "pairs from", size, "FLAC bytes")
    if panel != "example":
        for split, records in checked.items():
            print(split, "shape, level, combined", [sum(float(r[k]) for r in records)
                                                     for k in ("profile", "level", "combined")])
            replay(records, dev=split == "dev")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("panel", choices=("example", "dev", "reserve", "all"))
    parser.add_argument("--download", action="store_true", help="cache missing ranges in root")
    args = parser.parse_args()
    review(args.root, args.panel, args.download)
