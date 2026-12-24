#!/usr/bin/env python3
"""Replay the metadata-only Bleik Mendeley inventory; no media downloaded."""
import argparse
import json
from pathlib import Path
import subprocess

BASE = "https://data.mendeley.com/public-api/datasets/98j23jpzfn"
ACCEPT = "application/vnd.mendeley-public-dataset.1+json"
EXPECTED_HASH = "f05fe09a0aaa4d04685f986d94d3483f4cf9e1aa6ed902e1d59ae6ff5fa7f8c4"


def acquire(directory):
    directory.mkdir(parents=True, exist_ok=True)
    for v in range(1, 5):
        for kind, suffix in (
            ("snapshot", f"/snapshot/{v}"),
            ("folders", f"/folders/{v}"),
            ("file", f"/files?folder_id=root&version={v}&$start=0&$limit=1000"),
        ):
            subprocess.run(
                ["curl", "-fsSL", "--max-time", "40", "-H", f"Accept: {ACCEPT}",
                 BASE + suffix, "-o", str(directory / f"{kind}-v{v}.json")],
                check=True,
            )


def report(directory):
    hashes, filenames = set(), set()
    for v in range(1, 5):
        def read(kind):
            return json.loads((directory / f"{kind}-v{v}.json").read_text())
        snapshot, folders, files = read("snapshot"), read("folders"), read("file")
        if snapshot.get("version") != v or not isinstance(files, list) or not isinstance(folders, list):
            raise ValueError(f"unverified API response for version {v}")
        if folders or len(files) >= 1000:
            raise ValueError(f"unexpected folders or unexhausted listing for v{v}; revisit coverage")
        audio = sum(f["content_details"]["content_type"].startswith("audio/") for f in files)
        video = sum(f["content_details"]["content_type"].startswith("video/") for f in files)
        title_video = "video" in (snapshot.get("name") or snapshot["title"]).casefold()
        for f in files:
            hashes.add(f["content_details"]["sha256_hash"])
            filenames.add(f["filename"])
        print(f"v{v}: title_mentions_video={title_video} folders={len(folders)} "
              f"files={len(files)} audio={audio} video={video} "
              f"license={snapshot['licence']['short_name']}")
        if len(files) != 1 or audio != 1 or video != 0:
            raise ValueError(f"changed inventory for v{v}")
        print(f"  {files[0]['filename']} bytes={files[0]['content_details']['size']}")
    print(f"distinct file names={len(filenames)} distinct advertised media hashes={len(hashes)}")
    if hashes != {EXPECTED_HASH}:
        raise ValueError("advertised content identity changed from S382B")
    print("advertised SHA-256", EXPECTED_HASH)
    print("Same advertised file as S382B; no new media or paired movement records listed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--fetch", action="store_true", help="retrieve public metadata JSONs")
    args = parser.parse_args()
    if args.fetch:
        acquire(args.directory)
    report(args.directory)
