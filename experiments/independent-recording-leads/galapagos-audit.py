"""Metadata-only Galapagos video-availability audit; no raw rows emitted."""
import csv
import json
from collections import defaultdict
from pathlib import Path
import sys

def norm(s):
    return s.strip().upper()

def load(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def groups(rows, keys):
    result = defaultdict(list)
    for row in rows:
        result[tuple(row[k] for k in keys)].append(row)
    return result

def identities(rows):
    return {norm(row["ID"]) for row in rows if norm(row["ID"]) not in {"", "NA"}}

video, flights = load(sys.argv[1]), load(sys.argv[2])
clips = groups(video, ["mp4_file"])
frames = groups(video, ["mp4_file", "ss_sec"])
multi_clips = [r for r in clips.values() if len(identities(r)) >= 2]
multi_frames = [r for r in frames.values() if len(identities(r)) >= 2]
flight_names = {Path(r["videoFile"]).name.lower() for r in flights}
print("snapshot rows:", len(video), "case-folded labels:", len(identities(video)))
print("snapshot dates:", len({r["date"] for r in video}))
print("video references:", len(clips), "multi-label references:", len(multi_clips))
print("snapshot-time groups:", len(frames), "multi-label groups:", len(multi_frames))
print("multi-label snapshot dates:", len({v[0]["date"] for v in multi_frames}))
print("flight rows:", len(flights), "unique paths:", len({r["videoFile"] for r in flights}))
print("flight days:", len({r["LocalTime"][:10] for r in flights}),
      "listed duration hours:", round(sum(float(r["Duration_sec"]) for r in flights)/3600, 3))
print("exact case-insensitive clip basename overlaps:",
      sum(clip[0].lower() in flight_names for clip in clips))
tree = json.loads(Path(sys.argv[3]).read_text())
assert not tree.get("truncated")
blobs = [r for r in tree["tree"] if r["type"] == "blob"]
extensions = {".wav", ".mp3", ".flac", ".mp4", ".mov", ".avi", ".m4a", ".aif", ".aiff", ".ogg"}
print("tree blobs:", len(blobs),
      "common audio/video extension blobs:", sum(Path(r["path"]).suffix.lower() in extensions for r in blobs))
print("No aligned acoustic file, verified caller, or continuous recipient tracking tested.")
