"""Independent row selection and centered/prefix recount for T-1947 audit."""
import csv
import hashlib
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.io import loadmat

S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
S06 = {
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
HEBREW_MONTHS = {"מרץ": 3, "מאי": 5}
DATE_GROUPS = {
    "2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02",
    "2015-03-19", "2015-03-26", "2015-03-31", "2015-04-01",
    "2015-04-07", "2015-04-10", "2016-05-13", "2016-04-12",
    "2016-04-24", "2016-05-12",
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def date_key(text):
    d, m, y = text.split("-")
    m = HEBREW_MONTHS[m] if m in HEBREW_MONTHS else int(m)
    return f"{int(y):04}-{m:02}-{int(d):02}"


def read_csv(path):
    assert sha(path) == S19A
    kept = []
    all_dates = set()
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row_number, r in enumerate(csv.DictReader(f), 2):
            d = date_key(r["Date"])
            all_dates.add(d)
            if r["Focal"] == "1.0":
                tag = r["Tag"][2:].lstrip("0")
                if tag == "106a" and float(r["TsTo"]) > 30625:
                    continue
                gaps = tuple(float(r.get("ICI" + str(i)) or 0) for i in range(1, 13))
                kept.append((row_number, tag, r["TsTo"], float(r["TsTo"]), d,
                             r["guy_coda_type"], int(float(r["nClicks"])), gaps))
    assert all_dates == DATE_GROUPS, (all_dates, DATE_GROUPS)
    return kept


def get_sensor_files(path):
    result = {}
    for p in path.iterdir():
        match = re.fullmatch(r"sw\d\d_(\d+[a-z])prh(?:10|13)\.mat", p.name)
        if match:
            result[match.group(1).lstrip("0")] = p
    assert set(result) == {k.split("_", 1)[1].lstrip("0") for k in S06}
    for k, expected in S06.items():
        tag = k.split("_", 1)[1].lstrip("0")
        assert sha(result[tag]) == expected, tag
    return result


def classify(q, depth, j, width):
    # Deliberately coded separately from the primary scorer.
    def f(angle, speed):
        if angle < -45 and speed > .5:
            return "down"
        if angle > 45 and speed < -.5:
            return "up"
        return "other"
    c_pitch = float(np.degrees(np.median(q[j - width:j + width])))
    c_speed = float((depth[j + width] - depth[j - width]) / 20.0)
    p_pitch = float(np.degrees(np.median(q[j - width:j])))
    p_speed = float((depth[j] - depth[j - width]) / 10.0)
    if j >= 2 * width:
        x_pitch = float(np.degrees(np.median(q[j - 2*width:j - width])))
        x_speed = float((depth[j - width] - depth[j - 2*width]) / 10.0)
        old = f(x_pitch, x_speed)
    else:
        old = None
    return f(c_pitch, c_speed), f(p_pitch, p_speed), old


def main(retag, sensors):
    rows = read_csv(retag)
    files = get_sensor_files(sensors)
    # Independent all-pairs construction; record every near-identical pair,
    # then use each paired clock offset's 3-second neighborhood.
    pair_flags = set()
    pair_keep_left = set()
    pair_links = set()
    tags = sorted({r[1] for r in rows})
    for left_pos, a in enumerate(tags):
        for b in tags[left_pos + 1:]:
            if a[:-1] != b[:-1]:
                continue
            ai = [(i, x) for i, x in enumerate(rows) if x[1] == a]
            bi = [(i, x) for i, x in enumerate(rows) if x[1] == b]
            pairs = [(ia, ib, y[3] - x[3]) for ia, x in ai for ib, y in bi
                     if x[6] == y[6] and np.max(np.abs(np.asarray(x[7])-np.asarray(y[7]))) < .003]
            if len(pairs) < 3:
                continue
            offsets = sorted(p[2] for p in pairs)
            counts = [sum(abs(x - center) < 3 for x in offsets) for center in offsets]
            max_count = max(counts)
            modes = [offsets[i] for i, n in enumerate(counts) if n == max_count]
            # Match Python's first-maximum tie behavior in the PR implementation.
            center = modes[0]
            if max_count >= 3:
                for ia, ib, off in pairs:
                    if abs(off-center) < 3:
                        pair_flags.add(ia)
                        pair_flags.add(ib)
                        pair_keep_left.add(ia)
                        pair_links.add((ia, ib))

    all_rows = []
    excluded = Counter()
    for ri, row in enumerate(rows):
        _, tag, raw_t, t, date, form, _, _ = row
        if tag not in files:
            excluded["no_sensor"] += 1
            continue
        m = loadmat(files[tag], variable_names=["pitch", "p", "fs"])
        fs = float(np.asarray(m["fs"]).squeeze())
        q = np.nan_to_num(np.asarray(m["pitch"]).ravel())
        z = np.nan_to_num(np.asarray(m["p"]).ravel())
        j, width = int(t * fs), int(10 * fs)
        if j < width or j + width >= len(z):
            excluded["bounds"] += 1
            continue
        centered, prefix, nonoverlap = classify(q, z, j, width)
        all_rows.append((ri, tag, date, form, float(z[j]), centered, prefix, raw_t, nonoverlap))

    if len(pair_links) != 51 or len(pair_flags) != 102:
        raise AssertionError(f"duplicate pair inventory differs: {len(pair_links)} pairs / {len(pair_flags)} views")
    out = [x for x in all_rows if x[0] not in pair_flags]
    one_view = [x for x in all_rows if x[0] not in pair_flags or x[0] in pair_keep_left]
    excluded["duplicate_views"] = len(pair_flags)
    dupdates = Counter(rows[i][4] for i in pair_flags)
    print(f"duplicate views={len(pair_flags)} both views removed from {len(pair_links)} pairs; by date={dict(sorted(dupdates.items()))}")

    center_d = [x for x in out if 60 < x[4] < 250 and x[5] == "down"]
    center_u = [x for x in out if 60 < x[4] < 250 and x[5] == "up"]
    prefix_d = [x for x in out if 60 < x[4] < 250 and x[6] == "down"]
    prefix_u = [x for x in out if 60 < x[4] < 250 and x[6] == "up"]
    assert sum(x[3] == "5R1" for x in out) == 196
    assert (len(center_d), len(center_u)) == (333, 91)
    assert round(100 * sum(x[3] == "5R1" for x in center_d) / len(center_d)) == 55
    assert sum(x[3] == "5R1" for x in center_u) == 0
    print(f"independent gate PASS; rows={len(out)} exclusions={dict(excluded)}")
    for name, group in (("center-down", center_d), ("center-up", center_u),
                        ("prefix-down", prefix_d), ("prefix-up", prefix_u)):
        n = sum(x[3] == "5R1" for x in group)
        print(f"{name} {n}/{len(group)} {100*n/len(group):.3f}%")
    oneband = [x for x in one_view if 60 < x[4] < 250]
    for name, idx in (("centered", 5), ("prefix", 6)):
        for direction in ("down", "up", "other"):
            g = [x for x in oneband if x[idx] == direction]
            print(f"oneview {name} {direction}: {sum(x[3]=='5R1' for x in g)}/{len(g)}")
    print("oneview per date, centered 5R1 down/up")
    for date in sorted({x[2] for x in oneband}):
        g = [x for x in oneband if x[2] == date]
        cells = []
        for direction in ("down", "up"):
            v = [x for x in g if x[5] == direction]
            cells.append(f"{direction}={sum(x[3]=='5R1' for x in v)}/{len(v)}")
        print(f"  {date}: {' '.join(cells)} total={len(g)}")
    oldband = [x for x in out if 60 < x[4] < 250 and x[8] is not None]
    for direction in ("down", "up", "other"):
        g = [x for x in oldband if x[8] == direction]
        print(f"nonoverlap {direction}: {sum(x[3]=='5R1' for x in g)}/{len(g)}")
    both = []
    for date in sorted({x[2] for x in oldband}):
        down = [x for x in oldband if x[2] == date and x[8] == "down"]
        up = [x for x in oldband if x[2] == date and x[8] == "up"]
        if down and up:
            rd = sum(x[3] == "5R1" for x in down)/len(down)
            ru = sum(x[3] == "5R1" for x in up)/len(up)
            both.append((date, down, up, rd, ru))
    print(f"nonoverlap dates both directions: {len(both)}; favour down={sum(x[3]>x[4] for x in both)}; tie={sum(x[3]==x[4] for x in both)}")
    for date, down, up, _, _ in both:
        print(f"  {date} down={sum(x[3]=='5R1' for x in down)}/{len(down)} up={sum(x[3]=='5R1' for x in up)}/{len(up)}")
    table = Counter((x[5], x[6]) for x in out if 60 < x[4] < 250)
    for a in ("down", "up", "other"):
        print(" ".join(f"{a}->{b}:{table[a,b]}" for b in ("down", "up", "other")))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: way_down_prefix_check.py S19A.csv S06_DIR")
    main(Path(sys.argv[1]), Path(sys.argv[2]))
