"""Iteration 11 (paired-tag-sync): Two-whale 3D body-axis alignment & vertical convergence.

Implements the frozen plan in experiments/overlap-suite/iter11/plan.md using only
the Python 3.12 standard library. Verifies pinned SHA-256 digests for S19A and all
S06 MATLAB v5 sensor files before reading.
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

# Pinned SHA-256 digests (external inputs in $D).
SHA_S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"

TAG_INFO = {
    "sw106a": ("2014-04-16", "sw14_106aprh10.mat", "22565bea4ff573ea949fd30f37bd0ce32a242f5a995c503c2feaa39929d7460c"),
    "sw106b": ("2014-04-16", "sw14_106bprh10.mat", "88b6b45e4ea385677e16b4f85fd9c6f33e454b238437f91028de92d14ac9d8ae"),
    "sw119a": ("2014-04-29", "sw14_119aprh10.mat", "1b7cfcc18195c63bcd6e800f76269859ed84606be88e7f3a7a2a66c3b5648f48"),
    "sw119b": ("2014-04-29", "sw14_119bprh10.mat", "782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e"),
    "sw078a": ("2015-03-19", "sw15_078aprh10.mat", "d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c"),
    "sw078c": ("2015-03-19", "sw15_078cprh10.mat", "88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704"),
    "sw090a": ("2015-03-31", "sw15_090aprh10.mat", "3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371"),
    "sw090b": ("2015-03-31", "sw15_090bprh10.mat", "277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8"),
    "sw091a": ("2015-04-01", "sw15_091aprh10.mat", "f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e"),
    "sw091b": ("2015-04-01", "sw15_091bprh10.mat", "b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853"),
    "sw100a": ("2015-04-10", "sw15_100aprh10.mat", "7e86b54c24c9d9d19a9d8ab12951967abaf66274f92c1cb2a211cdc46cc46792"),
    "sw100b": ("2015-04-10", "sw15_100bprh10.mat", "4d379bf111dc7341e2115b9fc4dc101b877f0358a546630e89f8c696a008467b"),
    "sw133a": ("2016-05-12", "sw16_133aprh10.mat", "06f68cfe256c7cb2e5f8cc4cab128b8bb4d399bf58aebb8ddd2094a639066261"),
    "sw133b": ("2016-05-12", "sw16_133bprh13.mat", "83efd20d38baf9c3dd0131ffb616bd80c40177200eba8d43f29887a542768cd3"),
}

DATE_BY_PREFIX = {
    "106": "2014-04-16", "114": "2014-04-24", "119": "2014-04-29",
    "061": "2015-03-02", "078": "2015-03-19", "085": "2015-03-26",
    "090": "2015-03-31", "091": "2015-04-01", "097": "2015-04-07",
    "100": "2015-04-10", "103": "2016-04-12", "115": "2016-04-24",
    "133": "2016-05-12", "134": "2016-05-13",
}

ALL_SAME_DATE_PAIRS = [
    ("2014-04-16", "sw106a", "sw106b", "dev"),
    ("2014-04-29", "sw119a", "sw119b", "dev"),
    ("2015-03-19", "sw078a", "sw078c", "dev"),
    ("2015-03-31", "sw090a", "sw090b", "dev"),
    ("2015-04-01", "sw091a", "sw091b", "later"),
    ("2015-04-10", "sw100a", "sw100b", "later"),
    ("2016-05-12", "sw133a", "sw133b", "later"),
]

# W02 release times (seconds); 30 s safety margin applied on read.
W02_RELEASE = {
    "sw061b": 26830, "sw078a": 35600, "sw085a": 34260, "sw090b": 32485,
    "sw106a": 30655, "sw106b": 32175, "sw114b": 23390, "sw119a": 33470, "sw119b": 31620,
}

BASE_NAMES = [
    "align_pred",
    "prior_align_change_5s",
    "during_align_change_1s",
    "vsep_pred",
    "prior_vsep_change_5s",
    "mean_depth_pred",
    "mean_vspeed_5s",
    "other_calls_15s",
    "wearer_calls_15s",
    "prior_a_clicking",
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
    a_norm_med: float


@dataclass(frozen=True)
class PairClock:
    date: str
    tag_a: str
    tag_b: str
    split: str
    total_gap_matches: int
    window_matches: int
    synchronized: bool
    offset_ab: Decimal | None  # t_B ≈ t_A + offset_ab
    window_span_s: float | None
    disputed_pairs: int
    confirmed_partner_rows: frozenset[int]  # row_ids of Focal==0 rows confirmed as partner Focal==1


@dataclass(frozen=True)
class PairCase:
    date: str
    split: str
    pair_label: str
    tag: str
    partner_tag: str
    direction: str  # "A" or "B"
    rec: str
    row_id: int
    t_pair: Decimal
    t_x1: float
    t_pred: float
    cue: int
    cue_row_id: int | None
    cue_lag_s: float | None
    confirmed_partner_wearer: int
    y_align: float
    y_vsep: float
    y_align_pre: float
    y_vsep_pre: float
    y_cos_align: float
    align_pre5: float
    align_b1: float
    align_pred: float
    align_post5: float
    vsep_pre5: float
    vsep_b1: float
    vsep_pred: float
    vsep_post10: float
    features: tuple[float, ...]


def check_sha(path: Path, expected: str) -> bytes:
    raw = path.read_bytes()
    got = sha256(raw).hexdigest()
    if got != expected:
        raise ValueError(f"SHA-256 mismatch for {path}: got {got}, expected {expected}")
    return raw


def _read_mat_subelement(buf: bytes, pos: int) -> tuple[int, int, bytes]:
    tag0, tag1 = struct.unpack_from("<II", buf, pos)
    upper = (tag0 >> 16) & 0xFFFF
    if upper != 0:
        dtype = tag0 & 0xFFFF
        nbytes = upper
        payload = buf[pos + 4:pos + 4 + nbytes]
        return pos + 8, dtype, payload
    dtype = tag0
    nbytes = tag1
    payload = buf[pos + 8:pos + 8 + nbytes]
    next_pos = pos + 8 + 8 * ((nbytes + 7) // 8)
    return next_pos, dtype, payload


def _parse_mat_v5_array(record: bytes):
    if len(record) < 56 or struct.unpack_from("<I", record, 0)[0] != 14:
        return None
    pos = 8
    # 1. Array flags
    pos, _, _ = _read_mat_subelement(record, pos)
    # 2. Dimensions
    pos, _, dims_raw = _read_mat_subelement(record, pos)
    dims = struct.unpack(f"<{len(dims_raw) // 4}i", dims_raw)
    # 3. Name
    pos, _, name_raw = _read_mat_subelement(record, pos)
    if name_raw not in (b"fs", b"p", b"pitch", b"head", b"A"):
        return None
    # 4. Real data
    _, kind, raw = _read_mat_subelement(record, pos)
    dtype_map = {1: "b", 2: "B", 3: "h", 4: "H", 5: "i", 6: "I", 7: "f", 9: "d"}
    if kind not in dtype_map:
        raise ValueError(f"Unsupported MAT data type {kind} for {name_raw!r}")
    dtype = dtype_map[kind]
    total = 1
    for d in dims:
        total *= d
    if len(raw) != total * struct.calcsize("<" + dtype):
        raise ValueError(f"Unexpected byte length for {name_raw!r}: dims={dims}, len={len(raw)}")
    vals = array(dtype)
    vals.frombytes(raw)
    if sys.byteorder != "little":
        vals.byteswap()
    return name_raw.decode("ascii"), dims, vals


def load_sensor(root: Path, tag: str) -> TagSensor:
    _, mat_name, expected_sha = TAG_INFO[tag]
    raw = check_sha(root / "S06" / mat_name, expected_sha)
    if raw[126:128] != b"IM":
        raise ValueError(f"{mat_name}: expected little-endian MATLAB v5 ('IM')")
    cursor = 128
    found: dict[str, tuple[tuple[int, ...], array]] = {}
    while cursor < len(raw):
        kind, count = struct.unpack_from("<II", raw, cursor)
        rec = raw[cursor:cursor + 8 + count]
        if len(rec) != count + 8:
            raise ValueError(f"{mat_name}: truncated top-level element")
        if kind == 15:
            z = zlib.decompressobj()
            rec = z.decompress(rec[8:], 128_000_000)
            if not z.eof:
                raise ValueError(f"{mat_name}: compressed element exceeded buffer")
        parsed = _parse_mat_v5_array(rec)
        if parsed is not None:
            name, dims, vals = parsed
            found[name] = (dims, vals)
        cursor += 8 + count

    for req in ("fs", "p", "pitch", "head", "A"):
        if req not in found:
            raise ValueError(f"{mat_name}: missing field {req!r}")

    fs_dims, fs_arr = found["fs"]
    fs_vals = list(fs_arr)
    if len(fs_vals) != 1 or fs_vals[0] not in (10.0, 12.5):
        raise ValueError(f"{mat_name}: unexpected fs={fs_vals} (dims={fs_dims})")
    fs = Decimal("10") if fs_vals[0] == 10.0 else Decimal("12.5")
    n1 = int(fs)  # 10 at 10 Hz, 12 at 12.5 Hz

    p = array("d", found["p"][1])
    pitch = array("d", found["pitch"][1])
    head = array("d", found["head"][1])
    n_len = len(p)
    if not (n_len == len(pitch) == len(head) and n_len > 200):
        raise ValueError(f"{mat_name}: mismatched vector lengths")

    # Verify A is N x 3 column-major and 0.85 <= median(||A||) <= 1.15.
    a_dims, a_vals = found["A"]
    if a_dims != (n_len, 3):
        raise ValueError(f"{mat_name}: unexpected A shape {a_dims}, expected ({n_len}, 3)")
    step = max(1, n_len // 5000)
    a_norms = []
    for k in range(0, n_len, step):
        ax = a_vals[k]
        ay = a_vals[n_len + k]
        az = a_vals[2 * n_len + k]
        if math.isfinite(ax) and math.isfinite(ay) and math.isfinite(az):
            a_norms.append(math.sqrt(ax * ax + ay * ay + az * az))
    if not a_norms:
        raise ValueError(f"{mat_name}: no finite A samples")
    a_med = statistics.median(a_norms)
    if not (0.85 <= a_med <= 1.15):
        raise ValueError(f"{mat_name}: median(||A||)={a_med:.4f} outside [0.85, 1.15]")

    # Verify pitch and head are in radians.
    max_p = max(abs(pitch[k]) for k in range(0, n_len, step) if math.isfinite(pitch[k]))
    max_h = max(abs(head[k]) for k in range(0, n_len, step) if math.isfinite(head[k]))
    if max_p > math.pi / 2 + 0.15 or max_h > math.pi + 0.15:
        raise ValueError(f"{mat_name}: pitch/head not in radians (max_p={max_p}, max_h={max_h})")

    p[0] = p[1]
    if tag in W02_RELEASE:
        end_idx = min(n_len, int(math.floor(fs * (Decimal(W02_RELEASE[tag]) - Decimal("30")))))
    else:
        end_idx = max(0, n_len - int(math.ceil(float(fs) * 30.0)))
    return TagSensor(tag=tag, fs=fs, n1=n1, end_idx=end_idx, p=p, pitch=pitch, head=head, a_norm_med=a_med)


def load_s19a(root: Path) -> list[CodaRow]:
    candidates = [
        root / "retagged" / "dswp-2014-2016-retagged-maor-2025.csv",
        root / "S14" / "dswp-2014-2016-retagged-maor-2025.csv",
        root / "retag.csv",
    ]
    path = next((p for p in candidates if p.exists()), None)
    if path is None:
        raise FileNotFoundError(f"S19A CSV not found under {root}")
    raw = check_sha(path, SHA_S19A)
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
            clicks=tuple(clicks_list), valid=valid,
        ))
    return rows


def align_pair_clocks(
    rows: list[CodaRow],
    pairs: list[tuple[str, str, str, str]] = ALL_SAME_DATE_PAIRS,
) -> tuple[dict[str, PairClock], set[int]]:
    """Compute cross-tag clock offsets (densest 3 s window, >=5 matches) and disputed rows."""
    by_tag: dict[str, list[CodaRow]] = defaultdict(list)
    for r in rows:
        if r.valid:
            by_tag[r.tag].append(r)

    d002 = Decimal("0.002")
    d3 = Decimal("3")
    d15 = Decimal("1.5")

    clocks: dict[str, PairClock] = {}
    disputed: set[int] = set()

    for date, tag_a, tag_b, split in pairs:
        la = by_tag.get(tag_a, [])
        lb = by_tag.get(tag_b, [])
        by_key_b: dict[tuple[int, int], list[CodaRow]] = defaultdict(list)
        for rb in lb:
            by_key_b[(rb.nclicks, len(rb.icis))].append(rb)

        cands: list[tuple[Decimal, CodaRow, CodaRow]] = []
        for ra in la:
            for rb in by_key_b.get((ra.nclicks, len(ra.icis)), ()):
                if all(abs(ga - gb) <= d002 for ga, gb in zip(ra.icis, rb.icis)):
                    cands.append((rb.tsto - ra.tsto, ra, rb))

        cands.sort(key=lambda x: (x[0], x[1].row_id, x[2].row_id))
        m = len(cands)
        best_count = 0
        best_span = Decimal("999999")
        best_start = Decimal("999999")
        best_slice = (0, 0)
        j = 0
        for i in range(m):
            while j < m and cands[j][0] - cands[i][0] <= d3:
                j += 1
            cnt = j - i
            span = cands[j - 1][0] - cands[i][0]
            start_val = cands[i][0]
            if (cnt > best_count) or (
                cnt == best_count and (span < best_span or (span == best_span and start_val < best_start))
            ):
                best_count = cnt
                best_span = span
                best_start = start_val
                best_slice = (i, j)

        synced = best_count >= 5
        if synced:
            win_ds = [cands[k][0] for k in range(best_slice[0], best_slice[1])]
            if best_count % 2 == 1:
                offset = win_ds[best_count // 2]
            else:
                offset = (win_ds[best_count // 2 - 1] + win_ds[best_count // 2]) / Decimal("2")
            kept = [(ra, rb) for d, ra, rb in cands if abs(d - offset) <= d15]
        else:
            offset = None
            kept = [(ra, rb) for _, ra, rb in cands]

        disp_cnt = 0
        local_disp: set[int] = set()
        for ra, rb in kept:
            if ra.focal == 1 and rb.focal == 1:
                local_disp.add(ra.row_id)
                local_disp.add(rb.row_id)
                disp_cnt += 1
        disputed.update(local_disp)

        confirmed_partner: set[int] = set()
        if synced:
            for ra, rb in kept:
                if ra.focal == 0 and rb.focal == 1 and rb.row_id not in local_disp:
                    confirmed_partner.add(ra.row_id)
                if rb.focal == 0 and ra.focal == 1 and ra.row_id not in local_disp:
                    confirmed_partner.add(rb.row_id)

        clocks[date] = PairClock(
            date=date,
            tag_a=tag_a,
            tag_b=tag_b,
            split=split,
            total_gap_matches=m,
            window_matches=best_count,
            synchronized=synced,
            offset_ab=offset,
            window_span_s=float(best_span) if synced else None,
            disputed_pairs=disp_cnt,
            confirmed_partner_rows=frozenset(confirmed_partner),
        )
    return clocks, disputed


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


def trailing_depth(sensor: TagSensor, t: Decimal) -> float | None:
    i = int(math.floor(sensor.fs * t))
    start = i - sensor.n1 + 1
    if start < 0 or i >= sensor.end_idx:
        return None
    ps = []
    for k in range(start, i + 1):
        pk = sensor.p[k]
        if not math.isfinite(pk):
            return None
        ps.append(pk)
    return statistics.median(ps)


def axis_angle_deg(u1: tuple[float, float, float], u2: tuple[float, float, float]) -> float:
    dot = u1[0] * u2[0] + u1[1] * u2[1] + u1[2] * u2[2]
    if dot > 1.0:
        dot = 1.0
    elif dot < -1.0:
        dot = -1.0
    return math.degrees(math.acos(dot))


def axis_dot(u1: tuple[float, float, float], u2: tuple[float, float, float]) -> float:
    dot = u1[0] * u2[0] + u1[1] * u2[1] + u1[2] * u2[2]
    return max(-1.0, min(1.0, dot))


def extract_pair_cases(
    clock: PairClock,
    rows: list[CodaRow],
    sensor_a: TagSensor,
    sensor_b: TagSensor,
    disputed: set[int],
    spacing_s: Decimal | None = Decimal("5"),
    offset_jitter: Decimal = Decimal("0"),
    direction_filter: str | None = None,
) -> tuple[list[PairCase], Counter]:
    assert clock.synchronized and clock.offset_ab is not None
    offset_ab = clock.offset_ab + offset_jitter
    pair_label = f"{clock.tag_a}/{clock.tag_b}"

    d002 = Decimal("0.002")
    d010 = Decimal("0.010")
    d1 = Decimal("1")
    d4 = Decimal("4")
    d5 = Decimal("5")
    d6 = Decimal("6")
    d11 = Decimal("11")
    d15 = Decimal("15")

    counts = Counter()
    eligible: list[PairCase] = []

    views = [
        ("A", clock.tag_a, clock.tag_b, sensor_a, sensor_b, offset_ab),
        ("B", clock.tag_b, clock.tag_a, sensor_b, sensor_a, -offset_ab),
    ]
    for direction, tag_x, tag_y, sx, sy, signed_off in views:
        if direction_filter is not None and direction != direction_filter:
            continue
        x_rows = [r for r in rows if r.tag == tag_x]
        counts["all_rows"] += len(x_rows)
        counts["blank_focal_rows"] += sum(1 for r in x_rows if r.focal is None)

        by_rec: dict[str, list[CodaRow]] = defaultdict(list)
        for r in x_rows:
            by_rec[r.rec].append(r)
        for rec_rows in by_rec.values():
            rec_rows.sort(key=lambda r: (r.tsto, r.row_id))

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

                t_x1 = r.tsto
                t_pred_x = t_x1 + d1
                t_y1 = t_x1 + signed_off
                t_pred_y = t_y1 + d1
                t_pair = t_x1 if direction == "A" else (t_x1 - offset_ab)

                # Simultaneous two-tag coverage guard over [t - 6, t + 11].
                if t_x1 - d6 < 0 or t_y1 - d6 < 0:
                    counts["excl_coverage"] += 1
                    continue

                ux_pre5 = trailing_axis(sx, t_x1 - d5)
                ux_b1 = trailing_axis(sx, t_x1)
                ux_pred = trailing_axis(sx, t_pred_x)
                ux_post5 = trailing_axis(sx, t_x1 + d6)

                uy_pre5 = trailing_axis(sy, t_y1 - d5)
                uy_b1 = trailing_axis(sy, t_y1)
                uy_pred = trailing_axis(sy, t_pred_y)
                uy_post5 = trailing_axis(sy, t_y1 + d6)

                dx_pre5 = trailing_depth(sx, t_x1 - d5)
                dx_pre4 = trailing_depth(sx, t_x1 - d4)
                dx_b1 = trailing_depth(sx, t_x1)
                dx_pred = trailing_depth(sx, t_pred_x)
                dx_post10 = trailing_depth(sx, t_x1 + d11)

                dy_pre5 = trailing_depth(sy, t_y1 - d5)
                dy_pre4 = trailing_depth(sy, t_y1 - d4)
                dy_b1 = trailing_depth(sy, t_y1)
                dy_pred = trailing_depth(sy, t_pred_y)
                dy_post10 = trailing_depth(sy, t_y1 + d11)

                # Also verify axes at t_pred + 10 for full [t-6, t+11] pitch/head coverage.
                ux_post10 = trailing_axis(sx, t_x1 + d11)
                uy_post10 = trailing_axis(sy, t_y1 + d11)

                if None in (
                    ux_pre5, ux_b1, ux_pred, ux_post5, ux_post10,
                    uy_pre5, uy_b1, uy_pred, uy_post5, uy_post10,
                    dx_pre5, dx_pre4, dx_b1, dx_pred, dx_post10,
                    dy_pre5, dy_pre4, dy_b1, dy_pred, dy_post10,
                ):
                    counts["excl_coverage"] += 1
                    continue

                # Active-exchange guard & overlap cue strictly <= t_pred_x on Tag X.
                other_15s = 0
                wearer_15s = 0
                prior_a_clicking = 0.0
                ambiguous = False
                clean_entries: list[CodaRow] = []
                flagged_echo = False
                b_clicks_obs = [c for c in r.clicks if c <= t_pred_x]

                for o in rec_rows:
                    if o.row_id == r.row_id or not o.valid:
                        continue
                    dt = o.tsto - t_x1
                    if dt < -d15:
                        if o.focal == 0 and o.clicks and o.clicks[-1] >= t_x1:
                            if any(t_x1 <= c <= t_pred_x for c in o.clicks):
                                prior_a_clicking = 1.0
                        continue
                    if dt > d1:
                        break
                    if -d15 <= dt <= -d010:
                        if o.focal == 0:
                            other_15s += 1
                            if any(t_x1 <= c <= t_pred_x for c in o.clicks):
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
                            a_clicks_obs = [c for c in o.clicks if c <= t_pred_x]
                            shared = sum(
                                1 for ca in a_clicks_obs
                                if any(abs(ca - cb) <= d002 for cb in b_clicks_obs)
                            )
                            same_gaps = False
                            if len(a_clicks_obs) >= 3 and len(a_clicks_obs) == len(b_clicks_obs):
                                ag = [a_clicks_obs[i + 1] - a_clicks_obs[i] for i in range(len(a_clicks_obs) - 1)]
                                bg = [b_clicks_obs[i + 1] - b_clicks_obs[i] for i in range(len(b_clicks_obs) - 1)]
                                same_gaps = all(abs(a_g - b_g) <= d002 for a_g, b_g in zip(ag, bg))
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
                conf_partner = 1 if any(o.row_id in clock.confirmed_partner_rows for o in clean_entries) else 0

                align_pre5 = axis_angle_deg(ux_pre5, uy_pre5)
                align_b1 = axis_angle_deg(ux_b1, uy_b1)
                align_pred = axis_angle_deg(ux_pred, uy_pred)
                align_post5 = axis_angle_deg(ux_post5, uy_post5)

                vsep_pre5 = abs(dx_pre5 - dy_pre5)
                vsep_b1 = abs(dx_b1 - dy_b1)
                vsep_pred = abs(dx_pred - dy_pred)
                vsep_post10 = abs(dx_post10 - dy_post10)

                mean_depth_pred = 0.5 * (dx_pred + dy_pred)
                vspeed_x = (dx_pred - dx_pre4) / 5.0
                vspeed_y = (dy_pred - dy_pre4) / 5.0
                mean_vspeed_5s = 0.5 * (vspeed_x + vspeed_y)

                feats = (
                    align_pred,
                    align_b1 - align_pre5,
                    align_pred - align_b1,
                    vsep_pred,
                    vsep_b1 - vsep_pre5,
                    mean_depth_pred,
                    mean_vspeed_5s,
                    float(other_15s),
                    float(wearer_15s),
                    prior_a_clicking,
                )

                eligible.append(PairCase(
                    date=clock.date,
                    split=clock.split,
                    pair_label=pair_label,
                    tag=tag_x,
                    partner_tag=tag_y,
                    direction=direction,
                    rec=rec,
                    row_id=r.row_id,
                    t_pair=t_pair,
                    t_x1=float(t_x1),
                    t_pred=float(t_pred_x),
                    cue=cue,
                    cue_row_id=first_entry.row_id if first_entry else None,
                    cue_lag_s=float(first_entry.tsto - t_x1) if first_entry else None,
                    confirmed_partner_wearer=conf_partner,
                    y_align=align_post5 - align_pred,
                    y_vsep=vsep_post10 - vsep_pred,
                    y_align_pre=align_b1 - align_pre5,
                    y_vsep_pre=vsep_b1 - vsep_pre5,
                    y_cos_align=axis_dot(ux_post5, uy_post5) - axis_dot(ux_pred, uy_pred),
                    align_pre5=align_pre5,
                    align_b1=align_b1,
                    align_pred=align_pred,
                    align_post5=align_post5,
                    vsep_pre5=vsep_pre5,
                    vsep_b1=vsep_b1,
                    vsep_pred=vsep_pred,
                    vsep_post10=vsep_post10,
                    features=feats,
                ))

    eligible.sort(key=lambda c: (c.t_pair, c.tag, c.row_id))
    if spacing_s is None:
        counts["kept"] = len(eligible)
        return eligible, counts

    spaced: list[PairCase] = []
    last_t: Decimal | None = None
    for c in eligible:
        if last_t is None or c.t_pair >= last_t + spacing_s:
            spaced.append(c)
            last_t = c.t_pair
        else:
            counts["excl_spacing"] += 1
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


def lodo_score_arrays(
    x_base: list[list[float]],
    cues: list[int],
    ys: list[float],
    dates: list[str],
    lam: float = 10.0,
) -> dict:
    uniq_dates = sorted(set(dates))
    per_date = {}
    fold_betas = {}
    preds = [None] * len(ys)

    for held in uniq_dates:
        tr_idx = [i for i, d in enumerate(dates) if d != held]
        te_idx = [i for i, d in enumerate(dates) if d == held]
        x_tr_b = [x_base[i] for i in tr_idx]
        x_te_b = [x_base[i] for i in te_idx]
        c_tr = [float(cues[i]) for i in tr_idx]
        c_te = [float(cues[i]) for i in te_idx]
        x_tr_c = [row + [cv] for row, cv in zip(x_tr_b, c_tr)]
        x_te_c = [row + [cv] for row, cv in zip(x_te_b, c_te)]
        y_tr = [ys[i] for i in tr_idx]
        y_te = [ys[i] for i in te_idx]
        d_tr = [dates[i] for i in tr_idx]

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
        n_c1 = sum(cues[i] for i in te_idx)
        per_date[held] = {
            "n": len(te_idx),
            "n_cue1": n_c1,
            "n_cue0": len(te_idx) - n_c1,
            "mse_base": mse_b,
            "mse_cue": mse_c,
            "gain": mse_b - mse_c,
            "mae_base": mae_b,
            "mae_cue": mae_c,
            "beta_cue": b_raw,
        }
        for idx_i, pb, pc in zip(te_idx, p_b, p_c):
            preds[idx_i] = (pb, pc)

    eq_base = sum(v["mse_base"] for v in per_date.values()) / len(per_date)
    eq_cue = sum(v["mse_cue"] for v in per_date.values()) / len(per_date)
    eq_gain = eq_base - eq_cue
    rel_gain = (eq_gain / eq_base) if eq_base > 0.0 else 0.0
    eq_mae_base = sum(v["mae_base"] for v in per_date.values()) / len(per_date)
    eq_mae_cue = sum(v["mae_cue"] for v in per_date.values()) / len(per_date)

    x_all_c = [row + [float(cv)] for row, cv in zip(x_base, cues)]
    m_full_b = fit_ridge(x_base, ys, dates, lam=lam)
    m_full_c = fit_ridge(x_all_c, ys, dates, lam=lam)
    full_beta_cue = (m_full_c[1][-1] / m_full_c[3][-1]) if m_full_c[3][-1] > 0.0 else 0.0

    return {
        "per_date": per_date,
        "eq_base": eq_base,
        "eq_cue": eq_cue,
        "eq_gain": eq_gain,
        "rel_gain": rel_gain,
        "eq_mae_base": eq_mae_base,
        "eq_mae_cue": eq_mae_cue,
        "fold_betas": fold_betas,
        "full_beta_cue": full_beta_cue,
        "full_models": (m_full_b, m_full_c),
        "preds": preds,
    }


def eval_transfer_arrays(
    train_models: tuple,
    x_base: list[list[float]],
    cues: list[int],
    ys: list[float],
    dates: list[str],
) -> dict:
    m_b, m_c = train_models
    by_date: dict[str, list[int]] = defaultdict(list)
    for i, d in enumerate(dates):
        by_date[d].append(i)
    per_date = {}
    for d, idxs in sorted(by_date.items()):
        xb = [x_base[i] for i in idxs]
        xc = [x_base[i] + [float(cues[i])] for i in idxs]
        yte = [ys[i] for i in idxs]
        pb = predict_ridge(xb, m_b)
        pc = predict_ridge(xc, m_c)
        mse_b = sum((y - p) ** 2 for y, p in zip(yte, pb)) / len(yte)
        mse_c = sum((y - p) ** 2 for y, p in zip(yte, pc)) / len(yte)
        mae_b = sum(abs(y - p) for y, p in zip(yte, pb)) / len(yte)
        mae_c = sum(abs(y - p) for y, p in zip(yte, pc)) / len(yte)
        n_c1 = sum(cues[i] for i in idxs)
        per_date[d] = {
            "n": len(idxs),
            "n_cue1": n_c1,
            "n_cue0": len(idxs) - n_c1,
            "mse_base": mse_b,
            "mse_cue": mse_c,
            "gain": mse_b - mse_c,
            "mae_base": mae_b,
            "mae_cue": mae_c,
        }
    if not per_date:
        return {"per_date": {}, "eq_base": math.nan, "eq_cue": math.nan, "eq_gain": math.nan, "rel_gain": math.nan}
    eq_b = sum(v["mse_base"] for v in per_date.values()) / len(per_date)
    eq_c = sum(v["mse_cue"] for v in per_date.values()) / len(per_date)
    eq_g = eq_b - eq_c
    return {
        "per_date": per_date,
        "eq_base": eq_b,
        "eq_cue": eq_c,
        "eq_gain": eq_g,
        "rel_gain": (eq_g / eq_b) if eq_b > 0.0 else 0.0,
    }


def _precompute_lodo_folds(
    x_base: list[list[float]],
    ys: list[float],
    dates: list[str],
    lam: float = 10.0,
) -> list[dict]:
    """Precompute baseline Gram matrices and standardized features for fast cyclic rotations."""
    uniq_dates = sorted(set(dates))
    folds = []
    for held in uniq_dates:
        tr_idx = [i for i, d in enumerate(dates) if d != held]
        te_idx = [i for i, d in enumerate(dates) if d == held]
        n = len(tr_idx)
        p = len(x_base[0])
        d_tr = [dates[i] for i in tr_idx]
        d_counts = Counter(d_tr)
        n_dates = len(d_counts)
        ws = [(n / n_dates) / d_counts[d] for d in d_tr]
        w_sum = math.fsum(ws)

        x_tr = [x_base[i] for i in tr_idx]
        x_te = [x_base[i] for i in te_idx]
        y_tr = [ys[i] for i in tr_idx]
        y_te = [ys[i] for i in te_idx]

        means = [math.fsum(ws[i] * x_tr[i][j] for i in range(n)) / w_sum for j in range(p)]
        sds = []
        for j in range(p):
            var = math.fsum(ws[i] * (x_tr[i][j] - means[j]) ** 2 for i in range(n)) / w_sum
            sd = math.sqrt(var)
            sds.append(sd if sd > 1e-12 else 0.0)

        z_tr = [[1.0] + [((x_tr[i][j] - means[j]) / sds[j]) if sds[j] > 0.0 else 0.0 for j in range(p)] for i in range(n)]
        z_te = [[1.0] + [((x_te[i][j] - means[j]) / sds[j]) if sds[j] > 0.0 else 0.0 for j in range(p)] for i in range(len(te_idx))]

        dim = p + 1
        ata_b = [[0.0] * dim for _ in range(dim)]
        aty_b = [0.0] * dim
        for i in range(n):
            w = ws[i]
            zi = z_tr[i]
            yi = y_tr[i]
            for r in range(dim):
                wz = w * zi[r]
                aty_b[r] += wz * yi
                for c in range(r, dim):
                    ata_b[r][c] += wz * zi[c]
        for r in range(dim):
            for c in range(r):
                ata_b[r][c] = ata_b[c][r]
        for j in range(1, dim):
            ata_b[j][j] += lam

        beta_b = solve_linear(ata_b, aty_b)
        mse_b = sum((y_te[i] - sum(beta_b[j] * z_te[i][j] for j in range(dim))) ** 2 for i in range(len(te_idx))) / len(te_idx)

        folds.append({
            "tr_idx": tr_idx,
            "te_idx": te_idx,
            "ws": ws,
            "w_sum": w_sum,
            "z_tr": z_tr,
            "z_te": z_te,
            "y_tr": y_tr,
            "y_te": y_te,
            "ata_b": ata_b,
            "aty_b": aty_b,
            "mse_b": mse_b,
            "dim": dim,
            "lam": lam,
        })
    return folds


def _fast_lodo_gain(folds: list[dict], cues: list[int]) -> float:
    total_gain = 0.0
    for f in folds:
        tr_idx = f["tr_idx"]
        te_idx = f["te_idx"]
        ws = f["ws"]
        w_sum = f["w_sum"]
        z_tr = f["z_tr"]
        z_te = f["z_te"]
        y_tr = f["y_tr"]
        y_te = f["y_te"]
        dim = f["dim"]
        lam = f["lam"]

        n = len(tr_idx)
        c_tr = [float(cues[i]) for i in tr_idx]
        mean_c = math.fsum(ws[i] * c_tr[i] for i in range(n)) / w_sum
        var_c = math.fsum(ws[i] * (c_tr[i] - mean_c) ** 2 for i in range(n)) / w_sum
        sd_c = math.sqrt(var_c) if var_c > 1e-24 else 0.0
        if sd_c <= 1e-12:
            sd_c = 0.0

        zc_tr = [((c_tr[i] - mean_c) / sd_c) if sd_c > 0.0 else 0.0 for i in range(n)]
        zc_te = [((float(cues[i]) - mean_c) / sd_c) if sd_c > 0.0 else 0.0 for i in te_idx]

        col = [0.0] * dim
        diag_c = lam
        aty_c = 0.0
        for i in range(n):
            wzc = ws[i] * zc_tr[i]
            if wzc != 0.0:
                zi = z_tr[i]
                for r in range(dim):
                    col[r] += wzc * zi[r]
                diag_c += wzc * zc_tr[i]
                aty_c += wzc * y_tr[i]

        ata = [row[:] + [col[r]] for r, row in enumerate(f["ata_b"])]
        ata.append(col[:] + [diag_c])
        aty = f["aty_b"] + [aty_c]
        beta = solve_linear(ata, aty)

        mse_c = 0.0
        for i in range(len(te_idx)):
            zi = z_te[i]
            pred = beta[dim] * zc_te[i]
            for j in range(dim):
                pred += beta[j] * zi[j]
            diff = y_te[i] - pred
            mse_c += diff * diff
        mse_c /= len(te_idx)
        total_gain += (f["mse_b"] - mse_c)
    return total_gain / len(folds)


def cyclic_rotation_test(
    cases: list[PairCase],
    x_base: list[list[float]],
    cues: list[int],
    ys: list[float],
    obs_gain: float,
    n_rot: int = 1000,
    seed: int = 20261222,
    lam: float = 10.0,
) -> tuple[float, float, float]:
    dates = [c.date for c in cases]
    folds = _precompute_lodo_folds(x_base, ys, dates, lam=lam)

    # Group indices by tag, chronologically sorted by (t_x1, row_id).
    by_tag: dict[str, list[int]] = defaultdict(list)
    for idx, c in enumerate(cases):
        by_tag[c.tag].append(idx)
    tag_groups = []
    for tag in sorted(by_tag.keys()):
        idxs = sorted(by_tag[tag], key=lambda i: (cases[i].t_x1, cases[i].row_id))
        tag_cues = [cues[i] for i in idxs]
        tag_groups.append((idxs, tag_cues))

    rng = random.Random(seed)
    gains = []
    ge_count = 0
    rot_cues = cues[:]
    for _ in range(n_rot):
        for idxs, orig in tag_groups:
            m = len(idxs)
            shift = rng.randrange(1, m) if m > 1 else 0
            for k, i_pos in enumerate(idxs):
                rot_cues[i_pos] = orig[(k + shift) % m]
        g = _fast_lodo_gain(folds, rot_cues)
        gains.append(g)
        if g >= obs_gain - 1e-15:
            ge_count += 1
    p_rot = (1 + ge_count) / (n_rot + 1)
    gains.sort()
    p95 = gains[int(0.95 * (n_rot - 1))]
    mean_g = sum(gains) / len(gains)
    return p_rot, mean_g, p95


def evaluate_suite(
    cases: list[PairCase],
    target_attr: str,
    placebo_attr: str,
    placebo_x_fn,
    expected_sign: int,  # -1 for convergence (<0), +1 for >0
    n_rot: int = 1000,
    lam: float = 10.0,
    cue_override: list[int] | None = None,
) -> dict:
    x_base = [list(c.features) for c in cases]
    cues = cue_override if cue_override is not None else [c.cue for c in cases]
    ys = [getattr(c, target_attr) for c in cases]
    dates = [c.date for c in cases]

    n_c1 = sum(cues)
    n_c0 = len(cues) - n_c1
    uniq_dates = sorted(set(dates))
    mixed_dates = sum(
        1 for d in uniq_dates
        if sum(cues[i] for i in range(len(cases)) if dates[i] == d) >= 3
        and sum(1 - cues[i] for i in range(len(cases)) if dates[i] == d) >= 3
    )
    support_ok = (mixed_dates >= 3 and n_c1 >= 25 and n_c0 >= 25)

    primary = lodo_score_arrays(x_base, cues, ys, dates, lam=lam)
    n_dates = len(uniq_dates)
    if expected_sign < 0:
        sign_folds = sum(1 for b in primary["fold_betas"].values() if b < 0.0)
        full_sign_ok = primary["full_beta_cue"] < 0.0
    else:
        sign_folds = sum(1 for b in primary["fold_betas"].values() if b > 0.0)
        full_sign_ok = primary["full_beta_cue"] > 0.0

    # Delete-one-date jackknife (requires >= 3 dates so omitting one leaves >= 2).
    jk_gains = []
    if n_dates >= 3:
        for drop_d in uniq_dates:
            keep = [i for i, d in enumerate(dates) if d != drop_d]
            rk = lodo_score_arrays(
                [x_base[i] for i in keep],
                [cues[i] for i in keep],
                [ys[i] for i in keep],
                [dates[i] for i in keep],
                lam=lam,
            )
            jk_gains.append((drop_d, rk["eq_gain"], rk["rel_gain"]))
        jk_min = min(g for _, g, _ in jk_gains)
        jk_max = max(g for _, g, _ in jk_gains)
    else:
        jk_min = math.nan
        jk_max = math.nan

    p_rot, rot_mean, rot_p95 = cyclic_rotation_test(
        cases, x_base, cues, ys, primary["eq_gain"], n_rot=n_rot, lam=lam,
    )

    x_plac = [placebo_x_fn(c) for c in cases]
    y_plac = [getattr(c, placebo_attr) for c in cases]
    placebo = lodo_score_arrays(x_plac, cues, y_plac, dates, lam=lam)

    maj_needed = (n_dates // 2) + 1
    g1 = (primary["eq_gain"] > 0.0 and primary["rel_gain"] >= 0.01)
    g2 = (sign_folds >= maj_needed and full_sign_ok)
    g3 = (math.isfinite(jk_min) and jk_min > 0.0)
    g4 = (p_rot < 0.05)
    g5 = (placebo["eq_gain"] < primary["eq_gain"])

    if not support_ok:
        verdict = "INCONCLUSIVE (below support floor)"
    elif g1 and g2 and g3 and g4 and g5:
        verdict = "CANDIDATE POSITIVE (exploratory on reused dates)"
    else:
        verdict = "FAILED (retire prediction)"

    return {
        "n": len(cases),
        "n_cue1": n_c1,
        "n_cue0": n_c0,
        "n_dates": n_dates,
        "mixed_dates": mixed_dates,
        "support_ok": support_ok,
        "primary": primary,
        "sign_folds": sign_folds,
        "maj_needed": maj_needed,
        "jk_gains": jk_gains,
        "jk_min": jk_min,
        "jk_max": jk_max,
        "p_rot": p_rot,
        "rot_mean": rot_mean,
        "rot_p95": rot_p95,
        "placebo": placebo,
        "gates": {"g1": g1, "g2": g2, "g3": g3, "g4": g4, "g5": g5},
        "verdict": verdict,
    }


def placebo_x_align(c: PairCase) -> list[float]:
    # [align(t_B1 - 5.0), vsep_pred, prior_vsep_change_5s, mean_depth, mean_vspeed, other_15s, wearer_15s, prior_a_clicking]
    return [c.align_pre5, c.features[3], c.features[4], c.features[5], c.features[6], c.features[7], c.features[8], c.features[9]]


def placebo_x_vsep(c: PairCase) -> list[float]:
    # [vsep(t_B1 - 5.0), align_pred, prior_align_change_5s, during_align_change_1s, mean_depth, mean_vspeed, other_15s, wearer_15s, prior_a_clicking]
    return [c.vsep_pre5, c.features[0], c.features[1], c.features[2], c.features[5], c.features[6], c.features[7], c.features[8], c.features[9]]


def print_lodo_table(title: str, res: dict, unit: str = "deg") -> None:
    print(f"\n--- {title} ---")
    print(f"{'Date':10s} {'N':>4s} {'Cue1':>5s} {'Cue0':>5s} {'MSE_base':>10s} {'MSE_cue':>10s} {'Gain':>10s} {'Beta_cue':>10s}")
    for d, v in sorted(res["per_date"].items()):
        b = v.get("beta_cue", float("nan"))
        b_s = f"{b:+.5f}" if math.isfinite(b) else "      —"
        print(f"{d:10s} {v['n']:4d} {v['n_cue1']:5d} {v['n_cue0']:5d} {v['mse_base']:10.4f} {v['mse_cue']:10.4f} {v['gain']:+10.4f} {b_s:>10s}")
    rel = 100.0 * res["rel_gain"] if math.isfinite(res.get("rel_gain", float("nan"))) else float("nan")
    print(f"Equal-date MSE: base={res['eq_base']:.4f}, cue={res['eq_cue']:.4f}, gain={res['eq_gain']:+.4f} ({rel:+.2f}%)")
    if "eq_mae_base" in res:
        print(f"Equal-date MAE: base={res['eq_mae_base']:.4f} {unit}, cue={res['eq_mae_cue']:.4f} {unit}, saving={res['eq_mae_base'] - res['eq_mae_cue']:+.4f} {unit}")
    if "full_beta_cue" in res:
        print(f"Full-fit beta_cue (unstandardized): {res['full_beta_cue']:+.5f} {unit}")


def run_selftest() -> None:
    print("=== RUNNING SELF-TESTS ===")
    # 1. Linear solver exactness.
    a = [[5.0, 1.2, -0.4], [1.2, 4.0, 0.7], [-0.4, 0.7, 3.0]]
    true_x = [-2.5, 1.25, 0.75]
    b = [sum(a[i][j] * true_x[j] for j in range(3)) for i in range(3)]
    got_x = solve_linear(a, b)
    err = max(abs(g - t) for g, t in zip(got_x, true_x))
    assert err < 1e-12, f"Linear solver error {err}"
    print(f"[PASS] Linear solver accuracy: max err = {err:.2e}")

    # 2. Cross-tag clock alignment & densest 3 s window + <5 rejection.
    d = Decimal
    syn_rows = []
    rid = 2
    true_off = d("-1234.560")
    for k in range(8):
        t_a = d(str(2000 + 20 * k))
        t_b = t_a + true_off + d("0.010") * (k % 3 - 1)
        icis = (d("0.150") + d("0.010") * k, d("0.200"), d("0.250"))
        clicks_a = (t_a, t_a + icis[0], t_a + icis[0] + icis[1], t_a + icis[0] + icis[1] + icis[2])
        clicks_b = (t_b, t_b + icis[0], t_b + icis[0] + icis[1], t_b + icis[0] + icis[1] + icis[2])
        syn_rows.append(CodaRow(rid, "sw99a", "2099-01-01", "r1", 1, 1, t_a, 4, icis, clicks_a, True))
        rid += 1
        syn_rows.append(CodaRow(rid, "sw99b", "2099-01-01", "r1", 0, 2, t_b, 4, icis, clicks_b, True))
        rid += 1
    # Add 2 false matches far away + 1 double-Focal=1 disputed match at the true offset.
    icis_d = (d("0.310"), d("0.320"), d("0.330"))
    syn_rows.append(CodaRow(rid, "sw99a", "2099-01-01", "r1", 1, 1, d("3000"), 4, icis_d, (d("3000"),), True))
    syn_rows.append(CodaRow(rid + 1, "sw99b", "2099-01-01", "r1", 1, 1, d("3000") + true_off, 4, icis_d, (d("3000") + true_off,), True))
    rid += 2
    # Add an unsynchronized pair with only 3 matches.
    for k in range(3):
        icis_u = (d("0.400") + d("0.010") * k, d("0.450"))
        syn_rows.append(CodaRow(rid, "sw98a", "2099-01-02", "r1", 1, 1, d(str(100 + 10 * k)), 3, icis_u, (d("0"),), True))
        syn_rows.append(CodaRow(rid + 1, "sw98b", "2099-01-02", "r1", 0, 2, d(str(500 + 10 * k)), 3, icis_u, (d("0"),), True))
        rid += 2

    clks, disp = align_pair_clocks(
        syn_rows,
        [("2099-01-01", "sw99a", "sw99b", "dev"), ("2099-01-02", "sw98a", "sw98b", "dev")],
    )
    assert clks["2099-01-01"].synchronized and abs(clks["2099-01-01"].offset_ab - true_off) <= d("0.010")
    assert clks["2099-01-01"].disputed_pairs == 1 and len(disp) == 2
    assert not clks["2099-01-02"].synchronized and clks["2099-01-02"].window_matches == 3
    print(f"[PASS] Cross-tag clock alignment: offset={clks['2099-01-01'].offset_ab}, disputed=1, <5 pair rejected")

    # 3. Bit-for-bit zero future sensor leakage on BOTH Tag A and Tag B.
    fs_a = d("10")
    fs_b = d("12.5")
    n_a, n_b = 2000, 2500
    pa = array("d", [10.0 + 0.002 * i for i in range(n_a)])
    pit_a = array("d", [0.15 * math.sin(i / 40.0) for i in range(n_a)])
    hd_a = array("d", [0.4 * math.cos(i / 55.0) for i in range(n_a)])
    pb = array("d", [14.0 - 0.001 * i for i in range(n_b)])
    pit_b = array("d", [-0.10 * math.cos(i / 45.0) for i in range(n_b)])
    hd_b = array("d", [-0.5 * math.sin(i / 60.0) for i in range(n_b)])

    sa_clean = TagSensor("sw99a", fs_a, 10, n_a - 300, pa, pit_a, hd_a, 1.0)
    sb_clean = TagSensor("sw99b", fs_b, 12, n_b - 375, pb, pit_b, hd_b, 1.0)

    # Anchor on sw99a at t_x1 = 60.0 -> t_pred_x = 61.0 (idx 610).
    # Offset = -10.0 -> t_y1 = 50.0 -> t_pred_y = 51.0 (idx floor(12.5*51.0)=637).
    pa2, pit_a2, hd_a2 = array("d", pa), array("d", pit_a), array("d", hd_a)
    pb2, pit_b2, hd_b2 = array("d", pb), array("d", pit_b), array("d", hd_b)
    for k in range(611, n_a):
        pa2[k] += 40.0
        pit_a2[k] += 0.8
        hd_a2[k] += 1.1
    for k in range(638, n_b):
        pb2[k] += 35.0
        pit_b2[k] -= 0.7
        hd_b2[k] -= 1.3
    sa_pert = TagSensor("sw99a", fs_a, 10, n_a - 300, pa2, pit_a2, hd_a2, 1.0)
    sb_pert = TagSensor("sw99b", fs_b, 12, n_b - 375, pb2, pit_b2, hd_b2, 1.0)

    leak_clock = PairClock("2099-01-01", "sw99a", "sw99b", "dev", 10, 10, True, d("-10"), 0.01, 0, frozenset())
    leak_rows = [
        CodaRow(2, "sw99a", "2099-01-01", "r1", 0, 2, d("55.0"), 4, (d("0.2"),) * 3, (d("55.0"), d("55.2"), d("55.4"), d("55.6")), True),
        CodaRow(3, "sw99a", "2099-01-01", "r1", 1, 1, d("60.0"), 4, (d("0.2"),) * 3, (d("60.0"), d("60.2"), d("60.4"), d("60.6")), True),
        CodaRow(4, "sw99a", "2099-01-01", "r1", 0, 2, d("60.35"), 4, (d("0.15"),) * 3, (d("60.35"), d("60.50"), d("60.65"), d("60.80")), True),
    ]
    c_clean, _ = extract_pair_cases(leak_clock, leak_rows, sa_clean, sb_clean, set())
    c_pert, _ = extract_pair_cases(leak_clock, leak_rows, sa_pert, sb_pert, set())
    assert len(c_clean) == 1 and len(c_pert) == 1
    assert c_clean[0].features == c_pert[0].features, "Future sensor leakage in features!"
    assert c_clean[0].y_align_pre == c_pert[0].y_align_pre
    assert c_clean[0].y_vsep_pre == c_pert[0].y_vsep_pre
    assert c_clean[0].cue == c_pert[0].cue == 1
    assert c_clean[0].y_align != c_pert[0].y_align
    assert c_clean[0].y_vsep != c_pert[0].y_vsep
    print("[PASS] Zero future sensor leakage on both 10 Hz and 12.5 Hz tags verified bit-for-bit")

    # 4. Synthetic planted convergence (-12 deg) vs shared-state null + fast-rotation parity.
    def make_syn(planted_deg: float, shared_conf: float, seed: int) -> list[PairCase]:
        rng = random.Random(seed)
        out = []
        for d_i in range(5):
            date = f"2099-01-{d_i + 1:02d}"
            for k in range(50):
                state = rng.gauss(0.0, 1.0)
                p_cue = 1.0 / (1.0 + math.exp(-(shared_conf * state - 0.2)))
                cue = 1 if rng.random() < p_cue else 0
                align_pre5 = max(5.0, min(175.0, 75.0 + 25.0 * rng.gauss(0, 1)))
                prior_chg = -0.25 * (align_pre5 - 70.0) - 5.0 * shared_conf * state + rng.gauss(0, 8.0)
                align_b1 = max(2.0, min(178.0, align_pre5 + prior_chg))
                dur_chg = -1.0 * shared_conf * state + rng.gauss(0, 3.0)
                align_pred = max(2.0, min(178.0, align_b1 + dur_chg))
                post_chg = -0.30 * (align_pred - 70.0) - 5.0 * shared_conf * state + planted_deg * cue + rng.gauss(0, 10.0)
                vsep_pre5 = abs(10.0 + 4.0 * rng.gauss(0, 1))
                vsep_b1 = abs(vsep_pre5 + rng.gauss(0, 2.0))
                vsep_pred = abs(vsep_b1 + rng.gauss(0, 0.8))
                vsep_post = abs(vsep_pred + rng.gauss(0, 2.5))
                feats = (
                    align_pred,
                    align_b1 - align_pre5,
                    align_pred - align_b1,
                    vsep_pred,
                    vsep_b1 - vsep_pre5,
                    20.0 + 5.0 * rng.gauss(0, 1),
                    rng.gauss(0, 0.3),
                    float(max(1, int(3 + shared_conf * state))),
                    2.0,
                    0.0,
                )
                out.append(PairCase(
                    date=date, split="dev", pair_label=f"sw9{d_i}a/b", tag=f"sw9{d_i}a", partner_tag=f"sw9{d_i}b",
                    direction="A", rec="r1", row_id=k + 2, t_pair=Decimal(str(10 * k)),
                    t_x1=10.0 * k, t_pred=10.0 * k + 1.0, cue=cue, cue_row_id=None, cue_lag_s=0.3 if cue else None,
                    confirmed_partner_wearer=cue,
                    y_align=post_chg, y_vsep=vsep_post - vsep_pred,
                    y_align_pre=align_b1 - align_pre5, y_vsep_pre=vsep_b1 - vsep_pre5,
                    y_cos_align=math.cos(math.radians(max(0.0, min(180.0, align_pred + post_chg)))) - math.cos(math.radians(align_pred)),
                    align_pre5=align_pre5, align_b1=align_b1, align_pred=align_pred, align_post5=align_pred + post_chg,
                    vsep_pre5=vsep_pre5, vsep_b1=vsep_b1, vsep_pred=vsep_pred, vsep_post10=vsep_post,
                    features=feats,
                ))
        return out

    syn_pos = make_syn(planted_deg=-12.0, shared_conf=0.6, seed=1101)
    # Verify fast precomputed LODO matches full lodo_score_arrays to <1e-12.
    xb_s = [list(c.features) for c in syn_pos]
    c_s = [c.cue for c in syn_pos]
    y_s = [c.y_align for c in syn_pos]
    d_s = [c.date for c in syn_pos]
    full_g = lodo_score_arrays(xb_s, c_s, y_s, d_s, lam=10.0)["eq_gain"]
    fast_g = _fast_lodo_gain(_precompute_lodo_folds(xb_s, y_s, d_s, lam=10.0), c_s)
    assert abs(full_g - fast_g) < 1e-12, f"Fast vs full mismatch: {full_g} vs {fast_g}"
    print(f"[PASS] Fast rotation solver matches full LODO: diff = {abs(full_g - fast_g):.2e}")

    res_pos = evaluate_suite(syn_pos, "y_align", "y_align_pre", placebo_x_align, expected_sign=-1, n_rot=200)
    assert res_pos["support_ok"] and all(res_pos["gates"].values()), f"Planted positive failed: {res_pos['gates']}"
    print(f"[PASS] Synthetic planted -12 deg convergence: rel_gain={100*res_pos['primary']['rel_gain']:+.2f}%, "
          f"folds={res_pos['sign_folds']}/5, p_rot={res_pos['p_rot']:.4f}")

    syn_null = make_syn(planted_deg=0.0, shared_conf=1.6, seed=2201)
    res_null = evaluate_suite(syn_null, "y_align", "y_align_pre", placebo_x_align, expected_sign=-1, n_rot=200)
    assert not all(res_null["gates"].values()), f"Shared-state null false positive: {res_null['gates']}"
    print(f"[PASS] Synthetic shared-state null: rel_gain={100*res_null['primary']['rel_gain']:+.2f}%, "
          f"p_rot={res_null['p_rot']:.4f}, verdict={res_null['verdict']}")
    print("=== ALL SELF-TESTS PASSED ===")


def main() -> None:
    ap = argparse.ArgumentParser(description="Score paired-tag two-whale alignment & vertical convergence.")
    ap.add_argument("input_dir", nargs="?", type=Path, help="External input directory ($D)")
    ap.add_argument("--selftest", action="store_true", help="Run synthetic and leakage self-tests")
    ap.add_argument("--details", action="store_true", help="Print per-case biggest wins/misses and diagnostics")
    ap.add_argument("--rotations", type=int, default=1000, help="Cyclic rotations (default 1000)")
    args = ap.parse_args()

    if args.selftest:
        run_selftest()
        if args.input_dir is None:
            return
    if args.input_dir is None:
        ap.error("input_dir is required unless --selftest is used alone")

    root = args.input_dir
    rows = load_s19a(root)
    clocks, disputed = align_pair_clocks(rows, ALL_SAME_DATE_PAIRS)

    print(f"Loaded S19A: {len(rows)} rows; cross-tag disputed wearer rows: {len(disputed)}")
    print("\n=== CROSS-TAG CLOCK ALIGNMENT (ALL 7 SAME-DATE PAIRS) ===")
    print(f"{'Date':10s} {'Split':5s} {'Pair':13s} {'GapM':>5s} {'Win3s':>5s} {'Sync':>5s} {'Offset_AB (s)':>14s} {'Span(s)':>8s} {'DispF1':>6s} {'ConfP':>6s}")
    for date, ta, tb, split in ALL_SAME_DATE_PAIRS:
        ck = clocks[date]
        off_s = f"{float(ck.offset_ab):+14.3f}" if ck.offset_ab is not None else "             —"
        sp_s = f"{ck.window_span_s:8.3f}" if ck.window_span_s is not None else "       —"
        print(f"{date:10s} {split:5s} {ta + '/' + tb:13s} {ck.total_gap_matches:5d} {ck.window_matches:5d} "
              f"{'YES' if ck.synchronized else 'NO':>5s} {off_s} {sp_s} {ck.disputed_pairs:6d} {len(ck.confirmed_partner_rows):6d}")

    synced_pairs = [(d, ta, tb, sp) for d, ta, tb, sp in ALL_SAME_DATE_PAIRS if clocks[d].synchronized]
    sensors: dict[str, TagSensor] = {}
    for _, ta, tb, _ in synced_pairs:
        sensors[ta] = load_sensor(root, ta)
        sensors[tb] = load_sensor(root, tb)
    print("\n=== LOADED S06 SENSORS (SHA-256 + RADIAN + ||A|| VERIFIED) ===")
    for t in sorted(sensors.keys()):
        s = sensors[t]
        print(f"  {t:7s}: fs={str(s.fs):4s} Hz, N={len(s.p):7d}, end_idx={s.end_idx:7d}, median(||A||)={s.a_norm_med:.4f}")

    def collect_all(spacing_s: Decimal | None = Decimal("5"), offset_jitter: Decimal = Decimal("0"), direction_filter: str | None = None):
        all_cases: list[PairCase] = []
        cnts: dict[str, Counter] = {}
        for d, ta, tb, _ in synced_pairs:
            cs, cnt = extract_pair_cases(
                clocks[d], rows, sensors[ta], sensors[tb], disputed,
                spacing_s=spacing_s, offset_jitter=offset_jitter, direction_filter=direction_filter,
            )
            all_cases.extend(cs)
            cnts[d] = cnt
        return all_cases, cnts

    all_cases, pair_cnts = collect_all(spacing_s=Decimal("5"))
    print("\n=== PAIRED-SYNC EXCLUSIONS (5 SYNCHRONIZED DATES, 5 s PAIR-CLOCK SPACING) ===")
    print(f"{'Date':10s} {'Split':5s} {'Pair':13s} {'All':>5s} {'BlkF':>5s} {'Wear':>5s} {'Short':>5s} {'Disp':>5s} {'Cov':>5s} {'NoEx':>5s} {'Amb':>5s} {'Spac':>5s} {'Kept':>5s} {'Cue1':>5s} {'Cue0':>5s} {'ConfY':>5s}")
    tot = Counter()
    for d, ta, tb, sp in synced_pairs:
        c = pair_cnts[d]
        cs = [x for x in all_cases if x.date == d]
        c1 = sum(x.cue for x in cs)
        c0 = len(cs) - c1
        cy = sum(x.confirmed_partner_wearer for x in cs)
        print(f"{d:10s} {sp:5s} {ta + '/' + tb:13s} {c['all_rows']:5d} {c['blank_focal_rows']:5d} {c['wearer_rows']:5d} "
              f"{c['excl_short_or_invalid']:5d} {c['excl_disputed_credit']:5d} {c['excl_coverage']:5d} "
              f"{c['excl_no_active_exchange']:5d} {c['excl_ambiguous_entry']:5d} {c['excl_spacing']:5d} "
              f"{c['kept']:5d} {c1:5d} {c0:5d} {cy:5d}")
        tot.update(c)
    tot_c1 = sum(x.cue for x in all_cases)
    tot_c0 = len(all_cases) - tot_c1
    tot_cy = sum(x.confirmed_partner_wearer for x in all_cases)
    print(f"{'TOTAL':10s} {'all':5s} {'5 pairs':13s} {tot['all_rows']:5d} {tot['blank_focal_rows']:5d} {tot['wearer_rows']:5d} "
          f"{tot['excl_short_or_invalid']:5d} {tot['excl_disputed_credit']:5d} {tot['excl_coverage']:5d} "
          f"{tot['excl_no_active_exchange']:5d} {tot['excl_ambiguous_entry']:5d} {tot['excl_spacing']:5d} "
          f"{tot['kept']:5d} {tot_c1:5d} {tot_c0:5d} {tot_cy:5d}")

    # Descriptive raw summaries.
    print("\n=== RAW DESCRIPTIVE SUMMARIES (ALL 5 SYNCHRONIZED DATES) ===")
    for label, sub in [
        ("cue=1 (overlap entry)", [c for c in all_cases if c.cue == 1]),
        ("cue=0 (non-overlap)", [c for c in all_cases if c.cue == 0]),
        ("cue=1 confirmed Tag-Y wearer", [c for c in all_cases if c.confirmed_partner_wearer == 1]),
    ]:
        if sub:
            print(f"  {label:30s} (n={len(sub):3d}): "
                  f"align(t_pred)={statistics.mean(c.align_pred for c in sub):5.2f} deg, "
                  f"d_align_pre5={statistics.mean(c.y_align_pre for c in sub):+6.2f} deg, "
                  f"d_align_post5={statistics.mean(c.y_align for c in sub):+6.2f} deg (med={statistics.median(c.y_align for c in sub):+6.2f}) | "
                  f"vsep(t_pred)={statistics.mean(c.vsep_pred for c in sub):5.2f} m, "
                  f"d_vsep_post10={statistics.mean(c.y_vsep for c in sub):+6.2f} m (med={statistics.median(c.y_vsep for c in sub):+6.2f})")

    # 1. ALL-5-DATE LODO (PRIMARY TARGET: Y_align)
    res_all5 = evaluate_suite(all_cases, "y_align", "y_align_pre", placebo_x_align, expected_sign=-1, n_rot=args.rotations)
    print("\n=================================================================")
    print("PRIMARY TARGET (Y_align): ALL-5-DATE LODO (3 dev + 2 spent dates)")
    print("=================================================================")
    print(f"Support check: mixed_dates(>=[3,3])={res_all5['mixed_dates']}/{res_all5['n_dates']} (need >=3), "
          f"cue1={res_all5['n_cue1']} (>=25), cue0={res_all5['n_cue0']} (>=25) -> {'PASS' if res_all5['support_ok'] else 'UNDERPOWERED'}")
    print_lodo_table("ALL-5-DATE LODO: Y_align (deg, expected beta_cue < 0)", res_all5["primary"], unit="deg")
    print(f"Negative beta_cue folds: {res_all5['sign_folds']}/{res_all5['n_dates']} (need >={res_all5['maj_needed']})")
    print("\n--- DELETE-ONE-DATE JACKKNIFE (ALL-5-DATE, Y_align) ---")
    for drop_d, jg, jrel in res_all5["jk_gains"]:
        print(f"  omit {drop_d}: eq_gain = {jg:+.4f} ({100*jrel:+.2f}%)")
    print(f"Jackknife gain range: [{res_all5['jk_min']:+.4f}, {res_all5['jk_max']:+.4f}]")
    print(f"\n--- WITHIN-TAG CYCLIC ROTATION ({args.rotations} draws, ALL-5-DATE Y_align) ---")
    print(f"Observed gain={res_all5['primary']['eq_gain']:+.4f}, rot_mean={res_all5['rot_mean']:+.4f}, "
          f"rot_p95={res_all5['rot_p95']:+.4f}, one-sided p_rot={res_all5['p_rot']:.4f}")
    print_lodo_table("PRE-CUE PLACEBO (ALL-5-DATE): Y_align_pre = align(t_B1) - align(t_B1-5)", res_all5["placebo"], unit="deg")

    g = res_all5["gates"]
    print("\n=== ALL-5-DATE PRIMARY VERDICT (Y_align) ===")
    print(f"Support floor:   {'PASS' if res_all5['support_ok'] else 'FAIL'}")
    print(f"Gate 1 (rel>=1%):{'PASS' if g['g1'] else 'FAIL'} (gain={res_all5['primary']['eq_gain']:+.4f}, rel={100*res_all5['primary']['rel_gain']:+.2f}%)")
    print(f"Gate 2 (sign<0): {'PASS' if g['g2'] else 'FAIL'} (neg_folds={res_all5['sign_folds']}/{res_all5['n_dates']}, full_beta={res_all5['primary']['full_beta_cue']:+.5f})")
    print(f"Gate 3 (jk>0):   {'PASS' if g['g3'] else 'FAIL'} (jk_min={res_all5['jk_min']:+.4f})")
    print(f"Gate 4 (p<.05):  {'PASS' if g['g4'] else 'FAIL'} (p_rot={res_all5['p_rot']:.4f})")
    print(f"Gate 5 (plac):   {'PASS' if g['g5'] else 'FAIL'} (placebo_gain={res_all5['placebo']['eq_gain']:+.4f} vs post={res_all5['primary']['eq_gain']:+.4f})")
    print(f"VERDICT (ALL-5-DATE Y_align): {res_all5['verdict']}")

    # 2. 3-DEV-DATE LODO + 2-LATER-DATE TRANSFER (Y_align)
    dev_cases = [c for c in all_cases if c.split == "dev"]
    later_cases = [c for c in all_cases if c.split == "later"]
    res_dev3 = evaluate_suite(dev_cases, "y_align", "y_align_pre", placebo_x_align, expected_sign=-1, n_rot=args.rotations)
    later_tr_align = eval_transfer_arrays(
        res_dev3["primary"]["full_models"],
        [list(c.features) for c in later_cases],
        [c.cue for c in later_cases],
        [c.y_align for c in later_cases],
        [c.date for c in later_cases],
    )
    print("\n=================================================================")
    print("PRIMARY TARGET (Y_align): 3-DEV-DATE LODO & 2-LATER-DATE TRANSFER")
    print("=================================================================")
    print(f"3-dev support: mixed_dates={res_dev3['mixed_dates']}/{res_dev3['n_dates']}, cue1={res_dev3['n_cue1']}, cue0={res_dev3['n_cue0']} -> {'PASS' if res_dev3['support_ok'] else 'UNDERPOWERED'}")
    print_lodo_table("3-DEV-DATE LODO: Y_align", res_dev3["primary"], unit="deg")
    print(f"3-dev neg_folds={res_dev3['sign_folds']}/{res_dev3['n_dates']}, jk=[{res_dev3['jk_min']:+.4f}, {res_dev3['jk_max']:+.4f}], "
          f"p_rot={res_dev3['p_rot']:.4f}, placebo_gain={res_dev3['placebo']['eq_gain']:+.4f}")
    print(f"VERDICT (3-DEV-DATE Y_align): {res_dev3['verdict']}")
    print_lodo_table("2-LATER-DATE TRANSFER (frozen 3-dev model -> spent dates 2015-04-01, 2016-05-12): Y_align", later_tr_align, unit="deg")

    # 3. SECONDARY TARGET (Y_vsep): ALL-5-DATE LODO + 3-DEV + 2-LATER
    res_vsep5 = evaluate_suite(all_cases, "y_vsep", "y_vsep_pre", placebo_x_vsep, expected_sign=-1, n_rot=args.rotations)
    res_vsep3 = evaluate_suite(dev_cases, "y_vsep", "y_vsep_pre", placebo_x_vsep, expected_sign=-1, n_rot=args.rotations)
    later_tr_vsep = eval_transfer_arrays(
        res_vsep3["primary"]["full_models"],
        [list(c.features) for c in later_cases],
        [c.cue for c in later_cases],
        [c.y_vsep for c in later_cases],
        [c.date for c in later_cases],
    )
    print("\n=================================================================")
    print("SECONDARY TARGET (Y_vsep, 10 s): ALL-5-DATE LODO & 3-DEV/2-LATER")
    print("=================================================================")
    print_lodo_table("ALL-5-DATE LODO: Y_vsep (m, expected beta_cue < 0)", res_vsep5["primary"], unit="m")
    print(f"Neg folds={res_vsep5['sign_folds']}/{res_vsep5['n_dates']}, jk=[{res_vsep5['jk_min']:+.4f}, {res_vsep5['jk_max']:+.4f}], "
          f"p_rot={res_vsep5['p_rot']:.4f}, placebo_gain={res_vsep5['placebo']['eq_gain']:+.4f}, verdict={res_vsep5['verdict']}")
    print_lodo_table("3-DEV-DATE LODO: Y_vsep (m)", res_vsep3["primary"], unit="m")
    print(f"3-dev neg_folds={res_vsep3['sign_folds']}/{res_vsep3['n_dates']}, jk=[{res_vsep3['jk_min']:+.4f}, {res_vsep3['jk_max']:+.4f}], p_rot={res_vsep3['p_rot']:.4f}")
    print_lodo_table("2-LATER-DATE TRANSFER: Y_vsep (m)", later_tr_vsep, unit="m")

    # 4. PLANNED SENSITIVITIES (ALL-5-DATE)
    print("\n=== PLANNED SENSITIVITIES (ALL 5 SYNCHRONIZED DATES) ===")

    # S1: Confirmed Tag-Y wearer overlap (a) subset dropping unconfirmed cue=1, (b) recoding cue = confirmed_partner_wearer
    sub_conf = [c for c in all_cases if c.cue == 0 or c.confirmed_partner_wearer == 1]
    if len({c.date for c in sub_conf}) >= 2:
        r_sc = lodo_score_arrays([list(c.features) for c in sub_conf], [c.cue for c in sub_conf], [c.y_align for c in sub_conf], [c.date for c in sub_conf])
        r_sc_v = lodo_score_arrays([list(c.features) for c in sub_conf], [c.cue for c in sub_conf], [c.y_vsep for c in sub_conf], [c.date for c in sub_conf])
        print(f"1a. Confirmed Tag-Y wearer subset (drop unconf cue=1; n={len(sub_conf)}, c1={sum(c.cue for c in sub_conf)}, dates={len({c.date for c in sub_conf})}):")
        print(f"    Y_align: base={r_sc['eq_base']:.4f}, cue={r_sc['eq_cue']:.4f}, gain={r_sc['eq_gain']:+.4f} ({100*r_sc['rel_gain']:+.2f}%), beta={r_sc['full_beta_cue']:+.4f}")
        print(f"    Y_vsep:  base={r_sc_v['eq_base']:.4f}, cue={r_sc_v['eq_cue']:.4f}, gain={r_sc_v['eq_gain']:+.4f} ({100*r_sc_v['rel_gain']:+.2f}%), beta={r_sc_v['full_beta_cue']:+.4f}")
    r_rec = lodo_score_arrays([list(c.features) for c in all_cases], [c.confirmed_partner_wearer for c in all_cases], [c.y_align for c in all_cases], [c.date for c in all_cases])
    r_rec_v = lodo_score_arrays([list(c.features) for c in all_cases], [c.confirmed_partner_wearer for c in all_cases], [c.y_vsep for c in all_cases], [c.date for c in all_cases])
    print(f"1b. Recoded cue = confirmed Tag-Y wearer (n={len(all_cases)}, c1={sum(c.confirmed_partner_wearer for c in all_cases)}):")
    print(f"    Y_align: base={r_rec['eq_base']:.4f}, cue={r_rec['eq_cue']:.4f}, gain={r_rec['eq_gain']:+.4f} ({100*r_rec['rel_gain']:+.2f}%), beta={r_rec['full_beta_cue']:+.4f}")
    print(f"    Y_vsep:  base={r_rec_v['eq_base']:.4f}, cue={r_rec_v['eq_cue']:.4f}, gain={r_rec_v['eq_gain']:+.4f} ({100*r_rec_v['rel_gain']:+.2f}%), beta={r_rec_v['full_beta_cue']:+.4f}")

    # S2: Spacing variants (10 s and unspaced)
    c10, _ = collect_all(spacing_s=Decimal("10"))
    r10_a = lodo_score_arrays([list(c.features) for c in c10], [c.cue for c in c10], [c.y_align for c in c10], [c.date for c in c10])
    r10_v = lodo_score_arrays([list(c.features) for c in c10], [c.cue for c in c10], [c.y_vsep for c in c10], [c.date for c in c10])
    print(f"2a. 10 s pair-clock spacing (n={len(c10)}, c1={sum(c.cue for c in c10)}):")
    print(f"    Y_align: base={r10_a['eq_base']:.4f}, cue={r10_a['eq_cue']:.4f}, gain={r10_a['eq_gain']:+.4f} ({100*r10_a['rel_gain']:+.2f}%), beta={r10_a['full_beta_cue']:+.4f}")
    print(f"    Y_vsep:  base={r10_v['eq_base']:.4f}, cue={r10_v['eq_cue']:.4f}, gain={r10_v['eq_gain']:+.4f} ({100*r10_v['rel_gain']:+.2f}%), beta={r10_v['full_beta_cue']:+.4f}")

    cun, _ = collect_all(spacing_s=None)
    run_a = lodo_score_arrays([list(c.features) for c in cun], [c.cue for c in cun], [c.y_align for c in cun], [c.date for c in cun])
    run_v = lodo_score_arrays([list(c.features) for c in cun], [c.cue for c in cun], [c.y_vsep for c in cun], [c.date for c in cun])
    print(f"2b. Unspaced anchors (n={len(cun)}, c1={sum(c.cue for c in cun)}):")
    print(f"    Y_align: base={run_a['eq_base']:.4f}, cue={run_a['eq_cue']:.4f}, gain={run_a['eq_gain']:+.4f} ({100*run_a['rel_gain']:+.2f}%), beta={run_a['full_beta_cue']:+.4f}")
    print(f"    Y_vsep:  base={run_v['eq_base']:.4f}, cue={run_v['eq_cue']:.4f}, gain={run_v['eq_gain']:+.4f} ({100*run_v['rel_gain']:+.2f}%), beta={run_v['full_beta_cue']:+.4f}")

    # S3: Single-direction views (Tag A only vs Tag B only)
    for d_dir, lbl in [("A", "Tag A only"), ("B", "Tag B only")]:
        cd, _ = collect_all(spacing_s=Decimal("5"), direction_filter=d_dir)
        if len({c.date for c in cd}) >= 2:
            rd = lodo_score_arrays([list(c.features) for c in cd], [c.cue for c in cd], [c.y_align for c in cd], [c.date for c in cd])
            print(f"3. {lbl:10s} (n={len(cd)}, c1={sum(c.cue for c in cd)}, dates={len({c.date for c in cd})}): "
                  f"Y_align gain={rd['eq_gain']:+.4f} ({100*rd['rel_gain']:+.2f}%), beta={rd['full_beta_cue']:+.4f}")

    # S4: Immediate 1 s alignment change [t_B1, t_pred] from pre-t_B1 baseline
    x_imm = [[c.align_b1, c.features[1], c.vsep_b1, c.features[4], c.features[5], c.features[6], c.features[7], c.features[8], c.features[9]] for c in all_cases]
    y_imm = [c.align_pred - c.align_b1 for c in all_cases]
    r_imm = lodo_score_arrays(x_imm, [c.cue for c in all_cases], y_imm, [c.date for c in all_cases])
    print(f"4. Immediate 1 s alignment change [t_B1, t_pred]: base={r_imm['eq_base']:.4f}, cue={r_imm['eq_cue']:.4f}, "
          f"gain={r_imm['eq_gain']:+.4f} ({100*r_imm['rel_gain']:+.2f}%), beta={r_imm['full_beta_cue']:+.4f}")

    # S5: Strict clean entry (prior_a_clicking == 0)
    cln = [c for c in all_cases if c.features[9] == 0.0]
    if len({c.date for c in cln}) >= 2:
        r_cln = lodo_score_arrays([list(c.features[:9]) for c in cln], [c.cue for c in cln], [c.y_align for c in cln], [c.date for c in cln])
        print(f"5. Strict clean entry (prior_a_clicking=0, n={len(cln)}, c1={sum(c.cue for c in cln)}): "
              f"Y_align gain={r_cln['eq_gain']:+.4f} ({100*r_cln['rel_gain']:+.2f}%), beta={r_cln['full_beta_cue']:+.4f}")

    # S6: Initially misaligned subset (align(t_pred) >= 30 deg)
    mis = [c for c in all_cases if c.align_pred >= 30.0]
    if len({c.date for c in mis}) >= 2:
        r_mis = lodo_score_arrays([list(c.features) for c in mis], [c.cue for c in mis], [c.y_align for c in mis], [c.date for c in mis])
        print(f"6. Misaligned subset (align>=30 deg, n={len(mis)}, c1={sum(c.cue for c in mis)}): "
              f"Y_align gain={r_mis['eq_gain']:+.4f} ({100*r_mis['rel_gain']:+.2f}%), beta={r_mis['full_beta_cue']:+.4f}")

    # S7: Clock-offset jitter (+/- 0.10 s)
    for jit in (Decimal("-0.10"), Decimal("0.10")):
        cj, _ = collect_all(spacing_s=Decimal("5"), offset_jitter=jit)
        rj = lodo_score_arrays([list(c.features) for c in cj], [c.cue for c in cj], [c.y_align for c in cj], [c.date for c in cj])
        print(f"7. Clock jitter {str(jit):>5s} s (n={len(cj)}, c1={sum(c.cue for c in cj)}): "
              f"Y_align gain={rj['eq_gain']:+.4f} ({100*rj['rel_gain']:+.2f}%), beta={rj['full_beta_cue']:+.4f}")

    # S8: Ridge lambda grid
    xb_all = [list(c.features) for c in all_cases]
    c_all = [c.cue for c in all_cases]
    y_all = [c.y_align for c in all_cases]
    d_all = [c.date for c in all_cases]
    for lam in (1.0, 10.0, 50.0):
        rl = lodo_score_arrays(xb_all, c_all, y_all, d_all, lam=lam)
        print(f"8. Ridge lambda={lam:4.1f}: base={rl['eq_base']:.4f}, cue={rl['eq_cue']:.4f}, "
              f"gain={rl['eq_gain']:+.4f} ({100*rl['rel_gain']:+.2f}%), beta={rl['full_beta_cue']:+.4f}")

    # S9: Cosine alignment target (expected beta_cue > 0)
    rcos = lodo_score_arrays(xb_all, c_all, [c.y_cos_align for c in all_cases], d_all, lam=10.0)
    print(f"9. Cosine alignment change (expected beta>0): base={rcos['eq_base']:.5f}, cue={rcos['eq_cue']:.5f}, "
          f"gain={rcos['eq_gain']:+.5f} ({100*rcos['rel_gain']:+.2f}%), beta={rcos['full_beta_cue']:+.5f}")

    if args.details:
        scored = []
        for idx, c in enumerate(all_cases):
            pb, pc = res_all5["primary"]["preds"][idx]
            eb = (c.y_align - pb) ** 2
            ec = (c.y_align - pc) ** 2
            scored.append((eb - ec, c, pb, pc))
        scored.sort(key=lambda x: x[0])
        print("\n=== LARGEST MISSES (Y_align: cue hurt most) ===")
        for dg, c, pb, pc in scored[:8]:
            print(f"  {c.date} {c.tag} row={c.row_id} cue={c.cue} (confY={c.confirmed_partner_wearer}) "
                  f"align: {c.align_pred:5.1f}->{c.align_post5:5.1f} (y={c.y_align:+6.1f} deg) | "
                  f"pred_b={pb:+6.1f} pred_c={pc:+6.1f} | dSE={dg:+8.2f}")
        print("\n=== LARGEST WINS (Y_align: cue helped most) ===")
        for dg, c, pb, pc in reversed(scored[-8:]):
            print(f"  {c.date} {c.tag} row={c.row_id} cue={c.cue} (confY={c.confirmed_partner_wearer}) "
                  f"align: {c.align_pred:5.1f}->{c.align_post5:5.1f} (y={c.y_align:+6.1f} deg) | "
                  f"pred_b={pb:+6.1f} pred_c={pc:+6.1f} | dSE={dg:+8.2f}")


if __name__ == "__main__":
    main()
