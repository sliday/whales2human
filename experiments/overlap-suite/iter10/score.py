"""Iteration 10 (matched-overlap): causal rhythm-matched overlapping entry vs 5 s body turn.

Implements the frozen plan in plan.md using only the Python 3.12 standard library.
Reads S19A and S06 v2 from an external input directory ($D) after verifying pinned SHA-256 digests.
"""
from __future__ import annotations

import argparse
from array import array
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
import math
from pathlib import Path
import random
import statistics
import struct
import sys
import zlib

# Pinned SHA-256 digests (files kept external to checkout in $D).
SHA_S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"

TAG_INFO = {
    # tag: (date, mat_filename, sha256)
    "sw106a": ("2014-04-16", "sw14_106aprh10.mat", "22565bea4ff573ea949fd30f37bd0ce32a242f5a995c503c2feaa39929d7460c"),
    "sw106b": ("2014-04-16", "sw14_106bprh10.mat", "88b6b45e4ea385677e16b4f85fd9c6f33e454b238437f91028de92d14ac9d8ae"),
    "sw114b": ("2014-04-24", "sw14_114bprh10.mat", "f0a42b091984a804904e307dec6a76041d9007ec9c511731f23d9bd554a1fee6"),
    "sw119a": ("2014-04-29", "sw14_119aprh10.mat", "1b7cfcc18195c63bcd6e800f76269859ed84606be88e7f3a7a2a66c3b5648f48"),
    "sw119b": ("2014-04-29", "sw14_119bprh10.mat", "782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e"),
    "sw061b": ("2015-03-02", "sw15_061bprh10.mat", "3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861"),
    "sw078a": ("2015-03-19", "sw15_078aprh10.mat", "d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c"),
    "sw078c": ("2015-03-19", "sw15_078cprh10.mat", "88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704"),
    "sw085a": ("2015-03-26", "sw15_085aprh10.mat", "4eb203ba4c8e54d6a8531677f4bcaae9f7388c2899bfa65f1e012993b87491bc"),
    "sw090a": ("2015-03-31", "sw15_090aprh10.mat", "3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371"),
    "sw090b": ("2015-03-31", "sw15_090bprh10.mat", "277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8"),
    "sw091a": ("2015-04-01", "sw15_091aprh10.mat", "f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e"),
    "sw091b": ("2015-04-01", "sw15_091bprh10.mat", "b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853"),
    "sw097a": ("2015-04-07", "sw15_097aprh10.mat", "10bc24d323132cfc7db2fbde61b60b9dd98e6ec460ed84d7e96b86cac378aac5"),
    "sw100a": ("2015-04-10", "sw15_100aprh10.mat", "7e86b54c24c9d9d19a9d8ab12951967abaf66274f92c1cb2a211cdc46cc46792"),
    "sw100b": ("2015-04-10", "sw15_100bprh10.mat", "4d379bf111dc7341e2115b9fc4dc101b877f0358a546630e89f8c696a008467b"),
    "sw103a": ("2016-04-12", "sw16_103aprh10.mat", "5a6a8e10032a2e332dacbd10a29df5ffca0023308f6287500fb1381a1717171d"),
    "sw115b": ("2016-04-24", "sw16_115bprh10.mat", "e15234d27247d4f55229e7116210c88b654761db105df60cff16fb31ef0fe274"),
    "sw133a": ("2016-05-12", "sw16_133aprh10.mat", "06f68cfe256c7cb2e5f8cc4cab128b8bb4d399bf58aebb8ddd2094a639066261"),
    "sw133b": ("2016-05-12", "sw16_133bprh13.mat", "83efd20d38baf9c3dd0131ffb616bd80c40177200eba8d43f29887a542768cd3"),
    "sw134a": ("2016-05-13", "sw16_134aprh13.mat", "c325460e2ad22bbdc32c7c736cf769d5f2fdedbf7959d04efdc71ea652349ed6"),
}

DATE_BY_PREFIX = {
    "106": "2014-04-16", "114": "2014-04-24", "119": "2014-04-29",
    "061": "2015-03-02", "078": "2015-03-19", "085": "2015-03-26",
    "090": "2015-03-31", "091": "2015-04-01", "097": "2015-04-07",
    "100": "2015-04-10", "103": "2016-04-12", "115": "2016-04-24",
    "133": "2016-05-12", "134": "2016-05-13",
}

DEV_PRIMARY = ["sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a"]
DEV_ALT = ["sw106b", "sw114b", "sw119b", "sw061b", "sw078c", "sw085a", "sw090b"]
LATER_PRIMARY = ["sw091b", "sw097a", "sw100b", "sw103a", "sw115b", "sw133b", "sw134a"]
LATER_ALT = ["sw091a", "sw097a", "sw100a", "sw103a", "sw115b", "sw133a", "sw134a"]

# W02 release times (seconds); 30 s safety margin applied on read.
W02_RELEASE = {
    "sw061b": 26830, "sw078a": 35600, "sw085a": 34260, "sw090b": 32485,
    "sw106a": 30655, "sw106b": 32175, "sw114b": 23390, "sw119a": 33470, "sw119b": 31620,
}

FEAT_NAMES = [
    "prior_turn_5s", "prior_path_5s", "during_turn_1s",
    "depth", "vspeed_5s", "abs_pitch",
    "b_clicks_1s", "other_calls_15s", "wearer_calls_15s", "prior_a_clicking",
    "overlap_entry",
]
IDX_BASE10 = list(range(10))
IDX_BASE10_OV = list(range(11))
IDX_PLACEBO_OV = [3, 4, 5, 6, 7, 8, 9, 10]
IDX_PLACEBO_BASE10 = [3, 4, 5, 6, 7, 8, 9]

L1_PRIMARY = Decimal("0.15")
L1_LOOSE = Decimal("0.25")
TEMPO_THRESH = Decimal("0.25")


@dataclass(frozen=True)
class CodaRow:
    row_id: int
    tag: str
    date: str
    rec: str
    focal: int | None
    whale: int | None
    tsto: Decimal
    nclicks: int
    icis: tuple[Decimal, ...]
    clicks: tuple[Decimal, ...]
    guy_coda_type: str
    valid: bool


@dataclass(frozen=True)
class TagSensor:
    tag: str
    fs: Decimal
    n1: int
    end_idx: int
    p: array
    pitch: array
    head: array


@dataclass(frozen=True)
class AnchorCase:
    tag: str
    date: str
    rec: str
    row_id: int
    t_b1: float
    t_pred: float
    overlap_entry: int
    matched_overlap: int
    matched_overlap_l1_25: int
    retro_guy_match: int
    ov_has_ge2: int
    ov_lt2_reason: str  # "", "b_lt2", "a_lt2", "both_lt2"
    rep_entry_row_id: int | None
    rep_m: int | None
    rep_l1: float | None
    rep_tempo: float | None
    y_post: float
    theta_post: float
    y_pre: float
    theta_pre: float
    theta_during: float
    features: tuple[float, ...]  # 11 values: Base10 + overlap_entry


def verify_sha256(path: Path, expected: str) -> bytes:
    raw = path.read_bytes()
    got = sha256(raw).hexdigest()
    if got != expected:
        raise ValueError(f"SHA-256 mismatch for {path.name}: got {got}, expected {expected}")
    return raw


def _parse_mat_v5_numeric(record: bytes):
    if len(record) < 56 or struct.unpack_from("<I", record)[0] != 14:
        return None
    rows, cols = struct.unpack_from("<II", record, 32)
    short = struct.unpack_from("<H", record, 42)[0]
    if short:
        name = record[44:44 + short]
        pos = 48
    else:
        size = struct.unpack_from("<I", record, 44)[0]
        name = record[48:48 + size]
        pos = 48 + 8 * ((size + 7) // 8)
    if name not in (b"fs", b"p", b"pitch", b"roll", b"head", b"A"):
        return None
    kind, length = struct.unpack_from("<HH", record, pos)
    if length:
        raw = record[pos + 4:pos + 4 + length]
    else:
        length = struct.unpack_from("<I", record, pos + 4)[0]
        raw = record[pos + 8:pos + 8 + length]
    dtype_map = {1: "b", 2: "B", 3: "h", 4: "H", 5: "i", 6: "I", 7: "f", 9: "d"}
    dtype = dtype_map[kind]
    if length != rows * cols * struct.calcsize("<" + dtype):
        raise ValueError(f"Byte length mismatch for {name!r}: {rows}x{cols}, len={length}")
    vals = array(dtype)
    vals.frombytes(raw)
    if sys.byteorder != "little":
        vals.byteswap()
    return name.decode("ascii"), rows, cols, vals


def load_sensor(root: Path, tag: str) -> TagSensor:
    _, mat_name, expected_sha = TAG_INFO[tag]
    raw = verify_sha256(root / "S06" / mat_name, expected_sha)
    if raw[126:128] != b"IM":
        raise ValueError(f"{mat_name}: expected little-endian MATLAB v5 (IM)")
    cursor = 128
    found: dict[str, tuple[int, int, array]] = {}
    while cursor < len(raw):
        kind, count = struct.unpack_from("<II", raw, cursor)
        rec = raw[cursor:cursor + 8 + count]
        if len(rec) != count + 8:
            raise ValueError(f"{mat_name}: truncated MAT v5 element")
        if kind == 15:
            z = zlib.decompressobj()
            rec = z.decompress(rec[8:], 128_000_000)
            if not z.eof:
                raise ValueError(f"{mat_name}: compressed element exceeded buffer")
        parsed = _parse_mat_v5_numeric(rec)
        if parsed is not None:
            name, rows, cols, vals = parsed
            found[name] = (rows, cols, vals)
        cursor += 8 + count

    fs_rows, fs_cols, fs_arr = found["fs"]
    if fs_rows * fs_cols != 1 or fs_arr[0] not in (10.0, 12.5):
        raise ValueError(f"{mat_name}: unexpected fs={list(fs_arr)}")
    fs = Decimal("10") if fs_arr[0] == 10.0 else Decimal("12.5")
    n1 = int(fs)

    p = array("d", found["p"][2])
    pitch = array("d", found["pitch"][2])
    roll = array("d", found["roll"][2])
    head = array("d", found["head"][2])
    n = len(p)
    if not (n == len(pitch) == len(roll) == len(head) and n > 200):
        raise ValueError(f"{mat_name}: mismatched vector lengths")

    # Verify accelerometer matrix A (N x 3, MATLAB column-major) norm ~ 1g.
    a_rows, a_cols, a_vals = found["A"]
    if a_rows != n or a_cols != 3 or len(a_vals) != 3 * n:
        raise ValueError(f"{mat_name}: unexpected A shape {a_rows}x{a_cols}")
    step = max(1, n // 5000)
    a_norms = []
    for k in range(0, n, step):
        ax, ay, az = a_vals[k], a_vals[n + k], a_vals[2 * n + k]
        if math.isfinite(ax) and math.isfinite(ay) and math.isfinite(az):
            a_norms.append(math.sqrt(ax * ax + ay * ay + az * az))
    med_a = statistics.median(a_norms)
    if not (0.85 <= med_a <= 1.15):
        raise ValueError(f"{mat_name}: median(||A||)={med_a:.4f} outside [0.85, 1.15]")

    # Verify pitch/roll/head in radians.
    max_p = max(abs(pitch[i]) for i in range(0, n, step) if math.isfinite(pitch[i]))
    max_r = max(abs(roll[i]) for i in range(0, n, step) if math.isfinite(roll[i]))
    max_h = max(abs(head[i]) for i in range(0, n, step) if math.isfinite(head[i]))
    if max_p > math.pi / 2 + 0.15 or max_r > math.pi + 0.15 or max_h > math.pi + 0.15:
        raise ValueError(f"{mat_name}: angles not in radians ({max_p}, {max_r}, {max_h})")

    p[0] = p[1]
    if tag in W02_RELEASE:
        end_idx = min(n, int(math.floor(fs * (Decimal(W02_RELEASE[tag]) - Decimal("30")))))
    else:
        end_idx = max(0, n - int(math.ceil(float(fs) * 30.0)))
    return TagSensor(tag=tag, fs=fs, n1=n1, end_idx=end_idx, p=p, pitch=pitch, head=head)


def load_s19a(root: Path) -> list[CodaRow]:
    candidates = [
        root / "retagged" / "dswp-2014-2016-retagged-maor-2025.csv",
        root / "S14" / "dswp-2014-2016-retagged-maor-2025.csv",
        root / "retag.csv",
    ]
    path = next((p for p in candidates if p.exists()), None)
    if path is None:
        raise FileNotFoundError("S19A CSV not found under input_dir")
    raw = verify_sha256(path, SHA_S19A)
    rows: list[CodaRow] = []
    reader = csv.DictReader(raw.decode("utf-8-sig").splitlines())
    for idx, row in enumerate(reader, start=2):
        tag = row["Tag"].strip()
        rec = row["REC"].strip()
        date = DATE_BY_PREFIX[tag[2:5]]
        f_raw = row["Focal"].strip()
        if f_raw in ("1", "1.0"):
            focal = 1
        elif f_raw in ("0", "0.0"):
            focal = 0
        else:
            focal = None
        w_raw = row["Whale"].strip()
        whale = int(float(w_raw)) if w_raw else None
        gtype = row.get("guy_coda_type", "").strip()
        if gtype.lower() in ("", "na", "nan", "none"):
            gtype = ""
        try:
            tsto = Decimal(row["TsTo"].strip())
            nclicks = int(Decimal(row["nClicks"].strip()))
            valid = tsto.is_finite() and nclicks >= 3
        except Exception:
            tsto, nclicks, valid = Decimal("0"), 0, False
        icis_list: list[Decimal] = []
        if valid:
            n_gaps = min(nclicks - 1, 40)
            for k in range(1, n_gaps + 1):
                s = row[f"ICI{k}"].strip()
                try:
                    g = Decimal(s)
                except Exception:
                    valid = False
                    break
                if not g.is_finite() or g <= 0:
                    valid = False
                    break
                icis_list.append(g)
            if len(icis_list) < 2:
                valid = False
        clicks_list: list[Decimal] = []
        if valid:
            cur = tsto
            clicks_list.append(cur)
            for g in icis_list:
                cur += g
                clicks_list.append(cur)
        rows.append(CodaRow(
            row_id=idx, tag=tag, date=date, rec=rec, focal=focal, whale=whale,
            tsto=tsto, nclicks=nclicks, icis=tuple(icis_list),
            clicks=tuple(clicks_list), guy_coda_type=gtype, valid=valid,
        ))
    return rows


def find_disputed_wearer_rows(rows: list[CodaRow]) -> tuple[set[int], dict[str, int]]:
    by_date_tag: dict[str, dict[str, list[CodaRow]]] = defaultdict(lambda: defaultdict(list))
    for r in rows:
        if r.valid:
            by_date_tag[r.date][r.tag].append(r)
    disputed: set[int] = set()
    pair_counts: dict[str, int] = {}
    d002 = Decimal("0.002")
    d15 = Decimal("1.5")
    for date, tag_map in sorted(by_date_tag.items()):
        tags = sorted(tag_map.keys())
        for a_i in range(len(tags)):
            for b_i in range(a_i + 1, len(tags)):
                t1, t2 = tags[a_i], tags[b_i]
                l1, l2 = tag_map[t1], tag_map[t2]
                by_n2: dict[int, list[CodaRow]] = defaultdict(list)
                for r2 in l2:
                    by_n2[len(r2.icis)].append(r2)
                cands: list[tuple[CodaRow, CodaRow, Decimal]] = []
                for r1 in l1:
                    m = len(r1.icis)
                    for r2 in by_n2.get(m, ()):
                        if r1.nclicks != r2.nclicks:
                            continue
                        if all(abs(g1 - g2) <= d002 for g1, g2 in zip(r1.icis, r2.icis)):
                            cands.append((r1, r2, r2.tsto - r1.tsto))
                if not cands:
                    continue
                bin_counts = Counter(round(float(d)) for _, _, d in cands)
                modal_bin, modal_n = bin_counts.most_common(1)[0]
                if modal_n >= 5:
                    kept = [(r1, r2) for r1, r2, d in cands if abs(d - Decimal(modal_bin)) <= d15]
                else:
                    kept = [(r1, r2) for r1, r2, _ in cands]
                both_f1 = 0
                for r1, r2 in kept:
                    if r1.focal == 1 and r2.focal == 1:
                        disputed.add(r1.row_id)
                        disputed.add(r2.row_id)
                        both_f1 += 1
                pair_counts[f"{date}:{t1}-{t2}"] = both_f1
    return disputed, pair_counts


def trailing_axis(sensor: TagSensor, t: Decimal) -> tuple[float, float, float] | None:
    i = int(math.floor(sensor.fs * t))
    start = i - sensor.n1 + 1
    if start < 0 or i >= sensor.end_idx:
        return None
    sx = sy = sz = 0.0
    pitch = sensor.pitch
    head = sensor.head
    for k in range(start, i + 1):
        pk = pitch[k]
        hk = head[k]
        if not (math.isfinite(pk) and math.isfinite(hk)):
            return None
        cp = math.cos(pk)
        sx += cp * math.cos(hk)
        sy += cp * math.sin(hk)
        sz -= math.sin(pk)
    norm = math.sqrt(sx * sx + sy * sy + sz * sz)
    if norm < 1e-6:
        return None
    return (sx / norm, sy / norm, sz / norm)


def trailing_depth_pitch(sensor: TagSensor, t: Decimal) -> tuple[float, float] | None:
    i = int(math.floor(sensor.fs * t))
    start = i - sensor.n1 + 1
    if start < 0 or i >= sensor.end_idx:
        return None
    ps = []
    pitch_sum = 0.0
    for k in range(start, i + 1):
        pk = sensor.p[k]
        pt = sensor.pitch[k]
        if not (math.isfinite(pk) and math.isfinite(pt)):
            return None
        ps.append(pk)
        pitch_sum += pt
    return statistics.median(ps), abs(pitch_sum / sensor.n1)


def axis_angle_deg(u1: tuple[float, float, float], u2: tuple[float, float, float]) -> float:
    dot = u1[0] * u2[0] + u1[1] * u2[1] + u1[2] * u2[2]
    if dot > 1.0:
        dot = 1.0
    elif dot < -1.0:
        dot = -1.0
    return math.degrees(math.acos(dot))


def eval_rhythm_match(
    b_gaps: list[Decimal],
    a_gaps: list[Decimal],
    l1_thresh: Decimal,
    tempo_thresh: Decimal,
) -> tuple[bool, int, float | None, float | None]:
    """Exact Decimal causal opening rhythm & tempo match over m = min(|b|, |a|, 3) >= 2 gaps."""
    m = min(len(b_gaps), len(a_gaps), 3)
    if m < 2:
        return False, m, None, None
    sum_b = Decimal("0")
    sum_a = Decimal("0")
    for k in range(m):
        sum_b += b_gaps[k]
        sum_a += a_gaps[k]
    l1_num = Decimal("0")
    for k in range(m):
        l1_num += abs(b_gaps[k] * sum_a - a_gaps[k] * sum_b)
    denom = sum_b * sum_a
    l1_ok = (l1_num <= l1_thresh * denom)
    tempo_diff = abs(sum_b - sum_a)
    tempo_ok = (tempo_diff <= tempo_thresh * sum_b)
    return (l1_ok and tempo_ok), m, float(l1_num) / float(denom), float(tempo_diff) / float(sum_b)


def extract_tag_cases(
    tag: str,
    rows: list[CodaRow],
    sensor: TagSensor,
    disputed: set[int],
    apply_spacing: bool = True,
) -> tuple[list[AnchorCase], Counter]:
    tag_rows = [r for r in rows if r.tag == tag]
    by_rec: dict[str, list[CodaRow]] = defaultdict(list)
    for r in tag_rows:
        by_rec[r.rec].append(r)
    for rec_rows in by_rec.values():
        rec_rows.sort(key=lambda r: (r.tsto, r.row_id))

    d002 = Decimal("0.002")
    d010 = Decimal("0.010")
    d05 = Decimal("0.5")
    d1 = Decimal("1")
    d5 = Decimal("5")
    d6 = Decimal("6")
    d15 = Decimal("15")

    counts = Counter()
    counts["all_rows"] = len(tag_rows)
    counts["blank_focal_rows"] = sum(1 for r in tag_rows if r.focal is None)

    eligible: list[tuple[Decimal, AnchorCase]] = []
    for rec, rec_rows in sorted(by_rec.items()):
        for r in rec_rows:
            if r.focal != 1:
                continue
            counts["wearer_rows"] += 1
            if not r.valid:
                counts["excl_short_or_invalid"] += 1
                continue
            if r.row_id in disputed:
                counts["excl_disputed_credit"] += 1
                continue
            t_b1 = r.tsto
            t_pred = t_b1 + d1
            if t_b1 - d6 < 0:
                counts["excl_coverage"] += 1
                continue
            u_pre5 = trailing_axis(sensor, t_b1 - d5)
            u_b1 = trailing_axis(sensor, t_b1)
            u_pred = trailing_axis(sensor, t_pred)
            u_post5 = trailing_axis(sensor, t_pred + d5)
            dp_pred = trailing_depth_pitch(sensor, t_pred)
            dp_pred5 = trailing_depth_pitch(sensor, t_pred - d5)
            if None in (u_pre5, u_b1, u_pred, u_post5, dp_pred, dp_pred5):
                counts["excl_coverage"] += 1
                continue
            path_max_deg = 0.0
            path_ok = True
            for step_m in range(1, 11):
                um = trailing_axis(sensor, t_b1 - d05 * Decimal(step_m))
                if um is None:
                    path_ok = False
                    break
                ang = axis_angle_deg(um, u_b1)
                if ang > path_max_deg:
                    path_max_deg = ang
            if not path_ok:
                counts["excl_coverage"] += 1
                continue

            other_15s = 0
            wearer_15s = 0
            prior_a_clicking = 0.0
            ambiguous = False
            clean_entries: list[tuple[CodaRow, list[Decimal]]] = []
            flagged_echo = False
            b_clicks_obs = [c for c in r.clicks if c <= t_pred]
            b_gaps_obs = [b_clicks_obs[i + 1] - b_clicks_obs[i] for i in range(len(b_clicks_obs) - 1)]

            for o in rec_rows:
                if o.row_id == r.row_id or not o.valid:
                    continue
                dt = o.tsto - t_b1
                if dt < -d15:
                    if o.focal == 0 and o.clicks and o.clicks[-1] >= t_b1:
                        if any(t_b1 <= c <= t_pred for c in o.clicks):
                            prior_a_clicking = 1.0
                    continue
                if dt > d1:
                    break
                if -d15 <= dt <= -d010:
                    if o.focal == 0:
                        other_15s += 1
                        if any(t_b1 <= c <= t_pred for c in o.clicks):
                            prior_a_clicking = 1.0
                    elif o.focal == 1:
                        wearer_15s += 1
                elif -d010 < dt < d010:
                    if o.focal == 0 or o.focal is None:
                        ambiguous = True
                elif d010 <= dt <= d1:
                    if o.focal is None:
                        ambiguous = True
                    elif o.focal == 0:
                        a_clicks_obs = [c for c in o.clicks if c <= t_pred]
                        shared = sum(
                            1 for ca in a_clicks_obs
                            if any(abs(ca - cb) <= d002 for cb in b_clicks_obs)
                        )
                        same_gaps = False
                        if len(a_clicks_obs) >= 3 and len(a_clicks_obs) == len(b_clicks_obs):
                            ag = [a_clicks_obs[i + 1] - a_clicks_obs[i] for i in range(len(a_clicks_obs) - 1)]
                            same_gaps = all(abs(x - y) <= d002 for x, y in zip(ag, b_gaps_obs))
                        if shared >= 2 or same_gaps:
                            flagged_echo = True
                        else:
                            a_gaps_obs = [a_clicks_obs[i + 1] - a_clicks_obs[i] for i in range(len(a_clicks_obs) - 1)]
                            clean_entries.append((o, a_gaps_obs))

            if other_15s == 0:
                counts["excl_no_active_exchange"] += 1
                continue
            if ambiguous or (not clean_entries and flagged_echo):
                counts["excl_ambiguous_entry"] += 1
                continue

            overlap_entry = 1 if clean_entries else 0
            matched_overlap = 0
            matched_l1_25 = 0
            retro_guy_match = 0
            ov_has_ge2 = 0
            ov_lt2_reason = ""
            rep_entry_row_id: int | None = None
            rep_m: int | None = None
            rep_l1: float | None = None
            rep_tempo: float | None = None

            if clean_entries:
                first_matched = None
                first_ge2 = None
                any_a_ge2 = False
                for o, a_gaps in clean_entries:
                    if len(a_gaps) >= 2:
                        any_a_ge2 = True
                    ok15, m_val, l1_val, tempo_val = eval_rhythm_match(b_gaps_obs, a_gaps, L1_PRIMARY, TEMPO_THRESH)
                    ok25, _, _, _ = eval_rhythm_match(b_gaps_obs, a_gaps, L1_LOOSE, TEMPO_THRESH)
                    if m_val >= 2:
                        ov_has_ge2 = 1
                        if first_ge2 is None:
                            first_ge2 = (o.row_id, m_val, l1_val, tempo_val)
                    if ok15:
                        matched_overlap = 1
                        if first_matched is None:
                            first_matched = (o.row_id, m_val, l1_val, tempo_val)
                    if ok25:
                        matched_l1_25 = 1
                    if r.guy_coda_type and o.guy_coda_type and r.guy_coda_type == o.guy_coda_type:
                        retro_guy_match = 1

                if first_matched is not None:
                    rep_entry_row_id, rep_m, rep_l1, rep_tempo = first_matched
                elif first_ge2 is not None:
                    rep_entry_row_id, rep_m, rep_l1, rep_tempo = first_ge2
                else:
                    o0, ag0 = clean_entries[0]
                    rep_entry_row_id = o0.row_id
                    rep_m = min(len(b_gaps_obs), len(ag0), 3)
                    b_lt2 = len(b_gaps_obs) < 2
                    a_lt2 = not any_a_ge2
                    if b_lt2 and a_lt2:
                        ov_lt2_reason = "both_lt2"
                    elif b_lt2:
                        ov_lt2_reason = "b_lt2"
                    else:
                        ov_lt2_reason = "a_lt2"

            theta_pre = axis_angle_deg(u_pre5, u_b1)
            theta_during = axis_angle_deg(u_b1, u_pred)
            theta_post = axis_angle_deg(u_pred, u_post5)
            depth_pred, abs_pitch_pred = dp_pred
            depth_pred5, _ = dp_pred5
            vspeed_5s = (depth_pred - depth_pred5) / 5.0

            feats = (
                math.log1p(theta_pre),
                math.log1p(path_max_deg),
                math.log1p(theta_during),
                depth_pred,
                vspeed_5s,
                abs_pitch_pred,
                float(len(b_clicks_obs)),
                float(other_15s),
                float(wearer_15s),
                prior_a_clicking,
                float(overlap_entry),
            )
            eligible.append((t_b1, AnchorCase(
                tag=tag, date=r.date, rec=rec, row_id=r.row_id,
                t_b1=float(t_b1), t_pred=float(t_pred),
                overlap_entry=overlap_entry,
                matched_overlap=matched_overlap,
                matched_overlap_l1_25=matched_l1_25,
                retro_guy_match=retro_guy_match,
                ov_has_ge2=ov_has_ge2,
                ov_lt2_reason=ov_lt2_reason,
                rep_entry_row_id=rep_entry_row_id,
                rep_m=rep_m, rep_l1=rep_l1, rep_tempo=rep_tempo,
                y_post=math.log1p(theta_post), theta_post=theta_post,
                y_pre=math.log1p(theta_pre), theta_pre=theta_pre,
                theta_during=theta_during, features=feats,
            )))

    eligible.sort(key=lambda item: (item[0], item[1].row_id))
    if not apply_spacing:
        counts["kept"] = len(eligible)
        return [c for _, c in eligible], counts

    spaced: list[AnchorCase] = []
    last_t: Decimal | None = None
    for t_b1_dec, c in eligible:
        if last_t is None or t_b1_dec >= last_t + d5:
            spaced.append(c)
            last_t = t_b1_dec
        else:
            counts["excl_spacing_5s"] += 1
    counts["kept"] = len(spaced)
    return spaced, counts


def solve_linear(a: list[list[float]], b: list[float]) -> list[float]:
    """Gaussian elimination with partial pivoting."""
    n = len(b)
    m = [row[:] + [b[i]] for i, row in enumerate(a)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(m[r][col]))
        if abs(m[piv][col]) < 1e-15:
            raise ValueError("Singular matrix in ridge solver")
        if piv != col:
            m[col], m[piv] = m[piv], m[col]
        diag = m[col][col]
        for j in range(col, n + 1):
            m[col][j] /= diag
        for r in range(n):
            if r == col:
                continue
            f = m[r][col]
            if f != 0.0:
                for j in range(col, n + 1):
                    m[r][j] -= f * m[col][j]
    return [m[i][n] for i in range(n)]


def fit_ridge(
    xs: list[list[float]],
    ys: list[float],
    dates: list[str],
    lam: float = 10.0,
) -> tuple[float, list[float], list[float], list[float]]:
    n = len(ys)
    p = len(xs[0])
    d_counts = Counter(dates)
    n_dates = len(d_counts)
    ws = [(n / n_dates) / d_counts[d] for d in dates]
    w_sum = math.fsum(ws)

    means = [math.fsum(ws[i] * xs[i][j] for i in range(n)) / w_sum for j in range(p)]
    sds = []
    for j in range(p):
        var = math.fsum(ws[i] * (xs[i][j] - means[j]) ** 2 for i in range(n)) / w_sum
        sd = math.sqrt(var)
        sds.append(sd if sd > 1e-12 else 0.0)

    dim = p + 1
    ata = [[0.0] * dim for _ in range(dim)]
    aty = [0.0] * dim
    for i in range(n):
        w = ws[i]
        z = [1.0] + [((xs[i][j] - means[j]) / sds[j]) if sds[j] > 0.0 else 0.0 for j in range(p)]
        yi = ys[i]
        for r in range(dim):
            wz = w * z[r]
            aty[r] += wz * yi
            for c in range(r, dim):
                ata[r][c] += wz * z[c]
    for r in range(dim):
        for c in range(r):
            ata[r][c] = ata[c][r]
    for j in range(1, dim):
        ata[j][j] += lam
    beta = solve_linear(ata, aty)
    return beta[0], beta[1:], means, sds


def predict_ridge(
    xs: list[list[float]],
    model: tuple[float, list[float], list[float], list[float]],
) -> list[float]:
    b0, betas, means, sds = model
    out = []
    for row in xs:
        val = b0
        for xj, bj, mj, sj in zip(row, betas, means, sds):
            if sj > 0.0:
                val += bj * (xj - mj) / sj
        out.append(val)
    return out


def lodo_score(
    cases: list[AnchorCase],
    feature_idx: list[int],
    cue_attr: str = "matched_overlap",
    target_attr: str = "y_post",
    cue_override: list[int] | None = None,
    lam: float = 10.0,
) -> dict:
    cues = cue_override if cue_override is not None else [getattr(c, cue_attr) for c in cases]
    by_date_idx: dict[str, list[int]] = defaultdict(list)
    for i, c in enumerate(cases):
        by_date_idx[c.date].append(i)
    dates = sorted(by_date_idx.keys())
    per_date = {}
    preds_all: dict[tuple[str, int], tuple[float, float]] = {}
    fold_betas = {}
    for held in dates:
        tr_i = [i for i, c in enumerate(cases) if c.date != held]
        te_i = by_date_idx[held]
        x_tr_b = [[cases[i].features[k] for k in feature_idx] for i in tr_i]
        x_te_b = [[cases[i].features[k] for k in feature_idx] for i in te_i]
        c_tr = [cues[i] for i in tr_i]
        c_te = [cues[i] for i in te_i]
        x_tr_c = [row + [float(cv)] for row, cv in zip(x_tr_b, c_tr)]
        x_te_c = [row + [float(cv)] for row, cv in zip(x_te_b, c_te)]
        y_tr = [getattr(cases[i], target_attr) for i in tr_i]
        y_te = [getattr(cases[i], target_attr) for i in te_i]
        d_tr = [cases[i].date for i in tr_i]

        m_b = fit_ridge(x_tr_b, y_tr, d_tr, lam=lam)
        m_c = fit_ridge(x_tr_c, y_tr, d_tr, lam=lam)
        p_b = predict_ridge(x_te_b, m_b)
        p_c = predict_ridge(x_te_c, m_c)

        mse_b = sum((y - p) ** 2 for y, p in zip(y_te, p_b)) / len(y_te)
        mse_c = sum((y - p) ** 2 for y, p in zip(y_te, p_c)) / len(y_te)
        deg_y = [math.expm1(y) for y in y_te]
        deg_b = [max(0.0, math.expm1(p)) for p in p_b]
        deg_c = [max(0.0, math.expm1(p)) for p in p_c]
        mae_b = sum(abs(y - p) for y, p in zip(deg_y, deg_b)) / len(y_te)
        mae_c = sum(abs(y - p) for y, p in zip(deg_y, deg_c)) / len(y_te)

        b_std = m_c[1][-1]
        sd_cue = m_c[3][-1]
        b_raw = (b_std / sd_cue) if sd_cue > 0.0 else 0.0
        fold_betas[held] = b_raw
        per_date[held] = {
            "n": len(te_i),
            "n_cue1": sum(c_te),
            "n_cue0": len(te_i) - sum(c_te),
            "mse_base": mse_b,
            "mse_cue": mse_c,
            "gain": mse_b - mse_c,
            "mae_deg_base": mae_b,
            "mae_deg_cue": mae_c,
            "beta_cue": b_raw,
        }
        for idx_case, pb, pc in zip(te_i, p_b, p_c):
            c = cases[idx_case]
            preds_all[(c.tag, c.row_id)] = (pb, pc)

    eq_base = sum(v["mse_base"] for v in per_date.values()) / len(per_date)
    eq_cue = sum(v["mse_cue"] for v in per_date.values()) / len(per_date)
    eq_gain = eq_base - eq_cue
    rel_gain = (eq_gain / eq_base) if eq_base > 0 else 0.0

    x_all_b = [[c.features[k] for k in feature_idx] for c in cases]
    x_all_c = [row + [float(cv)] for row, cv in zip(x_all_b, cues)]
    y_all = [getattr(c, target_attr) for c in cases]
    d_all = [c.date for c in cases]
    m_full_b = fit_ridge(x_all_b, y_all, d_all, lam=lam)
    m_full_c = fit_ridge(x_all_c, y_all, d_all, lam=lam)
    full_beta_cue = (m_full_c[1][-1] / m_full_c[3][-1]) if m_full_c[3][-1] > 0.0 else 0.0

    return {
        "per_date": per_date,
        "eq_base": eq_base,
        "eq_cue": eq_cue,
        "eq_gain": eq_gain,
        "rel_gain": rel_gain,
        "fold_betas": fold_betas,
        "full_beta_cue": full_beta_cue,
        "full_models": (m_full_b, m_full_c),
        "preds": preds_all,
    }


def eval_transfer(
    train_models: tuple,
    cases: list[AnchorCase],
    feature_idx: list[int],
    cue_attr: str = "matched_overlap",
    target_attr: str = "y_post",
) -> dict:
    m_b, m_c = train_models
    by_date: dict[str, list[AnchorCase]] = defaultdict(list)
    for c in cases:
        by_date[c.date].append(c)
    per_date = {}
    for d, items in sorted(by_date.items()):
        xb = [[c.features[k] for k in feature_idx] for c in items]
        cues = [getattr(c, cue_attr) for c in items]
        xc = [row + [float(cv)] for row, cv in zip(xb, cues)]
        ys = [getattr(c, target_attr) for c in items]
        pb = predict_ridge(xb, m_b)
        pc = predict_ridge(xc, m_c)
        mse_b = sum((y - p) ** 2 for y, p in zip(ys, pb)) / len(ys)
        mse_c = sum((y - p) ** 2 for y, p in zip(ys, pc)) / len(ys)
        per_date[d] = {
            "n": len(items),
            "n_cue1": sum(cues),
            "n_cue0": len(items) - sum(cues),
            "mse_base": mse_b,
            "mse_cue": mse_c,
            "gain": mse_b - mse_c,
        }
    if not per_date:
        return {"per_date": {}, "eq_base": math.nan, "eq_cue": math.nan, "eq_gain": math.nan}
    eq_b = sum(v["mse_base"] for v in per_date.values()) / len(per_date)
    eq_c = sum(v["mse_cue"] for v in per_date.values()) / len(per_date)
    return {"per_date": per_date, "eq_base": eq_b, "eq_cue": eq_c, "eq_gain": eq_b - eq_c}


class PrecomputedLodo:
    """Fast exact LODO evaluator for binary cue rotations with fixed baseline features."""

    def __init__(
        self,
        cases: list[AnchorCase],
        feature_idx: list[int],
        target_attr: str = "y_post",
        lam: float = 10.0,
    ) -> None:
        self.lam = lam
        self.p = len(feature_idx)
        by_date_idx: dict[str, list[int]] = defaultdict(list)
        for i, c in enumerate(cases):
            by_date_idx[c.date].append(i)
        dates = sorted(by_date_idx.keys())
        self.folds = []
        base_mses = []

        for held in dates:
            tr_i = [i for i, c in enumerate(cases) if c.date != held]
            te_i = by_date_idx[held]
            n_tr = len(tr_i)
            x_tr_b = [[cases[i].features[k] for k in feature_idx] for i in tr_i]
            x_te_b = [[cases[i].features[k] for k in feature_idx] for i in te_i]
            y_tr = [getattr(cases[i], target_attr) for i in tr_i]
            y_te = [getattr(cases[i], target_attr) for i in te_i]
            d_tr = [cases[i].date for i in tr_i]

            m_b = fit_ridge(x_tr_b, y_tr, d_tr, lam=lam)
            p_b = predict_ridge(x_te_b, m_b)
            mse_b = sum((y - pr) ** 2 for y, pr in zip(y_te, p_b)) / len(y_te)
            base_mses.append(mse_b)

            d_counts = Counter(d_tr)
            n_dates = len(d_counts)
            ws = [(n_tr / n_dates) / d_counts[d] for d in d_tr]
            w_sum = math.fsum(ws)
            means = m_b[2]
            sds = m_b[3]

            # Precompute standardized baseline matrices and top-left (p+1)x(p+1) normal equations.
            p = self.p
            dim_b = p + 1
            ata_b = [[0.0] * dim_b for _ in range(dim_b)]
            aty_b = [0.0] * dim_b
            wz_tr_b = []
            wy_tr = []
            for local_idx in range(n_tr):
                w = ws[local_idx]
                row = x_tr_b[local_idx]
                zb = [((row[j] - means[j]) / sds[j]) if sds[j] > 0.0 else 0.0 for j in range(p)]
                z_full = [1.0] + zb
                yi = y_tr[local_idx]
                wy_tr.append(w * yi)
                wz_tr_b.append([w * v for v in zb])
                for r in range(dim_b):
                    wzr = w * z_full[r]
                    aty_b[r] += wzr * yi
                    for col in range(r, dim_b):
                        ata_b[r][col] += wzr * z_full[col]
            for r in range(dim_b):
                for col in range(r):
                    ata_b[r][col] = ata_b[col][r]
            for j in range(1, dim_b):
                ata_b[j][j] += lam

            z_te_b = [
                [((row[j] - means[j]) / sds[j]) if sds[j] > 0.0 else 0.0 for j in range(p)]
                for row in x_te_b
            ]
            sum_wy = math.fsum(wy_tr)

            self.folds.append((
                tr_i, te_i, ws, w_sum, wz_tr_b, wy_tr, sum_wy, ata_b, aty_b, z_te_b, y_te,
            ))

        self.eq_base = sum(base_mses) / len(base_mses)

    def eval_gain(self, cues: list[int]) -> float:
        p = self.p
        dim = p + 2
        lam = self.lam
        mse_c_sum = 0.0
        for (tr_i, te_i, ws, w_sum, wz_tr_b, wy_tr, sum_wy, ata_b, aty_b, z_te_b, y_te) in self.folds:
            pos_local = [loc for loc, gi in enumerate(tr_i) if cues[gi]]
            sum_wc = math.fsum(ws[loc] for loc in pos_local)
            mc = sum_wc / w_sum
            var_c = mc * (1.0 - mc)
            sd_c = math.sqrt(var_c) if var_c > 0.0 else 0.0
            if sd_c <= 1e-12:
                sd_c = 0.0

            ata = [row[:] + [0.0] for row in ata_b]
            ata.append([0.0] * dim)
            aty = aty_b[:] + [0.0]

            if sd_c > 0.0:
                inv_sd = 1.0 / sd_c
                # Column p+1 entries using sum_i w_i * z_b[i,j] == 0.
                for j in range(p):
                    s_j = 0.0
                    for loc in pos_local:
                        s_j += wz_tr_b[loc][j]
                    v = s_j * inv_sd
                    ata[j + 1][p + 1] = v
                    ata[p + 1][j + 1] = v
                ata[p + 1][p + 1] = w_sum + lam
                s_y = 0.0
                for loc in pos_local:
                    s_y += wy_tr[loc]
                aty[p + 1] = (s_y - mc * sum_wy) * inv_sd
            else:
                ata[p + 1][p + 1] = lam

            beta = solve_linear(ata, aty)
            b0 = beta[0]
            b_base = beta[1:p + 1]
            b_cue = beta[p + 1]

            sq_err = 0.0
            if sd_c > 0.0:
                z_c1 = (1.0 - mc) / sd_c
                z_c0 = -mc / sd_c
                for loc_te, gi in enumerate(te_i):
                    pred = b0 + b_cue * (z_c1 if cues[gi] else z_c0)
                    zb_row = z_te_b[loc_te]
                    for j in range(p):
                        pred += b_base[j] * zb_row[j]
                    d = y_te[loc_te] - pred
                    sq_err += d * d
            else:
                for loc_te in range(len(te_i)):
                    pred = b0
                    zb_row = z_te_b[loc_te]
                    for j in range(p):
                        pred += b_base[j] * zb_row[j]
                    d = y_te[loc_te] - pred
                    sq_err += d * d
            mse_c_sum += sq_err / len(te_i)

        eq_cue = mse_c_sum / len(self.folds)
        return self.eq_base - eq_cue


def cyclic_rotation_test(
    cases: list[AnchorCase],
    feature_idx: list[int],
    obs_gain: float,
    cue_attr: str = "matched_overlap",
    mode: str = "within_overlap",
    n_rot: int = 1000,
    seed: int = 20261222,
    lam: float = 10.0,
) -> tuple[float, float, float]:
    """Within-tag cyclic rotation control.

    mode='within_overlap': shift cue along each tag's time-ordered overlap_entry==1 anchors
        (preserving matched_overlap <= overlap_entry and exact overlap structure).
    mode='all_anchors': shift cue along all time-ordered anchors within each tag.
    """
    rng = random.Random(seed)
    pre = PrecomputedLodo(cases, feature_idx, target_attr="y_post", lam=lam)

    by_tag: dict[str, list[int]] = defaultdict(list)
    for idx, c in enumerate(cases):
        if mode == "within_overlap":
            if c.overlap_entry == 1:
                by_tag[c.tag].append(idx)
        else:
            by_tag[c.tag].append(idx)
    tag_groups: list[tuple[list[int], list[int]]] = []
    for tag in sorted(by_tag.keys()):
        idxs = sorted(by_tag[tag], key=lambda i: (cases[i].t_b1, cases[i].row_id))
        cues = [getattr(cases[i], cue_attr) for i in idxs]
        tag_groups.append((idxs, cues))

    n_cases = len(cases)
    gains = []
    ge_count = 0
    for _ in range(n_rot):
        rot_cues = [0] * n_cases
        for idxs, cues in tag_groups:
            m = len(idxs)
            shift = rng.randrange(1, m) if m > 1 else 0
            for pos, gi in enumerate(idxs):
                rot_cues[gi] = cues[(pos + shift) % m]
        g = pre.eval_gain(rot_cues)
        gains.append(g)
        if g >= obs_gain - 1e-15:
            ge_count += 1
    p_rot = (1 + ge_count) / (n_rot + 1)
    gains.sort()
    p95 = gains[int(0.95 * (n_rot - 1))]
    mean_g = sum(gains) / len(gains)
    return p_rot, mean_g, p95


def run_selftest() -> None:
    print("=== RUNNING SELF-TESTS ===")
    # 1. Linear solver check.
    a = [[4.0, 1.0, 0.5], [1.0, 3.0, 0.2], [0.5, 0.2, 2.0]]
    true_x = [1.5, -0.75, 2.25]
    b = [sum(a[i][j] * true_x[j] for j in range(3)) for i in range(3)]
    got_x = solve_linear(a, b)
    err = max(abs(g - t) for g, t in zip(got_x, true_x))
    assert err < 1e-12, f"Linear solver error {err}"
    print(f"[PASS] Linear solver accuracy: max err = {err:.2e}")

    # 2. Causal rhythm-match unit tests (exact Decimal thresholds).
    d = Decimal
    ok, m, l1, tp = eval_rhythm_match([d("0.20"), d("0.20"), d("0.20")], [d("0.21"), d("0.21"), d("0.21")], L1_PRIMARY, TEMPO_THRESH)
    assert ok and m == 3 and l1 < 1e-12 and abs(tp - 0.05) < 1e-12
    # Different rhythm (L1 > 0.15) fails even with identical sum.
    ok2, m2, l12, _ = eval_rhythm_match([d("0.10"), d("0.30")], [d("0.30"), d("0.10")], L1_PRIMARY, TEMPO_THRESH)
    assert (not ok2) and m2 == 2 and abs(l12 - 1.0) < 1e-12
    # Same rhythm, tempo > 25% off fails.
    ok3, _, _, tp3 = eval_rhythm_match([d("0.20"), d("0.20")], [d("0.30"), d("0.30")], L1_PRIMARY, TEMPO_THRESH)
    assert (not ok3) and abs(tp3 - 0.5) < 1e-12
    # Fewer than 2 gaps fails.
    ok4, m4, _, _ = eval_rhythm_match([d("0.20"), d("0.20")], [d("0.20")], L1_PRIMARY, TEMPO_THRESH)
    assert (not ok4) and m4 == 1
    print("[PASS] Causal rhythm-match boundary & exact Decimal tests")

    # 3. Bit-for-bit zero future sensor AND future click leakage check.
    fs = Decimal("10")
    n_samp = 2000
    p = array("d", [5.0 + 0.001 * i for i in range(n_samp)])
    pitch = array("d", [0.1 * math.sin(i / 50.0) for i in range(n_samp)])
    head = array("d", [0.3 * math.cos(i / 70.0) for i in range(n_samp)])
    s_clean = TagSensor("sw_syn", fs, 10, n_samp - 300, p, pitch, head)
    p2, pitch2, head2 = array("d", p), array("d", pitch), array("d", head)
    for k in range(511, n_samp):
        p2[k] += 50.0
        pitch2[k] += 0.9
        head2[k] += 1.2
    s_pert = TagSensor("sw_syn", fs, 10, n_samp - 300, p2, pitch2, head2)
    # Anchor B starts at 50.0, t_pred = 51.0.
    # Clean clicks <= 51.0: B has 50.0, 50.2, 50.4, 50.6 (3 gaps of 0.2).
    # Overlapping A starts at 50.15 with clicks 50.15, 50.36, 50.57, 50.78 (3 gaps of 0.21 -> matched!).
    # Add future click strictly after 51.0 on both B and A in perturbed rows; must not alter anything causal!
    syn_rows_clean = [
        CodaRow(2, "sw_syn", "2099-01-01", "rec1", 0, 2, d("45.0"), 4, (d("0.2"),) * 3,
                (d("45.0"), d("45.2"), d("45.4"), d("45.6")), "4R", True),
        CodaRow(3, "sw_syn", "2099-01-01", "rec1", 1, 1, d("50.0"), 4, (d("0.2"),) * 3,
                (d("50.0"), d("50.2"), d("50.4"), d("50.6")), "4R", True),
        CodaRow(4, "sw_syn", "2099-01-01", "rec1", 0, 2, d("50.15"), 4, (d("0.21"),) * 3,
                (d("50.15"), d("50.36"), d("50.57"), d("50.78")), "4R", True),
    ]
    syn_rows_pert = [
        syn_rows_clean[0],
        CodaRow(3, "sw_syn", "2099-01-01", "rec1", 1, 1, d("50.0"), 5,
                (d("0.2"), d("0.2"), d("0.2"), d("0.8")),
                (d("50.0"), d("50.2"), d("50.4"), d("50.6"), d("51.4")), "5R", True),
        CodaRow(4, "sw_syn", "2099-01-01", "rec1", 0, 2, d("50.15"), 5,
                (d("0.21"), d("0.21"), d("0.21"), d("0.9")),
                (d("50.15"), d("50.36"), d("50.57"), d("50.78"), d("51.68")), "1+4", True),
    ]
    c_clean, _ = extract_tag_cases("sw_syn", syn_rows_clean, s_clean, set())
    c_pert, _ = extract_tag_cases("sw_syn", syn_rows_pert, s_pert, set())
    assert len(c_clean) == 1 and len(c_pert) == 1
    assert c_clean[0].features == c_pert[0].features, "Future sensor/click leakage in features!"
    assert c_clean[0].overlap_entry == c_pert[0].overlap_entry == 1
    assert c_clean[0].matched_overlap == c_pert[0].matched_overlap == 1
    assert c_clean[0].y_post != c_pert[0].y_post
    print("[PASS] Zero future sensor & click leakage verified bit-for-bit")

    # 4. Synthetic planted positive (matched_overlap adds +10 deg beyond overlap_entry & shared state)
    #    AND fast PrecomputedLodo exact parity check vs full lodo_score.
    def make_synthetic(planted_match_deg: float, overlap_deg: float, shared_confound: float, seed: int) -> list[AnchorCase]:
        r = random.Random(seed)
        out = []
        for d_i in range(7):
            date = f"2099-01-{d_i + 1:02d}"
            tag = f"sw99{d_i}"
            for k in range(60):
                state = r.gauss(0.0, 1.0)
                prob_ov = 1.0 / (1.0 + math.exp(-(shared_confound * state - 0.1)))
                ov = 1 if r.random() < prob_ov else 0
                if ov:
                    prob_m = 1.0 / (1.0 + math.exp(-(0.5 * shared_confound * state)))
                    mo = 1 if r.random() < prob_m else 0
                else:
                    mo = 0
                pre_deg = max(0.5, 10.0 + 4.0 * shared_confound * state + r.gauss(0.0, 3.0))
                during_deg = max(0.2, 3.0 + 1.0 * shared_confound * state + r.gauss(0.0, 1.0))
                post_deg = max(
                    0.5,
                    10.0 + 4.0 * shared_confound * state
                    + overlap_deg * ov
                    + planted_match_deg * mo
                    + r.gauss(0.0, 3.0),
                )
                feats = (
                    math.log1p(pre_deg), math.log1p(pre_deg * 1.2), math.log1p(during_deg),
                    15.0 + 5.0 * r.gauss(0, 1), r.gauss(0, 0.3), abs(r.gauss(0, 0.3)),
                    5.0, float(max(1, int(3 + shared_confound * state))), 2.0, 0.0,
                    float(ov),
                )
                out.append(AnchorCase(
                    tag=tag, date=date, rec="r1", row_id=k + 2,
                    t_b1=10.0 * k, t_pred=10.0 * k + 1.0,
                    overlap_entry=ov, matched_overlap=mo,
                    matched_overlap_l1_25=mo, retro_guy_match=mo,
                    ov_has_ge2=ov, ov_lt2_reason="",
                    rep_entry_row_id=None, rep_m=2 if ov else None, rep_l1=0.05 if mo else 0.4, rep_tempo=0.05,
                    y_post=math.log1p(post_deg), theta_post=post_deg,
                    y_pre=math.log1p(pre_deg), theta_pre=pre_deg,
                    theta_during=during_deg, features=feats,
                ))
        return out

    syn_pos = make_synthetic(planted_match_deg=10.0, overlap_deg=3.0, shared_confound=0.6, seed=101)
    res_pos = lodo_score(syn_pos, IDX_BASE10_OV, cue_attr="matched_overlap", lam=10.0)
    pre_pos = PrecomputedLodo(syn_pos, IDX_BASE10_OV, target_attr="y_post", lam=10.0)
    fast_g = pre_pos.eval_gain([c.matched_overlap for c in syn_pos])
    parity_err = abs(fast_g - res_pos["eq_gain"])
    assert parity_err < 1e-12, f"PrecomputedLodo parity error {parity_err}"
    print(f"[PASS] Fast rotation solver exact parity: err = {parity_err:.2e}")

    p_rot_pos, _, _ = cyclic_rotation_test(
        syn_pos, IDX_BASE10_OV, res_pos["eq_gain"],
        cue_attr="matched_overlap", mode="within_overlap", n_rot=200, seed=102,
    )
    pos_folds = sum(1 for b in res_pos["fold_betas"].values() if b > 0)
    assert res_pos["eq_gain"] > 0.005 and pos_folds == 7 and p_rot_pos < 0.05, (
        f"Planted positive failed: gain={res_pos['eq_gain']}, folds={pos_folds}, p={p_rot_pos}"
    )
    print(f"[PASS] Synthetic planted +10 deg matched_overlap: gain={res_pos['eq_gain']:+.5f}, folds={pos_folds}/7, p_rot={p_rot_pos:.4f}")

    # 5. Shared-state + generic-overlap null (matched_overlap adds 0 deg).
    syn_null = make_synthetic(planted_match_deg=0.0, overlap_deg=6.0, shared_confound=1.5, seed=201)
    res_null = lodo_score(syn_null, IDX_BASE10_OV, cue_attr="matched_overlap", lam=10.0)
    p_rot_null, _, _ = cyclic_rotation_test(
        syn_null, IDX_BASE10_OV, res_null["eq_gain"],
        cue_attr="matched_overlap", mode="within_overlap", n_rot=200, seed=202,
    )
    assert res_null["eq_gain"] < 0.005 or p_rot_null >= 0.05, (
        f"Shared-state+overlap null false positive: gain={res_null['eq_gain']}, p={p_rot_null}"
    )
    print(f"[PASS] Synthetic shared-state + overlap-only null: gain={res_null['eq_gain']:+.5f}, p_rot={p_rot_null:.4f}")
    print("=== ALL SELF-TESTS PASSED ===")


def print_table(title: str, res: dict) -> None:
    print(f"\n--- {title} ---")
    print(f"{'Date':10s} {'N':>4s} {'Cue1':>5s} {'Cue0':>5s} {'MSE_base':>10s} {'MSE_cue':>10s} {'Gain':>10s} {'Beta_cue':>10s}")
    for d, v in sorted(res["per_date"].items()):
        b = v.get("beta_cue", float("nan"))
        b_s = f"{b:+.5f}" if math.isfinite(b) else "      —"
        print(f"{d:10s} {v['n']:4d} {v['n_cue1']:5d} {v['n_cue0']:5d} {v['mse_base']:10.6f} {v['mse_cue']:10.6f} {v['gain']:+10.6f} {b_s:>10s}")
    rel = (100.0 * res["eq_gain"] / res["eq_base"]) if res["eq_base"] > 0 else 0.0
    print(f"Equal-date MSE: base={res['eq_base']:.6f}, cue={res['eq_cue']:.6f}, gain={res['eq_gain']:+.6f} ({rel:+.2f}%)")
    if "full_beta_cue" in res:
        print(f"Full-fit beta_cue (unstandardized): {res['full_beta_cue']:+.6f}")


def summarize_breakdown(label: str, cases: list[AnchorCase]) -> None:
    n_all = len(cases)
    n_no_ov = sum(1 for c in cases if c.overlap_entry == 0)
    n_ov = sum(1 for c in cases if c.overlap_entry == 1)
    n_match = sum(1 for c in cases if c.matched_overlap == 1)
    n_unm_ge2 = sum(1 for c in cases if c.overlap_entry == 1 and c.matched_overlap == 0 and c.ov_has_ge2 == 1)
    n_unm_lt2 = sum(1 for c in cases if c.overlap_entry == 1 and c.ov_has_ge2 == 0)
    n_b_lt2 = sum(1 for c in cases if c.ov_lt2_reason == "b_lt2")
    n_a_lt2 = sum(1 for c in cases if c.ov_lt2_reason == "a_lt2")
    n_both_lt2 = sum(1 for c in cases if c.ov_lt2_reason == "both_lt2")
    n_l1_25 = sum(1 for c in cases if c.matched_overlap_l1_25 == 1)
    n_retro = sum(1 for c in cases if c.retro_guy_match == 1)
    print(f"\n=== OVERLAP & RHYTHM-MATCH BREAKDOWN ({label}) ===")
    print(f"Total anchors N={n_all}: no_overlap={n_no_ov}, overlap_entry={n_ov}")
    print(f"  Within overlap_entry={n_ov}: matched_overlap(L1<=0.15,tempo<=0.25,m>=2)={n_match}, "
          f"unmatched_ge2={n_unm_ge2}, unmatched_lt2={n_unm_lt2} (b_lt2={n_b_lt2}, a_lt2={n_a_lt2}, both_lt2={n_both_lt2})")
    print(f"  Sensitivity counts: matched_L1<=0.25={n_l1_25}, non-causal guy_coda_type match={n_retro}")


def print_raw_turns(label: str, cases: list[AnchorCase]) -> None:
    print(f"\n--- RAW TURN DESCRIPTIVES ({label}) ---")
    groups = [
        ("matched_overlap=1", [c for c in cases if c.matched_overlap == 1]),
        ("unmatched_ov (m>=2)", [c for c in cases if c.overlap_entry == 1 and c.matched_overlap == 0 and c.ov_has_ge2 == 1]),
        ("unmatched_ov (m<2)", [c for c in cases if c.overlap_entry == 1 and c.ov_has_ge2 == 0]),
        ("all unmatched_ov", [c for c in cases if c.overlap_entry == 1 and c.matched_overlap == 0]),
        ("no_overlap", [c for c in cases if c.overlap_entry == 0]),
    ]
    for gname, sub in groups:
        if sub:
            m_pre = statistics.mean(c.theta_pre for c in sub)
            med_pre = statistics.median(c.theta_pre for c in sub)
            m_dur = statistics.mean(c.theta_during for c in sub)
            m_post = statistics.mean(c.theta_post for c in sub)
            med_post = statistics.median(c.theta_post for c in sub)
            print(f"  {gname:20s} (n={len(sub):3d}): pre_5s mean={m_pre:5.2f} (med={med_pre:5.2f}), "
                  f"dur_1s mean={m_dur:5.2f}, post_5s mean={m_post:5.2f} (med={med_post:5.2f}) deg")


def main() -> None:
    ap = argparse.ArgumentParser(description="Score Iteration 10: matched-overlap 5 s body-turn forecast.")
    ap.add_argument("input_dir", nargs="?", type=Path, help="External input directory ($D)")
    ap.add_argument("--selftest", action="store_true", help="Run synthetic and leakage self-tests")
    ap.add_argument("--details", action="store_true", help="Print per-case extreme wins/misses and diagnostics")
    ap.add_argument("--rotations", type=int, default=1000, help="Number of cyclic rotations (default 1000)")
    args = ap.parse_args()

    if args.selftest:
        run_selftest()
        if args.input_dir is None:
            return
    if args.input_dir is None:
        ap.error("input_dir is required unless --selftest is used alone")

    root = args.input_dir
    rows = load_s19a(root)
    disputed, pair_counts = find_disputed_wearer_rows(rows)
    print(f"Loaded S19A: {len(rows)} rows; cross-tag disputed wearer rows: {len(disputed)}")

    all_tags = sorted(set(DEV_PRIMARY + DEV_ALT + LATER_PRIMARY + LATER_ALT))
    sensors = {t: load_sensor(root, t) for t in all_tags}

    def collect(tag_list: list[str], spacing: bool = True) -> tuple[list[AnchorCase], dict[str, Counter]]:
        out: list[AnchorCase] = []
        cnts: dict[str, Counter] = {}
        for t in tag_list:
            cs, cnt = extract_tag_cases(t, rows, sensors[t], disputed, apply_spacing=spacing)
            out.extend(cs)
            cnts[t] = cnt
        return out, cnts

    dev_cases, dev_cnts = collect(DEV_PRIMARY, spacing=True)
    print("\n=== DEVELOPMENT PRIMARY EXCLUSIONS & COUNTS (7 dates) ===")
    print(f"{'Tag':7s} {'All':>5s} {'Wear':>5s} {'Kept':>5s} {'Ov1':>4s} {'Match':>5s} {'Unm>=2':>6s} {'Unm<2':>5s} {'NoOv':>5s}")
    for t in DEV_PRIMARY:
        c = dev_cnts[t]
        cs = [x for x in dev_cases if x.tag == t]
        ov1 = sum(x.overlap_entry for x in cs)
        m1 = sum(x.matched_overlap for x in cs)
        uge2 = sum(1 for x in cs if x.overlap_entry == 1 and x.matched_overlap == 0 and x.ov_has_ge2 == 1)
        ult2 = sum(1 for x in cs if x.overlap_entry == 1 and x.ov_has_ge2 == 0)
        noov = len(cs) - ov1
        print(f"{t:7s} {c['all_rows']:5d} {c['wearer_rows']:5d} {c['kept']:5d} {ov1:4d} {m1:5d} {uge2:6d} {ult2:5d} {noov:5d}")
    tot_n = len(dev_cases)
    tot_ov = sum(x.overlap_entry for x in dev_cases)
    tot_m1 = sum(x.matched_overlap for x in dev_cases)
    tot_m0 = tot_n - tot_m1
    tot_uge2 = sum(1 for x in dev_cases if x.overlap_entry == 1 and x.matched_overlap == 0 and x.ov_has_ge2 == 1)
    tot_ult2 = sum(1 for x in dev_cases if x.overlap_entry == 1 and x.ov_has_ge2 == 0)
    print(f"{'TOTAL':7s} {sum(c['all_rows'] for c in dev_cnts.values()):5d} "
          f"{sum(c['wearer_rows'] for c in dev_cnts.values()):5d} {tot_n:5d} "
          f"{tot_ov:4d} {tot_m1:5d} {tot_uge2:6d} {tot_ult2:5d} {tot_n - tot_ov:5d}")

    summarize_breakdown("DEV PRIMARY", dev_cases)
    print_raw_turns("DEV PRIMARY", dev_cases)

    # Support floor check (Primary test: matched_overlap=1 vs matched_overlap=0).
    mixed_dates = sum(
        1 for d in {c.date for c in dev_cases}
        if sum(c.matched_overlap for c in dev_cases if c.date == d) >= 3
        and sum(1 - c.matched_overlap for c in dev_cases if c.date == d) >= 3
    )
    support_ok = (mixed_dates >= 4 and tot_m1 >= 25 and tot_m0 >= 25)
    print(f"\nPrimary support check: mixed_dates(>=[3,3])={mixed_dates}/7 (need >=4), "
          f"matched=1: {tot_m1} (>=25), matched=0: {tot_m0} (>=25) -> {'PASS' if support_ok else 'UNDERPOWERED'}")

    # =========================================================================
    # 1. PRIMARY TEST: Base10 + overlap_entry vs Base10 + overlap_entry + matched_overlap
    # =========================================================================
    primary = lodo_score(dev_cases, IDX_BASE10_OV, cue_attr="matched_overlap", lam=10.0)
    print_table("PRIMARY DEV LODO: (Base10 + overlap_entry) + matched_overlap (lambda=10.0)", primary)
    pos_folds = sum(1 for b in primary["fold_betas"].values() if b > 0)
    neg_folds = sum(1 for b in primary["fold_betas"].values() if b < 0)
    print(f"Fold beta_matched signs: positive={pos_folds}/7, negative={neg_folds}/7")

    eq_mae_b = sum(v["mae_deg_base"] for v in primary["per_date"].values()) / len(primary["per_date"])
    eq_mae_c = sum(v["mae_deg_cue"] for v in primary["per_date"].values()) / len(primary["per_date"])
    print(f"Equal-date raw-degree MAE: base={eq_mae_b:.4f} deg, cue={eq_mae_c:.4f} deg, saving={eq_mae_b - eq_mae_c:+.4f} deg")

    # Delete-one-date jackknife.
    print("\n--- PRIMARY DELETE-ONE-DATE JACKKNIFE ---")
    jk_gains = []
    for drop_d in sorted({c.date for c in dev_cases}):
        sub = [c for c in dev_cases if c.date != drop_d]
        r_jk = lodo_score(sub, IDX_BASE10_OV, cue_attr="matched_overlap", lam=10.0)
        jk_gains.append((drop_d, r_jk["eq_gain"]))
        print(f"  omit {drop_d}: eq_gain = {r_jk['eq_gain']:+.6f} (base={r_jk['eq_base']:.6f}, cue={r_jk['eq_cue']:.6f})")
    jk_min = min(g for _, g in jk_gains)
    jk_max = max(g for _, g in jk_gains)
    print(f"Primary jackknife gain range: [{jk_min:+.6f}, {jk_max:+.6f}]")

    # Within-tag cyclic rotations (within-overlap primary + all-anchor diagnostic).
    p_rot_ov, rot_mean_ov, rot_p95_ov = cyclic_rotation_test(
        dev_cases, IDX_BASE10_OV, primary["eq_gain"],
        cue_attr="matched_overlap", mode="within_overlap", n_rot=args.rotations, seed=20261222, lam=10.0,
    )
    p_rot_all, rot_mean_all, rot_p95_all = cyclic_rotation_test(
        dev_cases, IDX_BASE10_OV, primary["eq_gain"],
        cue_attr="matched_overlap", mode="all_anchors", n_rot=args.rotations, seed=20261223, lam=10.0,
    )
    print(f"\n--- PRIMARY CYCLIC ROTATION ({args.rotations} draws) ---")
    print(f"  Within-overlap rotation (primary): obs={primary['eq_gain']:+.6f}, mean={rot_mean_ov:+.6f}, p95={rot_p95_ov:+.6f}, p_rot={p_rot_ov:.4f}")
    print(f"  All-anchor rotation (diagnostic):  obs={primary['eq_gain']:+.6f}, mean={rot_mean_all:+.6f}, p95={rot_p95_all:+.6f}, p_rot={p_rot_all:.4f}")

    # Pre-cue placebo (Primary).
    placebo = lodo_score(dev_cases, IDX_PLACEBO_OV, cue_attr="matched_overlap", target_attr="y_pre", lam=10.0)
    print_table("PRIMARY PRE-CUE PLACEBO (target = prior_turn_5s; base includes overlap_entry)", placebo)

    # Held-out later dates (frozen primary model scored once).
    later_cases, later_cnts = collect(LATER_PRIMARY, spacing=True)
    summarize_breakdown("LATER PRIMARY", later_cases)
    print_raw_turns("LATER PRIMARY", later_cases)
    later_res = eval_transfer(primary["full_models"], later_cases, IDX_BASE10_OV, cue_attr="matched_overlap")
    print_table("HELD-OUT LATER DATES — PRIMARY (frozen 7-date dev model)", later_res)

    # =========================================================================
    # 2. BASELINE-ONLY TEST: Base10 vs Base10 + matched_overlap
    # =========================================================================
    baseonly = lodo_score(dev_cases, IDX_BASE10, cue_attr="matched_overlap", lam=10.0)
    print_table("BASELINE-ONLY DEV LODO: Base10 + matched_overlap (without overlap_entry)", baseonly)
    bo_pos = sum(1 for b in baseonly["fold_betas"].values() if b > 0)
    bo_jk = [lodo_score([c for c in dev_cases if c.date != d], IDX_BASE10, cue_attr="matched_overlap", lam=10.0)["eq_gain"]
             for d in sorted({c.date for c in dev_cases})]
    bo_prot, bo_rmean, bo_rp95 = cyclic_rotation_test(
        dev_cases, IDX_BASE10, baseonly["eq_gain"],
        cue_attr="matched_overlap", mode="all_anchors", n_rot=args.rotations, seed=20261224, lam=10.0,
    )
    bo_placebo = lodo_score(dev_cases, IDX_PLACEBO_BASE10, cue_attr="matched_overlap", target_attr="y_pre", lam=10.0)
    bo_later = eval_transfer(baseonly["full_models"], later_cases, IDX_BASE10, cue_attr="matched_overlap")
    print(f"Baseline-only summary: folds_pos={bo_pos}/7, jk=[{min(bo_jk):+.6f}, {max(bo_jk):+.6f}], "
          f"p_rot(all)={bo_prot:.4f}, placebo={bo_placebo['eq_gain']:+.6f}, later_gain={bo_later['eq_gain']:+.6f}")

    # =========================================================================
    # 3. SECONDARY TEST: Within overlap_entry==1 & m>=2 ONLY (matched vs unmatched_ge2)
    # =========================================================================
    dev_ov_ge2 = [c for c in dev_cases if c.overlap_entry == 1 and c.ov_has_ge2 == 1]
    later_ov_ge2 = [c for c in later_cases if c.overlap_entry == 1 and c.ov_has_ge2 == 1]
    sec_m1 = sum(c.matched_overlap for c in dev_ov_ge2)
    sec_m0 = len(dev_ov_ge2) - sec_m1
    sec_mixed = sum(
        1 for d in {c.date for c in dev_ov_ge2}
        if sum(c.matched_overlap for c in dev_ov_ge2 if c.date == d) >= 3
        and sum(1 - c.matched_overlap for c in dev_ov_ge2 if c.date == d) >= 3
    )
    print(f"\n=== SECONDARY TEST (WITHIN OVERLAPS WITH m>=2 ONLY) ===")
    print(f"Dev within-overlap(m>=2) N={len(dev_ov_ge2)}: matched={sec_m1}, unmatched_ge2={sec_m0}, "
          f"dates={len({c.date for c in dev_ov_ge2})}, mixed(>=[3,3])={sec_mixed}")
    if len({c.date for c in dev_ov_ge2}) >= 2:
        sec_res = lodo_score(dev_ov_ge2, IDX_BASE10, cue_attr="matched_overlap", lam=10.0)
        print_table("SECONDARY DEV LODO: within overlap_entry==1 & m>=2 (Base10 + matched_overlap)", sec_res)
        sec_pos = sum(1 for b in sec_res["fold_betas"].values() if b > 0)
        sec_jk = [
            lodo_score([c for c in dev_ov_ge2 if c.date != d], IDX_BASE10, cue_attr="matched_overlap", lam=10.0)["eq_gain"]
            for d in sorted({c.date for c in dev_ov_ge2})
        ]
        sec_prot, sec_rmean, sec_rp95 = cyclic_rotation_test(
            dev_ov_ge2, IDX_BASE10, sec_res["eq_gain"],
            cue_attr="matched_overlap", mode="all_anchors", n_rot=args.rotations, seed=20261225, lam=10.0,
        )
        sec_placebo = lodo_score(dev_ov_ge2, IDX_PLACEBO_BASE10, cue_attr="matched_overlap", target_attr="y_pre", lam=10.0)
        sec_later = eval_transfer(sec_res["full_models"], later_ov_ge2, IDX_BASE10, cue_attr="matched_overlap")
        print(f"Secondary summary: folds_pos={sec_pos}/{len(sec_res['fold_betas'])}, "
              f"jk=[{min(sec_jk):+.6f}, {max(sec_jk):+.6f}], p_rot={sec_prot:.4f}, "
              f"placebo={sec_placebo['eq_gain']:+.6f}, later(N={len(later_ov_ge2)}, m1={sum(c.matched_overlap for c in later_ov_ge2)})="
              f"base={sec_later['eq_base']:.6f}, cue={sec_later['eq_cue']:.6f}, gain={sec_later['eq_gain']:+.6f}")

    # =========================================================================
    # 4. PLANNED SENSITIVITIES (Primary specification: Base10 + overlap_entry + cue)
    # =========================================================================
    print("\n=== PLANNED SENSITIVITIES (PRIMARY SPEC: Base10 + overlap_entry + cue) ===")
    # 4.1 Alternate dev & later tags.
    alt_dev_cases, _ = collect(DEV_ALT, spacing=True)
    res_alt_dev = lodo_score(alt_dev_cases, IDX_BASE10_OV, cue_attr="matched_overlap", lam=10.0)
    print(f"1a. Alternate dev tags (N={len(alt_dev_cases)}, m1={sum(c.matched_overlap for c in alt_dev_cases)}): "
          f"base={res_alt_dev['eq_base']:.6f}, cue={res_alt_dev['eq_cue']:.6f}, "
          f"gain={res_alt_dev['eq_gain']:+.6f} ({100*res_alt_dev['rel_gain']:+.2f}%), beta={res_alt_dev['full_beta_cue']:+.5f}")
    alt_later_cases, _ = collect(LATER_ALT, spacing=True)
    res_alt_later = eval_transfer(primary["full_models"], alt_later_cases, IDX_BASE10_OV, cue_attr="matched_overlap")
    print(f"1b. Alternate later tags (N={len(alt_later_cases)}, m1={sum(c.matched_overlap for c in alt_later_cases)}): "
          f"base={res_alt_later['eq_base']:.6f}, cue={res_alt_later['eq_cue']:.6f}, gain={res_alt_later['eq_gain']:+.6f}")

    # 4.2 Looser rhythm threshold L1 <= 0.25.
    res_l1_25 = lodo_score(dev_cases, IDX_BASE10_OV, cue_attr="matched_overlap_l1_25", lam=10.0)
    res_l1_25_later = eval_transfer(res_l1_25["full_models"], later_cases, IDX_BASE10_OV, cue_attr="matched_overlap_l1_25")
    print(f"2. Looser L1<=0.25 (dev m1={sum(c.matched_overlap_l1_25 for c in dev_cases)}): "
          f"dev base={res_l1_25['eq_base']:.6f}, cue={res_l1_25['eq_cue']:.6f}, "
          f"gain={res_l1_25['eq_gain']:+.6f} ({100*res_l1_25['rel_gain']:+.2f}%), beta={res_l1_25['full_beta_cue']:+.5f} | "
          f"later(m1={sum(c.matched_overlap_l1_25 for c in later_cases)}) gain={res_l1_25_later['eq_gain']:+.6f}")

    # 4.3 NON-CAUSAL RETROSPECTIVE DIAGNOSTIC: S19A guy_coda_type exact match.
    res_retro = lodo_score(dev_cases, IDX_BASE10_OV, cue_attr="retro_guy_match", lam=10.0)
    res_retro_later = eval_transfer(res_retro["full_models"], later_cases, IDX_BASE10_OV, cue_attr="retro_guy_match")
    print(f"3. [NON-CAUSAL RETROSPECTIVE] guy_coda_type exact match (dev m1={sum(c.retro_guy_match for c in dev_cases)}): "
          f"dev base={res_retro['eq_base']:.6f}, cue={res_retro['eq_cue']:.6f}, "
          f"gain={res_retro['eq_gain']:+.6f} ({100*res_retro['rel_gain']:+.2f}%), beta={res_retro['full_beta_cue']:+.5f} | "
          f"later(m1={sum(c.retro_guy_match for c in later_cases)}) gain={res_retro_later['eq_gain']:+.6f}")

    # 4.4 Unspaced dev anchors.
    unsp_cases, _ = collect(DEV_PRIMARY, spacing=False)
    res_unsp = lodo_score(unsp_cases, IDX_BASE10_OV, cue_attr="matched_overlap", lam=10.0)
    print(f"4. Unspaced dev anchors (N={len(unsp_cases)}, m1={sum(c.matched_overlap for c in unsp_cases)}): "
          f"base={res_unsp['eq_base']:.6f}, cue={res_unsp['eq_cue']:.6f}, "
          f"gain={res_unsp['eq_gain']:+.6f} ({100*res_unsp['rel_gain']:+.2f}%), beta={res_unsp['full_beta_cue']:+.5f}")

    # 4.5 Ridge lambda grid.
    for lam in (1.0, 10.0, 50.0):
        rl = lodo_score(dev_cases, IDX_BASE10_OV, cue_attr="matched_overlap", lam=lam)
        print(f"5. Ridge lambda={lam:4.1f}: base={rl['eq_base']:.6f}, cue={rl['eq_cue']:.6f}, "
              f"gain={rl['eq_gain']:+.6f} ({100*rl['rel_gain']:+.2f}%), beta={rl['full_beta_cue']:+.5f}")

    # =========================================================================
    # 5. FROZEN PLAN VERDICT (PRIMARY TEST)
    # =========================================================================
    g1 = (primary["eq_gain"] >= 0.005 and primary["rel_gain"] >= 0.01)
    g2 = (pos_folds >= 5 and primary["full_beta_cue"] > 0.0)
    g3 = (jk_min > 0.0)
    g4 = (p_rot_ov < 0.05)
    g5_placebo = (placebo["eq_gain"] < primary["eq_gain"])
    later_mixed = sum(1 for v in later_res["per_date"].values() if v["n_cue1"] >= 1 and v["n_cue0"] >= 1)
    later_m1 = sum(v["n_cue1"] for v in later_res["per_date"].values())
    later_floor = (later_mixed >= 3 and later_m1 >= 15)
    g5_later = (later_res["eq_gain"] > 0.0) if later_floor else True

    if not support_ok:
        verdict = "INCONCLUSIVE (underpowered)"
    elif g1 and g2 and g3 and g4 and g5_placebo and g5_later:
        verdict = "CANDIDATE POSITIVE (exploratory on reused dates)"
    else:
        verdict = "FAILED (retire prediction)"

    print("\n=== FROZEN PLAN VERDICT (PRIMARY TEST) ===")
    print(f"Support floor:   {'PASS' if support_ok else 'FAIL'} (mixed={mixed_dates}/7, m1={tot_m1}, m0={tot_m0})")
    print(f"Gate 1 (gain):   {'PASS' if g1 else 'FAIL'} (gain={primary['eq_gain']:+.6f}, rel={100*primary['rel_gain']:+.2f}%)")
    print(f"Gate 2 (sign+):  {'PASS' if g2 else 'FAIL'} (pos_folds={pos_folds}/7, neg_folds={neg_folds}/7, full_beta={primary['full_beta_cue']:+.6f})")
    print(f"Gate 3 (jk):     {'PASS' if g3 else 'FAIL'} (jk_range=[{jk_min:+.6f}, {jk_max:+.6f}])")
    print(f"Gate 4 (rot):    {'PASS' if g4 else 'FAIL'} (p_rot_ov={p_rot_ov:.4f}, p_rot_all={p_rot_all:.4f})")
    print(f"Gate 5a (plac):  {'PASS' if g5_placebo else 'FAIL'} (placebo_gain={placebo['eq_gain']:+.6f})")
    print(f"Gate 5b (later): {'PASS' if g5_later else 'FAIL'} (later_floor={later_floor} [mixed={later_mixed}, m1={later_m1}], later_gain={later_res['eq_gain']:+.6f})")
    print(f"VERDICT: {verdict}")

    if args.details:
        scored_rows = []
        for c in dev_cases:
            pb, pc = primary["preds"][(c.tag, c.row_id)]
            eb = (c.y_post - pb) ** 2
            ec = (c.y_post - pc) ** 2
            scored_rows.append((eb - ec, c, pb, pc))
        scored_rows.sort(key=lambda x: x[0])
        print("\n=== LARGEST MISSES (matched_overlap hurt most) ===")
        for dg, c, pb, pc in scored_rows[:8]:
            l1_s = f"{c.rep_l1:.3f}" if c.rep_l1 is not None else "—"
            tp_s = f"{c.rep_tempo:.3f}" if c.rep_tempo is not None else "—"
            print(f"  {c.date} {c.tag} row={c.row_id} ov={c.overlap_entry} m={c.matched_overlap} "
                  f"(A_row={c.rep_entry_row_id}, gaps={c.rep_m}, L1={l1_s}, tempo={tp_s}) "
                  f"pre={c.theta_pre:5.1f} post={c.theta_post:5.1f} deg | "
                  f"pred_b={math.expm1(pb):5.1f} pred_c={math.expm1(pc):5.1f} | dSE={dg:+.5f}")
        print("\n=== LARGEST WINS (matched_overlap helped most) ===")
        for dg, c, pb, pc in reversed(scored_rows[-8:]):
            l1_s = f"{c.rep_l1:.3f}" if c.rep_l1 is not None else "—"
            tp_s = f"{c.rep_tempo:.3f}" if c.rep_tempo is not None else "—"
            print(f"  {c.date} {c.tag} row={c.row_id} ov={c.overlap_entry} m={c.matched_overlap} "
                  f"(A_row={c.rep_entry_row_id}, gaps={c.rep_m}, L1={l1_s}, tempo={tp_s}) "
                  f"pre={c.theta_pre:5.1f} post={c.theta_post:5.1f} deg | "
                  f"pred_b={math.expm1(pb):5.1f} pred_c={math.expm1(pc):5.1f} | dSE={dg:+.5f}")


if __name__ == "__main__":
    main()
