"""Iteration 03 (cumulative-arc): Test whether an overlapping companion coda
predicts a larger 5-second cumulative 3D angular path length by the tag wearer.

Implements experiments/overlap-suite/iter03/plan.md using only the Python 3.12
standard library. Reads verified S19A, S01 (role cross-check only), and S06 v2
sensor files from an external input directory ($D).
"""
from __future__ import annotations

import argparse
from array import array
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal, ROUND_FLOOR
from hashlib import sha256
import math
from pathlib import Path
import random
import statistics
import struct
import sys
import time
import zlib

# Pinned SHA-256 digests (files kept external to checkout in $D).
SHA_S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
SHA_S01 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"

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

# W02 release times (seconds); 30 s safety margin applied on load.
W02_RELEASE = {
    "sw061b": 26830, "sw078a": 35600, "sw085a": 34260, "sw090b": 32485,
    "sw106a": 30655, "sw106b": 32175, "sw114b": 23390, "sw119a": 33470, "sw119b": 31620,
}

BASE_NAMES = [
    "prior_arc_5s",      # 0: ln(1 + arc_pre_5s)
    "prior_turn_5s",     # 1: ln(1 + net 5s turn)
    "prior_path_5s",     # 2: ln(1 + peak 5s internal excursion)
    "during_arc_1s",     # 3: ln(1 + arc_during_1s)
    "depth",             # 4: median p over 1s trailing at t_pred
    "vspeed_5s",         # 5: (depth(t_pred) - depth(t_pred - 5)) / 5
    "abs_pitch",         # 6: |mean(pitch)| over 1s trailing at t_pred
    "b_clicks_1s",       # 7: count of B anchor clicks in [t_B1, t_pred]
    "other_calls_15s",   # 8: non-wearer codas in [t_B1 - 15, t_B1 - 0.010]
    "wearer_calls_15s",  # 9: wearer codas in [t_B1 - 15, t_B1 - 0.010]
    "prior_a_clicking",  # 10: 1.0 if prior A coda clicks in [t_B1, t_pred] else 0.0
]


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
    ipi_med: float | None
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
    cue: int
    cue_row_id: int | None
    cue_lag_s: float | None
    ipi_diff_ms: float | None
    y_post: float
    arc_post: float
    y_pre: float
    arc_pre: float
    arc_during: float
    theta_post_net: float
    features: tuple[float, ...]


def floor_dec(x: Decimal) -> int:
    return int(x.to_integral_value(rounding=ROUND_FLOOR))


def check_sha(path: Path, expected: str) -> bytes:
    raw = path.read_bytes()
    got = sha256(raw).hexdigest()
    if got != expected:
        raise ValueError(f"SHA-256 mismatch for {path.name}: got {got}, expected {expected}")
    return raw


def _parse_mat_v5_field(record: bytes):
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
    if name not in (b"fs", b"p", b"pitch", b"head", b"A"):
        return None
    kind, length = struct.unpack_from("<HH", record, pos)
    if length:
        raw = record[pos + 4:pos + 4 + length]
    else:
        length = struct.unpack_from("<I", record, pos + 4)[0]
        raw = record[pos + 8:pos + 8 + length]
    dtype_map = {1: "b", 2: "B", 3: "h", 4: "H", 5: "i", 6: "I", 7: "f", 9: "d"}
    dtype = dtype_map[kind]
    expected_bytes = rows * cols * struct.calcsize("<" + dtype)
    if length != expected_bytes:
        raise ValueError(f"Unexpected byte length for {name!r}: {length} vs {expected_bytes}")
    if name == b"A":
        if cols != 3:
            raise ValueError(f"Unexpected shape for A: {rows}x{cols}")
    else:
        if 1 not in (rows, cols):
            raise ValueError(f"Unexpected shape for {name!r}: {rows}x{cols}")
    vals = array(dtype)
    vals.frombytes(raw)
    if sys.byteorder != "little":
        vals.byteswap()
    return name.decode("ascii"), (rows, cols), vals


def load_sensor(root: Path, tag: str) -> TagSensor:
    _, mat_name, expected_sha = TAG_INFO[tag]
    raw = check_sha(root / "S06" / mat_name, expected_sha)
    if raw[126:128] != b"IM":
        raise ValueError(f"{mat_name}: expected little-endian MATLAB v5 header 'IM'")
    cursor = 128
    found: dict[str, tuple[tuple[int, int], array]] = {}
    while cursor < len(raw):
        kind, count = struct.unpack_from("<II", raw, cursor)
        rec = raw[cursor:cursor + 8 + count]
        if len(rec) != count + 8:
            raise ValueError(f"{mat_name}: truncated MAT element")
        if kind == 15:
            z = zlib.decompressobj()
            rec = z.decompress(rec[8:], 128_000_000)
            if not z.eof:
                raise ValueError(f"{mat_name}: compressed element exceeded buffer")
        parsed = _parse_mat_v5_field(rec)
        if parsed is not None:
            name, shape, vals = parsed
            found[name] = (shape, vals)
        cursor += 8 + count
        if kind != 15 and (count % 8) != 0:
            cursor += 8 - (count % 8)

    fs_vals = list(found.pop("fs")[1])
    if len(fs_vals) != 1 or fs_vals[0] not in (10.0, 12.5):
        raise ValueError(f"{mat_name}: unexpected fs={fs_vals}")
    fs = Decimal("10") if fs_vals[0] == 10.0 else Decimal("12.5")
    n1 = int(fs)
    p = array("d", found["p"][1])
    pitch = array("d", found["pitch"][1])
    head = array("d", found["head"][1])
    n_len = len(p)
    if not (n_len == len(pitch) == len(head) and n_len > 200):
        raise ValueError(f"{mat_name}: mismatched vector lengths")

    # Verify pitch/head units are radians.
    step = max(1, n_len // 5000)
    max_p = max(abs(pitch[i]) for i in range(0, n_len, step) if math.isfinite(pitch[i]))
    max_h = max(abs(head[i]) for i in range(0, n_len, step) if math.isfinite(head[i]))
    if max_p > math.pi / 2 + 0.15 or max_h > math.pi + 0.15:
        raise ValueError(f"{mat_name}: orientation not in radians (max_p={max_p}, max_h={max_h})")

    # Verify accelerometer gravity norm (column-major N x 3).
    if "A" not in found:
        raise ValueError(f"{mat_name}: missing accelerometer field A")
    (a_rows, a_cols), a_vals = found["A"]
    if a_rows != n_len or a_cols != 3:
        raise ValueError(f"{mat_name}: A shape {a_rows}x{a_cols} != {n_len}x3")
    a_norms = []
    for i in range(0, n_len, step):
        ax = a_vals[i]
        ay = a_vals[n_len + i]
        az = a_vals[2 * n_len + i]
        if math.isfinite(ax) and math.isfinite(ay) and math.isfinite(az):
            a_norms.append(math.sqrt(ax * ax + ay * ay + az * az))
    med_a = statistics.median(a_norms)
    if not (0.85 <= med_a <= 1.15):
        raise ValueError(f"{mat_name}: unexpected median ||A|| = {med_a:.4f}")

    p[0] = p[1]
    if tag in W02_RELEASE:
        end_idx = min(n_len, floor_dec(fs * (Decimal(W02_RELEASE[tag]) - Decimal("30"))))
    else:
        end_idx = max(0, n_len - int(math.ceil(float(fs) * 30.0)))
    return TagSensor(tag=tag, fs=fs, n1=n1, end_idx=end_idx, p=p, pitch=pitch, head=head)


def load_s19a(root: Path) -> list[CodaRow]:
    candidates = [
        root / "retagged" / "dswp-2014-2016-retagged-maor-2025.csv",
        root / "S14" / "dswp-2014-2016-retagged-maor-2025.csv",
        root / "retag.csv",
    ]
    path = next((p for p in candidates if p.exists()), None)
    if path is None:
        raise FileNotFoundError("S19A CSV not found under external input dir")
    raw = check_sha(path, SHA_S19A)
    rows: list[CodaRow] = []
    reader = csv.DictReader(raw.decode("utf-8-sig").splitlines())
    for idx, row in enumerate(reader, start=2):
        tag = row["Tag"].strip()
        rec = row["REC"].strip()
        date = DATE_BY_PREFIX[tag[2:5]]
        f_raw = row["Focal"].strip()
        if f_raw in ("1.0", "1"):
            focal = 1
        elif f_raw in ("0.0", "0"):
            focal = 0
        else:
            focal = None
        w_raw = row["Whale"].strip()
        whale = int(float(w_raw)) if w_raw else None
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
        ipis = []
        for k in range(1, 41):
            s = row.get(f"IPI{k}", "").strip()
            if not s:
                continue
            try:
                v = float(s)
            except ValueError:
                continue
            if math.isfinite(v) and 0.0 < v < 65535.0:
                ipis.append(v)
        ipi_med = statistics.median(ipis) if ipis else None
        rows.append(CodaRow(
            row_id=idx, tag=tag, date=date, rec=rec, focal=focal, whale=whale,
            tsto=tsto, nclicks=nclicks, icis=tuple(icis_list),
            clicks=tuple(clicks_list), ipi_med=ipi_med, valid=valid,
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


def trailing_axis_win(sensor: TagSensor, t: Decimal, n_win: int) -> tuple[float, float, float] | None:
    i = floor_dec(sensor.fs * t)
    start = i - n_win + 1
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
    i = floor_dec(sensor.fs * t)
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


def cumulative_arc_deg(
    sensor: TagSensor,
    t_start: Decimal,
    t_end: Decimal,
    step_s: Decimal,
) -> float | None:
    n_steps = int((t_end - t_start) / step_s)
    if step_s * n_steps != (t_end - t_start):
        raise ValueError(f"Window [{t_start}, {t_end}] not an exact multiple of step {step_s}")
    n_win = floor_dec(sensor.fs * step_s)
    if n_win < 1:
        raise ValueError(f"Window sample count < 1 for fs={sensor.fs}, step={step_s}")
    u_prev = trailing_axis_win(sensor, t_start, n_win)
    if u_prev is None:
        return None
    total = 0.0
    for m in range(1, n_steps + 1):
        u_cur = trailing_axis_win(sensor, t_start + step_s * Decimal(m), n_win)
        if u_cur is None:
            return None
        total += axis_angle_deg(u_prev, u_cur)
        u_prev = u_cur
    return total


def extract_tag_cases(
    tag: str,
    rows: list[CodaRow],
    sensor: TagSensor,
    disputed: set[int],
    apply_spacing: bool = True,
    arc_step: Decimal = Decimal("0.5"),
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

            # 1-second trailing controls + net post turn diagnostic.
            u_pre5 = trailing_axis_win(sensor, t_b1 - d5, sensor.n1)
            u_b1 = trailing_axis_win(sensor, t_b1, sensor.n1)
            u_pred = trailing_axis_win(sensor, t_pred, sensor.n1)
            u_post5 = trailing_axis_win(sensor, t_pred + d5, sensor.n1)
            dp_pred = trailing_depth_pitch(sensor, t_pred)
            dp_pred5 = trailing_depth_pitch(sensor, t_pred - d5)
            if None in (u_pre5, u_b1, u_pred, u_post5, dp_pred, dp_pred5):
                counts["excl_coverage"] += 1
                continue

            path_max_deg = 0.0
            path_ok = True
            for m in range(1, 11):
                um = trailing_axis_win(sensor, t_b1 - d05 * Decimal(m), sensor.n1)
                if um is None:
                    path_ok = False
                    break
                ang = axis_angle_deg(um, u_b1)
                if ang > path_max_deg:
                    path_max_deg = ang
            if not path_ok:
                counts["excl_coverage"] += 1
                continue

            # Cumulative arcs (step = 0.5 s primary, or 0.2 s sensitivity).
            arc_pre = cumulative_arc_deg(sensor, t_b1 - d5, t_b1, arc_step)
            arc_during = cumulative_arc_deg(sensor, t_b1, t_pred, arc_step)
            arc_post = cumulative_arc_deg(sensor, t_pred, t_pred + d5, arc_step)
            if None in (arc_pre, arc_during, arc_post):
                counts["excl_coverage"] += 1
                continue

            # Active-exchange coverage guard & overlap cue extraction (strictly <= t_pred).
            other_15s = 0
            wearer_15s = 0
            prior_a_clicking = 0.0
            ambiguous = False
            clean_entries: list[CodaRow] = []
            flagged_echo = False
            b_clicks_obs = [c for c in r.clicks if c <= t_pred]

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
                            bg = [b_clicks_obs[i + 1] - b_clicks_obs[i] for i in range(len(b_clicks_obs) - 1)]
                            same_gaps = all(abs(x - y) <= d002 for x, y in zip(ag, bg))
                        if shared >= 2 or same_gaps:
                            flagged_echo = True
                        else:
                            clean_entries.append(o)

            if other_15s == 0:
                counts["excl_no_active_exchange"] += 1
                continue
            if ambiguous or (not clean_entries and flagged_echo):
                counts["excl_ambiguous_entry"] += 1
                continue

            cue = 1 if clean_entries else 0
            first_entry = clean_entries[0] if clean_entries else None
            ipi_diff = None
            if first_entry is not None and r.ipi_med is not None and first_entry.ipi_med is not None:
                ipi_diff = abs(first_entry.ipi_med - r.ipi_med)

            theta_pre_net = axis_angle_deg(u_pre5, u_b1)
            theta_post_net = axis_angle_deg(u_pred, u_post5)
            depth_pred, abs_pitch_pred = dp_pred
            depth_pred5, _ = dp_pred5
            vspeed_5s = (depth_pred - depth_pred5) / 5.0

            feats = (
                math.log1p(arc_pre),
                math.log1p(theta_pre_net),
                math.log1p(path_max_deg),
                math.log1p(arc_during),
                depth_pred,
                vspeed_5s,
                abs_pitch_pred,
                float(len(b_clicks_obs)),
                float(other_15s),
                float(wearer_15s),
                prior_a_clicking,
            )
            eligible.append((t_b1, AnchorCase(
                tag=tag, date=r.date, rec=rec, row_id=r.row_id,
                t_b1=float(t_b1), t_pred=float(t_pred), cue=cue,
                cue_row_id=first_entry.row_id if first_entry else None,
                cue_lag_s=float(first_entry.tsto - t_b1) if first_entry else None,
                ipi_diff_ms=ipi_diff,
                y_post=math.log1p(arc_post), arc_post=arc_post,
                y_pre=math.log1p(arc_pre), arc_pre=arc_pre,
                arc_during=arc_during, theta_post_net=theta_post_net,
                features=feats,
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
    """Solve Ax = b via Gaussian elimination with partial pivoting."""
    n = len(b)
    m = [row[:] + [b[i]] for i, row in enumerate(a)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(m[r][col]))
        if abs(m[piv][col]) < 1e-15:
            raise ValueError("Singular matrix in linear solver")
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
    """Date-equal-weighted standardized ridge regression (unpenalized intercept)."""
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
    target_attr: str = "y_post",
    cue_override: dict[tuple[str, int], int] | None = None,
    lam: float = 10.0,
) -> dict:
    by_date: dict[str, list[AnchorCase]] = defaultdict(list)
    for c in cases:
        by_date[c.date].append(c)
    dates = sorted(by_date.keys())
    per_date = {}
    preds_all: dict[tuple[str, int], tuple[float, float]] = {}
    fold_betas = {}
    for held in dates:
        train = [c for c in cases if c.date != held]
        test = by_date[held]
        x_tr_b = [[c.features[k] for k in feature_idx] for c in train]
        x_te_b = [[c.features[k] for k in feature_idx] for c in test]
        c_tr = [cue_override[(c.tag, c.row_id)] if cue_override else c.cue for c in train]
        c_te = [cue_override[(c.tag, c.row_id)] if cue_override else c.cue for c in test]
        x_tr_c = [row + [float(cv)] for row, cv in zip(x_tr_b, c_tr)]
        x_te_c = [row + [float(cv)] for row, cv in zip(x_te_b, c_te)]
        y_tr = [getattr(c, target_attr) for c in train]
        y_te = [getattr(c, target_attr) for c in test]
        d_tr = [c.date for c in train]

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
            "n": len(test),
            "n_cue1": sum(c_te),
            "n_cue0": len(test) - sum(c_te),
            "mse_base": mse_b,
            "mse_cue": mse_c,
            "gain": mse_b - mse_c,
            "mae_deg_base": mae_b,
            "mae_deg_cue": mae_c,
            "beta_cue": b_raw,
        }
        for c, pb, pc in zip(test, p_b, p_c):
            preds_all[(c.tag, c.row_id)] = (pb, pc)

    eq_base = sum(v["mse_base"] for v in per_date.values()) / len(per_date)
    eq_cue = sum(v["mse_cue"] for v in per_date.values()) / len(per_date)
    eq_gain = eq_base - eq_cue
    rel_gain = (eq_gain / eq_base) if eq_base > 0 else 0.0

    x_all_b = [[c.features[k] for k in feature_idx] for c in cases]
    c_all = [cue_override[(c.tag, c.row_id)] if cue_override else c.cue for c in cases]
    x_all_c = [row + [float(cv)] for row, cv in zip(x_all_b, c_all)]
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
    target_attr: str = "y_post",
) -> dict:
    m_b, m_c = train_models
    by_date: dict[str, list[AnchorCase]] = defaultdict(list)
    for c in cases:
        by_date[c.date].append(c)
    per_date = {}
    for d, items in sorted(by_date.items()):
        xb = [[c.features[k] for k in feature_idx] for c in items]
        xc = [row + [float(c.cue)] for row, c in zip(xb, items)]
        ys = [getattr(c, target_attr) for c in items]
        pb = predict_ridge(xb, m_b)
        pc = predict_ridge(xc, m_c)
        mse_b = sum((y - p) ** 2 for y, p in zip(ys, pb)) / len(ys)
        mse_c = sum((y - p) ** 2 for y, p in zip(ys, pc)) / len(ys)
        per_date[d] = {
            "n": len(items),
            "n_cue1": sum(c.cue for c in items),
            "n_cue0": sum(1 - c.cue for c in items),
            "mse_base": mse_b,
            "mse_cue": mse_c,
            "gain": mse_b - mse_c,
        }
    if not per_date:
        return {"per_date": {}, "eq_base": math.nan, "eq_cue": math.nan, "eq_gain": math.nan}
    eq_b = sum(v["mse_base"] for v in per_date.values()) / len(per_date)
    eq_c = sum(v["mse_cue"] for v in per_date.values()) / len(per_date)
    return {"per_date": per_date, "eq_base": eq_b, "eq_cue": eq_c, "eq_gain": eq_b - eq_c}


class FastLodoRotator:
    """Precomputed fold design matrices & Gram blocks for exact fast LODO rotations."""

    def __init__(
        self,
        cases: list[AnchorCase],
        feature_idx: list[int],
        target_attr: str = "y_post",
        lam: float = 10.0,
    ) -> None:
        self.lam = lam
        self.p = len(feature_idx)
        self.dim_b = self.p + 1
        self.dim_c = self.p + 2
        # Canonical ordering of cases -> integer index 0..N-1.
        self.cases = list(cases)
        self.key_to_idx = {(c.tag, c.row_id): i for i, c in enumerate(self.cases)}

        # Group indices by tag sorted by (t_b1, row_id) for cyclic shifts.
        by_tag: dict[str, list[int]] = defaultdict(list)
        for i, c in enumerate(self.cases):
            by_tag[c.tag].append(i)
        self.tag_groups: list[tuple[list[int], list[int]]] = []
        for tag in sorted(by_tag.keys()):
            idxs = sorted(by_tag[tag], key=lambda i: (self.cases[i].t_b1, self.cases[i].row_id))
            cues = [self.cases[i].cue for i in idxs]
            self.tag_groups.append((idxs, cues))

        dates = sorted({c.date for c in self.cases})
        self.n_dates = len(dates)
        self.folds = []
        eq_base_sum = 0.0
        for held in dates:
            tr_idx = [i for i, c in enumerate(self.cases) if c.date != held]
            te_idx = [i for i, c in enumerate(self.cases) if c.date == held]
            n_tr = len(tr_idx)
            d_tr = [self.cases[i].date for i in tr_idx]
            d_counts = Counter(d_tr)
            n_tr_dates = len(d_counts)
            ws = [(n_tr / n_tr_dates) / d_counts[d] for d in d_tr]
            w_sum = math.fsum(ws)

            x_tr = [[self.cases[i].features[k] for k in feature_idx] for i in tr_idx]
            x_te = [[self.cases[i].features[k] for k in feature_idx] for i in te_idx]
            y_tr = [getattr(self.cases[i], target_attr) for i in tr_idx]
            y_te = [getattr(self.cases[i], target_attr) for i in te_idx]

            means = [math.fsum(ws[m] * x_tr[m][j] for m in range(n_tr)) / w_sum for j in range(self.p)]
            sds = []
            for j in range(self.p):
                var = math.fsum(ws[m] * (x_tr[m][j] - means[j]) ** 2 for m in range(n_tr)) / w_sum
                sd = math.sqrt(var)
                sds.append(sd if sd > 1e-12 else 0.0)

            wz_tr = []
            wy_tr = [ws[m] * y_tr[m] for m in range(n_tr)]
            sum_wy = math.fsum(wy_tr)
            ata_b = [[0.0] * self.dim_b for _ in range(self.dim_b)]
            aty_b = [0.0] * self.dim_b
            sum_wz = [0.0] * self.dim_b
            for m in range(n_tr):
                w = ws[m]
                z = [1.0] + [((x_tr[m][j] - means[j]) / sds[j]) if sds[j] > 0.0 else 0.0 for j in range(self.p)]
                wz = [w * z[r] for r in range(self.dim_b)]
                wz_tr.append(tuple(wz))
                yi = y_tr[m]
                for r in range(self.dim_b):
                    wzr = wz[r]
                    sum_wz[r] += wzr
                    aty_b[r] += wzr * yi
                    for c in range(r, self.dim_b):
                        ata_b[r][c] += wzr * z[c]
            for r in range(self.dim_b):
                for c in range(r):
                    ata_b[r][c] = ata_b[c][r]
            for j in range(1, self.dim_b):
                ata_b[j][j] += lam

            # Precompute standardized test baseline features and baseline MSE.
            z_te = [
                tuple([1.0] + [((row[j] - means[j]) / sds[j]) if sds[j] > 0.0 else 0.0 for j in range(self.p)])
                for row in x_te
            ]
            beta_b = solve_linear(ata_b, aty_b)
            mse_b = sum(
                (y_te[m] - sum(beta_b[r] * z_te[m][r] for r in range(self.dim_b))) ** 2
                for m in range(len(te_idx))
            ) / len(te_idx)
            eq_base_sum += mse_b

            # Invert ata_b once via columns -> enables O(p^2) exact block-matrix solve per rotation!
            inv_ata_b = []
            for col in range(self.dim_b):
                e = [0.0] * self.dim_b
                e[col] = 1.0
                inv_ata_b.append(solve_linear(ata_b, e))
            # Transpose inv_ata_b so inv_b[r][c] is (A_b^{-1})_{r,c} (symmetric).
            inv_b = [tuple(inv_ata_b[c][r] for c in range(self.dim_b)) for r in range(self.dim_b)]

            self.folds.append((
                tr_idx, te_idx, ws, w_sum, wz_tr, wy_tr, sum_wy, sum_wz,
                beta_b, inv_b, z_te, y_te, mse_b,
            ))
        self.eq_base = eq_base_sum / self.n_dates

    def score_cue_vector(self, cue_vec: list[int]) -> float:
        dim_b = self.dim_b
        lam = self.lam
        eq_cue_sum = 0.0
        for (
            tr_idx, te_idx, ws, w_sum, wz_tr, wy_tr, sum_wy, sum_wz,
            beta_b, inv_b, z_te, y_te, mse_b,
        ) in self.folds:
            # Accumulate sums over indices with cue == 1.
            w1 = 0.0
            wy1 = 0.0
            wz1 = [0.0] * dim_b
            for m, gi in enumerate(tr_idx):
                if cue_vec[gi]:
                    w1 += ws[m]
                    wy1 += wy_tr[m]
                    wzm = wz_tr[m]
                    for r in range(dim_b):
                        wz1[r] += wzm[r]
            m_c = w1 / w_sum
            var_c = m_c * (1.0 - m_c)
            if var_c <= 1e-24:
                eq_cue_sum += mse_b
                continue
            s_c = math.sqrt(var_c)
            inv_sc = 1.0 / s_c
            # Last column u of A_full: u[r] = (wz1[r] - m_c * sum_wz[r]) / s_c
            u = [(wz1[r] - m_c * sum_wz[r]) * inv_sc for r in range(dim_b)]
            d_last = w_sum + lam
            aty_last = (wy1 - m_c * sum_wy) * inv_sc

            # Exact block Schur complement solution for [[A_b, u], [u^T, d_last]] [beta_top; b_c] = [aty_b; aty_last]:
            # Since A_b * beta_b = aty_b, let v = A_b^{-1} u.
            # Then schur = d_last - u^T v, b_c = (aty_last - u^T beta_b) / schur,
            # and beta_top = beta_b - b_c * v.
            v = [sum(inv_b[r][c] * u[c] for c in range(dim_b)) for r in range(dim_b)]
            schur = d_last - sum(u[r] * v[r] for r in range(dim_b))
            ub = sum(u[r] * beta_b[r] for r in range(dim_b))
            b_c = (aty_last - ub) / schur
            beta_top = [beta_b[r] - b_c * v[r] for r in range(dim_b)]

            # Evaluate held-out MSE.
            b_c_scaled = b_c * inv_sc
            b_c_offset = -b_c_scaled * m_c
            se = 0.0
            for m, gi in enumerate(te_idx):
                zm = z_te[m]
                pred = b_c_offset + (b_c_scaled if cue_vec[gi] else 0.0)
                for r in range(dim_b):
                    pred += beta_top[r] * zm[r]
                diff = y_te[m] - pred
                se += diff * diff
            eq_cue_sum += se / len(te_idx)
        return self.eq_base - (eq_cue_sum / self.n_dates)

    def run_rotations(self, obs_gain: float, n_rot: int = 1000, seed: int = 20261222) -> tuple[float, float, float]:
        rng = random.Random(seed)
        n = len(self.cases)
        cue_vec = [0] * n
        gains = []
        ge_count = 0
        for _ in range(n_rot):
            for idxs, cues in self.tag_groups:
                m = len(idxs)
                shift = rng.randrange(1, m) if m > 1 else 0
                for pos, gi in enumerate(idxs):
                    cue_vec[gi] = cues[(pos + shift) % m]
            g = self.score_cue_vector(cue_vec)
            gains.append(g)
            if g >= obs_gain - 1e-15:
                ge_count += 1
        p_rot = (1 + ge_count) / (n_rot + 1)
        gains.sort()
        p95 = gains[int(0.95 * (n_rot - 1))]
        mean_g = sum(gains) / len(gains)
        return p_rot, mean_g, p95


def check_s01_agreement(root: Path, dev_cases: list[AnchorCase], rows_by_id: dict[int, CodaRow]) -> dict:
    s01_path = root / "S01" / "sperm-whale-dialogues.csv"
    if not s01_path.exists():
        return {"available": False}
    raw = check_sha(s01_path, SHA_S01)
    by_tag: dict[str, list[tuple[Decimal, int]]] = defaultdict(list)
    reader = csv.DictReader(raw.decode("utf-8-sig").splitlines())
    for row in reader:
        tag = row["REC"].strip()[:6]
        try:
            tsto = Decimal(row["TsTo"].strip())
            wh = int(Decimal(row["Whale"].strip()))
        except Exception:
            continue
        by_tag[tag].append((tsto, wh))

    d002 = Decimal("0.002")
    matched = role1 = role_other = unmatched = 0
    cue_matched = cue_non1 = cue_role1 = 0
    for c in dev_cases:
        ar = rows_by_id[c.row_id]
        cands = [w for ts, w in by_tag.get(c.tag, ()) if abs(ts - ar.tsto) <= d002]
        if cands:
            matched += 1
            if all(w == 1 for w in cands):
                role1 += 1
            else:
                role_other += 1
        else:
            unmatched += 1
        if c.cue == 1 and c.cue_row_id is not None:
            cr = rows_by_id[c.cue_row_id]
            cc = [w for ts, w in by_tag.get(c.tag, ()) if abs(ts - cr.tsto) <= d002]
            if cc:
                cue_matched += 1
                if all(w != 1 for w in cc):
                    cue_non1 += 1
                else:
                    cue_role1 += 1
    return {
        "available": True,
        "total": len(dev_cases),
        "matched": matched,
        "role1": role1,
        "role_other": role_other,
        "unmatched": unmatched,
        "cue_total": sum(c.cue for c in dev_cases),
        "cue_matched": cue_matched,
        "cue_non1": cue_non1,
        "cue_role1": cue_role1,
    }


def run_selftest() -> None:
    print("=== RUNNING SELF-TESTS (iter03: cumulative-arc) ===")
    # 1. Linear solver accuracy.
    a = [[4.0, 1.0, 0.5], [1.0, 3.0, 0.2], [0.5, 0.2, 2.0]]
    true_x = [1.5, -0.75, 2.25]
    b = [sum(a[i][j] * true_x[j] for j in range(3)) for i in range(3)]
    got_x = solve_linear(a, b)
    err = max(abs(g - t) for g, t in zip(got_x, true_x))
    assert err < 1e-12, f"Linear solver error {err}"
    print(f"[PASS] Linear solver accuracy: max err = {err:.2e}")

    # 2. Zero future sensor leakage (both 10 Hz and 12.5 Hz).
    d = Decimal
    for fs_val, n1_val in [(d("10"), 10), (d("12.5"), 12)]:
        n_samp = 2500
        p = array("d", [5.0 + 0.001 * i for i in range(n_samp)])
        pitch = array("d", [0.1 * math.sin(i / 50.0) for i in range(n_samp)])
        head = array("d", [0.3 * math.cos(i / 70.0) for i in range(n_samp)])
        s_clean = TagSensor("sw_syn", fs_val, n1_val, n_samp - 400, p, pitch, head)
        cutoff = floor_dec(fs_val * d("51.0"))
        p2, pitch2, head2 = array("d", p), array("d", pitch), array("d", head)
        for k in range(cutoff + 1, n_samp):
            p2[k] += 50.0
            pitch2[k] += 0.9
            head2[k] += 1.2
        s_pert = TagSensor("sw_syn", fs_val, n1_val, n_samp - 400, p2, pitch2, head2)
        syn_rows = [
            CodaRow(2, "sw_syn", "2099-01-01", "rec1", 0, 2, d("45.0"), 5, (d("0.2"),) * 4,
                    (d("45.0"), d("45.2"), d("45.4"), d("45.6"), d("45.8")), 3.0, True),
            CodaRow(3, "sw_syn", "2099-01-01", "rec1", 1, 1, d("50.0"), 5, (d("0.2"),) * 4,
                    (d("50.0"), d("50.2"), d("50.4"), d("50.6"), d("50.8")), 4.0, True),
            CodaRow(4, "sw_syn", "2099-01-01", "rec1", 0, 2, d("50.3"), 5, (d("0.15"),) * 4,
                    (d("50.3"), d("50.45"), d("50.6"), d("50.75"), d("50.9")), 3.0, True),
        ]
        c_clean, _ = extract_tag_cases("sw_syn", syn_rows, s_clean, set())
        c_pert, _ = extract_tag_cases("sw_syn", syn_rows, s_pert, set())
        assert len(c_clean) == 1 and len(c_pert) == 1
        assert c_clean[0].features == c_pert[0].features, f"Future sensor leakage at fs={fs_val}!"
        assert c_clean[0].cue == c_pert[0].cue == 1
        assert c_clean[0].y_post != c_pert[0].y_post
    print("[PASS] Zero future sensor leakage verified bit-for-bit at 10 Hz and 12.5 Hz")

    # 3. Turn-and-return cumulative arc vs net turn test.
    fs_val = d("10")
    n_samp = 2000
    p_tr = array("d", [10.0] * n_samp)
    pitch_tr = array("d", [0.0] * n_samp)
    head_tr = array("d", [0.0] * n_samp)
    # Between t=51.0 (k=510) and t=53.5 (k=535): ramp heading from 0 to +45 deg,
    # hold at +45 deg for 0.5 s (k=530..535), then ramp back to 0 deg by t=56.0 (k=560) and settle.
    # Use piecewise constant 0.5 s blocks so trailing 0.5 s average equals exact step heading.
    block_deg = [0.0, 15.0, 30.0, 45.0, 45.0, 45.0, 30.0, 15.0, 0.0, 0.0, 0.0]
    for m, deg in enumerate(block_deg):
        rad = math.radians(deg)
        # m=0 covers k=506..510 (ending at t=51.0), m=1 covers 511..515, ..., m=10 covers 556..560 (ending at t=56.0)
        for k in range(506 + 5 * m, 511 + 5 * m):
            head_tr[k] = rad
    s_tr = TagSensor("sw_tr", fs_val, 10, n_samp - 300, p_tr, pitch_tr, head_tr)
    arc_val = cumulative_arc_deg(s_tr, d("51.0"), d("56.0"), d("0.5"))
    u0 = trailing_axis_win(s_tr, d("51.0"), 10)
    u5 = trailing_axis_win(s_tr, d("56.0"), 10)
    net_val = axis_angle_deg(u0, u5)
    assert abs(net_val) < 1e-9, f"Expected ~0 deg net turn, got {net_val}"
    assert abs(arc_val - 90.0) < 1e-9, f"Expected 90.0 deg cumulative arc, got {arc_val}"
    print(f"[PASS] Turn-and-return geometry: net={net_val:.2f} deg, cumulative_arc={arc_val:.2f} deg")

    # 4. Synthetic planted positive recovery + fast rotator exact parity vs naive LODO + shared-state null.
    def make_synthetic(planted_deg: float, shared_confound: float, seed: int) -> list[AnchorCase]:
        r = random.Random(seed)
        out = []
        for d_i in range(7):
            date = f"2099-01-{d_i + 1:02d}"
            tag = f"sw99{d_i}"
            for k in range(50):
                state = r.gauss(0.0, 1.0)
                prob_cue = 1.0 / (1.0 + math.exp(-(shared_confound * state - 0.3)))
                cue = 1 if r.random() < prob_cue else 0
                arc_pre = max(1.0, 20.0 + 8.0 * shared_confound * state + r.gauss(0.0, 4.0))
                net_pre = max(0.5, 0.5 * arc_pre + r.gauss(0.0, 2.0))
                arc_dur = max(0.5, 4.0 + 1.5 * shared_confound * state + r.gauss(0.0, 1.0))
                arc_post = max(1.0, 20.0 + 8.0 * shared_confound * state + planted_deg * cue + r.gauss(0.0, 4.0))
                feats = (
                    math.log1p(arc_pre),
                    math.log1p(net_pre),
                    math.log1p(net_pre * 1.2),
                    math.log1p(arc_dur),
                    15.0 + 5.0 * r.gauss(0, 1),
                    r.gauss(0, 0.3),
                    abs(r.gauss(0, 0.3)),
                    5.0,
                    float(max(1, int(3 + shared_confound * state))),
                    2.0,
                    0.0,
                )
                out.append(AnchorCase(
                    tag=tag, date=date, rec="r1", row_id=k + 2,
                    t_b1=10.0 * k, t_pred=10.0 * k + 1.0, cue=cue,
                    cue_row_id=None, cue_lag_s=0.3 if cue else None, ipi_diff_ms=None,
                    y_post=math.log1p(arc_post), arc_post=arc_post,
                    y_pre=math.log1p(arc_pre), arc_pre=arc_pre,
                    arc_during=arc_dur, theta_post_net=0.4 * arc_post,
                    features=feats,
                ))
        return out

    idx_all = list(range(len(BASE_NAMES)))
    syn_pos = make_synthetic(planted_deg=15.0, shared_confound=0.5, seed=101)
    res_pos = lodo_score(syn_pos, idx_all)
    rotator = FastLodoRotator(syn_pos, idx_all)
    obs_fast = rotator.score_cue_vector([c.cue for c in syn_pos])
    assert abs(obs_fast - res_pos["eq_gain"]) < 1e-12, f"Fast rotator mismatch: {obs_fast} vs {res_pos['eq_gain']}"
    # Check 15 random shifts against naive lodo_score.
    rng_chk = random.Random(777)
    max_diff = 0.0
    for _ in range(15):
        cue_vec = [0] * len(syn_pos)
        override = {}
        for idxs, cues in rotator.tag_groups:
            sh = rng_chk.randrange(1, len(idxs))
            for pos, gi in enumerate(idxs):
                val = cues[(pos + sh) % len(idxs)]
                cue_vec[gi] = val
                override[(syn_pos[gi].tag, syn_pos[gi].row_id)] = val
        g_fast = rotator.score_cue_vector(cue_vec)
        g_naive = lodo_score(syn_pos, idx_all, cue_override=override)["eq_gain"]
        max_diff = max(max_diff, abs(g_fast - g_naive))
    assert max_diff < 1e-12, f"Fast vs naive rotation max diff = {max_diff}"
    print(f"[PASS] Fast Schur-complement rotator exact parity: max diff = {max_diff:.2e}")

    p_rot_pos, _, _ = rotator.run_rotations(res_pos["eq_gain"], n_rot=200, seed=102)
    pos_folds = sum(1 for b in res_pos["fold_betas"].values() if b > 0)
    assert res_pos["eq_gain"] > 0.005 and pos_folds == 7 and p_rot_pos < 0.05, (
        f"Planted positive failed: gain={res_pos['eq_gain']}, folds={pos_folds}, p={p_rot_pos}"
    )
    print(f"[PASS] Synthetic planted +15 deg arc: gain={res_pos['eq_gain']:+.5f}, folds={pos_folds}/7, p_rot={p_rot_pos:.4f}")

    syn_null = make_synthetic(planted_deg=0.0, shared_confound=1.5, seed=201)
    res_null = lodo_score(syn_null, idx_all)
    rot_null = FastLodoRotator(syn_null, idx_all)
    p_rot_null, _, _ = rot_null.run_rotations(res_null["eq_gain"], n_rot=200, seed=202)
    assert res_null["eq_gain"] < 0.005 or p_rot_null >= 0.05, (
        f"Shared-state null false positive: gain={res_null['eq_gain']}, p={p_rot_null}"
    )
    print(f"[PASS] Synthetic shared-state null: gain={res_null['eq_gain']:+.5f}, p_rot={p_rot_null:.4f}")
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


def main() -> None:
    ap = argparse.ArgumentParser(description="Score iter03 cumulative-arc overlap forecast.")
    ap.add_argument("input_dir", nargs="?", type=Path, help="External input directory ($D)")
    ap.add_argument("--selftest", action="store_true", help="Run synthetic and leakage self-tests")
    ap.add_argument("--details", action="store_true", help="Print per-case extreme wins/misses and summaries")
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
    for k, v in sorted(pair_counts.items()):
        if v > 0:
            print(f"  disputed pair {k}: {v} double-Focal=1 matches")

    sensors: dict[str, TagSensor] = {}
    all_tags = sorted(set(DEV_PRIMARY + DEV_ALT + LATER_PRIMARY + LATER_ALT))
    for t in all_tags:
        sensors[t] = load_sensor(root, t)

    def collect(
        tag_list: list[str],
        spacing: bool = True,
        arc_step: Decimal = Decimal("0.5"),
    ) -> tuple[list[AnchorCase], dict[str, Counter]]:
        out = []
        cnts = {}
        for t in tag_list:
            cs, cnt = extract_tag_cases(t, rows, sensors[t], disputed, apply_spacing=spacing, arc_step=arc_step)
            out.extend(cs)
            cnts[t] = cnt
        return out, cnts

    dev_cases, dev_cnts = collect(DEV_PRIMARY, spacing=True, arc_step=Decimal("0.5"))
    print("\n=== DEVELOPMENT PRIMARY EXCLUSIONS (7 dates) ===")
    print(f"{'Tag':7s} {'All':>5s} {'BlkF':>5s} {'Wear':>5s} {'Short':>5s} {'Disp':>5s} {'Cov':>5s} {'NoEx':>5s} {'Amb':>5s} {'Spac':>5s} {'Kept':>5s} {'Cue1':>5s} {'Cue0':>5s}")
    tot = Counter()
    for t in DEV_PRIMARY:
        c = dev_cnts[t]
        cs = [x for x in dev_cases if x.tag == t]
        c1 = sum(x.cue for x in cs)
        c0 = len(cs) - c1
        print(f"{t:7s} {c['all_rows']:5d} {c['blank_focal_rows']:5d} {c['wearer_rows']:5d} "
              f"{c['excl_short_or_invalid']:5d} {c['excl_disputed_credit']:5d} {c['excl_coverage']:5d} "
              f"{c['excl_no_active_exchange']:5d} {c['excl_ambiguous_entry']:5d} {c['excl_spacing_5s']:5d} "
              f"{c['kept']:5d} {c1:5d} {c0:5d}")
        tot.update(c)
    tot_c1 = sum(x.cue for x in dev_cases)
    tot_c0 = len(dev_cases) - tot_c1
    print(f"{'TOTAL':7s} {tot['all_rows']:5d} {tot['blank_focal_rows']:5d} {tot['wearer_rows']:5d} "
          f"{tot['excl_short_or_invalid']:5d} {tot['excl_disputed_credit']:5d} {tot['excl_coverage']:5d} "
          f"{tot['excl_no_active_exchange']:5d} {tot['excl_ambiguous_entry']:5d} {tot['excl_spacing_5s']:5d} "
          f"{tot['kept']:5d} {tot_c1:5d} {tot_c0:5d}")

    mixed_dates = sum(
        1 for d in {c.date for c in dev_cases}
        if sum(c.cue for c in dev_cases if c.date == d) >= 3
        and sum(1 - c.cue for c in dev_cases if c.date == d) >= 3
    )
    support_ok = (mixed_dates >= 4 and tot_c1 >= 30 and tot_c0 >= 30)
    print(f"\nSupport check: mixed_dates(>=[3,3])={mixed_dates}/7 (need >=4), cue1={tot_c1} (>=30), cue0={tot_c0} (>=30) -> {'PASS' if support_ok else 'UNDERPOWERED'}")

    rows_by_id = {r.row_id: r for r in rows}
    s01_chk = check_s01_agreement(root, dev_cases, rows_by_id)
    if s01_chk.get("available"):
        print(f"S01 role check on dev anchors: matched={s01_chk['matched']}/{s01_chk['total']}, "
              f"S01_Whale=1: {s01_chk['role1']}, S01_Whale!=1: {s01_chk['role_other']}, unmatched: {s01_chk['unmatched']}")
        print(f"S01 role check on dev cue=1 A_rows: matched={s01_chk['cue_matched']}/{s01_chk['cue_total']}, "
              f"S01_Whale!=1: {s01_chk['cue_non1']}, S01_Whale==1: {s01_chk['cue_role1']}")

    # Descriptive raw cumulative arc summaries.
    for label, subset in [("cue=1 (overlap entry)", [c for c in dev_cases if c.cue == 1]),
                          ("cue=0 (non-overlap)", [c for c in dev_cases if c.cue == 0])]:
        if subset:
            m_pre = statistics.mean(c.arc_pre for c in subset)
            med_pre = statistics.median(c.arc_pre for c in subset)
            m_dur = statistics.mean(c.arc_during for c in subset)
            m_post = statistics.mean(c.arc_post for c in subset)
            med_post = statistics.median(c.arc_post for c in subset)
            m_net = statistics.mean(c.theta_post_net for c in subset)
            print(f"Raw {label:22s} (n={len(subset):3d}): arc_pre_5s mean={m_pre:6.2f} deg (med={med_pre:5.2f}), "
                  f"arc_dur_1s mean={m_dur:5.2f} deg, arc_post_5s mean={m_post:6.2f} deg (med={med_post:5.2f}), "
                  f"net_post mean={m_net:5.2f} deg")

    # Primary LODO score.
    idx_all = list(range(len(BASE_NAMES)))
    primary = lodo_score(dev_cases, idx_all, lam=10.0)
    print_table("PRIMARY DEVELOPMENT LODO (cumulative-arc, 0.5s step, lambda=10.0)", primary)
    pos_folds = sum(1 for b in primary["fold_betas"].values() if b > 0)
    print(f"Positive beta_cue folds: {pos_folds}/{len(primary['fold_betas'])}")

    eq_mae_b = sum(v["mae_deg_base"] for v in primary["per_date"].values()) / len(primary["per_date"])
    eq_mae_c = sum(v["mae_deg_cue"] for v in primary["per_date"].values()) / len(primary["per_date"])
    print(f"Equal-date raw-degree MAE: base={eq_mae_b:.4f} deg, cue={eq_mae_c:.4f} deg, saving={eq_mae_b - eq_mae_c:+.4f} deg")

    # Delete-one-date jackknife.
    print("\n--- DELETE-ONE-DATE JACKKNIFE (refit without omitted date) ---")
    jk_gains = []
    for drop_d in sorted({c.date for c in dev_cases}):
        sub = [c for c in dev_cases if c.date != drop_d]
        r_jk = lodo_score(sub, idx_all, lam=10.0)
        jk_gains.append((drop_d, r_jk["eq_gain"]))
        print(f"  omit {drop_d}: eq_gain = {r_jk['eq_gain']:+.6f} (base={r_jk['eq_base']:.6f}, cue={r_jk['eq_cue']:.6f})")
    jk_min = min(g for _, g in jk_gains)
    jk_max = max(g for _, g in jk_gains)
    print(f"Jackknife gain range: [{jk_min:+.6f}, {jk_max:+.6f}]")

    # Fast exact within-tag cyclic rotation control.
    t0 = time.monotonic()
    rotator = FastLodoRotator(dev_cases, idx_all, lam=10.0)
    p_rot, rot_mean, rot_p95 = rotator.run_rotations(primary["eq_gain"], n_rot=args.rotations, seed=20261222)
    rot_sec = time.monotonic() - t0
    print(f"\n--- WITHIN-TAG CYCLIC ROTATION ({args.rotations} draws, {rot_sec:.2f}s) ---")
    print(f"Observed gain={primary['eq_gain']:+.6f}, rot_mean={rot_mean:+.6f}, rot_p95={rot_p95:+.6f}, one-sided p_rot={p_rot:.4f}")

    # Pre-cue placebo (target = ln(1 + arc_pre_5s), 7 non-angular features + cue).
    idx_placebo = [4, 5, 6, 7, 8, 9, 10]
    placebo = lodo_score(dev_cases, idx_placebo, target_attr="y_pre", lam=10.0)
    print_table("PRE-CUE PLACEBO (target = ln(1 + arc_pre_5s))", placebo)

    # Held-out later dates (frozen full dev model evaluated once).
    later_cases, later_cnts = collect(LATER_PRIMARY, spacing=True, arc_step=Decimal("0.5"))
    print("\n=== LATER PRIMARY EXCLUSIONS (7 later dates) ===")
    print(f"{'Tag':7s} {'All':>5s} {'BlkF':>5s} {'Wear':>5s} {'Short':>5s} {'Disp':>5s} {'Cov':>5s} {'NoEx':>5s} {'Amb':>5s} {'Spac':>5s} {'Kept':>5s} {'Cue1':>5s} {'Cue0':>5s}")
    for t in LATER_PRIMARY:
        c = later_cnts[t]
        cs = [x for x in later_cases if x.tag == t]
        c1 = sum(x.cue for x in cs)
        print(f"{t:7s} {c['all_rows']:5d} {c['blank_focal_rows']:5d} {c['wearer_rows']:5d} "
              f"{c['excl_short_or_invalid']:5d} {c['excl_disputed_credit']:5d} {c['excl_coverage']:5d} "
              f"{c['excl_no_active_exchange']:5d} {c['excl_ambiguous_entry']:5d} {c['excl_spacing_5s']:5d} "
              f"{c['kept']:5d} {c1:5d} {len(cs) - c1:5d}")
    later_res = eval_transfer(primary["full_models"], later_cases, idx_all)
    print_table("HELD-OUT LATER DATES (frozen 7-date dev model)", later_res)

    # Planned sensitivities.
    print("\n=== PLANNED SENSITIVITIES ===")
    # 1. Alternate dev/later tags.
    alt_cases, _ = collect(DEV_ALT, spacing=True, arc_step=Decimal("0.5"))
    res_alt = lodo_score(alt_cases, idx_all, lam=10.0)
    print(f"1a. Alternate dev tags (n={len(alt_cases)}, c1={sum(c.cue for c in alt_cases)}): "
          f"base={res_alt['eq_base']:.6f}, cue={res_alt['eq_cue']:.6f}, gain={res_alt['eq_gain']:+.6f}, beta={res_alt['full_beta_cue']:+.5f}")
    later_alt_cases, _ = collect(LATER_ALT, spacing=True, arc_step=Decimal("0.5"))
    res_later_alt = eval_transfer(primary["full_models"], later_alt_cases, idx_all)
    print(f"1b. Alternate later tags (n={len(later_alt_cases)}, c1={sum(c.cue for c in later_alt_cases)}): "
          f"base={res_later_alt['eq_base']:.6f}, cue={res_later_alt['eq_cue']:.6f}, gain={res_later_alt['eq_gain']:+.6f}")

    # 2. Finer 0.2 s step arc.
    dev_02, _ = collect(DEV_PRIMARY, spacing=True, arc_step=Decimal("0.2"))
    res_02 = lodo_score(dev_02, idx_all, lam=10.0)
    later_02, _ = collect(LATER_PRIMARY, spacing=True, arc_step=Decimal("0.2"))
    res_later_02 = eval_transfer(res_02["full_models"], later_02, idx_all)
    print(f"2a. Finer 0.2s step dev LODO (n={len(dev_02)}, c1={sum(c.cue for c in dev_02)}): "
          f"base={res_02['eq_base']:.6f}, cue={res_02['eq_cue']:.6f}, gain={res_02['eq_gain']:+.6f}, beta={res_02['full_beta_cue']:+.5f}")
    print(f"2b. Finer 0.2s step later transfer (n={len(later_02)}, c1={sum(c.cue for c in later_02)}): "
          f"base={res_later_02['eq_base']:.6f}, cue={res_later_02['eq_cue']:.6f}, gain={res_later_02['eq_gain']:+.6f}")

    # 3. Settled wearers (arc_pre_5s <= 20 deg).
    settled = [c for c in dev_cases if c.arc_pre <= 20.0]
    if len({c.date for c in settled}) >= 2:
        res_set = lodo_score(settled, idx_all, lam=10.0)
        print(f"3.  Settled wearers (arc_pre<=20 deg, n={len(settled)}, c1={sum(c.cue for c in settled)}): "
              f"base={res_set['eq_base']:.6f}, cue={res_set['eq_cue']:.6f}, gain={res_set['eq_gain']:+.6f}, beta={res_set['full_beta_cue']:+.5f}")

    # 4. IPI-verified distinct callers (|dIPI| >= 0.15 ms).
    ipi_sub = [c for c in dev_cases if c.cue == 0 or (c.ipi_diff_ms is not None and c.ipi_diff_ms >= 0.15)]
    if len({c.date for c in ipi_sub}) >= 2:
        res_ipi = lodo_score(ipi_sub, idx_all, lam=10.0)
        print(f"4.  IPI-verified cue=1 (|dIPI|>=0.15 ms, n={len(ipi_sub)}, c1={sum(c.cue for c in ipi_sub)}): "
              f"base={res_ipi['eq_base']:.6f}, cue={res_ipi['eq_cue']:.6f}, gain={res_ipi['eq_gain']:+.6f}, beta={res_ipi['full_beta_cue']:+.5f}")

    # 5. Unspaced anchors.
    unspaced_cases, _ = collect(DEV_PRIMARY, spacing=False, arc_step=Decimal("0.5"))
    res_unsp = lodo_score(unspaced_cases, idx_all, lam=10.0)
    print(f"5.  Unspaced dev anchors (n={len(unspaced_cases)}, c1={sum(c.cue for c in unspaced_cases)}): "
          f"base={res_unsp['eq_base']:.6f}, cue={res_unsp['eq_cue']:.6f}, gain={res_unsp['eq_gain']:+.6f}, beta={res_unsp['full_beta_cue']:+.5f}")

    # 6. Ridge lambda grid.
    for lam in (1.0, 10.0, 50.0):
        rl = lodo_score(dev_cases, idx_all, lam=lam)
        print(f"6.  Ridge lambda={lam:4.1f}: base={rl['eq_base']:.6f}, cue={rl['eq_cue']:.6f}, gain={rl['eq_gain']:+.6f}, beta={rl['full_beta_cue']:+.5f}")

    # 7. Pre-B1-only baseline (drop during_arc_1s) + direct immediate arc target.
    idx_nob1 = [0, 1, 2, 4, 5, 6, 7, 8, 9, 10]
    res_nob1 = lodo_score(dev_cases, idx_nob1, lam=10.0)
    print(f"7a. Pre-B1 baseline (drop during_arc_1s): base={res_nob1['eq_base']:.6f}, cue={res_nob1['eq_cue']:.6f}, "
          f"gain={res_nob1['eq_gain']:+.6f}, beta={res_nob1['full_beta_cue']:+.5f}")
    dur_cases = [AnchorCase(**{**c.__dict__, "y_post": math.log1p(c.arc_during)}) for c in dev_cases]
    res_dur = lodo_score(dur_cases, idx_nob1, lam=10.0)
    print(f"7b. Immediate arc target [t_B1, t_pred]: base={res_dur['eq_base']:.6f}, cue={res_dur['eq_cue']:.6f}, "
          f"gain={res_dur['eq_gain']:+.6f}, beta={res_dur['full_beta_cue']:+.5f}")

    # 8. Strict clean entry (prior_a_clicking == 0).
    clean_only = [c for c in dev_cases if c.features[10] == 0.0]
    if len({c.date for c in clean_only}) >= 2:
        res_cln = lodo_score(clean_only, [0, 1, 2, 3, 4, 5, 6, 7, 8, 9], lam=10.0)
        print(f"8.  Strict clean entry (prior_a_clicking=0, n={len(clean_only)}, c1={sum(c.cue for c in clean_only)}): "
              f"base={res_cln['eq_base']:.6f}, cue={res_cln['eq_cue']:.6f}, gain={res_cln['eq_gain']:+.6f}, beta={res_cln['full_beta_cue']:+.5f}")

    # Verdict evaluation against frozen plan gates.
    g1 = (primary["eq_gain"] >= 0.005 and primary["rel_gain"] >= 0.01)
    g2 = (pos_folds >= 5 and primary["full_beta_cue"] > 0.0)
    g3 = (jk_min > 0.0)
    g4 = (p_rot < 0.05)
    g5_placebo = (placebo["eq_gain"] < primary["eq_gain"])
    later_mixed = sum(1 for v in later_res["per_date"].values() if v["n_cue1"] >= 1 and v["n_cue0"] >= 1)
    later_c1 = sum(v["n_cue1"] for v in later_res["per_date"].values())
    later_floor = (later_mixed >= 3 and later_c1 >= 15)
    g5_later = (later_res["eq_gain"] > 0.0) if later_floor else True

    if not support_ok:
        verdict = "INCONCLUSIVE (underpowered)"
    elif g1 and g2 and g3 and g4 and g5_placebo and g5_later:
        verdict = "CANDIDATE POSITIVE (exploratory on reused dates)"
    else:
        verdict = "FAILED (retire prediction)"

    print("\n=== FROZEN PLAN VERDICT ===")
    print(f"Support floor:   {'PASS' if support_ok else 'FAIL'}")
    print(f"Gate 1 (gain):   {'PASS' if g1 else 'FAIL'} (gain={primary['eq_gain']:+.6f}, rel={100*primary['rel_gain']:+.2f}%)")
    print(f"Gate 2 (sign):   {'PASS' if g2 else 'FAIL'} (pos_folds={pos_folds}/7, full_beta={primary['full_beta_cue']:+.6f})")
    print(f"Gate 3 (jk):     {'PASS' if g3 else 'FAIL'} (min_jk_gain={jk_min:+.6f})")
    print(f"Gate 4 (rot):    {'PASS' if g4 else 'FAIL'} (p_rot={p_rot:.4f})")
    print(f"Gate 5a (plac):  {'PASS' if g5_placebo else 'FAIL'} (placebo_gain={placebo['eq_gain']:+.6f})")
    print(f"Gate 5b (later): {'PASS' if g5_later else 'FAIL'} (later_floor={later_floor}, later_gain={later_res['eq_gain']:+.6f})")
    print(f"VERDICT: {verdict}")

    if args.details:
        scored_rows = []
        for c in dev_cases:
            pb, pc = primary["preds"][(c.tag, c.row_id)]
            eb = (c.y_post - pb) ** 2
            ec = (c.y_post - pc) ** 2
            scored_rows.append((eb - ec, c, pb, pc))
        scored_rows.sort(key=lambda x: x[0])
        print("\n=== LARGEST MISSES (cue hurt most) ===")
        for dg, c, pb, pc in scored_rows[:8]:
            print(f"  {c.date} {c.tag} row={c.row_id} cue={c.cue} (A_row={c.cue_row_id}) "
                  f"arc_pre={c.arc_pre:5.1f} arc_post={c.arc_post:5.1f} net_post={c.theta_post_net:5.1f} deg | "
                  f"pred_b={math.expm1(pb):5.1f} pred_c={math.expm1(pc):5.1f} | dSE={dg:+.5f}")
        print("\n=== LARGEST WINS (cue helped most) ===")
        for dg, c, pb, pc in reversed(scored_rows[-8:]):
            print(f"  {c.date} {c.tag} row={c.row_id} cue={c.cue} (A_row={c.cue_row_id}) "
                  f"arc_pre={c.arc_pre:5.1f} arc_post={c.arc_post:5.1f} net_post={c.theta_post_net:5.1f} deg | "
                  f"pred_b={math.expm1(pb):5.1f} pred_c={math.expm1(pc):5.1f} | dSE={dg:+.5f}")


if __name__ == "__main__":
    main()
