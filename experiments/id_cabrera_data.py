"""Cabrera selection and local loading only. See id-cabrera-data.md."""
import argparse
import csv
from datetime import datetime
import hashlib
import io
from itertools import product
from pathlib import Path
import re
import sys
import zipfile
import zlib

TABLE_SHA256 = "5ddf3624dd35e1d958cc4b93860f7a4460b2ebb04d4a39c3258542b6f2c9d360"
SPECIES = {"Physeter macrocephalus": "PM", "Delphinidae": "D"}
# Numeric Raven selection -> (uncompressed FLAC bytes, CRC32) in Zenodo 20702261.
MEMBERS = {
    69: (765261, 0x7012d5dd),
    73: (3152952, 0x60e97919),
    75: (3317713, 0x3ad704e0),
    84: (1708811, 0xde7511d2),
    90: (2209098, 0x756b2bc9),
    91: (1366237, 0x759f5acb),
    94: (2029166, 0xa6e70894),
    142: (1101302, 0xce6aa1e6),
    150: (1120977, 0x6c5182b1),
    151: (1729224, 0x63224617),
    250: (2758975, 0x42f42f65),
    253: (2631107, 0xb62ee8ab),
    255: (3345938, 0x80e4e465),
    259: (1266422, 0x20323be6),
    278: (2502153, 0x1c957f33),
    299: (2325070, 0x45b28802),
    1029: (1016666, 0x7078a307),
    1035: (1832761, 0x13132a74),
    1055: (2453832, 0x8fc36121),
    1107: (2795596, 0x7e122e6f),
    1108: (3478545, 0x9ca5a553),
    1119: (1091132, 0xad2fec0c),
    1291: (2759032, 0x40f850d6),
    1296: (3187482, 0x3fe0c795),
}


def pins():
    with Path(__file__).with_name("id-cabrera-clips.csv").open() as f:
        return {int(r["id"]): r for r in csv.DictReader(f)}


def stamp(filename):
    return datetime.strptime(filename[7:22], "%Y%m%d_%H%M%S")


def select(root):
    """Return all eligible shared-day rows, including primary pair flags."""
    table = Path(root) / "cabrera-table.txt"
    if hashlib.sha256(table.read_bytes()).hexdigest() != TABLE_SHA256:
        raise ValueError(f"Unexpected annotation table: {table}")
    with table.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
    spans = [(stamp(r["Begin File"]), stamp(r["End File"])) for r in rows]
    eligible = []
    for r, (begin, _) in zip(rows, spans):
        name = r["Begin File"]
        if (name != r["End File"] or r["Signal Type"] != "clicks"
                or r["Species"] not in SPECIES or r["annotator"] != "A1"
                or not re.fullmatch(r"CESCAB_\d{8}_\d{6}\.flac", name)):
            continue
        # Include every annotation spanning this file, even multi-file selections.
        if sum(start <= begin <= end for start, end in spans) != 1:
            continue
        duration = float(r["End Time (s)"]) - float(r["Begin Time (s)"])
        if duration >= 5:
            eligible.append(dict(id=int(r["Selection"]), day=begin.date().isoformat(),
                                 species=SPECIES[r["Species"]], primary=False,
                                 file=name, duration=duration))

    def cost(pair):
        p, d = pair
        return (abs(stamp(p["file"])-stamp(d["file"])), abs(p["duration"]-d["duration"]),
                p["id"], d["id"])

    result = []
    for day in sorted({r["day"] for r in eligible}):
        pm, dolphins = ([r for r in eligible if r["day"] == day and r["species"] == s]
                        for s in ("PM", "D"))
        if pm and dolphins:
            for r in min(product(pm, dolphins), key=cost):
                r["primary"] = True
            result.extend(pm + dolphins)
    if (len(rows) != 1626 or len(eligible) != 63 or len(result) != 24
            or {r["id"] for r in result} != MEMBERS.keys()
            or len({r["file"] for r in result}) != 24
            or [r["id"] for r in result if r["primary"]] !=
            [75, 73, 142, 150, 255, 253, 1029, 1035, 1119, 1108, 1296, 1291]):
        raise ValueError("Unexpected Cabrera support or pairing")
    return result


def read(root, row, zip_path=None):
    """Return complete mono selection as (float64 samples, rate)."""
    import soundfile as sf

    root = Path(root)
    k = row["id"]
    local = root / "Cabrera" / f"{k}.flac"
    if zip_path is None and local.is_file():
        data = local.read_bytes()
    else:
        archive = Path(zip_path) if zip_path is not None else root / "3_CESCAB-clips-flac.zip"
        with zipfile.ZipFile(archive) as z:
            expected = f"sel_0*{k}_(Physeter macrocephalus|Delphinidae)" + r"\.clicks\.flac"
            matches = [i for i in z.infolist() if re.fullmatch(expected, Path(i.filename).name)]
            if len(matches) != 1:
                raise ValueError(f"Missing or ambiguous selection {k} in {archive}")
            data = z.read(matches[0])
    if (len(data), zlib.crc32(data)) != MEMBERS[k]:
        raise ValueError(f"Clip size or CRC mismatch for selection {k}")
    if hashlib.sha256(data).hexdigest() != pins()[k]["sha256"]:
        raise ValueError(f"Clip SHA-256 mismatch for selection {k}")
    x, fs = sf.read(io.BytesIO(data), dtype="float64")
    if fs != 240000 or x.ndim != 1 or abs(len(x)/fs-row["duration"]) > .001:
        raise ValueError(f"Unexpected format or duration for selection {k}")
    return x, fs


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--check", action="store_true", help="also load and validate all 24 clips")
    parser.add_argument("--zip", type=Path, help="force a particular local clip archive and check it")
    args = parser.parse_args()
    selected = select(args.root)
    if args.check or args.zip:
        for record in selected:
            read(args.root, record, args.zip)
    out = csv.DictWriter(sys.stdout, fieldnames=list(selected[0]), lineterminator="\n")
    out.writeheader()
    out.writerows(selected)
