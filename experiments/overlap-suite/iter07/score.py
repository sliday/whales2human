"""Iteration 07 (vertical-shift): Test whether an overlapping companion coda
predicts a 10-second vertical movement response by the tag wearer.

Implements the frozen plan in experiments/overlap-suite/iter07/plan.md using
only the Python 3.12 standard library. Reads S19A, S01 (focal cross-check only),
and S06 v2 MAT v5 sensor files from an external input directory ($D) after
verifying pinned SHA-256 digests.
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
import time
import zlib

# Pinned SHA-256 digests (files kept external to the repository in $D).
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

W02_RELEASE = {
    "sw061b": 26830, "sw078a": 35600, "sw085a": 34260, "sw090b": 32485,
    "sw106a": 30655, "sw106b": 32175, "sw114b": 23390, "sw119a": 33470, "sw119b": 31620,
}

BASE_NAMES = [
    "depth_pred",
    "vspeed_pre_5s",
    "vspeed_pre_10s",
    "vspeed_during_1s",
    "mean_pitch",
    "abs_pitch",
    "prior_turn_5s",
    "b_clicks_1s",
    "other_calls_15s",
    "wearer_calls_15s",
    "prior_a_clicking",
]
PLACEBO_IDX = [0, 4, 5, 6, 7, 8, 9, 10]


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
    y_dz: float          # primary: depth(t_pred + 10) - depth(t_pred) (m)
    y_dv: float          # secondary: ln(0.05 + |vspeed_post_10s - vspeed_pre_5s|)
    dv_raw: float        # |vspeed_post_10s - vspeed_pre_5s| (m/s)
    vspeed_post_10s: float
    y_dz_pre: float      # pre-cue placebo for Y_dz: depth(t_B1) - depth(t_B1 - 10)
    y_dv_pre: float      # pre-cue placebo for Y_dv: ln(0.05 + |vs(tB1-5->tB1) - vs(tB1-10->tB1-5)|)
    features: tuple[float, ...]


def check_sha(path: Path, expected: str) -> bytes:
    raw = path.read_bytes()
    got = sha256(raw).hexdigest()
    if got != expected:
        raise ValueError(f"SHA-256 mismatch for {path.name}: got {got}, expected {expected}")
    return raw


def _parse_mat_v5_array(record: bytes):
    """Parse numeric MATLAB v5 miMATRIX record for fs, p, pitch, head, A."""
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
        raise ValueError(f"Byte length mismatch for {name!r}: {length} != {expected_bytes}")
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
            raise ValueError(f"{mat_name}: truncated element")
        if kind == 15:
            z = zlib.decompressobj()
            rec = z.decompress(rec[8:], 128_000_000)
            if not z.eof:
                raise ValueError(f"{mat_name}: compressed element exceeded buffer")
        parsed = _parse_mat_v5_array(rec)
        if parsed is not None:
            name, shape, vals = parsed
            found[name] = (shape, vals)
        cursor += 8 + count

    fs_vals = list(found["fs"][1])
    if len(fs_vals) != 1 or fs_vals[0] not in (10.0, 12.5):
        raise ValueError(f"{mat_name}: unexpected fs={fs_vals}")
    fs = Decimal("10") if fs_vals[0] == 10.0 else Decimal("12.5")
    n1 = int(fs)

    for nm in ("p", "pitch", "head"):
        shp = found[nm][0]
        if 1 not in shp:
            raise ValueError(f"{mat_name}: {nm} not a 1D vector ({shp})")
    p = array("d", found["p"][1])
    pitch = array("d", found["pitch"][1])
    head = array("d", found["head"][1])
    n_len = len(p)
    if not (n_len == len(pitch) == len(head) and n_len > 200):
        raise ValueError(f"{mat_name}: mismatched vector lengths")

    # Verify pitch/head in radians.
    step = max(1, n_len // 5000)
    max_p = max(abs(pitch[i]) for i in range(0, n_len, step) if math.isfinite(pitch[i]))
    max_h = max(abs(head[i]) for i in range(0, n_len, step) if math.isfinite(head[i]))
    if max_p > math.pi / 2 + 0.15 or max_h > math.pi + 0.15:
        raise ValueError(f"{mat_name}: orientation not in radians (max_p={max_p}, max_h={max_h})")

    # Verify accelerometer A is N x 3 column-major and median(||A||) in [0.85, 1.15].
    if "A" not in found:
        raise ValueError(f"{mat_name}: missing accelerometer matrix A")
    a_shape, a_vals = found["A"]
    if a_shape != (n_len, 3):
        raise ValueError(f"{mat_name}: unexpected A shape {a_shape}, expected ({n_len}, 3)")
    a_step = max(1, n_len // 10000)
    norms = []
    n2 = 2 * n_len
    for i in range(0, n_len, a_step):
        ax, ay, az = a_vals[i], a_vals[i + n_len], a_vals[i + n2]
        if math.isfinite(ax) and math.isfinite(ay) and math.isfinite(az):
            norms.append(math.sqrt(ax * ax + ay * ay + az * az))
    med_norm = statistics.median(norms)
    if not (0.85 <= med_norm <= 1.15):
        raise ValueError(f"{mat_name}: median(||A||)={med_norm:.4f} outside [0.85, 1.15]")

    p[0] = p[1]
    if tag in W02_RELEASE:
        end_idx = min(n_len, int(math.floor(fs * (Decimal(W02_RELEASE[tag]) - Decimal("30")))))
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
        raise FileNotFoundError("S19A CSV not found under input directory")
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


def trailing_depth(sensor: TagSensor, t: Decimal) -> float:
    i = int(math.floor(sensor.fs * t))
    start = i - sensor.n1 + 1
    ps = [sensor.p[k] for k in range(start, i + 1)]
    return statistics.median(ps)


def trailing_mean_pitch(sensor: TagSensor, t: Decimal) -> float:
    i = int(math.floor(sensor.fs * t))
    start = i - sensor.n1 + 1
    return math.fsum(sensor.pitch[k] for k in range(start, i + 1)) / sensor.n1


def trailing_axis(sensor: TagSensor, t: Decimal) -> tuple[float, float, float] | None:
    i = int(math.floor(sensor.fs * t))
    start = i - sensor.n1 + 1
    sx = sy = sz = 0.0
    pitch = sensor.pitch
    head = sensor.head
    for k in range(start, i + 1):
        pk = pitch[k]
        hk = head[k]
        cp = math.cos(pk)
        sx += cp * math.cos(hk)
        sy += cp * math.sin(hk)
        sz -= math.sin(pk)
    norm = math.sqrt(sx * sx + sy * sy + sz * sz)
    if norm < 1e-6:
        return None
    return (sx / norm, sy / norm, sz / norm)


def axis_angle_deg(u1: tuple[float, float, float], u2: tuple[float, float, float]) -> float:
    dot = u1[0] * u2[0] + u1[1] * u2[1] + u1[2] * u2[2]
    if dot > 1.0:
        dot = 1.0
    elif dot < -1.0:
        dot = -1.0
    return math.degrees(math.acos(dot))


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
    d1 = Decimal("1")
    d5 = Decimal("5")
    d10 = Decimal("10")
    d11 = Decimal("11")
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

            # Sensor coverage over [t_B1 - 11.0, t_pred + 10.0].
            if t_b1 - d11 < 0:
                counts["excl_coverage"] += 1
                continue
            i_lo = int(math.floor(sensor.fs * (t_b1 - d11)))
            i_hi = int(math.floor(sensor.fs * (t_pred + d10)))
            if i_lo < 0 or i_hi >= sensor.end_idx:
                counts["excl_coverage"] += 1
                continue
            finite_ok = True
            p_arr = sensor.p
            pitch_arr = sensor.pitch
            head_arr = sensor.head
            for k in range(i_lo, i_hi + 1):
                if not (math.isfinite(p_arr[k]) and math.isfinite(pitch_arr[k]) and math.isfinite(head_arr[k])):
                    finite_ok = False
                    break
            if not finite_ok:
                counts["excl_coverage"] += 1
                continue
            u_pre5 = trailing_axis(sensor, t_b1 - d5)
            u_b1 = trailing_axis(sensor, t_b1)
            if u_pre5 is None or u_b1 is None:
                counts["excl_coverage"] += 1
                continue

            # Active-exchange coverage guard & causal cue in [t_B1 + 0.010, t_B1 + 1.000].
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

            # Depths strictly at <= t_pred for features and placebo.
            d_b1_m10 = trailing_depth(sensor, t_b1 - d10)
            d_b1_m5 = trailing_depth(sensor, t_b1 - d5)
            d_b1 = trailing_depth(sensor, t_b1)
            d_pred_m5 = trailing_depth(sensor, t_pred - d5)
            d_pred = trailing_depth(sensor, t_pred)
            # Post-cue depth at t_pred + 10.0.
            d_post10 = trailing_depth(sensor, t_pred + d10)

            vspeed_pre_5s = (d_pred - d_pred_m5) / 5.0
            vspeed_pre_10s = (d_b1 - d_b1_m10) / 10.0
            vspeed_during_1s = d_pred - d_b1
            mean_pitch_pred = trailing_mean_pitch(sensor, t_pred)
            abs_pitch_pred = abs(mean_pitch_pred)
            theta_pre = axis_angle_deg(u_pre5, u_b1)
            prior_turn_5s = math.log1p(theta_pre)

            y_dz = d_post10 - d_pred
            vspeed_post_10s = y_dz / 10.0
            dv_raw = abs(vspeed_post_10s - vspeed_pre_5s)
            y_dv = math.log(0.05 + dv_raw)

            # Pre-cue placebo targets (strictly <= t_B1).
            y_dz_pre = d_b1 - d_b1_m10
            vs_pre_early_5s = (d_b1_m5 - d_b1_m10) / 5.0
            vs_pre_late_5s = (d_b1 - d_b1_m5) / 5.0
            y_dv_pre = math.log(0.05 + abs(vs_pre_late_5s - vs_pre_early_5s))

            feats = (
                d_pred,
                vspeed_pre_5s,
                vspeed_pre_10s,
                vspeed_during_1s,
                mean_pitch_pred,
                abs_pitch_pred,
                prior_turn_5s,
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
                y_dz=y_dz, y_dv=y_dv, dv_raw=dv_raw,
                vspeed_post_10s=vspeed_post_10s,
                y_dz_pre=y_dz_pre, y_dv_pre=y_dv_pre,
                features=feats,
            )))

    eligible.sort(key=lambda item: (item[0], item[1].row_id))
    if not apply_spacing:
        counts["kept"] = len(eligible)
        return [c for _, c in eligible], counts

    spaced: list[AnchorCase] = []
    last_t: Decimal | None = None
    for t_b1_dec, c in eligible:
        if last_t is None or t_b1_dec >= last_t + d10:
            spaced.append(c)
            last_t = t_b1_dec
        else:
            counts["excl_spacing_10s"] += 1
    counts["kept"] = len(spaced)
    return spaced, counts


def solve_linear(a: list[list[float]], b: list[float]) -> list[float]:
    """Solve Ax = b via Gaussian elimination with partial pivoting."""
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


def invert_matrix(a: list[list[float]]) -> list[list[float]]:
    """Invert symmetric positive-definite matrix via Gauss-Jordan."""
    n = len(a)
    m = [row[:] + [1.0 if i == j else 0.0 for j in range(n)] for i, row in enumerate(a)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(m[r][col]))
        if abs(m[piv][col]) < 1e-15:
            raise ValueError("Singular matrix in invert_matrix")
        if piv != col:
            m[col], m[piv] = m[piv], m[col]
        diag = m[col][col]
        for j in range(col, 2 * n):
            m[col][j] /= diag
        for r in range(n):
            if r == col:
                continue
            f = m[r][col]
            if f != 0.0:
                for j in range(col, 2 * n):
                    m[r][j] -= f * m[col][j]
    return [m[i][n:] for i in range(n)]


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
    target_attr: str = "y_dz",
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
        mae_b = sum(abs(y - p) for y, p in zip(y_te, p_b)) / len(y_te)
        mae_c = sum(abs(y - p) for y, p in zip(y_te, p_c)) / len(y_te)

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
            "mae_base": mae_b,
            "mae_cue": mae_c,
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
    target_attr: str = "y_dz",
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


class FastBorderedLODO:
    """Exact precomputed bordered-Schur LODO evaluator for fast cyclic rotations."""

    def __init__(self, cases: list[AnchorCase], feature_idx: list[int], target_attrs: list[str], lam: float = 10.0):
        self.cases = sorted(cases, key=lambda c: (c.tag, c.t_b1, c.row_id))
        self.n = len(self.cases)
        self.lam = lam
        self.target_attrs = target_attrs

        # Group indices by tag (preserving chronological order within tag).
        by_tag_idx: dict[str, list[int]] = defaultdict(list)
        for idx, c in enumerate(self.cases):
            by_tag_idx[c.tag].append(idx)
        self.tag_groups = [
            (tag, idxs, [self.cases[i].cue for i in idxs])
            for tag, idxs in sorted(by_tag_idx.items())
        ]

        dates = sorted({c.date for c in self.cases})
        self.n_dates = len(dates)
        p = len(feature_idx)
        dim = p + 1
        self.dim = dim
        self.folds = []

        for held in dates:
            tr_idx = [i for i, c in enumerate(self.cases) if c.date != held]
            te_idx = [i for i, c in enumerate(self.cases) if c.date == held]
            n_tr = len(tr_idx)
            n_te = len(te_idx)
            d_tr = [self.cases[i].date for i in tr_idx]
            d_counts = Counter(d_tr)
            n_d_tr = len(d_counts)
            ws = [(n_tr / n_d_tr) / d_counts[d] for d in d_tr]
            w_sum = math.fsum(ws)

            x_tr = [[self.cases[i].features[k] for k in feature_idx] for i in tr_idx]
            x_te = [[self.cases[i].features[k] for k in feature_idx] for i in te_idx]
            means = [math.fsum(ws[i] * x_tr[i][j] for i in range(n_tr)) / w_sum for j in range(p)]
            sds = []
            for j in range(p):
                var = math.fsum(ws[i] * (x_tr[i][j] - means[j]) ** 2 for i in range(n_tr)) / w_sum
                sd = math.sqrt(var)
                sds.append(sd if sd > 1e-12 else 0.0)

            z_tr = [
                [1.0] + [((x_tr[i][j] - means[j]) / sds[j]) if sds[j] > 0.0 else 0.0 for j in range(p)]
                for i in range(n_tr)
            ]
            z_te = [
                [1.0] + [((x_te[i][j] - means[j]) / sds[j]) if sds[j] > 0.0 else 0.0 for j in range(p)]
                for i in range(n_te)
            ]
            # Precompute weighted Z_tr rows and their column sums.
            wz_tr = [[ws[i] * z_tr[i][r] for r in range(dim)] for i in range(n_tr)]
            wz_sum = [math.fsum(wz_tr[i][r] for i in range(n_tr)) for r in range(dim)]

            g_b = [[0.0] * dim for _ in range(dim)]
            for i in range(n_tr):
                zi = z_tr[i]
                wzi = wz_tr[i]
                for r in range(dim):
                    wzir = wzi[r]
                    for c in range(r, dim):
                        g_b[r][c] += wzir * zi[c]
            for r in range(dim):
                for c in range(r):
                    g_b[r][c] = g_b[c][r]
            for j in range(1, dim):
                g_b[j][j] += lam
            g_b_inv = invert_matrix(g_b)

            targets_info = {}
            for attr in target_attrs:
                y_tr = [getattr(self.cases[i], attr) for i in tr_idx]
                y_te = [getattr(self.cases[i], attr) for i in te_idx]
                wy_tr = [ws[i] * y_tr[i] for i in range(n_tr)]
                wy_sum = math.fsum(wy_tr)
                aty = [math.fsum(wz_tr[i][r] * y_tr[i] for i in range(n_tr)) for r in range(dim)]
                beta_b = [math.fsum(g_b_inv[r][c] * aty[c] for c in range(dim)) for r in range(dim)]
                p_b = [math.fsum(z_te[i][r] * beta_b[r] for r in range(dim)) for i in range(n_te)]
                res_b = [y_te[i] - p_b[i] for i in range(n_te)]
                mse_b = math.fsum(e * e for e in res_b) / n_te
                targets_info[attr] = (wy_tr, wy_sum, beta_b, res_b, mse_b)

            self.folds.append((tr_idx, te_idx, ws, w_sum, wz_tr, wz_sum, z_te, g_b_inv, targets_info))

    def score_cues(self, cues: list[int]) -> dict[str, float]:
        """Return exact equal-date MSE gain for each target given full cue vector."""
        dim = self.dim
        lam = self.lam
        totals = {attr: 0.0 for attr in self.target_attrs}

        for tr_idx, te_idx, ws, w_sum, wz_tr, wz_sum, z_te, g_b_inv, targets_info in self.folds:
            n_tr = len(tr_idx)
            n_te = len(te_idx)
            # Weighted mean & variance of binary cue on training fold.
            w1 = 0.0
            ones_pos = []
            for pos, gi in enumerate(tr_idx):
                if cues[gi]:
                    w1 += ws[pos]
                    ones_pos.append(pos)
            mc = w1 / w_sum
            var_c = mc * (1.0 - mc)
            if var_c <= 1e-24:
                continue  # zero SD -> zero gain on this fold
            sc = math.sqrt(var_c)
            inv_sc = 1.0 / sc

            # v = Z_tr^T W z_c, using z_c = (c - mc) / sc.
            v = [0.0] * dim
            for r in range(dim):
                s1 = 0.0
                for pos in ones_pos:
                    s1 += wz_tr[pos][r]
                v[r] = (s1 - mc * wz_sum[r]) * inv_sc

            # u = G_b^{-1} v.
            u = [0.0] * dim
            for r in range(dim):
                row_inv = g_b_inv[r]
                s = 0.0
                for c in range(dim):
                    s += row_inv[c] * v[c]
                u[r] = s

            # Exact diagonal d = sum_i w_i * z_c[i]^2 + lam = w_sum + lam.
            vtu = 0.0
            for r in range(dim):
                vtu += v[r] * u[r]
            schur = (w_sum + lam) - vtu

            # Precompute delta_x[i] = z_c_te[i] - dot(z_te[i], u) on test fold.
            delta_x = [0.0] * n_te
            for i in range(n_te):
                zt = z_te[i]
                zu = 0.0
                for r in range(dim):
                    zu += zt[r] * u[r]
                delta_x[i] = (cues[te_idx[i]] - mc) * inv_sc - zu

            sum_dx2 = 0.0
            for dx in delta_x:
                sum_dx2 += dx * dx

            for attr in self.target_attrs:
                wy_tr, wy_sum, beta_b, res_b, _ = targets_info[attr]
                sy1 = 0.0
                for pos in ones_pos:
                    sy1 += wy_tr[pos]
                s_y = (sy1 - mc * wy_sum) * inv_sc
                vtb = 0.0
                for r in range(dim):
                    vtb += v[r] * beta_b[r]
                beta_c = (s_y - vtb) / schur
                # mse_base - mse_cue = (2*beta_c*sum(res_b*dx) - beta_c^2*sum(dx^2)) / n_te
                sum_rdx = 0.0
                for i in range(n_te):
                    sum_rdx += res_b[i] * delta_x[i]
                totals[attr] += (2.0 * beta_c * sum_rdx - beta_c * beta_c * sum_dx2) / n_te

        return {attr: totals[attr] / self.n_dates for attr in self.target_attrs}

    def run_rotations(
        self,
        obs_gains: dict[str, float],
        n_rot: int = 1000,
        seed: int = 20261222,
    ) -> dict[str, tuple[float, float, float]]:
        rng = random.Random(seed)
        gains = {attr: [] for attr in self.target_attrs}
        ge_counts = {attr: 0 for attr in self.target_attrs}
        cues = [0] * self.n

        for _ in range(n_rot):
            for _, idxs, orig_cues in self.tag_groups:
                m = len(idxs)
                shift = rng.randrange(1, m) if m > 1 else 0
                for pos, gi in enumerate(idxs):
                    cues[gi] = orig_cues[(pos + shift) % m]
            g_map = self.score_cues(cues)
            for attr in self.target_attrs:
                g = g_map[attr]
                gains[attr].append(g)
                if g >= obs_gains[attr] - 1e-15:
                    ge_counts[attr] += 1

        out = {}
        for attr in self.target_attrs:
            gs = sorted(gains[attr])
            p_rot = (1 + ge_counts[attr]) / (n_rot + 1)
            mean_g = sum(gs) / len(gs)
            p95 = gs[int(0.95 * (n_rot - 1))]
            out[attr] = (p_rot, mean_g, p95)
        return out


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
    print("=== RUNNING SELF-TESTS (iter07 vertical-shift) ===")

    # 1. Linear solver accuracy.
    a = [[5.0, 1.2, 0.4], [1.2, 3.5, -0.3], [0.4, -0.3, 2.2]]
    true_x = [1.25, -0.8, 2.1]
    b = [sum(a[i][j] * true_x[j] for j in range(3)) for i in range(3)]
    got_x = solve_linear(a, b)
    err = max(abs(g - t) for g, t in zip(got_x, true_x))
    assert err < 1e-12, f"Linear solver error {err}"
    print(f"[PASS] Linear solver accuracy: max err = {err:.2e}")

    # 2. Bit-for-bit zero future sensor leakage check.
    fs = Decimal("10")
    n_samp = 3000
    p = array("d", [10.0 + 0.02 * i + 0.3 * math.sin(i / 40.0) for i in range(n_samp)])
    pitch = array("d", [-0.15 + 0.1 * math.sin(i / 50.0) for i in range(n_samp)])
    head = array("d", [0.4 * math.cos(i / 70.0) for i in range(n_samp)])
    s_clean = TagSensor("sw_syn", fs, 10, n_samp - 300, p, pitch, head)

    # Perturb sensor strictly AFTER t_pred = 61.0 (index > 610).
    p2, pitch2, head2 = array("d", p), array("d", pitch), array("d", head)
    for k in range(611, n_samp):
        p2[k] += 40.0
        pitch2[k] += 0.7
        head2[k] += 1.1
    s_pert = TagSensor("sw_syn", fs, 10, n_samp - 300, p2, pitch2, head2)

    d = Decimal
    syn_rows = [
        CodaRow(2, "sw_syn", "2099-01-01", "rec1", 0, 2, d("55.0"), 5, (d("0.2"),) * 4,
                (d("55.0"), d("55.2"), d("55.4"), d("55.6"), d("55.8")), 3.0, True),
        CodaRow(3, "sw_syn", "2099-01-01", "rec1", 1, 1, d("60.0"), 5, (d("0.2"),) * 4,
                (d("60.0"), d("60.2"), d("60.4"), d("60.6"), d("60.8")), 4.0, True),
        CodaRow(4, "sw_syn", "2099-01-01", "rec1", 0, 2, d("60.35"), 5, (d("0.15"),) * 4,
                (d("60.35"), d("60.50"), d("60.65"), d("60.80"), d("60.95")), 3.0, True),
        # Second wearer coda 8.0 s later -> must be dropped by 10.0 s causal spacing.
        CodaRow(5, "sw_syn", "2099-01-01", "rec1", 1, 1, d("68.0"), 5, (d("0.2"),) * 4,
                (d("68.0"), d("68.2"), d("68.4"), d("68.6"), d("68.8")), 4.0, True),
    ]
    c_clean, cnt_clean = extract_tag_cases("sw_syn", syn_rows, s_clean, set(), apply_spacing=True)
    c_pert, _ = extract_tag_cases("sw_syn", syn_rows, s_pert, set(), apply_spacing=True)
    assert len(c_clean) == 1 and len(c_pert) == 1
    assert cnt_clean["excl_spacing_10s"] == 1
    assert c_clean[0].features == c_pert[0].features, "Future sensor leakage in features!"
    assert c_clean[0].cue == c_pert[0].cue == 1
    assert c_clean[0].y_dz_pre == c_pert[0].y_dz_pre, "Future leakage in y_dz_pre!"
    assert c_clean[0].y_dv_pre == c_pert[0].y_dv_pre, "Future leakage in y_dv_pre!"
    assert c_clean[0].y_dz != c_pert[0].y_dz and c_clean[0].y_dv != c_pert[0].y_dv
    print("[PASS] Zero future sensor leakage & 10s spacing verified bit-for-bit")

    # 3. Synthetic planted positive & shared-state null (both Y_dz and Y_dv) + FastBorderedLODO parity.
    def make_synthetic(planted_dz: float, shared_confound: float, seed: int) -> list[AnchorCase]:
        r = random.Random(seed)
        out = []
        for d_i in range(7):
            date = f"2099-01-{d_i + 1:02d}"
            tag = f"sw99{d_i}"
            for k in range(50):
                state = r.gauss(0.0, 1.0)
                prob_cue = 1.0 / (1.0 + math.exp(-(shared_confound * state - 0.3)))
                cue = 1 if r.random() < prob_cue else 0
                depth_pred = max(1.0, 20.0 + 8.0 * r.gauss(0.0, 1.0))
                vs_pre_5 = 0.2 * shared_confound * state + r.gauss(0.0, 0.15)
                vs_pre_10 = 0.2 * shared_confound * state + r.gauss(0.0, 0.15)
                vs_dur_1 = vs_pre_5 + r.gauss(0.0, 0.1)
                mpitch = -0.3 * vs_pre_5 + r.gauss(0.0, 0.1)
                apitch = abs(mpitch)
                pturn = math.log1p(abs(r.gauss(8.0, 4.0)))
                dz_post = 10.0 * vs_pre_5 + planted_dz * cue + r.gauss(0.0, 2.0)
                vs_post = dz_post / 10.0
                dv_raw = abs(vs_post - vs_pre_5)
                y_dv = math.log(0.05 + dv_raw)
                feats = (
                    depth_pred, vs_pre_5, vs_pre_10, vs_dur_1,
                    mpitch, apitch, pturn,
                    5.0, float(max(1, int(3 + shared_confound * state))), 2.0, 0.0,
                )
                out.append(AnchorCase(
                    tag=tag, date=date, rec="r1", row_id=k + 2,
                    t_b1=15.0 * k, t_pred=15.0 * k + 1.0, cue=cue,
                    cue_row_id=None, cue_lag_s=0.3 if cue else None, ipi_diff_ms=None,
                    y_dz=dz_post, y_dv=y_dv, dv_raw=dv_raw, vspeed_post_10s=vs_post,
                    y_dz_pre=10.0 * vs_pre_10, y_dv_pre=math.log(0.05 + abs(vs_pre_5 - vs_pre_10)),
                    features=feats,
                ))
        return out

    idx_all = list(range(len(BASE_NAMES)))
    syn_pos = make_synthetic(planted_dz=3.5, shared_confound=0.5, seed=101)
    res_dz = lodo_score(syn_pos, idx_all, target_attr="y_dz", lam=10.0)
    res_dv = lodo_score(syn_pos, idx_all, target_attr="y_dv", lam=10.0)

    # Verify exact parity between FastBorderedLODO and full lodo_score.
    fast_pos = FastBorderedLODO(syn_pos, idx_all, ["y_dz", "y_dv"], lam=10.0)
    fast_obs = fast_pos.score_cues([c.cue for c in fast_pos.cases])
    err_dz = abs(fast_obs["y_dz"] - res_dz["eq_gain"])
    err_dv = abs(fast_obs["y_dv"] - res_dv["eq_gain"])
    assert err_dz < 1e-12 and err_dv < 1e-12, f"FastBorderedLODO mismatch: {err_dz}, {err_dv}"
    print(f"[PASS] FastBorderedLODO exact parity: err_dz={err_dz:.2e}, err_dv={err_dv:.2e}")

    rot_pos = fast_pos.run_rotations({"y_dz": res_dz["eq_gain"], "y_dv": res_dv["eq_gain"]}, n_rot=200, seed=102)
    pos_dz_folds = sum(1 for b in res_dz["fold_betas"].values() if b > 0)
    pos_dv_folds = sum(1 for b in res_dv["fold_betas"].values() if b > 0)
    assert res_dz["eq_gain"] >= 0.05 and pos_dz_folds == 7 and rot_pos["y_dz"][0] < 0.05
    assert res_dv["eq_gain"] >= 0.005 and pos_dv_folds == 7 and rot_pos["y_dv"][0] < 0.05
    print(f"[PASS] Planted +3.5 m response: Y_dz gain={res_dz['eq_gain']:+.4f} (folds={pos_dz_folds}/7, p={rot_pos['y_dz'][0]:.4f}); "
          f"Y_dv gain={res_dv['eq_gain']:+.5f} (folds={pos_dv_folds}/7, p={rot_pos['y_dv'][0]:.4f})")

    syn_null = make_synthetic(planted_dz=0.0, shared_confound=1.5, seed=201)
    null_dz = lodo_score(syn_null, idx_all, target_attr="y_dz", lam=10.0)
    null_dv = lodo_score(syn_null, idx_all, target_attr="y_dv", lam=10.0)
    fast_null = FastBorderedLODO(syn_null, idx_all, ["y_dz", "y_dv"], lam=10.0)
    rot_null = fast_null.run_rotations({"y_dz": null_dz["eq_gain"], "y_dv": null_dv["eq_gain"]}, n_rot=200, seed=202)
    assert null_dz["eq_gain"] < 0.05 or rot_null["y_dz"][0] >= 0.05
    assert null_dv["eq_gain"] < 0.005 or rot_null["y_dv"][0] >= 0.05
    print(f"[PASS] Shared-state null: Y_dz gain={null_dz['eq_gain']:+.4f} (p={rot_null['y_dz'][0]:.4f}); "
          f"Y_dv gain={null_dv['eq_gain']:+.5f} (p={rot_null['y_dv'][0]:.4f})")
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


def evaluate_target(
    label: str,
    target_attr: str,
    placebo_attr: str,
    gain_floor: float,
    dev_cases: list[AnchorCase],
    later_cases: list[AnchorCase],
    rot_res: tuple[float, float, float],
    support_ok: bool,
    idx_all: list[int],
    details: bool = False,
) -> dict:
    print(f"\n============================================================")
    print(f"TARGET: {label} ({target_attr})")
    print(f"============================================================")

    primary = lodo_score(dev_cases, idx_all, target_attr=target_attr, lam=10.0)
    print_table(f"DEV PRIMARY LODO ({target_attr}, lambda=10.0)", primary)

    full_b = primary["full_beta_cue"]
    full_sign = 1 if full_b > 0 else (-1 if full_b < 0 else 0)
    pos_folds = sum(1 for b in primary["fold_betas"].values() if b > 0)
    neg_folds = sum(1 for b in primary["fold_betas"].values() if b < 0)
    same_sign_folds = sum(1 for b in primary["fold_betas"].values() if (b > 0 and full_sign > 0) or (b < 0 and full_sign < 0))
    print(f"Fold beta_cue signs: positive={pos_folds}/{len(primary['fold_betas'])}, "
          f"negative={neg_folds}/{len(primary['fold_betas'])}, matching full-fit sign={same_sign_folds}/{len(primary['fold_betas'])}")

    eq_mae_b = sum(v["mae_base"] for v in primary["per_date"].values()) / len(primary["per_date"])
    eq_mae_c = sum(v["mae_cue"] for v in primary["per_date"].values()) / len(primary["per_date"])
    print(f"Equal-date MAE ({target_attr}): base={eq_mae_b:.6f}, cue={eq_mae_c:.6f}, saving={eq_mae_b - eq_mae_c:+.6f}")

    # Delete-one-date jackknife.
    print(f"\n--- DELETE-ONE-DATE JACKKNIFE ({target_attr}) ---")
    jk_gains = []
    for drop_d in sorted({c.date for c in dev_cases}):
        sub = [c for c in dev_cases if c.date != drop_d]
        r_jk = lodo_score(sub, idx_all, target_attr=target_attr, lam=10.0)
        jk_gains.append((drop_d, r_jk["eq_gain"]))
        print(f"  omit {drop_d}: eq_gain = {r_jk['eq_gain']:+.6f} (base={r_jk['eq_base']:.6f}, cue={r_jk['eq_cue']:.6f})")
    jk_min = min(g for _, g in jk_gains)
    jk_max = max(g for _, g in jk_gains)
    print(f"Jackknife gain range: [{jk_min:+.6f}, {jk_max:+.6f}]")

    # Cyclic rotation summary.
    p_rot, rot_mean, rot_p95 = rot_res
    print(f"\n--- WITHIN-TAG CYCLIC ROTATION ({target_attr}) ---")
    print(f"Observed gain={primary['eq_gain']:+.6f}, rot_mean={rot_mean:+.6f}, rot_p95={rot_p95:+.6f}, one-sided p_rot={p_rot:.4f}")

    # Pre-cue placebo.
    placebo = lodo_score(dev_cases, PLACEBO_IDX, target_attr=placebo_attr, lam=10.0)
    print_table(f"PRE-CUE PLACEBO ({placebo_attr})", placebo)

    # Held-out later dates (frozen 7-date dev model).
    later_res = eval_transfer(primary["full_models"], later_cases, idx_all, target_attr=target_attr)
    print_table(f"HELD-OUT LATER DATES ({target_attr}, frozen dev model)", later_res)

    # Gate checks.
    g1 = (primary["eq_gain"] >= gain_floor and primary["rel_gain"] >= 0.01)
    g2 = (full_sign != 0 and same_sign_folds >= 5)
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

    print(f"\n=== FROZEN PLAN VERDICT ({target_attr}) ===")
    print(f"Support floor:   {'PASS' if support_ok else 'FAIL'}")
    print(f"Gate 1 (gain):   {'PASS' if g1 else 'FAIL'} (gain={primary['eq_gain']:+.6f} vs >=+{gain_floor}, rel={100*primary['rel_gain']:+.2f}% vs >=1.0%)")
    print(f"Gate 2 (sign):   {'PASS' if g2 else 'FAIL'} (same_sign_folds={same_sign_folds}/7, pos={pos_folds}/7, neg={neg_folds}/7, full_beta={full_b:+.6f})")
    print(f"Gate 3 (jk):     {'PASS' if g3 else 'FAIL'} (min_jk_gain={jk_min:+.6f}, max={jk_max:+.6f})")
    print(f"Gate 4 (rot):    {'PASS' if g4 else 'FAIL'} (p_rot={p_rot:.4f})")
    print(f"Gate 5a (plac):  {'PASS' if g5_placebo else 'FAIL'} (placebo_gain={placebo['eq_gain']:+.6f})")
    print(f"Gate 5b (later): {'PASS' if g5_later else 'FAIL'} (later_floor={later_floor} [mixed={later_mixed}, c1={later_c1}], later_gain={later_res['eq_gain']:+.6f})")
    print(f"VERDICT ({target_attr}): {verdict}")

    if details:
        scored_rows = []
        for c in dev_cases:
            pb, pc = primary["preds"][(c.tag, c.row_id)]
            yv = getattr(c, target_attr)
            eb = (yv - pb) ** 2
            ec = (yv - pc) ** 2
            scored_rows.append((eb - ec, c, yv, pb, pc))
        scored_rows.sort(key=lambda x: x[0])
        print(f"\n--- LARGEST MISSES ({target_attr}, cue hurt most) ---")
        for dg, c, yv, pb, pc in scored_rows[:6]:
            print(f"  {c.date} {c.tag} row={c.row_id} cue={c.cue} (A_row={c.cue_row_id}) "
                  f"depth={c.features[0]:6.1f}m vs5={c.features[1]:+.2f} y={yv:+.3f} | "
                  f"pred_b={pb:+.3f} pred_c={pc:+.3f} | dSE={dg:+.5f}")
        print(f"\n--- LARGEST WINS ({target_attr}, cue helped most) ---")
        for dg, c, yv, pb, pc in reversed(scored_rows[-6:]):
            print(f"  {c.date} {c.tag} row={c.row_id} cue={c.cue} (A_row={c.cue_row_id}) "
                  f"depth={c.features[0]:6.1f}m vs5={c.features[1]:+.2f} y={yv:+.3f} | "
                  f"pred_b={pb:+.3f} pred_c={pc:+.3f} | dSE={dg:+.5f}")

    return {
        "primary": primary,
        "jk_min": jk_min,
        "jk_max": jk_max,
        "p_rot": p_rot,
        "placebo": placebo,
        "later": later_res,
        "later_floor": later_floor,
        "verdict": verdict,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Score iter07 vertical-shift overlap forecast.")
    ap.add_argument("input_dir", nargs="?", type=Path, help="External input directory ($D)")
    ap.add_argument("--selftest", action="store_true", help="Run synthetic and leakage self-tests")
    ap.add_argument("--details", action="store_true", help="Print per-case extreme wins/misses")
    ap.add_argument("--rotations", type=int, default=1000, help="Number of cyclic rotations (default 1000)")
    args = ap.parse_args()

    if args.selftest:
        run_selftest()
        if args.input_dir is None:
            return
    if args.input_dir is None:
        ap.error("input_dir is required unless --selftest is used alone")

    t0 = time.perf_counter()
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
    print(f"Loaded and verified {len(sensors)} S06 sensor files in {time.perf_counter() - t0:.2f}s")

    def collect(tag_list: list[str], spacing: bool = True) -> tuple[list[AnchorCase], dict[str, Counter]]:
        out = []
        cnts = {}
        for t in tag_list:
            cs, cnt = extract_tag_cases(t, rows, sensors[t], disputed, apply_spacing=spacing)
            out.extend(cs)
            cnts[t] = cnt
        return out, cnts

    dev_cases, dev_cnts = collect(DEV_PRIMARY, spacing=True)
    print("\n=== DEVELOPMENT PRIMARY EXCLUSIONS (7 dates, 10 s spacing) ===")
    print(f"{'Tag':7s} {'All':>5s} {'BlkF':>5s} {'Wear':>5s} {'Short':>5s} {'Disp':>5s} {'Cov':>5s} {'NoEx':>5s} {'Amb':>5s} {'Spac':>5s} {'Kept':>5s} {'Cue1':>5s} {'Cue0':>5s}")
    tot = Counter()
    for t in DEV_PRIMARY:
        c = dev_cnts[t]
        cs = [x for x in dev_cases if x.tag == t]
        c1 = sum(x.cue for x in cs)
        c0 = len(cs) - c1
        print(f"{t:7s} {c['all_rows']:5d} {c['blank_focal_rows']:5d} {c['wearer_rows']:5d} "
              f"{c['excl_short_or_invalid']:5d} {c['excl_disputed_credit']:5d} {c['excl_coverage']:5d} "
              f"{c['excl_no_active_exchange']:5d} {c['excl_ambiguous_entry']:5d} {c['excl_spacing_10s']:5d} "
              f"{c['kept']:5d} {c1:5d} {c0:5d}")
        tot.update(c)
    tot_c1 = sum(x.cue for x in dev_cases)
    tot_c0 = len(dev_cases) - tot_c1
    print(f"{'TOTAL':7s} {tot['all_rows']:5d} {tot['blank_focal_rows']:5d} {tot['wearer_rows']:5d} "
          f"{tot['excl_short_or_invalid']:5d} {tot['excl_disputed_credit']:5d} {tot['excl_coverage']:5d} "
          f"{tot['excl_no_active_exchange']:5d} {tot['excl_ambiguous_entry']:5d} {tot['excl_spacing_10s']:5d} "
          f"{tot['kept']:5d} {tot_c1:5d} {tot_c0:5d}")

    mixed_dates = sum(
        1 for d in {c.date for c in dev_cases}
        if sum(c.cue for c in dev_cases if c.date == d) >= 3
        and sum(1 - c.cue for c in dev_cases if c.date == d) >= 3
    )
    support_ok = (mixed_dates >= 4 and tot_c1 >= 25 and tot_c0 >= 25)
    print(f"\nSupport check: mixed_dates(>=[3,3])={mixed_dates}/7 (need >=4), cue1={tot_c1} (>=25), cue0={tot_c0} (>=25) -> {'PASS' if support_ok else 'UNDERPOWERED'}")

    rows_by_id = {r.row_id: r for r in rows}
    s01_chk = check_s01_agreement(root, dev_cases, rows_by_id)
    if s01_chk.get("available"):
        print(f"S01 role check on dev anchors: matched={s01_chk['matched']}/{s01_chk['total']}, "
              f"S01_Whale=1: {s01_chk['role1']}, S01_Whale!=1: {s01_chk['role_other']}, unmatched: {s01_chk['unmatched']}")
        print(f"S01 role check on dev cue=1 A_rows: matched={s01_chk['cue_matched']}/{s01_chk['cue_total']}, "
              f"S01_Whale!=1: {s01_chk['cue_non1']}, S01_Whale==1: {s01_chk['cue_role1']}")

    # Descriptive raw summaries.
    print("\n=== RAW DESCRIPTIVE SUMMARIES (DEV PRIMARY) ===")
    for label, subset in [("cue=1 (overlap entry)", [c for c in dev_cases if c.cue == 1]),
                          ("cue=0 (non-overlap)", [c for c in dev_cases if c.cue == 0])]:
        if subset:
            m_d = statistics.mean(c.features[0] for c in subset)
            med_d = statistics.median(c.features[0] for c in subset)
            m_dz = statistics.mean(c.y_dz for c in subset)
            med_dz = statistics.median(c.y_dz for c in subset)
            m_dv = statistics.mean(c.dv_raw for c in subset)
            med_dv = statistics.median(c.dv_raw for c in subset)
            m_ydv = statistics.mean(c.y_dv for c in subset)
            print(f"  {label:22s} (n={len(subset):3d}): depth={m_d:5.1f}m (med={med_d:5.1f}), "
                  f"Y_dz mean={m_dz:+.3f}m (med={med_dz:+.3f}), |dv| mean={m_dv:.3f}m/s (med={med_dv:.3f}), Y_dv mean={m_ydv:+.4f}")

    # Later primary cases & exclusion table.
    later_cases, later_cnts = collect(LATER_PRIMARY, spacing=True)
    print("\n=== LATER PRIMARY EXCLUSIONS (7 later dates, 10 s spacing) ===")
    print(f"{'Tag':7s} {'All':>5s} {'BlkF':>5s} {'Wear':>5s} {'Short':>5s} {'Disp':>5s} {'Cov':>5s} {'NoEx':>5s} {'Amb':>5s} {'Spac':>5s} {'Kept':>5s} {'Cue1':>5s} {'Cue0':>5s}")
    ltot = Counter()
    for t in LATER_PRIMARY:
        c = later_cnts[t]
        cs = [x for x in later_cases if x.tag == t]
        c1 = sum(x.cue for x in cs)
        print(f"{t:7s} {c['all_rows']:5d} {c['blank_focal_rows']:5d} {c['wearer_rows']:5d} "
              f"{c['excl_short_or_invalid']:5d} {c['excl_disputed_credit']:5d} {c['excl_coverage']:5d} "
              f"{c['excl_no_active_exchange']:5d} {c['excl_ambiguous_entry']:5d} {c['excl_spacing_10s']:5d} "
              f"{c['kept']:5d} {c1:5d} {len(cs) - c1:5d}")
        ltot.update(c)
    lt_c1 = sum(x.cue for x in later_cases)
    print(f"{'TOTAL':7s} {ltot['all_rows']:5d} {ltot['blank_focal_rows']:5d} {ltot['wearer_rows']:5d} "
          f"{ltot['excl_short_or_invalid']:5d} {ltot['excl_disputed_credit']:5d} {ltot['excl_coverage']:5d} "
          f"{ltot['excl_no_active_exchange']:5d} {ltot['excl_ambiguous_entry']:5d} {ltot['excl_spacing_10s']:5d} "
          f"{ltot['kept']:5d} {lt_c1:5d} {len(later_cases) - lt_c1:5d}")

    # Precompute fast bordered LODO and run 1,000 cyclic rotations for both targets simultaneously.
    idx_all = list(range(len(BASE_NAMES)))
    t_rot0 = time.perf_counter()
    fast_eval = FastBorderedLODO(dev_cases, idx_all, ["y_dz", "y_dv"], lam=10.0)
    obs_gains = fast_eval.score_cues([c.cue for c in fast_eval.cases])
    rot_results = fast_eval.run_rotations(obs_gains, n_rot=args.rotations, seed=20261222)
    print(f"\nCompleted {args.rotations} cyclic rotations for both targets in {time.perf_counter() - t_rot0:.2f}s")

    res_dz = evaluate_target(
        "PRIMARY: 10 s signed depth displacement (m)", "y_dz", "y_dz_pre", 0.05,
        dev_cases, later_cases, rot_results["y_dz"], support_ok, idx_all, details=args.details,
    )
    res_dv = evaluate_target(
        "SECONDARY: log vertical-speed change magnitude", "y_dv", "y_dv_pre", 0.005,
        dev_cases, later_cases, rot_results["y_dv"], support_ok, idx_all, details=args.details,
    )

    # Planned sensitivities for both targets.
    print("\n============================================================")
    print("PLANNED SENSITIVITIES (BOTH TARGETS)")
    print("============================================================")
    alt_dev, _ = collect(DEV_ALT, spacing=True)
    alt_later, _ = collect(LATER_ALT, spacing=True)
    shallow_dev = [c for c in dev_cases if c.features[0] <= 20.0]
    deep_dev = [c for c in dev_cases if c.features[0] > 20.0]
    ipi_dev = [c for c in dev_cases if c.cue == 0 or (c.ipi_diff_ms is not None and c.ipi_diff_ms >= 0.15)]
    unspaced_dev, _ = collect(DEV_PRIMARY, spacing=False)

    for target_attr, primary_models in [("y_dz", res_dz["primary"]["full_models"]),
                                        ("y_dv", res_dv["primary"]["full_models"])]:
        print(f"\n--- Sensitivities for {target_attr} ---")
        def report_lodo(name: str, subset: list[AnchorCase], lam: float = 10.0):
            nd = len({c.date for c in subset})
            c1 = sum(c.cue for c in subset)
            c0 = len(subset) - c1
            if nd < 2:
                print(f"  {name:38s}: SKIP (dates={nd}, n={len(subset)}, c1={c1}, c0={c0})")
                return
            r = lodo_score(subset, idx_all, target_attr=target_attr, lam=lam)
            print(f"  {name:38s} (d={nd}, n={len(subset):3d}, c1={c1:3d}, c0={c0:3d}): "
                  f"base={r['eq_base']:8.5f}, cue={r['eq_cue']:8.5f}, gain={r['eq_gain']:+9.5f} "
                  f"({100*r['rel_gain']:+6.2f}%), beta={r['full_beta_cue']:+.5f}")

        report_lodo("1a. Alternate dev tags", alt_dev)
        r_lat_alt = eval_transfer(primary_models, alt_later, idx_all, target_attr=target_attr)
        print(f"  {'1b. Alternate later tags':38s} (d={len(r_lat_alt['per_date'])}, n={len(alt_later):3d}, c1={sum(c.cue for c in alt_later):3d}, c0={sum(1-c.cue for c in alt_later):3d}): "
              f"base={r_lat_alt['eq_base']:8.5f}, cue={r_lat_alt['eq_cue']:8.5f}, gain={r_lat_alt['eq_gain']:+9.5f}")
        report_lodo("2. Shallow-only (depth <= 20 m)", shallow_dev)
        report_lodo("3. Deep-only (depth > 20 m)", deep_dev)
        report_lodo("4. IPI-verified cue=1 (|dIPI|>=0.15ms)", ipi_dev)
        report_lodo("5. Unspaced dev anchors", unspaced_dev)
        for lam in (1.0, 10.0, 50.0):
            report_lodo(f"6. Ridge lambda={lam:4.1f}", dev_cases, lam=lam)


if __name__ == "__main__":
    main()
