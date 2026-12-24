"""Check T-1045's full input list before scoring and when reading replay reports."""
from hashlib import file_digest, sha256
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
SAMPLE = "e43c5d0e7fcc2987abb36f3c82c2e1568664f3a3d37cde63ec25c1e6f36b0396"
LAYOUT = "3b9e4a5b7bb103950e2899683c5d6cd2cb69a518d9dfeb36ef705570c1d82744"
DEC19 = "2023-12-19--22-00-00.flac"
DEV = (DEC19, "2023-12-19--22-10-00.flac", "2023-12-21--22-00-00.flac")
OLD = ("2023-12-01--01-30-00.flac", "2023-12-07--08-30-00.flac")


def manifest(here=HERE):
    text = (here/"missed-click-sample.txt").read_text(encoding="ascii")
    if sha256(text.encode("ascii")).hexdigest() != SAMPLE:
        raise ValueError("Expected the 86 filenames fixed in 8054276")
    names = [*DEV, *OLD, *text.split()]
    pins = {}
    for line in (here/"missed-click.sha256").read_text(encoding="ascii").splitlines():
        digest, name = line.split()
        if name in pins or not re.fullmatch("[0-9a-f]{64}", digest):
            raise ValueError("Duplicate or malformed manifest entry for "+name)
        pins[name] = digest
    if len(set(pins.values())) != 91 or set(pins) != set(names):
        raise ValueError("Expected one distinct checksum per recording. Check "+str(set(names) ^ pins.keys()))
    return {name: pins[name] for name in names}


def inputs(root, only=None, here=HERE):
    pins = manifest(here)
    names = only or list(pins)
    if len(set(names)) != len(names) or not set(names) <= pins.keys():
        raise ValueError("Use each listed file at most once")
    if sha256((root/"channels.yaml").read_bytes()).hexdigest() != LAYOUT:
        raise ValueError("Wrong channel layout")
    for name in names:
        with (root/name).open("rb") as audio:
            if file_digest(audio, "sha256").hexdigest() != pins[name]:
                raise ValueError("Wrong version of "+name)
    return {name: pins[name] for name in names}


def report(root, name, digest, side):
    path = root/"checks"/f"{name}.{side}.json"
    data = json.loads(path.read_text(encoding="ascii"))
    if (data["file"], data["side"], data["sha256"], data["start"]) != (
            name, side, digest, 300 if name == DEC19 else 0):
        raise ValueError("Mismatched replay report "+path.name)
    return data
