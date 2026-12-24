"""Exploratory availability screen only. No observation is scored or exported."""
import collections
import hashlib
import json
import pathlib
import re
import subprocess
import sys

EXPECTED = {
    "witness24.pdf": "099238b7224200200153f7d4c4dd1741e10c0b2cc82c62c7ee4db3f79b55a04c",
    "witness26.pdf": "860a101faaf36e6368bf14b1496deef7b566e602b289a5b5bff329660dc58aef",
    "atlantic1.json": "51a80a20b96b26d6388f6abb11cc7d919f23a9155a007f9f09057c95d67251e3",
    "atlantic2.json": "7e56313a0981048cf23e023d41209aa40c005cb8c882e8d44dcc5829981df7a0",
    "indian.json": "b6e030e2651523deb1d3803b2b630053d211782d68c9567022404a19674edf8e",
    "datacite.json": "f78bc5974ef3290cfd9044b56df6c5e59acd6e253e964bf29222449c055719c3",
}


def between(s, start, end):
    return s.split(start, 1)[1].split(end, 1)[0]


def encounters(block, month, year):
    pattern = rf"(\d+)\s+whales?\s+\((\d+)(?:st|nd|rd|th)?\s+{month}\s+{year},\s*(\d{{1,2}})[:.](\d{{2}})"
    return [(int(n), int(day), 60 * int(h) + int(m))
            for n, day, h, m in re.findall(pattern, block)]


def projection(name, files, key, n_total):
    pages = [json.loads((root / f).read_text()) for f in files]
    assert all(p["count"] == n_total for p in pages)
    assert [p["offset"] for p in pages] == list(range(0, n_total, 300))
    assert [p["endOfRecords"] for p in pages] == [False] * (len(pages) - 1) + [True]
    all_rows = [r for p in pages for r in p["results"]]
    assert len(all_rows) == n_total == len({r["key"] for r in all_rows})
    assert all(r["datasetKey"] == key for r in all_rows)
    rows = [r for r in all_rows if r.get("species") == "Physeter macrocephalus"]
    dates = {r["eventDate"][:10] for r in rows}
    times = {r["eventDate"] for r in rows}
    ids = {r["occurrenceID"] for r in rows}
    assert len(ids) == len(rows)
    print(f"{name}: {len(all_rows)} returned / {len(rows)} sperm-labelled / {len(ids)} occurrenceIDs")
    print(f"  date labels={len(dates)} timestamp labels={len(times)} months={len({d[:7] for d in dates})}")
    print(f"  acoustic-only remarks={sum(r.get('occurrenceRemarks') == 'Acoustic detection' for r in rows)}")
    for field in ("organismID", "individualCount", "eventID", "behavior", "media",
                  "associatedMedia", "associatedOccurrences", "dynamicProperties"):
        print(f"  nonempty {field}={sum(bool(r.get(field)) for r in rows)}")
    print(f"  CC BY-NC 4.0={sum(r.get('license') == 'http://creativecommons.org/licenses/by-nc/4.0/legalcode' for r in rows)}")


if len(sys.argv) != 2:
    raise SystemExit("usage: python witness_audit.py DATA_DIR")
root = pathlib.Path(sys.argv[1])
for name, expected in EXPECTED.items():
    got = hashlib.sha256((root / name).read_bytes()).hexdigest()
    if got != expected:
        raise SystemExit(f"changed snapshot: {name}: {got}")
pdf24, pdf26 = (subprocess.check_output(["pdftotext", "-layout", str(root / f), "-"]).decode()
                for f in ("witness24.pdf", "witness26.pdf"))
a = encounters(between(between(pdf24, "Table 1. Acoustic detections", "Table 2. Sightings"),
                     "Sperm whale (Physeter", "Northern bottlenose"), "Aug", 2024)
v = encounters(between(between(pdf24, "Table 2. Sightings", "Table 3. Location"),
                     "Sperm whale (Physeter", "Minke whale"), "Aug", 2024)
assert len(a) == 22 and len(v) == 8
print("Witness 2024")
for name, rows in (("acoustic", a), ("visual", v)):
    print(f"  {name}: {len(rows)} entries; printed size counts={dict(sorted(collections.Counter(n for n, _, _ in rows).items()))}")
print(f"  same displayed day labels={len({d for _,d,_ in a} & {d for _,d,_ in v})}")
pairs = [(n,b,c) for n,d,b in a for _,e,c in v if d == e]
print(f"  same-day cross-product pairs={len(pairs)} of which multi-click-train={sum(n>1 for n,_,_ in pairs)}")
print(f"  exact displayed minute pairs={sum(b==c for _,b,c in pairs)}; multi-click-train={sum(n>1 and b==c for n,b,c in pairs)}")
print(f"  within 60 displayed minutes pairs={sum(abs(b-c)<=60 for _,b,c in pairs)}; multi-click-train={sum(n>1 and abs(b-c)<=60 for n,b,c in pairs)}")
photo24 = between(pdf24, "Table 3. Location and dates of sperm whales", "Discussion")
print(f"  photo-ID table labels={len(re.findall(r'GP2024NorwSea\s*Pma\d+',photo24))}")
a26 = between(pdf26, "Table 2. Acoustic detections", "Table 3. Visual encounters")
ac = re.search(r"Sperm whale\s+Physeter macrocephalus\s+(\d+)", a26)
v26 = between(between(pdf26, "Table 3. Visual encounters", "4.3 Photo-identification"),
              "Sperm whale", "Northern bottlenose whale")
v = encounters(v26, "May", 2026)
assert ac and len(v) == 6
print("Witness 2026")
print(f"  acoustic aggregate={ac[1]}; timestamp list not supplied in this table")
print(f"  visual={len(v)} entries; printed size counts={dict(sorted(collections.Counter(n for n,_,_ in v).items()))}")
print(f"  visual table positive photo-ID statements={len(re.findall(r'was photo-',v26))}")
projection("Atlantic acoustic occurrence projection", ["atlantic1.json","atlantic2.json"],
           "24e553dc-33f9-419f-8f08-7230f696e3da",310)
projection("Indian Ocean acoustic occurrence projection", ["indian.json"],
           "e7264900-459c-4a27-bb5a-c0b5eb88ff71",277)
meta = json.loads((root / "datacite.json").read_text())["data"]["attributes"]
assert meta["doi"] == "10.5281/zenodo.8285619"
description = " ".join(d["description"] for d in meta["descriptions"])
print("Saya de Malha supplementary DOI",meta["doi"])
print("  description specifies visually verified dolphin media:",
      "visually verified dolphin encounters" in description)
print("  metadata sizes/formats:", len(meta["sizes"]),len(meta["formats"]))
print("  CC BY 4.0:", any(d.get("rightsIdentifier") == "cc-by-4.0" for d in meta["rightsList"]))
print("Eligibility: no verified caller-A/time-aligned independent recipient-B future movement in supplied fields/tables. No behavior score.")
