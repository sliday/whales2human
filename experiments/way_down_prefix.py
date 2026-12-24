"""Replay T-1947 centered labels and compare a strictly pre-call prefix."""
from __future__ import annotations

import csv
import hashlib
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.io import loadmat

S19A_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
S06_SHA = {
    "14_106a": "22565bea4ff573ea949fd30f37bd0ce32a242f5a995c503c2feaa39929d7460c",
    "14_106b": "88b6b45e4ea385677e16b4f85fd9c6f33e454b238437f91028de92d14ac9d8ae",
    "14_114b": "f0a42b091984a804904e307dec6a76041d9007ec9c511731f23d9bd554a1fee6",
    "14_119a": "1b7cfcc18195c63bcd6e800f76269859ed84606be88e7f3a7a2a66c3b5648f48",
    "14_119b": "782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e",
    "15_061b": "3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861",
    "15_078a": "d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c",
    "15_078b": "d72d1eebd2433a8ec2594ce3c06d864895f837611302fbe4b8da32d82c13d2ef",
    "15_078c": "88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704",
    "15_085a": "4eb203ba4c8e54d6a8531677f4bcaae9f7388c2899bfa65f1e012993b87491bc",
    "15_090a": "3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371",
    "15_090b": "277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8",
    "15_097a": "10bc24d323132cfc7db2fbde61b60b9dd98e6ec460ed84d7e96b86cac378aac5",
    "15_091a": "f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e",
    "15_091b": "b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853",
    "15_100a": "7e86b54c24c9d9d19a9d8ab12951967abaf66274f92c1cb2a211cdc46cc46792",
    "15_100b": "4d379bf111dc7341e2115b9fc4dc101b877f0358a546630e89f8c696a008467b",
    "16_103a": "5a6a8e10032a2e332dacbd10a29df5ffca0023308f6287500fb1381a1717171d",
    "16_115b": "e15234d27247d4f55229e7116210c88b654761db105df60cff16fb31ef0fe274",
    "16_133a": "06f68cfe256c7cb2e5f8cc4cab128b8bb4d399bf58aebb8ddd2094a639066261",
    "16_134a": "c325460e2ad22bbdc32c7c736cf769d5f2fdedbf7959d04efdc71ea652349ed6",
    "14_114a": "f01720a148eed19fbffafa9a29f5d683de84a584b377b4bb96771f73d7bb6d51",
}
DATE_MAP = {
    "מרץ": "03",
    "מאי": "05",
}
EXPECTED_DATES = {
    "2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02",
    "2015-03-19", "2015-03-26", "2015-03-31", "2015-04-01",
    "2015-04-07", "2015-04-10", "2016-05-13", "2016-04-12",
    "2016-04-24", "2016-05-12",
}


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def canonical_date(raw: str) -> str:
    day, month, year = raw.split("-")
    month = DATE_MAP.get(month, month)
    if not (day.isdigit() and month.isdigit() and year.isdigit()):
        raise ValueError(f"unparseable S19A date: {raw!r}")
    return f"{int(year):04d}-{int(month):02d}-{int(day):02d}"


def read_calls(path: Path):
    if digest(path) != S19A_SHA:
        raise ValueError(f"wrong S19A SHA-256: {path}")
    calls = defaultdict(list)
    dates = set()
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        required = {"Tag", "TsTo", "guy_coda_type", "Focal", "nClicks", "ICI1", "Date"}
        if not required.issubset(reader.fieldnames or ()):
            raise ValueError("missing S19A columns")
        for rownum, row in enumerate(reader, 2):
            dt = canonical_date(row["Date"])
            dates.add(dt)
            if row["Focal"] != "1.0":
                continue
            tag = row["Tag"][2:].lstrip("0")
            s = float(row["TsTo"])
            if tag == "106a" and s > 30625:
                continue
            gaps = np.array([float(row.get(f"ICI{i}") or 0) for i in range(1, 13)])
            calls[tag].append({"row": rownum, "tag": tag, "t": s, "t_raw": row["TsTo"],
                               "type": row["guy_coda_type"], "date": dt,
                               "n": int(float(row["nClicks"])), "gaps": gaps})
    if dates != EXPECTED_DATES:
        raise ValueError(f"canonical date set differs: {sorted(dates)}")
    return calls


def duplicate_keys(calls):
    double = set()
    pairs_kept = set()
    tags = sorted(calls)
    for a in tags:
        for b in tags:
            if not (a < b and a[:-1] == b[:-1]):
                continue
            matches = []
            for i, x in enumerate(calls[a]):
                for j, y in enumerate(calls[b]):
                    if x["n"] == y["n"] and np.abs(x["gaps"] - y["gaps"]).max() < .003:
                        matches.append((i, j, y["t"] - x["t"]))
            if not matches:
                continue
            offsets = np.array([m[2] for m in matches])
            best = max(offsets, key=lambda d: (np.abs(offsets - d) < 3).sum())
            if (np.abs(offsets - best) < 3).sum() >= 3:
                for i, j, offset in matches:
                    if abs(offset - best) < 3:
                        double.add((a, i))
                        double.add((b, j))
                        pairs_kept.add(((a, i), (b, j)))
    return double, sorted(pairs_kept)


def classify(pitch, p, j, w):
    def label(q, v):
        return "down" if q < -45 and v > .5 else "up" if q > 45 and v < -.5 else "other"
    centered_pitch = np.degrees(np.median(pitch[j - w:j + w]))
    centered_speed = (p[j + w] - p[j - w]) / 20
    prefix_pitch = np.degrees(np.median(pitch[j - w:j]))
    prefix_speed = (p[j] - p[j - w]) / 10
    if j >= 2 * w:
        old_pitch = np.degrees(np.median(pitch[j - 2*w:j - w]))
        old_speed = (p[j - w] - p[j - 2*w]) / 10
        old = label(old_pitch, old_speed)
    else:
        old = None
    return label(centered_pitch, centered_speed), label(prefix_pitch, prefix_speed), old


def main(retag: Path, s06: Path):
    calls = read_calls(retag)
    double, dup_pairs = duplicate_keys(calls)
    sensor_files = {}
    for f in s06.glob("sw*prh*.mat"):
        m = re.fullmatch(r"sw\d\d_(\d+[a-z])prh(10|13)\.mat", f.name)
        if m:
            key = m.group(1).lstrip("0")
            sensor_files[key] = f
    expected_tags = {key.split("_", 1)[1].lstrip("0") for key in S06_SHA}
    for key, expected in S06_SHA.items():
        tag = key.split("_", 1)[1].lstrip("0")
        if tag not in sensor_files or digest(sensor_files[tag]) != expected:
            raise ValueError(f"S06 pin absent or mismatched: {key}")
    if set(sensor_files) != expected_tags:
        raise ValueError("unexpected S06 sensor file set")

    eligible = []
    exclusions = Counter()
    for tag, group in calls.items():
        if tag not in sensor_files:
            exclusions["no_sensor"] += len(group)
            continue
        mat = loadmat(sensor_files[tag], variable_names=["pitch", "p", "fs"])
        fs = float(np.asarray(mat["fs"]).squeeze())
        pitch, p = (np.nan_to_num(np.asarray(mat[k]).ravel()) for k in ("pitch", "p"))
        for i, call in enumerate(group):
            j, w = int(call["t"] * fs), int(10 * fs)
            if j < w or j + w >= len(p):
                exclusions["centered_window_bounds"] += 1
                continue
            c, q, old = classify(pitch, p, j, w)
            eligible.append({**call, "key": (tag, i), "depth": float(p[j]),
                             "centered": c, "prefix": q, "nonoverlap": old})

    exclusions["duplicate_views"] = len(double)
    events = [r for r in eligible if r["key"] not in double]
    keep = {pair[0] for pair in dup_pairs}  # lexicographically earlier normalized tag
    one_view = [r for r in eligible if r["key"] not in double or r["key"] in keep]
    if len(dup_pairs) != 51 or len(double) != 102:
        raise ValueError(f"duplicate pair gate: {len(dup_pairs)} pairs / {len(double)} views")
    dup_by_date = Counter(calls[tag][i]["date"] for tag, i in double)
    print(f"duplicate views={len(double)} both views removed from {len(dup_pairs)} pairs; by date={dict(sorted(dup_by_date.items()))}")

    all_5r1 = [r for r in events if r["type"] == "5R1"]
    inband = [r for r in events if 60 < r["depth"] < 250]
    print(f"events={len(events)} 5R1={len(all_5r1)} tags={len({r['tag'] for r in events})}")
    print("exclusions=" + ",".join(f"{k}:{v}" for k, v in sorted(exclusions.items())))
    for label in ("centered", "prefix"):
        print(f"{label} all-5R1-by-direction")
        for direction in ("down", "up", "other"):
            rows = [r for r in events if r[label] == direction]
            n5 = sum(r["type"] == "5R1" for r in rows)
            print(f"  {direction}: {n5}/{len(rows)} ({100*n5/len(rows) if rows else float('nan'):.1f}%)")
    oneband = [r for r in one_view if 60 < r["depth"] < 250]
    print("one-view-per-call (keep lexicographically earlier tag) matched-depth")
    for label in ("centered", "prefix"):
        for direction in ("down", "up", "other"):
            rows = [r for r in oneband if r[label] == direction]
            n5 = sum(r["type"] == "5R1" for r in rows)
            print(f"  {label} {direction}: {n5}/{len(rows)} ({100*n5/len(rows) if rows else float('nan'):.1f}%)")
    print("one-view per date, centered 5R1 down/up")
    for date in sorted({r["date"] for r in oneband}):
        rows = [r for r in oneband if r["date"] == date]
        def cell(direction):
            v = [r for r in rows if r["centered"] == direction]
            return f"{sum(r['type']=='5R1' for r in v)}/{len(v)}"
        print(f"  {date}: down={cell('down')} up={cell('up')} total={len(rows)}")
    for label in ("centered", "prefix"):
        print(f"{label} matched-depth")
        for direction in ("down", "up", "other"):
            rows = [r for r in inband if r[label] == direction]
            n5 = sum(r["type"] == "5R1" for r in rows)
            print(f"  {direction}: {n5}/{len(rows)} ({100*n5/len(rows) if rows else float('nan'):.1f}%)")
    print("transition centered->prefix, all matched-depth events")
    for c in ("down", "up", "other"):
        for q in ("down", "up", "other"):
            n = sum(r["centered"] == c and r["prefix"] == q for r in inband)
            print(f"  {c}->{q}: {n}")
    oldband = [r for r in inband if r["nonoverlap"] is not None]
    print("non-overlap prior interval [t-20,t-10] matched-depth")
    for direction in ("down", "up", "other"):
        rows = [r for r in oldband if r["nonoverlap"] == direction]
        n5 = sum(r["type"] == "5R1" for r in rows)
        print(f"  {direction}: {n5}/{len(rows)} ({100*n5/len(rows) if rows else float('nan'):.1f}%)")
    both_dates = []
    for date in sorted({r["date"] for r in oldband}):
        rows = [r for r in oldband if r["date"] == date]
        down = [r for r in rows if r["nonoverlap"] == "down"]
        up = [r for r in rows if r["nonoverlap"] == "up"]
        if down and up:
            rd = sum(r["type"] == "5R1" for r in down) / len(down)
            ru = sum(r["type"] == "5R1" for r in up) / len(up)
            both_dates.append((date, len(down), len(up), rd, ru))
    print("non-overlap dates with both directions: " + "; ".join(
        f"{date} down={sum(r['type']=='5R1' for r in oldband if r['date']==date and r['nonoverlap']=='down')}/{nd} "
        f"up={sum(r['type']=='5R1' for r in oldband if r['date']==date and r['nonoverlap']=='up')}/{nu}"
        for date, nd, nu, rd, ru in both_dates))
    print(f"non-overlap dates: {len(both_dates)} with both directions, {sum(rd > ru for _, _, _, rd, ru in both_dates)} favour down, {sum(rd == ru for _, _, _, rd, ru in both_dates)} tied")
    print("matched-depth by tag: tag, date, calls, centered down/up 5R1, prefix down/up 5R1")
    for tag in sorted({r["tag"] for r in inband}):
        rows = [r for r in inband if r["tag"] == tag]
        date = rows[0]["date"]
        def cell(label, direction):
            v = [r for r in rows if r[label] == direction]
            return f"{sum(r['type']=='5R1' for r in v)}/{len(v)}"
        print(f"  {tag} {date} n={len(rows)} Cdown={cell('centered','down')} Cup={cell('centered','up')} Pdown={cell('prefix','down')} Pup={cell('prefix','up')}")
    print("matched-depth by date: date, calls, centered and prefix 5R1 down/up")
    for date in sorted({r["date"] for r in inband}):
        rows = [r for r in inband if r["date"] == date]
        def cell(label, direction):
            v = [r for r in rows if r[label] == direction]
            return f"{sum(r['type']=='5R1' for r in v)}/{len(v)}"
        print(f"  {date} n={len(rows)} Cdown={cell('centered','down')} Cup={cell('centered','up')} Pdown={cell('prefix','down')} Pup={cell('prefix','up')}")
    if len(all_5r1) != 196:
        raise ValueError(f"centered reproduction gate: 5R1 count {len(all_5r1)} != 196")
    cd = [r for r in inband if r["centered"] == "down"]
    cu = [r for r in inband if r["centered"] == "up"]
    if len(cd) != 333 or len(cu) != 91:
        raise ValueError(f"centered reproduction gate denominators down/up={len(cd)}/{len(cu)} != 333/91")
    nd, nu = sum(r["type"] == "5R1" for r in cd), sum(r["type"] == "5R1" for r in cu)
    if int(100 * nd / len(cd) + .5) != 55 or nu != 0:
        raise ValueError(f"centered reproduction gate numerators/rates differ: {nd}/{len(cd)}, {nu}/{len(cu)}")
    print(f"GATE PASS: centered 5R1 total 196; matched-depth centered {nd}/{len(cd)} ({100*nd/len(cd):.2f}%) down and {nu}/{len(cu)} up")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: way_down_prefix.py S19A.csv S06_DIR")
    main(Path(sys.argv[1]), Path(sys.argv[2]))
