"""Convert the public inputs of #876 into the holder input schema (README.md), for the self-test.

    python3 -I experiments/w02-steward/convert_public.py --dialogues S01.csv --retag S19A.csv \
        --tags S06_DIR --set dev|later|a1 --out OUT_DIR

S01 = Sharma et al. dialogue CSV, S19A = Assayag et al. retagged table, S06_DIR = folder with the
S06 v2 prh files (hashes in experiments/w02-later.sha256). OUT_DIR must be outside the checkout.

  dev    the twelve development tags, with W02's suspected release flags as release_s (dive.py)
  later  the nine later dialogue tags (step 1 of #876)
  a1     the nine later tags plus sw103a read from S19A (addendum A1 of #876)

Values are copied as strings from the sources (start times, gaps) or written with repr()
(pressure), so the runner reads exactly the numbers w02_later.py reads. The two functions
prh_to_depth() and table_to_codas() are also templates for a holder's own conversion.
"""
import argparse
import csv
import hashlib
from pathlib import Path

DIALOGUES_SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
RETAG_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DEV_FLAGS = {"sw061b": 26830, "sw078a": 35600, "sw085a": 34260, "sw090b": 32485,
             "sw106a": 30655, "sw106b": 32175, "sw114b": 23390,
             "sw119a": 33470, "sw119b": 31620}  # copied from dive.py / w02_later.py
DEV_TAGS = ["sw106a", "sw106b", "sw114b", "sw119a", "sw119b", "sw061b", "sw078a", "sw078b",
            "sw078c", "sw085a", "sw090a", "sw090b"]
LATER_TAGS = ["sw091a", "sw091b", "sw097a", "sw100a", "sw100b", "sw115b", "sw133a", "sw133b", "sw134a"]
YEAR = {"106": 14, "114": 14, "119": 14, "103": 16, "115": 16, "133": 16, "134": 16}
HEBREW_MONTH = {"מרץ": "03", "אפר": "04", "אפר׳": "04", "אפריל": "04", "מאי": "05"}
HERE = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def pinned():
    out = {}
    for ln in (HERE.parent / "w02-later.sha256").read_text().splitlines():
        h, name = ln.split()
        out[Path(name).name] = h
    return out


def tag_dates(retag):
    out = {}
    with open(retag, newline="", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            if r["Tag"] not in out and r["Date"]:
                d, m, y = r["Date"].split("-")
                m = HEBREW_MONTH.get(m, m)
                out[r["Tag"]] = f"{y}-{int(m):02d}-{int(d):02d}"
    return out


def prh_to_depth(mat_path, out_csv):
    """DTAG prh .mat (variables p in metres and fs in Hz) -> depth file. Returns fs."""
    import numpy as np
    from scipy.io import loadmat
    d = loadmat(mat_path, squeeze_me=True, variable_names=["p", "fs"])
    p = np.asarray(d["p"], float)
    with open(out_csv, "w", newline="") as fh:
        fh.write("depth_m\n")
        fh.writelines(repr(float(x)) + "\n" for x in p)
    return float(d["fs"])


def table_to_codas(rows, writer):
    """rows: dicts with tag, coda_id, wearer ('1'/'0'), start (string), n (int), gaps (list of strings)."""
    for r in rows:
        writer.writerow([r["tag"], r["coda_id"], r["wearer"], r["start"], " ".join(r["gaps"]), r["n"]])


def s01_rows(path, tags):
    if sha(path) != DIALOGUES_SHA:
        raise SystemExit("dialogue checksum mismatch")
    out = []
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for i, r in enumerate(csv.DictReader(fh), start=2):
            tag = r["REC"][:6]
            if tag not in tags:
                continue
            n = int(r["nClicks"])
            out.append({"tag": tag, "coda_id": f"d{i}", "wearer": "1" if r["Whale"] == "1" else "0",
                        "start": r["TsTo"], "n": n, "gaps": [r[f"ICI{k}"] for k in range(1, min(n, 29))]})
    return out


def s19a_rows(path, tag):
    if sha(path) != RETAG_SHA:
        raise SystemExit("retag checksum mismatch")
    out = []
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for i, r in enumerate(csv.DictReader(fh), start=2):
            if r["Tag"] != tag:
                continue
            n = int(float(r["nClicks"]))
            foc = r["Focal"]
            whale = "1" if foc not in ("", "NaN", "nan") and float(foc) == 1 else "0"
            out.append({"tag": tag, "coda_id": f"r{i}", "wearer": whale, "start": r["TsTo"], "n": n,
                        "gaps": [r[f"ICI{k}"] for k in range(1, min(n, 41))]})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dialogues", required=True)
    ap.add_argument("--retag", required=True)
    ap.add_argument("--tags", required=True)
    ap.add_argument("--set", required=True, choices=["dev", "later", "a1"])
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    if out.resolve().is_relative_to(HERE.parent.parent.resolve()):
        raise SystemExit("write OUT_DIR outside the repository checkout")
    out.mkdir(parents=True, exist_ok=True)
    (out / "depth").mkdir(exist_ok=True)
    if sha(a.retag) != RETAG_SHA:
        raise SystemExit("retag checksum mismatch")
    dates = tag_dates(a.retag)
    tags = DEV_TAGS if a.set == "dev" else list(LATER_TAGS)
    rows = s01_rows(a.dialogues, set(tags))
    if a.set == "a1":
        tags.append("sw103a")
        rows += s19a_rows(a.retag, "sw103a")
    pins = pinned()
    with open(out / "tags.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["tag", "date", "depth_file", "fs_hz", "t0_s", "release_s", "clock_offset_s"])
        for t in tags:
            cands = sorted(Path(a.tags).glob(f"sw{YEAR.get(t[2:5], 15)}_{t[2:]}prh*.mat"))
            if len(cands) != 1:
                raise SystemExit(f"{t}: expected one prh file, found {len(cands)}")
            if pins.get(cands[0].name) != sha(cands[0]):
                raise SystemExit(f"{cands[0].name}: checksum differs from experiments/w02-later.sha256")
            fs = prh_to_depth(cands[0], out / "depth" / f"{t}.csv")
            rel = str(DEV_FLAGS[t]) if a.set == "dev" and t in DEV_FLAGS else ""
            w.writerow([t, dates[t], f"depth/{t}.csv", repr(fs), "0", rel, ""])
    with open(out / "codas.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["tag", "coda_id", "wearer", "start_s", "ici_s", "n_clicks"])
        table_to_codas(rows, w)
    print(f"{a.set}: {len(tags)} tags, {len(rows)} coda rows -> {out}")


if __name__ == "__main__":
    main()
