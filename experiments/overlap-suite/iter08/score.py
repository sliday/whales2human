"""Iteration 08 (reverse-causality): Does pre-call kinematic steadiness
prospectively predict companion overlap entry?

Implements the frozen plan in experiments/overlap-suite/iter08/plan.md using
only the Python 3.12 standard library. Verifies pinned SHA-256 checksums before
parsing S19A and S06 v2 inputs from an external directory ($D).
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
from operator import itemgetter, mul
from pathlib import Path
import random
import statistics
import struct
import sys
import time
import zlib

# Pinned SHA-256 digests (external to the checkout).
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

W02_RELEASE = {
    "sw061b": 26830, "sw078a": 35600, "sw085a": 34260, "sw090b": 32485,
    "sw106a": 30655, "sw106b": 32175, "sw114b": 23390, "sw119a": 33470, "sw119b": 31620,
}

BASE_NAMES = (
    "depth_b1",
    "vspeed_pre_5s",
    "abs_pitch_b1",
    "other_calls_15s",
    "wearer_calls_15s",
)
STEADY_NAMES = (
    "prior_turn_5s",
    "prior_path_5s",
    "prior_odba_5s",
)
POST_NAMES = (
    "post_turn_5s",
    "post_path_5s",
    "post_odba_5s",
)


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
    n5: int
    end_idx: int
    p: array
    pitch: array
    head: array
    ax: array
    ay: array
    az: array


@dataclass(frozen=True)
class RevAnchor:
    tag: str
    date: str
    rec: str
    row_id: int
    t_b1: float
    y: int                          # overlap_entry in {0, 1}
    cue_row_id: int | None
    cue_lag_s: float | None
    ipi_diff_ms: float | None
    prior_a_clicking: int           # diagnostic/sensitivity only
    depth_b1: float
    theta_pre: float
    theta_post: float
    odba_pre: float
    odba_post: float
    base_feats: tuple[float, ...]   # 5 strictly <= t_B1 features
    steady_feats: tuple[float, ...] # 3 strictly <= t_B1 features
    post_feats: tuple[float, ...]   # 3 strictly future [t_B1+1, t_B1+6] diagnostic features


def verify_sha256(path: Path, expected: str) -> bytes:
    raw = path.read_bytes()
    got = sha256(raw).hexdigest()
    if got != expected:
        raise ValueError(f"SHA-256 mismatch for {path.name}: got {got}, expected {expected}")
    return raw


def _parse_mat_v5_array(record: bytes):
    if len(record) < 56 or struct.unpack_from("<I", record, 0)[0] != 14:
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
    if kind not in dtype_map:
        raise ValueError(f"Unsupported MAT dtype {kind} for {name!r}")
    dtype = dtype_map[kind]
    expected_bytes = rows * cols * struct.calcsize("<" + dtype)
    if length != expected_bytes:
        raise ValueError(f"Unexpected byte length for {name!r}: {length} != {expected_bytes}")
    vals = array(dtype)
    vals.frombytes(raw)
    if sys.byteorder != "little":
        vals.byteswap()
    return name.decode("ascii"), rows, cols, vals


def load_sensor(root: Path, tag: str) -> TagSensor:
    _, mat_name, expected_sha = TAG_INFO[tag]
    raw = verify_sha256(root / "S06" / mat_name, expected_sha)
    if raw[126:128] != b"IM":
        raise ValueError(f"{mat_name}: expected little-endian MATLAB v5 header")
    cursor = 128
    found: dict[str, tuple[int, int, array]] = {}
    while cursor < len(raw):
        kind, count = struct.unpack_from("<II", raw, cursor)
        rec = raw[cursor:cursor + 8 + count]
        if len(rec) != count + 8:
            raise ValueError(f"{mat_name}: truncated element at {cursor}")
        if kind == 15:
            z = zlib.decompressobj()
            rec = z.decompress(rec[8:], 128_000_000)
            if not z.eof:
                raise ValueError(f"{mat_name}: compressed element exceeded buffer")
        parsed = _parse_mat_v5_array(rec)
        if parsed is not None:
            name, rows, cols, vals = parsed
            found[name] = (rows, cols, vals)
        cursor += 8 + count

    fs_r, fs_c, fs_arr = found["fs"]
    if fs_r * fs_c != 1 or fs_arr[0] not in (10.0, 12.5):
        raise ValueError(f"{mat_name}: unexpected fs={list(fs_arr)}")
    fs = Decimal("10") if fs_arr[0] == 10.0 else Decimal("12.5")
    n1 = int(fs)
    n5 = int(fs * Decimal("5"))

    for vn in ("p", "pitch", "head"):
        r, c, _ = found[vn]
        if 1 not in (r, c):
            raise ValueError(f"{mat_name}: {vn} not a vector ({r}x{c})")
    p = array("d", found["p"][2])
    pitch = array("d", found["pitch"][2])
    head = array("d", found["head"][2])
    n = len(p)
    if not (n == len(pitch) == len(head) and n > 200):
        raise ValueError(f"{mat_name}: mismatched vector lengths")

    # Unit check: radians.
    step = max(1, n // 5000)
    max_p = max(abs(pitch[i]) for i in range(0, n, step) if math.isfinite(pitch[i]))
    max_h = max(abs(head[i]) for i in range(0, n, step) if math.isfinite(head[i]))
    if max_p > math.pi / 2 + 0.15 or max_h > math.pi + 0.15:
        raise ValueError(f"{mat_name}: orientation not in radians (max_p={max_p}, max_h={max_h})")

    # Accelerometer matrix A: N x 3 in MATLAB column-major order.
    ar, ac, a_vals = found["A"]
    if ar != n or ac != 3:
        raise ValueError(f"{mat_name}: unexpected A shape {ar}x{ac} (expected {n}x3)")
    a_dbl = array("d", a_vals)
    ax = a_dbl[0:n]
    ay = a_dbl[n:2 * n]
    az = a_dbl[2 * n:3 * n]
    norms = [
        math.sqrt(ax[i] * ax[i] + ay[i] * ay[i] + az[i] * az[i])
        for i in range(0, n, step)
        if math.isfinite(ax[i]) and math.isfinite(ay[i]) and math.isfinite(az[i])
    ]
    med_norm = statistics.median(norms)
    if not (0.85 <= med_norm <= 1.15):
        raise ValueError(f"{mat_name}: median ||A|| = {med_norm:.4f} outside [0.85, 1.15]")

    p[0] = p[1]
    if tag in W02_RELEASE:
        end_idx = min(n, int(math.floor(fs * (Decimal(W02_RELEASE[tag]) - Decimal("30")))))
    else:
        end_idx = max(0, n - int(math.ceil(float(fs) * 30.0)))
    return TagSensor(tag=tag, fs=fs, n1=n1, n5=n5, end_idx=end_idx, p=p, pitch=pitch, head=head, ax=ax, ay=ay, az=az)


def load_s19a(root: Path) -> list[CodaRow]:
    candidates = [
        root / "retagged" / "dswp-2014-2016-retagged-maor-2025.csv",
        root / "S14" / "dswp-2014-2016-retagged-maor-2025.csv",
        root / "retag.csv",
    ]
    path = next((p for p in candidates if p.exists()), None)
    if path is None:
        raise FileNotFoundError("S19A CSV not found under input directory")
    raw = verify_sha256(path, SHA_S19A)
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


def causal_odba_5s(sensor: TagSensor, t_end: Decimal) -> float | None:
    i = int(math.floor(sensor.fs * t_end))
    start = i - sensor.n5 + 1
    if start < 0 or i >= sensor.end_idx:
        return None
    ax, ay, az = sensor.ax, sensor.ay, sensor.az
    sx = sy = sz = 0.0
    for k in range(start, i + 1):
        xk, yk, zk = ax[k], ay[k], az[k]
        if not (math.isfinite(xk) and math.isfinite(yk) and math.isfinite(zk)):
            return None
        sx += xk
        sy += yk
        sz += zk
    inv_n = 1.0 / sensor.n5
    mx, my, mz = sx * inv_n, sy * inv_n, sz * inv_n
    acc = 0.0
    for k in range(start, i + 1):
        acc += abs(ax[k] - mx) + abs(ay[k] - my) + abs(az[k] - mz)
    return acc * inv_n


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
) -> tuple[list[RevAnchor], Counter]:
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

    eligible: list[tuple[Decimal, RevAnchor]] = []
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
            t_pred_it1 = t_b1 + d1
            # Exact Iteration 1 coverage window [t_b1 - 6.0, t_b1 + 6.0] + finite A & depth at t_b1.
            if t_b1 - d6 < 0:
                counts["excl_coverage"] += 1
                continue
            u_pre5 = trailing_axis(sensor, t_b1 - d5)
            u_b1 = trailing_axis(sensor, t_b1)
            u_pred = trailing_axis(sensor, t_pred_it1)
            u_post5 = trailing_axis(sensor, t_pred_it1 + d5)
            dp_b1 = trailing_depth_pitch(sensor, t_b1)
            dp_b1_pre5 = trailing_depth_pitch(sensor, t_b1 - d5)
            dp_pred_chk = trailing_depth_pitch(sensor, t_pred_it1)
            dp_pred5_chk = trailing_depth_pitch(sensor, t_pred_it1 - d5)
            odba_pre = causal_odba_5s(sensor, t_b1)
            odba_post = causal_odba_5s(sensor, t_pred_it1 + d5)
            if None in (u_pre5, u_b1, u_pred, u_post5, dp_b1, dp_b1_pre5, dp_pred_chk, dp_pred5_chk, odba_pre, odba_post):
                counts["excl_coverage"] += 1
                continue

            prior_path_deg = 0.0
            post_path_deg = 0.0
            path_ok = True
            for m in range(1, 11):
                um_pre = trailing_axis(sensor, t_b1 - d05 * Decimal(m))
                um_post = trailing_axis(sensor, t_pred_it1 + d05 * Decimal(m))
                if um_pre is None or um_post is None:
                    path_ok = False
                    break
                ang_pre = axis_angle_deg(um_pre, u_b1)
                if ang_pre > prior_path_deg:
                    prior_path_deg = ang_pre
                ang_post = axis_angle_deg(u_pred, um_post)
                if ang_post > post_path_deg:
                    post_path_deg = ang_post
            if not path_ok:
                counts["excl_coverage"] += 1
                continue

            # Strictly pre-t_B1 bout context + outcome definition in [t_B1 + 0.010, t_B1 + 1.000].
            other_15s = 0
            wearer_15s = 0
            prior_a_clicking = 0
            ambiguous = False
            clean_entries: list[CodaRow] = []
            flagged_echo = False
            b_clicks_obs = [c for c in r.clicks if c <= t_pred_it1]

            for o in rec_rows:
                if o.row_id == r.row_id or not o.valid:
                    continue
                dt = o.tsto - t_b1
                if dt < -d15:
                    if o.focal == 0 and o.clicks and o.clicks[-1] >= t_b1:
                        if any(t_b1 <= c <= t_pred_it1 for c in o.clicks):
                            prior_a_clicking = 1
                    continue
                if dt > d1:
                    break
                if -d15 <= dt <= -d010:
                    if o.focal == 0:
                        other_15s += 1
                        if any(t_b1 <= c <= t_pred_it1 for c in o.clicks):
                            prior_a_clicking = 1
                    elif o.focal == 1:
                        wearer_15s += 1
                elif -d010 < dt < d010:
                    if o.focal == 0 or o.focal is None:
                        ambiguous = True
                elif d010 <= dt <= d1:
                    if o.focal is None:
                        ambiguous = True
                    elif o.focal == 0:
                        a_clicks_obs = [c for c in o.clicks if c <= t_pred_it1]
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

            y_ov = 1 if clean_entries else 0
            first_entry = clean_entries[0] if clean_entries else None
            ipi_diff = None
            if first_entry is not None and r.ipi_med is not None and first_entry.ipi_med is not None:
                ipi_diff = abs(first_entry.ipi_med - r.ipi_med)

            depth_b1, abs_pitch_b1 = dp_b1
            depth_b1_pre5, _ = dp_b1_pre5
            vspeed_pre_5s = (depth_b1 - depth_b1_pre5) / 5.0

            theta_pre = axis_angle_deg(u_pre5, u_b1)
            theta_post = axis_angle_deg(u_pred, u_post5)

            base_feats = (
                depth_b1,
                vspeed_pre_5s,
                abs_pitch_b1,
                float(other_15s),
                float(wearer_15s),
            )
            steady_feats = (
                math.log1p(theta_pre),
                math.log1p(prior_path_deg),
                math.log(0.01 + odba_pre),
            )
            post_feats = (
                math.log1p(theta_post),
                math.log1p(post_path_deg),
                math.log(0.01 + odba_post),
            )

            eligible.append((t_b1, RevAnchor(
                tag=tag, date=r.date, rec=rec, row_id=r.row_id,
                t_b1=float(t_b1), y=y_ov,
                cue_row_id=first_entry.row_id if first_entry else None,
                cue_lag_s=float(first_entry.tsto - t_b1) if first_entry else None,
                ipi_diff_ms=ipi_diff,
                prior_a_clicking=prior_a_clicking,
                depth_b1=depth_b1,
                theta_pre=theta_pre,
                theta_post=theta_post,
                odba_pre=odba_pre,
                odba_post=odba_post,
                base_feats=base_feats,
                steady_feats=steady_feats,
                post_feats=post_feats,
            )))

    eligible.sort(key=lambda item: (item[0], item[1].row_id))
    if not apply_spacing:
        counts["kept"] = len(eligible)
        return [c for _, c in eligible], counts

    spaced: list[RevAnchor] = []
    last_t: Decimal | None = None
    for t_b1_dec, c in eligible:
        if last_t is None or t_b1_dec >= last_t + d5:
            spaced.append(c)
            last_t = t_b1_dec
        else:
            counts["excl_spacing_5s"] += 1
    counts["kept"] = len(spaced)
    return spaced, counts


# ---------------------------------------------------------------------------
# L2-regularized date-equal-weighted logistic regression (damped Newton/IRLS)
# ---------------------------------------------------------------------------

def sigmoid(x: float) -> float:
    if x >= 0.0:
        z = math.exp(-x)
        return 1.0 / (1.0 + z)
    z = math.exp(x)
    return z / (1.0 + z)


def softplus(x: float) -> float:
    if x >= 0.0:
        return x + math.log1p(math.exp(-x))
    return math.log1p(math.exp(x))


def solve_linear(a: list[list[float]], b: list[float]) -> list[float]:
    n = len(b)
    m = [row[:] + [b[i]] for i, row in enumerate(a)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(m[r][col]))
        if abs(m[piv][col]) < 1e-15:
            raise ValueError("Singular Hessian in Newton-IRLS solver")
        if piv != col:
            m[col], m[piv] = m[piv], m[col]
        diag = m[col][col]
        row_c = m[col]
        for j in range(col, n + 1):
            row_c[j] /= diag
        for r in range(n):
            if r == col:
                continue
            row_r = m[r]
            f = row_r[col]
            if f != 0.0:
                for j in range(col, n + 1):
                    row_r[j] -= f * row_c[j]
    return [m[i][n] for i in range(n)]


def date_equal_weights(dates: list[str]) -> list[float]:
    n = len(dates)
    d_counts = Counter(dates)
    n_dates = len(d_counts)
    return [(n / n_dates) / d_counts[d] for d in dates]


def standardize_cols(
    cols_raw: list[list[float]],
    ws: list[float],
) -> tuple[list[list[float]], list[float], list[float]]:
    n = len(ws)
    w_sum = math.fsum(ws)
    means: list[float] = []
    sds: list[float] = []
    z_cols: list[list[float]] = []
    for col in cols_raw:
        mu = sum(map(mul, ws, col)) / w_sum
        var = sum(w * (x - mu) * (x - mu) for w, x in zip(ws, col)) / w_sum
        sd = math.sqrt(var)
        means.append(mu)
        if sd > 1e-12:
            inv_sd = 1.0 / sd
            sds.append(sd)
            z_cols.append([(x - mu) * inv_sd for x in col])
        else:
            sds.append(0.0)
            z_cols.append([0.0] * n)
    return z_cols, means, sds


def _logistic_loss_cols(
    theta: list[float],
    z_cols: list[list[float]],
    ys: list[float],
    ws: list[float],
    lam: float,
) -> float:
    n = len(ys)
    d = len(theta)
    b0 = theta[0]
    etas = [b0] * n
    for j in range(1, d):
        bj = theta[j]
        if bj != 0.0:
            cj = z_cols[j]
            etas = [e + bj * x for e, x in zip(etas, cj)]
    data_loss = 0.0
    for w, y, e in zip(ws, ys, etas):
        data_loss += w * (softplus(e) - y * e)
    pen = 0.5 * lam * sum(b * b for b in theta[1:])
    return data_loss + pen


def fit_logistic_cols(
    z_cols_no_intercept: list[list[float]],
    ys: list[float],
    ws: list[float],
    lam: float = 10.0,
    init_theta: list[float] | None = None,
    tol: float = 1e-11,
    max_iter: int = 60,
) -> tuple[list[float], float]:
    """Minimize date-equal-weighted L2-regularized logistic NLL via damped Newton."""
    n = len(ys)
    p = len(z_cols_no_intercept)
    d = p + 1
    z_cols = [[1.0] * n] + z_cols_no_intercept
    _exp = math.exp
    _log1p = math.log1p
    _mul = mul
    _sum = sum

    if init_theta is not None and len(init_theta) == d:
        theta = init_theta[:]
    else:
        w_sum = _sum(ws)
        wy = _sum(map(_mul, ws, ys))
        p0 = min(max(wy / w_sum, 1e-6), 1.0 - 1e-6)
        theta = [math.log(p0 / (1.0 - p0))] + [0.0] * p

    # Compute initial linear predictor etas = Z @ theta.
    b0 = theta[0]
    etas = [b0] * n
    for j in range(1, d):
        bj = theta[j]
        if bj != 0.0:
            cj = z_cols[j]
            etas = [e + bj * x for e, x in zip(etas, cj)]

    gnorm = float("inf")
    for _ in range(max_iter):
        probs = [1.0 / (1.0 + _exp(-e)) if e >= 0.0 else (_exp(e) / (1.0 + _exp(e))) for e in etas]
        w_diff = [w * (pr - y) for w, pr, y in zip(ws, probs, ys)]
        wt = [w * pr * (1.0 - pr) for w, pr in zip(ws, probs)]

        grad = [0.0] * d
        grad[0] = _sum(w_diff)
        for j in range(1, d):
            grad[j] = _sum(map(_mul, w_diff, z_cols[j])) + lam * theta[j]

        gnorm = math.sqrt(_sum(g * g for g in grad))
        if gnorm < tol:
            return theta, gnorm

        # Hessian H = Z^T diag(wt) Z + diag(0, lam, ..., lam).
        h = [[0.0] * d for _ in range(d)]
        h[0][0] = _sum(wt) + 1e-12
        for c in range(1, d):
            v = _sum(map(_mul, wt, z_cols[c]))
            h[0][c] = v
            h[c][0] = v
        for r in range(1, d):
            zr = z_cols[r]
            wtr = list(map(_mul, wt, zr))
            h[r][r] = _sum(map(_mul, wtr, zr)) + lam
            for c in range(r + 1, d):
                v = _sum(map(_mul, wtr, z_cols[c]))
                h[r][c] = v
                h[c][r] = v

        step = solve_linear(h, grad)
        dir_deriv = _sum(map(_mul, grad, step))
        loss_cur = _sum(
            w * ((e + _log1p(_exp(-e)) if e >= 0.0 else _log1p(_exp(e))) - y * e)
            for w, y, e in zip(ws, ys, etas)
        ) + 0.5 * lam * _sum(b * b for b in theta[1:])

        # d_etas = Z @ step, so candidate etas = etas - alpha * d_etas.
        s0 = step[0]
        d_etas = [s0] * n
        for j in range(1, d):
            sj = step[j]
            if sj != 0.0:
                cj = z_cols[j]
                d_etas = [de + sj * x for de, x in zip(d_etas, cj)]

        alpha = 1.0
        accepted = False
        cand = theta
        etas_new = etas
        for _ in range(30):
            cand = [t - alpha * s for t, s in zip(theta, step)]
            etas_new = [e - alpha * de for e, de in zip(etas, d_etas)]
            loss_new = _sum(
                w * ((e + _log1p(_exp(-e)) if e >= 0.0 else _log1p(_exp(e))) - y * e)
                for w, y, e in zip(ws, ys, etas_new)
            ) + 0.5 * lam * _sum(b * b for b in cand[1:])
            if loss_new <= loss_cur - 1e-4 * alpha * dir_deriv + 1e-12 * (1.0 + abs(loss_cur)):
                theta = cand
                etas = etas_new
                accepted = True
                break
            alpha *= 0.5
        if not accepted:
            theta = cand
            etas = etas_new

    if gnorm > 1e-9:
        raise RuntimeError(f"Newton-IRLS failed to converge: ||grad||={gnorm:.3e}")
    return theta, gnorm


@dataclass(frozen=True)
class LogisticModel:
    intercept: float
    betas_std: tuple[float, ...]
    means: tuple[float, ...]
    sds: tuple[float, ...]
    grad_norm: float

    @property
    def betas_raw(self) -> tuple[float, ...]:
        return tuple((b / s) if s > 0.0 else 0.0 for b, s in zip(self.betas_std, self.sds))


def fit_logistic(
    xs: list[list[float]],
    ys: list[int],
    dates: list[str],
    lam: float = 10.0,
) -> LogisticModel:
    n = len(ys)
    p = len(xs[0])
    ws = date_equal_weights(dates)
    cols_raw = [[xs[i][j] for i in range(n)] for j in range(p)]
    z_cols, means, sds = standardize_cols(cols_raw, ws)
    theta, gnorm = fit_logistic_cols(z_cols, [float(y) for y in ys], ws, lam=lam)
    return LogisticModel(
        intercept=theta[0],
        betas_std=tuple(theta[1:]),
        means=tuple(means),
        sds=tuple(sds),
        grad_norm=gnorm,
    )


def predict_proba(xs: list[list[float]], model: LogisticModel) -> list[float]:
    b0 = model.intercept
    betas = model.betas_std
    means = model.means
    sds = model.sds
    out: list[float] = []
    for row in xs:
        eta = b0
        for xj, bj, mj, sj in zip(row, betas, means, sds):
            if sj > 0.0:
                eta += bj * (xj - mj) / sj
        out.append(sigmoid(eta))
    return out


# ---------------------------------------------------------------------------
# Scoring metrics: Brier, Log-loss (bits), ROC AUC
# ---------------------------------------------------------------------------

def brier_score(ys: list[int], ps: list[float]) -> float:
    return sum((y - p) * (y - p) for y, p in zip(ys, ps)) / len(ys)


def logloss_bits(ys: list[int], ps: list[float]) -> float:
    acc = 0.0
    for y, p in zip(ys, ps):
        pc = min(max(p, 1e-15), 1.0 - 1e-15)
        if y == 1:
            acc -= math.log2(pc)
        else:
            acc -= math.log2(1.0 - pc)
    return acc / len(ys)


def roc_auc(ys: list[int], ps: list[float]) -> float | None:
    pos = [p for y, p in zip(ys, ps) if y == 1]
    neg = [p for y, p in zip(ys, ps) if y == 0]
    if not pos or not neg:
        return None
    wins = 0.0
    for pp in pos:
        for pn in neg:
            if pp > pn:
                wins += 1.0
            elif pp == pn:
                wins += 0.5
    return wins / (len(pos) * len(neg))


def lodo_eval(
    cases: list[RevAnchor],
    base_fn,
    extra_fn,
    lam: float = 10.0,
) -> dict:
    """Leave-one-date-out CV comparing baseline vs baseline + extra features."""
    by_date: dict[str, list[RevAnchor]] = defaultdict(list)
    for c in cases:
        by_date[c.date].append(c)
    dates = sorted(by_date.keys())
    per_date = {}
    all_y: list[int] = []
    all_pb: list[float] = []
    all_pm: list[float] = []
    preds_map: dict[tuple[str, int], tuple[float, float]] = {}
    fold_betas_raw: dict[str, tuple[float, ...]] = {}
    fold_betas_std: dict[str, tuple[float, ...]] = {}
    max_gnorm = 0.0

    for held in dates:
        train = [c for c in cases if c.date != held]
        test = by_date[held]
        xb_tr = [list(base_fn(c)) for c in train]
        xb_te = [list(base_fn(c)) for c in test]
        xm_tr = [list(base_fn(c)) + list(extra_fn(c)) for c in train]
        xm_te = [list(base_fn(c)) + list(extra_fn(c)) for c in test]
        y_tr = [c.y for c in train]
        y_te = [c.y for c in test]
        d_tr = [c.date for c in train]

        mb = fit_logistic(xb_tr, y_tr, d_tr, lam=lam)
        mm = fit_logistic(xm_tr, y_tr, d_tr, lam=lam)
        max_gnorm = max(max_gnorm, mb.grad_norm, mm.grad_norm)
        pb = predict_proba(xb_te, mb)
        pm = predict_proba(xm_te, mm)

        br_b = brier_score(y_te, pb)
        br_m = brier_score(y_te, pm)
        ll_b = logloss_bits(y_te, pb)
        ll_m = logloss_bits(y_te, pm)
        auc_b = roc_auc(y_te, pb)
        auc_m = roc_auc(y_te, pm)

        n_base = len(xb_tr[0])
        fold_betas_raw[held] = mm.betas_raw[n_base:]
        fold_betas_std[held] = mm.betas_std[n_base:]

        per_date[held] = {
            "n": len(test),
            "n_y1": sum(y_te),
            "n_y0": len(test) - sum(y_te),
            "brier_base": br_b,
            "brier_mod": br_m,
            "brier_gain": br_b - br_m,
            "ll_base": ll_b,
            "ll_mod": ll_m,
            "ll_gain": ll_b - ll_m,
            "auc_base": auc_b,
            "auc_mod": auc_m,
            "betas_raw": mm.betas_raw[n_base:],
            "betas_std": mm.betas_std[n_base:],
        }
        all_y.extend(y_te)
        all_pb.extend(pb)
        all_pm.extend(pm)
        for c, pbi, pmi in zip(test, pb, pm):
            preds_map[(c.tag, c.row_id)] = (pbi, pmi)

    nd = len(per_date)
    eq_brier_b = sum(v["brier_base"] for v in per_date.values()) / nd
    eq_brier_m = sum(v["brier_mod"] for v in per_date.values()) / nd
    eq_brier_gain = eq_brier_b - eq_brier_m
    rel_brier_gain = eq_brier_gain / eq_brier_b if eq_brier_b > 0 else 0.0

    eq_ll_b = sum(v["ll_base"] for v in per_date.values()) / nd
    eq_ll_m = sum(v["ll_mod"] for v in per_date.values()) / nd
    eq_ll_gain = eq_ll_b - eq_ll_m

    mixed_aucs_b = [v["auc_base"] for v in per_date.values() if v["auc_base"] is not None]
    mixed_aucs_m = [v["auc_mod"] for v in per_date.values() if v["auc_mod"] is not None]
    eq_auc_b = sum(mixed_aucs_b) / len(mixed_aucs_b) if mixed_aucs_b else None
    eq_auc_m = sum(mixed_aucs_m) / len(mixed_aucs_m) if mixed_aucs_m else None
    pool_auc_b = roc_auc(all_y, all_pb)
    pool_auc_m = roc_auc(all_y, all_pm)

    # Full fit on all cases.
    xb_all = [list(base_fn(c)) for c in cases]
    xm_all = [list(base_fn(c)) + list(extra_fn(c)) for c in cases]
    y_all = [c.y for c in cases]
    d_all = [c.date for c in cases]
    m_full_b = fit_logistic(xb_all, y_all, d_all, lam=lam)
    m_full_m = fit_logistic(xm_all, y_all, d_all, lam=lam)
    max_gnorm = max(max_gnorm, m_full_b.grad_norm, m_full_m.grad_norm)
    n_base = len(xb_all[0])

    return {
        "per_date": per_date,
        "eq_brier_base": eq_brier_b,
        "eq_brier_mod": eq_brier_m,
        "eq_brier_gain": eq_brier_gain,
        "rel_brier_gain": rel_brier_gain,
        "eq_ll_base": eq_ll_b,
        "eq_ll_mod": eq_ll_m,
        "eq_ll_gain": eq_ll_gain,
        "eq_auc_base": eq_auc_b,
        "eq_auc_mod": eq_auc_m,
        "pool_auc_base": pool_auc_b,
        "pool_auc_mod": pool_auc_m,
        "fold_betas_raw": fold_betas_raw,
        "fold_betas_std": fold_betas_std,
        "full_betas_raw": m_full_m.betas_raw[n_base:],
        "full_betas_std": m_full_m.betas_std[n_base:],
        "full_models": (m_full_b, m_full_m),
        "preds": preds_map,
        "max_gnorm": max_gnorm,
    }


def eval_transfer(
    full_models: tuple[LogisticModel, LogisticModel],
    cases: list[RevAnchor],
    base_fn,
    extra_fn,
) -> dict:
    mb, mm = full_models
    by_date: dict[str, list[RevAnchor]] = defaultdict(list)
    for c in cases:
        by_date[c.date].append(c)
    per_date = {}
    all_y: list[int] = []
    all_pb: list[float] = []
    all_pm: list[float] = []
    for d, items in sorted(by_date.items()):
        xb = [list(base_fn(c)) for c in items]
        xm = [list(base_fn(c)) + list(extra_fn(c)) for c in items]
        ys = [c.y for c in items]
        pb = predict_proba(xb, mb)
        pm = predict_proba(xm, mm)
        br_b = brier_score(ys, pb)
        br_m = brier_score(ys, pm)
        ll_b = logloss_bits(ys, pb)
        ll_m = logloss_bits(ys, pm)
        per_date[d] = {
            "n": len(items),
            "n_y1": sum(ys),
            "n_y0": len(ys) - sum(ys),
            "brier_base": br_b,
            "brier_mod": br_m,
            "brier_gain": br_b - br_m,
            "ll_base": ll_b,
            "ll_mod": ll_m,
            "ll_gain": ll_b - ll_m,
            "auc_base": roc_auc(ys, pb),
            "auc_mod": roc_auc(ys, pm),
        }
        all_y.extend(ys)
        all_pb.extend(pb)
        all_pm.extend(pm)
    if not per_date:
        return {"per_date": {}, "eq_brier_base": math.nan, "eq_brier_mod": math.nan, "eq_brier_gain": math.nan}
    nd = len(per_date)
    eq_b = sum(v["brier_base"] for v in per_date.values()) / nd
    eq_m = sum(v["brier_mod"] for v in per_date.values()) / nd
    eq_llb = sum(v["ll_base"] for v in per_date.values()) / nd
    eq_llm = sum(v["ll_mod"] for v in per_date.values()) / nd
    mixed_ab = [v["auc_base"] for v in per_date.values() if v["auc_base"] is not None]
    mixed_am = [v["auc_mod"] for v in per_date.values() if v["auc_mod"] is not None]
    return {
        "per_date": per_date,
        "eq_brier_base": eq_b,
        "eq_brier_mod": eq_m,
        "eq_brier_gain": eq_b - eq_m,
        "rel_brier_gain": (eq_b - eq_m) / eq_b if eq_b > 0 else 0.0,
        "eq_ll_base": eq_llb,
        "eq_ll_mod": eq_llm,
        "eq_ll_gain": eq_llb - eq_llm,
        "eq_auc_base": sum(mixed_ab) / len(mixed_ab) if mixed_ab else None,
        "eq_auc_mod": sum(mixed_am) / len(mixed_am) if mixed_am else None,
        "pool_auc_base": roc_auc(all_y, all_pb),
        "pool_auc_mod": roc_auc(all_y, all_pm),
    }


def fast_cyclic_rotation_test(
    cases: list[RevAnchor],
    base_fn,
    extra_fn,
    obs_brier_gain: float,
    n_rot: int = 1000,
    seed: int = 20261222,
    lam: float = 10.0,
) -> tuple[float, float, float]:
    """Within-tag cyclic rotation of the extra (steadiness) feature block.

    Precomputes per-fold baseline design matrices, weights, baseline Brier,
    and warm-start parameters so 1,000 rotations run in a few seconds.
    """
    # Order cases stably; track per-tag chronological order.
    ordered = sorted(cases, key=lambda c: (c.tag, c.t_b1, c.row_id))
    n_all = len(ordered)
    dates = sorted({c.date for c in ordered})
    n_dates = len(dates)

    # Tag index blocks for O(n) cyclic shifting.
    tag_spans: list[tuple[int, int]] = []
    idx_cur = 0
    while idx_cur < n_all:
        t0 = ordered[idx_cur].tag
        j = idx_cur + 1
        while j < n_all and ordered[j].tag == t0:
            j += 1
        tag_spans.append((idx_cur, j))
        idx_cur = j

    base_raw = [list(base_fn(c)) for c in ordered]
    extra_raw = [list(extra_fn(c)) for c in ordered]
    p_base = len(base_raw[0])
    p_ext = len(extra_raw[0])
    y_all = [float(c.y) for c in ordered]
    d_all = [c.date for c in ordered]

    # Precompute fold structures and baseline Brier.
    folds = []
    base_briers = []
    for held in dates:
        tr_idx = [i for i in range(n_all) if d_all[i] != held]
        te_idx = [i for i in range(n_all) if d_all[i] == held]
        ws_tr = date_equal_weights([d_all[i] for i in tr_idx])
        w_sum_tr = sum(ws_tr)
        y_tr = [y_all[i] for i in tr_idx]
        y_te = [y_all[i] for i in te_idx]

        # Standardize baseline columns once per fold.
        b_cols_tr = [[base_raw[i][j] for i in tr_idx] for j in range(p_base)]
        zb_tr, b_means, b_sds = standardize_cols(b_cols_tr, ws_tr)
        theta_b, _ = fit_logistic_cols(zb_tr, y_tr, ws_tr, lam=lam)

        # Precompute standardized baseline test columns.
        zb_te_cols = []
        for j in range(p_base):
            mu, sd = b_means[j], b_sds[j]
            if sd > 0.0:
                inv_sd = 1.0 / sd
                zb_te_cols.append([(base_raw[i][j] - mu) * inv_sd for i in te_idx])
            else:
                zb_te_cols.append([0.0] * len(te_idx))

        # Baseline test Brier on this fold.
        n_te = len(te_idx)
        eta_b = [theta_b[0]] * n_te
        for j in range(p_base):
            bj = theta_b[j + 1]
            if bj != 0.0:
                col_te = zb_te_cols[j]
                eta_b = [e + bj * x for e, x in zip(eta_b, col_te)]
        pb_te = [sigmoid(e) for e in eta_b]
        br_b = sum((y - p) * (y - p) for y, p in zip(y_te, pb_te)) / n_te
        base_briers.append(br_b)

        tr_getter = itemgetter(*tr_idx)
        folds.append((
            tr_getter, te_idx, ws_tr, w_sum_tr, y_tr, y_te,
            zb_tr, zb_te_cols, theta_b + [0.0] * p_ext, n_te,
        ))

    eq_brier_base = sum(base_briers) / n_dates
    extra_cols_orig = [[extra_raw[i][j] for i in range(n_all)] for j in range(p_ext)]

    rng = random.Random(seed)
    gains: list[float] = []
    ge_count = 0
    for _ in range(n_rot):
        # Build cyclically rotated extra columns (same shift across extra features within each tag).
        rot_cols = [[0.0] * n_all for _ in range(p_ext)]
        for s, e in tag_spans:
            m = e - s
            shift = rng.randrange(1, m) if m > 1 else 0
            for k in range(p_ext):
                src = extra_cols_orig[k]
                dst = rot_cols[k]
                if shift == 0:
                    dst[s:e] = src[s:e]
                else:
                    dst[s:e - shift] = src[s + shift:e]
                    dst[e - shift:e] = src[s:s + shift]

        brier_sum = 0.0
        for (tr_getter, te_idx, ws_tr, w_sum_tr, y_tr, y_te,
             zb_tr, zb_te_cols, warm_theta, n_te) in folds:
            ze_tr: list[list[float]] = []
            e_means: list[float] = []
            e_inv_sds: list[float] = []
            for k in range(p_ext):
                tr_col = tr_getter(rot_cols[k])
                mu = sum(map(mul, ws_tr, tr_col)) / w_sum_tr
                var = sum(w * (x - mu) * (x - mu) for w, x in zip(ws_tr, tr_col)) / w_sum_tr
                sd = math.sqrt(var)
                e_means.append(mu)
                if sd > 1e-12:
                    inv_sd = 1.0 / sd
                    e_inv_sds.append(inv_sd)
                    ze_tr.append([(x - mu) * inv_sd for x in tr_col])
                else:
                    e_inv_sds.append(0.0)
                    ze_tr.append([0.0] * len(y_tr))

            theta_m, _ = fit_logistic_cols(
                zb_tr + ze_tr, y_tr, ws_tr, lam=lam, init_theta=warm_theta, tol=1e-10
            )
            eta = [theta_m[0]] * n_te
            for j in range(p_base):
                bj = theta_m[j + 1]
                if bj != 0.0:
                    col_te = zb_te_cols[j]
                    eta = [ev + bj * x for ev, x in zip(eta, col_te)]
            for k in range(p_ext):
                bk = theta_m[1 + p_base + k]
                inv_sd = e_inv_sds[k]
                if bk != 0.0 and inv_sd > 0.0:
                    mu = e_means[k]
                    scale = bk * inv_sd
                    col = rot_cols[k]
                    eta = [ev + scale * (col[i] - mu) for ev, i in zip(eta, te_idx)]
            br_m = sum((y - sigmoid(ev)) ** 2 for y, ev in zip(y_te, eta)) / n_te
            brier_sum += br_m

        g = eq_brier_base - (brier_sum / n_dates)
        gains.append(g)
        if g >= obs_brier_gain - 1e-15:
            ge_count += 1

    p_rot = (1 + ge_count) / (n_rot + 1)
    gains.sort()
    p95 = gains[int(0.95 * (n_rot - 1))]
    mean_g = sum(gains) / len(gains)
    return p_rot, mean_g, p95


# ---------------------------------------------------------------------------
# Self-tests (must run & pass BEFORE running on real data)
# ---------------------------------------------------------------------------

def run_selftest() -> None:
    print("=== RUNNING SELF-TESTS (Iteration 08: reverse-causality) ===")

    # 1. IRLS/Newton convergence & analytical vs finite-difference optimality check.
    rng = random.Random(2026)
    xs_t = [[rng.gauss(0.0, 2.0), rng.gauss(5.0, 1.5), rng.gauss(-1.0, 0.5)] for _ in range(180)]
    dates_t = [f"2099-01-{1 + (i % 5):02d}" for i in range(180)]
    ys_t = [1 if rng.random() < sigmoid(-0.4 + 0.6 * r[0] - 0.5 * (r[1] - 5.0) + 0.9 * r[2]) else 0 for r in xs_t]
    m_t = fit_logistic(xs_t, ys_t, dates_t, lam=10.0)
    assert m_t.grad_norm < 1e-10, f"Gradient norm too large: {m_t.grad_norm}"
    # Verify optimality via central finite differences on standardized objective.
    ws_t = date_equal_weights(dates_t)
    cols_t = [[xs_t[i][j] for i in range(180)] for j in range(3)]
    z_cols_t, _, _ = standardize_cols(cols_t, ws_t)
    z_full = [[1.0] * 180] + z_cols_t
    theta_star = [m_t.intercept] + list(m_t.betas_std)
    eps = 1e-6
    max_fd_grad = 0.0
    for j in range(len(theta_star)):
        tp = theta_star[:]
        tm = theta_star[:]
        tp[j] += eps
        tm[j] -= eps
        fd = (_logistic_loss_cols(tp, z_full, [float(y) for y in ys_t], ws_t, 10.0)
              - _logistic_loss_cols(tm, z_full, [float(y) for y in ys_t], ws_t, 10.0)) / (2.0 * eps)
        max_fd_grad = max(max_fd_grad, abs(fd))
    assert max_fd_grad < 1e-7, f"Finite-difference gradient nonzero at optimum: {max_fd_grad}"
    print(f"[PASS] IRLS/Newton convergence: ||grad||={m_t.grad_norm:.2e}, max_fd_grad={max_fd_grad:.2e}")

    # 2. Bit-for-bit zero future sensor & click leakage after t_B1 (at both 10 Hz and 12.5 Hz).
    for fs_str, t_b1_str in (("10", "50.0"), ("12.5", "50.04")):
        fs = Decimal(fs_str)
        n1 = int(fs)
        n5 = int(fs * Decimal("5"))
        n_samp = 2500
        p = array("d", [12.0 + 0.002 * i for i in range(n_samp)])
        pitch = array("d", [0.15 * math.sin(i / 45.0) for i in range(n_samp)])
        head = array("d", [0.4 * math.cos(i / 60.0) for i in range(n_samp)])
        ax = array("d", [0.05 * math.sin(i / 7.0) for i in range(n_samp)])
        ay = array("d", [0.04 * math.cos(i / 9.0) for i in range(n_samp)])
        az = array("d", [1.0 + 0.03 * math.sin(i / 11.0) for i in range(n_samp)])
        s_clean = TagSensor("sw_syn", fs, n1, n5, n_samp - 400, p, pitch, head, ax, ay, az)

        t_b1_d = Decimal(t_b1_str)
        i_b1 = int(math.floor(fs * t_b1_d))
        p2, pitch2, head2 = array("d", p), array("d", pitch), array("d", head)
        ax2, ay2, az2 = array("d", ax), array("d", ay), array("d", az)
        for k in range(i_b1 + 1, n_samp):
            p2[k] += 40.0
            pitch2[k] += 0.7
            head2[k] -= 1.1
            ax2[k] += 0.4 * math.sin(k * 0.5)
            ay2[k] -= 0.3 * math.cos(k * 0.3)
            az2[k] += 0.2
        s_pert = TagSensor("sw_syn", fs, n1, n5, n_samp - 400, p2, pitch2, head2, ax2, ay2, az2)

        d = Decimal
        syn_rows_clean = [
            CodaRow(2, "sw_syn", "2099-01-01", "rec1", 0, 2, d("45.0"), 5, (d("0.2"),) * 4,
                    (d("45.0"), d("45.2"), d("45.4"), d("45.6"), d("45.8")), 3.0, True),
            CodaRow(3, "sw_syn", "2099-01-01", "rec1", 1, 1, t_b1_d, 5, (d("0.2"),) * 4,
                    tuple(t_b1_d + d("0.2") * k for k in range(5)), 4.0, True),
            CodaRow(4, "sw_syn", "2099-01-01", "rec1", 0, 2, t_b1_d + d("0.3"), 5, (d("0.15"),) * 4,
                    tuple(t_b1_d + d("0.3") + d("0.15") * k for k in range(5)), 3.0, True),
        ]
        # Perturb clicks strictly after t_B1 (keeping anchor start t_B1 and valid overlap intact).
        syn_rows_pert = [
            syn_rows_clean[0],
            CodaRow(3, "sw_syn", "2099-01-01", "rec1", 1, 1, t_b1_d, 4, (d("0.31"),) * 3,
                    tuple(t_b1_d + d("0.31") * k for k in range(4)), 4.0, True),
            CodaRow(4, "sw_syn", "2099-01-01", "rec1", 0, 2, t_b1_d + d("0.55"), 5, (d("0.12"),) * 4,
                    tuple(t_b1_d + d("0.55") + d("0.12") * k for k in range(5)), 3.0, True),
            CodaRow(5, "sw_syn", "2099-01-01", "rec1", 0, 2, t_b1_d + d("2.5"), 5, (d("0.2"),) * 4,
                    tuple(t_b1_d + d("2.5") + d("0.2") * k for k in range(5)), 3.0, True),
        ]
        c_clean, _ = extract_tag_cases("sw_syn", syn_rows_clean, s_clean, set())
        c_pert, _ = extract_tag_cases("sw_syn", syn_rows_pert, s_pert, set())
        assert len(c_clean) == 1 and len(c_pert) == 1
        assert c_clean[0].base_feats == c_pert[0].base_feats, f"Future leak in base_feats at {fs_str} Hz!"
        assert c_clean[0].steady_feats == c_pert[0].steady_feats, f"Future leak in steady_feats at {fs_str} Hz!"
        assert c_clean[0].post_feats != c_pert[0].post_feats, "Future diagnostic should reflect perturbation!"
        assert c_clean[0].y == c_pert[0].y == 1
    print("[PASS] Zero future sensor & click leakage after t_B1 verified bit-for-bit (10 Hz & 12.5 Hz)")

    # 3. Planted prospective steadiness recovery & shared-confounder null.
    def make_synthetic(planted_beta_turn: float, shared_confound: float, seed: int) -> list[RevAnchor]:
        r = random.Random(seed)
        out: list[RevAnchor] = []
        for d_i in range(7):
            date = f"2099-01-{d_i + 1:02d}"
            tag = f"sw99{d_i}"
            for k in range(60):
                depth = 15.0 + 8.0 * r.gauss(0.0, 1.0)
                vspeed = r.gauss(0.0, 0.3)
                apitch = abs(r.gauss(0.0, 0.3))
                other15 = float(max(1, int(round(3.0 + 1.5 * r.gauss(0.0, 1.0)))))
                wear15 = float(max(0, int(round(2.0 + 1.0 * r.gauss(0.0, 1.0)))))
                # Prior turn correlated with observed baseline covariates via shared_confound.
                turn_log = 2.0 + shared_confound * (-0.3 * other15 + 0.03 * depth) + r.gauss(0.0, 0.6)
                path_log = turn_log + abs(r.gauss(0.2, 0.2))
                odba_log = -3.0 + 0.5 * turn_log + r.gauss(0.0, 0.3)
                logit_y = -0.9 + 0.25 * (other15 - 3.0) - 0.02 * (depth - 15.0) + planted_beta_turn * (turn_log - 2.0)
                y = 1 if r.random() < sigmoid(logit_y) else 0
                out.append(RevAnchor(
                    tag=tag, date=date, rec="r1", row_id=k + 2,
                    t_b1=10.0 * k, y=y, cue_row_id=None, cue_lag_s=0.3 if y else None,
                    ipi_diff_ms=None, prior_a_clicking=0, depth_b1=depth,
                    theta_pre=max(0.0, math.expm1(turn_log)), theta_post=5.0,
                    odba_pre=0.05, odba_post=0.05,
                    base_feats=(depth, vspeed, apitch, other15, wear15),
                    steady_feats=(turn_log, path_log, odba_log),
                    post_feats=(2.0, 2.2, -2.5),
                ))
        return out

    syn_pos = make_synthetic(planted_beta_turn=-1.2, shared_confound=0.6, seed=101)
    res_pos = lodo_eval(syn_pos, lambda c: c.base_feats, lambda c: (c.steady_feats[0],), lam=10.0)
    p_rot_pos, _, _ = fast_cyclic_rotation_test(
        syn_pos, lambda c: c.base_feats, lambda c: (c.steady_feats[0],),
        res_pos["eq_brier_gain"], n_rot=200, seed=102, lam=10.0,
    )
    neg_folds = sum(1 for b in res_pos["fold_betas_raw"].values() if b[0] < 0.0)
    assert res_pos["eq_brier_gain"] > 0.005 and neg_folds == 7 and p_rot_pos < 0.05, (
        f"Planted positive failed: gain={res_pos['eq_brier_gain']}, neg_folds={neg_folds}, p={p_rot_pos}"
    )
    print(f"[PASS] Planted negative beta_turn (-1.2): Brier gain={res_pos['eq_brier_gain']:+.5f}, "
          f"neg_folds={neg_folds}/7, full_beta={res_pos['full_betas_raw'][0]:+.4f}, p_rot={p_rot_pos:.4f}")

    syn_null = make_synthetic(planted_beta_turn=0.0, shared_confound=1.5, seed=201)
    res_null = lodo_eval(syn_null, lambda c: c.base_feats, lambda c: (c.steady_feats[0],), lam=10.0)
    p_rot_null, _, _ = fast_cyclic_rotation_test(
        syn_null, lambda c: c.base_feats, lambda c: (c.steady_feats[0],),
        res_null["eq_brier_gain"], n_rot=200, seed=202, lam=10.0,
    )
    assert res_null["eq_brier_gain"] < 0.002 or p_rot_null >= 0.05, (
        f"Shared-confounder null false positive: gain={res_null['eq_brier_gain']}, p={p_rot_null}"
    )
    print(f"[PASS] Shared-confounder null: Brier gain={res_null['eq_brier_gain']:+.5f}, p_rot={p_rot_null:.4f}")
    print("=== ALL SELF-TESTS PASSED ===")


# ---------------------------------------------------------------------------
# Reporting helpers
# ---------------------------------------------------------------------------

def _fmt_opt(v: float | None, fmt: str = ".4f") -> str:
    return format(v, fmt) if (v is not None and math.isfinite(v)) else "   —  "


def print_lodo_table(title: str, res: dict, beta_label: str = "Beta_0") -> None:
    print(f"\n--- {title} ---")
    print(f"{'Date':10s} {'N':>4s} {'Y1':>4s} {'Y0':>4s} {'Br_base':>9s} {'Br_mod':>9s} {'Br_gain':>9s} "
          f"{'LL_gain':>9s} {'AUC_b':>7s} {'AUC_m':>7s} {beta_label:>10s}")
    for d, v in sorted(res["per_date"].items()):
        b0 = v["betas_raw"][0] if "betas_raw" in v and v["betas_raw"] else float("nan")
        b_s = f"{b0:+.5f}" if math.isfinite(b0) else "       —"
        print(f"{d:10s} {v['n']:4d} {v['n_y1']:4d} {v['n_y0']:4d} "
              f"{v['brier_base']:9.6f} {v['brier_mod']:9.6f} {v['brier_gain']:+9.6f} "
              f"{v['ll_gain']:+9.5f} {_fmt_opt(v['auc_base']):>7s} {_fmt_opt(v['auc_mod']):>7s} {b_s:>10s}")
    print(f"Equal-date Brier:    base={res['eq_brier_base']:.6f}, mod={res['eq_brier_mod']:.6f}, "
          f"gain={res['eq_brier_gain']:+.6f} ({100.0 * res['rel_brier_gain']:+.2f}%)")
    print(f"Equal-date LogLoss:  base={res['eq_ll_base']:.6f} b, mod={res['eq_ll_mod']:.6f} b, "
          f"gain={res['eq_ll_gain']:+.6f} bits")
    print(f"Equal-date AUC:      base={_fmt_opt(res['eq_auc_base'])}, mod={_fmt_opt(res['eq_auc_mod'])} | "
          f"Pooled AUC: base={_fmt_opt(res['pool_auc_base'])}, mod={_fmt_opt(res['pool_auc_mod'])}")
    if "full_betas_raw" in res:
        raw_s = ", ".join(f"{b:+.5f}" for b in res["full_betas_raw"])
        std_s = ", ".join(f"{b:+.5f}" for b in res["full_betas_std"])
        print(f"Full-fit extra betas: raw=[{raw_s}] | std=[{std_s}] (max ||grad||={res['max_gnorm']:.2e})")


def run_jackknife(cases: list[RevAnchor], base_fn, extra_fn, lam: float = 10.0) -> list[tuple[str, float]]:
    out = []
    for drop_d in sorted({c.date for c in cases}):
        sub = [c for c in cases if c.date != drop_d]
        r = lodo_eval(sub, base_fn, extra_fn, lam=lam)
        out.append((drop_d, r["eq_brier_gain"]))
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description="Iteration 08 (reverse-causality) scorer.")
    ap.add_argument("input_dir", nargs="?", type=Path, help="External verified input directory ($D)")
    ap.add_argument("--selftest", action="store_true", help="Run self-tests")
    ap.add_argument("--details", action="store_true", help="Print per-case extreme wins/misses and full diagnostics")
    ap.add_argument("--rotations", type=int, default=1000, help="Number of cyclic rotations (default 1000)")
    args = ap.parse_args()

    if args.selftest:
        run_selftest()
        if args.input_dir is None:
            return
    if args.input_dir is None:
        ap.error("input_dir is required unless --selftest is used alone")

    t0 = time.monotonic()
    root = args.input_dir
    rows = load_s19a(root)
    disputed, pair_counts = find_disputed_wearer_rows(rows)
    print(f"Loaded S19A: {len(rows)} rows; cross-tag disputed wearer rows: {len(disputed)}")

    sensors: dict[str, TagSensor] = {}
    all_tags = sorted(set(DEV_PRIMARY + DEV_ALT + LATER_PRIMARY + LATER_ALT))
    for t in all_tags:
        sensors[t] = load_sensor(root, t)
    print(f"Loaded and SHA-verified {len(sensors)} S06 tag sensor files (including A norm checks).")

    def collect(tag_list: list[str], spacing: bool = True) -> tuple[list[RevAnchor], dict[str, Counter]]:
        out = []
        cnts = {}
        for t in tag_list:
            cs, cnt = extract_tag_cases(t, rows, sensors[t], disputed, apply_spacing=spacing)
            out.extend(cs)
            cnts[t] = cnt
        return out, cnts

    dev_cases, dev_cnts = collect(DEV_PRIMARY, spacing=True)
    later_cases, later_cnts = collect(LATER_PRIMARY, spacing=True)

    print("\n=== DEVELOPMENT PRIMARY EXCLUSIONS (7 dates) ===")
    print(f"{'Tag':7s} {'All':>5s} {'Wear':>5s} {'Short':>5s} {'Disp':>5s} {'Cov':>5s} {'NoEx':>5s} {'Amb':>5s} {'Spac':>5s} {'Kept':>5s} {'Y1':>5s} {'Y0':>5s}")
    tot = Counter()
    for t in DEV_PRIMARY:
        c = dev_cnts[t]
        cs = [x for x in dev_cases if x.tag == t]
        y1 = sum(x.y for x in cs)
        print(f"{t:7s} {c['all_rows']:5d} {c['wearer_rows']:5d} {c['excl_short_or_invalid']:5d} "
              f"{c['excl_disputed_credit']:5d} {c['excl_coverage']:5d} {c['excl_no_active_exchange']:5d} "
              f"{c['excl_ambiguous_entry']:5d} {c['excl_spacing_5s']:5d} {c['kept']:5d} {y1:5d} {len(cs)-y1:5d}")
        tot.update(c)
    dev_y1 = sum(x.y for x in dev_cases)
    dev_y0 = len(dev_cases) - dev_y1
    print(f"{'TOTAL':7s} {tot['all_rows']:5d} {tot['wearer_rows']:5d} {tot['excl_short_or_invalid']:5d} "
          f"{tot['excl_disputed_credit']:5d} {tot['excl_coverage']:5d} {tot['excl_no_active_exchange']:5d} "
          f"{tot['excl_ambiguous_entry']:5d} {tot['excl_spacing_5s']:5d} {tot['kept']:5d} {dev_y1:5d} {dev_y0:5d}")

    mixed_dev = sum(
        1 for d in {c.date for c in dev_cases}
        if sum(c.y for c in dev_cases if c.date == d) >= 3
        and sum(1 - c.y for c in dev_cases if c.date == d) >= 3
    )
    support_ok = (mixed_dev >= 4 and dev_y1 >= 30 and dev_y0 >= 30)
    print(f"\nSupport check: dev N={len(dev_cases)} ({dev_y1}/{dev_y0}), mixed_dates(>=[3,3])={mixed_dev}/7 -> "
          f"{'PASS' if support_ok else 'UNDERPOWERED'}")

    # Descriptive raw feature summary by outcome.
    print("\n=== DESCRIPTIVE PRE-CALL & POST-CALL KINEMATICS BY OUTCOME (DEV) ===")
    for label, sub in (("Y=1 (overlapped)", [c for c in dev_cases if c.y == 1]),
                       ("Y=0 (non-overlapped)", [c for c in dev_cases if c.y == 0])):
        print(f"  {label:22s} (n={len(sub):3d}): "
              f"prior_turn mean={statistics.mean(c.theta_pre for c in sub):5.2f} deg (med={statistics.median(c.theta_pre for c in sub):5.2f}), "
              f"post_turn mean={statistics.mean(c.theta_post for c in sub):5.2f} deg (med={statistics.median(c.theta_post for c in sub):5.2f}), "
              f"prior_odba mean={statistics.mean(c.odba_pre for c in sub):.4f} g, "
              f"post_odba mean={statistics.mean(c.odba_post for c in sub):.4f} g, "
              f"depth med={statistics.median(c.depth_b1 for c in sub):5.1f} m, "
              f"other15 mean={statistics.mean(c.base_feats[3] for c in sub):.2f}")

    # Feature extractors.
    base_fn = lambda c: c.base_feats
    turn1_fn = lambda c: (c.steady_feats[0],)
    steady3_fn = lambda c: c.steady_feats
    post1_fn = lambda c: (c.post_feats[0],)
    post3_fn = lambda c: c.post_feats
    joint_turn_fn = lambda c: (c.steady_feats[0], c.post_feats[0])

    # 1. PRIMARY: Baseline + prior_turn_5s (1-feature steadiness).
    prim = lodo_eval(dev_cases, base_fn, turn1_fn, lam=10.0)
    print_lodo_table("PRIMARY MODEL: Baseline + prior_turn_5s (7-date LODO, lambda=10.0)", prim, "Beta_turn")
    prim_neg_folds = sum(1 for b in prim["fold_betas_raw"].values() if b[0] < 0.0)
    print(f"Negative beta_prior_turn folds: {prim_neg_folds}/7")

    jk_prim = run_jackknife(dev_cases, base_fn, turn1_fn, lam=10.0)
    print("Delete-one-date jackknife (Primary + prior_turn_5s):")
    for d, g in jk_prim:
        print(f"  omit {d}: Brier_gain = {g:+.6f}")
    jk_prim_min = min(g for _, g in jk_prim)
    jk_prim_max = max(g for _, g in jk_prim)
    print(f"Jackknife Brier gain range: [{jk_prim_min:+.6f}, {jk_prim_max:+.6f}]")

    t_rot0 = time.monotonic()
    p_rot_prim, rot_m_prim, rot_p95_prim = fast_cyclic_rotation_test(
        dev_cases, base_fn, turn1_fn, prim["eq_brier_gain"], n_rot=args.rotations, seed=20261222, lam=10.0
    )
    t_rot1 = time.monotonic()
    print(f"Within-tag cyclic rotation ({args.rotations} draws, {t_rot1 - t_rot0:.2f}s): "
          f"obs={prim['eq_brier_gain']:+.6f}, rot_mean={rot_m_prim:+.6f}, rot_p95={rot_p95_prim:+.6f}, p_rot={p_rot_prim:.4f}")

    # 2. SECONDARY: Baseline + 3-feature steadiness (prior_turn_5s, prior_path_5s, prior_odba_5s).
    sec3 = lodo_eval(dev_cases, base_fn, steady3_fn, lam=10.0)
    print_lodo_table("SECONDARY MODEL: Baseline + 3-feature steadiness (turn, path, odba)", sec3, "Beta_turn")
    sec3_neg_folds = sum(1 for b in sec3["fold_betas_raw"].values() if b[0] < 0.0)
    print(f"Negative beta_prior_turn folds (3-feat): {sec3_neg_folds}/7")

    jk_sec3 = run_jackknife(dev_cases, base_fn, steady3_fn, lam=10.0)
    jk_sec3_min = min(g for _, g in jk_sec3)
    jk_sec3_max = max(g for _, g in jk_sec3)
    print(f"Jackknife Brier gain range (3-feat): [{jk_sec3_min:+.6f}, {jk_sec3_max:+.6f}]")

    t_rot2 = time.monotonic()
    p_rot_sec3, rot_m_sec3, rot_p95_sec3 = fast_cyclic_rotation_test(
        dev_cases, base_fn, steady3_fn, sec3["eq_brier_gain"], n_rot=args.rotations, seed=20261223, lam=10.0
    )
    t_rot3 = time.monotonic()
    print(f"Within-tag cyclic rotation 3-feat ({args.rotations} draws, {t_rot3 - t_rot2:.2f}s): "
          f"obs={sec3['eq_brier_gain']:+.6f}, rot_mean={rot_m_sec3:+.6f}, rot_p95={rot_p95_sec3:+.6f}, p_rot={p_rot_sec3:.4f}")

    # 3. HELD-OUT LATER DATES TRANSFER.
    print("\n=== LATER PRIMARY EXCLUSIONS (7 tags) ===")
    print(f"{'Tag':7s} {'All':>5s} {'Wear':>5s} {'Short':>5s} {'Disp':>5s} {'Cov':>5s} {'NoEx':>5s} {'Amb':>5s} {'Spac':>5s} {'Kept':>5s} {'Y1':>5s} {'Y0':>5s}")
    for t in LATER_PRIMARY:
        c = later_cnts[t]
        cs = [x for x in later_cases if x.tag == t]
        y1 = sum(x.y for x in cs)
        print(f"{t:7s} {c['all_rows']:5d} {c['wearer_rows']:5d} {c['excl_short_or_invalid']:5d} "
              f"{c['excl_disputed_credit']:5d} {c['excl_coverage']:5d} {c['excl_no_active_exchange']:5d} "
              f"{c['excl_ambiguous_entry']:5d} {c['excl_spacing_5s']:5d} {c['kept']:5d} {y1:5d} {len(cs)-y1:5d}")
    lat_y1 = sum(x.y for x in later_cases)
    lat_y0 = len(later_cases) - lat_y1
    print(f"Later total: N={len(later_cases)} ({lat_y1}/{lat_y0}) across {len({c.date for c in later_cases})} active dates.")

    lat_prim = eval_transfer(prim["full_models"], later_cases, base_fn, turn1_fn)
    print_lodo_table("HELD-OUT LATER TRANSFER (Frozen Primary + prior_turn_5s)", lat_prim)
    lat_sec3 = eval_transfer(sec3["full_models"], later_cases, base_fn, steady3_fn)
    print_lodo_table("HELD-OUT LATER TRANSFER (Frozen Secondary 3-feature steadiness)", lat_sec3)

    # 4. CRUCIAL RIVAL DIAGNOSTIC: FUTURE PLACEBO (post_turn_5s & post_3feat & joint).
    print("\n=== CRUCIAL RIVAL DIAGNOSTIC: FUTURE PLACEBO (STEADY BOUT STATE vs PRE-CALL TRIGGER) ===")
    post1 = lodo_eval(dev_cases, base_fn, post1_fn, lam=10.0)
    print_lodo_table("FUTURE PLACEBO: Baseline + post_turn_5s [t_B1+1, t_B1+6]", post1, "Beta_post")
    p_rot_post1, rot_m_post1, rot_p95_post1 = fast_cyclic_rotation_test(
        dev_cases, base_fn, post1_fn, post1["eq_brier_gain"], n_rot=args.rotations, seed=20261224, lam=10.0
    )
    print(f"Future placebo post_turn_5s rotation ({args.rotations} draws): "
          f"obs={post1['eq_brier_gain']:+.6f}, rot_p95={rot_p95_post1:+.6f}, p_rot={p_rot_post1:.4f}")
    lat_post1 = eval_transfer(post1["full_models"], later_cases, base_fn, post1_fn)
    print(f"Future placebo post_turn_5s LATER transfer: base={lat_post1['eq_brier_base']:.6f}, "
          f"mod={lat_post1['eq_brier_mod']:.6f}, gain={lat_post1['eq_brier_gain']:+.6f}, "
          f"LL_gain={lat_post1['eq_ll_gain']:+.5f}, pool_AUC={_fmt_opt(lat_post1['pool_auc_mod'])}")

    post3 = lodo_eval(dev_cases, base_fn, post3_fn, lam=10.0)
    print(f"Future placebo 3-feature (post turn/path/odba) DEV LODO: "
          f"Brier_gain={post3['eq_brier_gain']:+.6f} ({100*post3['rel_brier_gain']:+.2f}%), "
          f"LL_gain={post3['eq_ll_gain']:+.5f}, pool_AUC={_fmt_opt(post3['pool_auc_mod'])}, "
          f"betas_std={[round(b, 4) for b in post3['full_betas_std']]}")
    lat_post3 = eval_transfer(post3["full_models"], later_cases, base_fn, post3_fn)
    print(f"Future placebo 3-feature LATER transfer: Brier_gain={lat_post3['eq_brier_gain']:+.6f}, "
          f"LL_gain={lat_post3['eq_ll_gain']:+.5f}")

    # Incremental test: prior_turn_5s on top of (Baseline + post_turn_5s), and vice versa.
    inc_prior_over_post = lodo_eval(
        dev_cases, lambda c: c.base_feats + (c.post_feats[0],), turn1_fn, lam=10.0
    )
    inc_post_over_prior = lodo_eval(
        dev_cases, lambda c: c.base_feats + (c.steady_feats[0],), post1_fn, lam=10.0
    )
    joint_res = lodo_eval(dev_cases, base_fn, joint_turn_fn, lam=10.0)
    print(f"Joint model (Base + prior_turn + post_turn) DEV LODO: "
          f"Brier_gain={joint_res['eq_brier_gain']:+.6f} ({100*joint_res['rel_brier_gain']:+.2f}%), "
          f"betas_raw(prior, post)=({joint_res['full_betas_raw'][0]:+.5f}, {joint_res['full_betas_raw'][1]:+.5f}), "
          f"betas_std=({joint_res['full_betas_std'][0]:+.5f}, {joint_res['full_betas_std'][1]:+.5f})")
    print(f"  Incremental prior_turn over (Base + post_turn):  Brier_gain={inc_prior_over_post['eq_brier_gain']:+.6f}, "
          f"LL_gain={inc_prior_over_post['eq_ll_gain']:+.5f}")
    print(f"  Incremental post_turn  over (Base + prior_turn): Brier_gain={inc_post_over_prior['eq_brier_gain']:+.6f}, "
          f"LL_gain={inc_post_over_prior['eq_ll_gain']:+.5f}")

    # Pearson correlation between prior_turn_5s and post_turn_5s (autocorrelation of steadiness).
    xs_pr = [c.steady_feats[0] for c in dev_cases]
    xs_po = [c.post_feats[0] for c in dev_cases]
    m_pr, m_po = statistics.mean(xs_pr), statistics.mean(xs_po)
    cov_pp = sum((a - m_pr) * (b - m_po) for a, b in zip(xs_pr, xs_po))
    sd_pr = math.sqrt(sum((a - m_pr) ** 2 for a in xs_pr))
    sd_po = math.sqrt(sum((b - m_po) ** 2 for b in xs_po))
    r_pre_post = cov_pp / (sd_pr * sd_po)
    print(f"  Correlation r(prior_turn_5s, post_turn_5s) on dev (n={len(dev_cases)}): r = {r_pre_post:+.4f}")

    # 5. PLANNED SENSITIVITIES.
    print("\n=== PLANNED SENSITIVITIES (DEVELOPMENT & TRANSFER) ===")
    # 5a. Individual steadiness features.
    for idx_f, name_f in enumerate(STEADY_NAMES):
        rf = lodo_eval(dev_cases, base_fn, lambda c, k=idx_f: (c.steady_feats[k],), lam=10.0)
        lf = eval_transfer(rf["full_models"], later_cases, base_fn, lambda c, k=idx_f: (c.steady_feats[k],))
        print(f"  Single feature + {name_f:14s}: DEV Br_gain={rf['eq_brier_gain']:+.6f} ({100*rf['rel_brier_gain']:+.2f}%), "
              f"LL_gain={rf['eq_ll_gain']:+.5f}, beta_raw={rf['full_betas_raw'][0]:+.5f}, "
              f"LATER Br_gain={lf['eq_brier_gain']:+.6f}")

    # 5b. Alternate tags.
    dev_alt, _ = collect(DEV_ALT, spacing=True)
    lat_alt, _ = collect(LATER_ALT, spacing=True)
    r_alt1 = lodo_eval(dev_alt, base_fn, turn1_fn, lam=10.0)
    r_alt3 = lodo_eval(dev_alt, base_fn, steady3_fn, lam=10.0)
    l_alt1 = eval_transfer(prim["full_models"], lat_alt, base_fn, turn1_fn)
    l_alt3 = eval_transfer(sec3["full_models"], lat_alt, base_fn, steady3_fn)
    print(f"  Alternate DEV tags (n={len(dev_alt)}, y1={sum(c.y for c in dev_alt)}): "
          f"+turn Br_gain={r_alt1['eq_brier_gain']:+.6f} (beta={r_alt1['full_betas_raw'][0]:+.5f}) | "
          f"+3feat Br_gain={r_alt3['eq_brier_gain']:+.6f}")
    print(f"  Alternate LATER tags (n={len(lat_alt)}, y1={sum(c.y for c in lat_alt)}): "
          f"+turn Br_gain={l_alt1['eq_brier_gain']:+.6f} | +3feat Br_gain={l_alt3['eq_brier_gain']:+.6f}")

    # 5c. Shallow vs Deep stratification (median depth & 20 m cutoff).
    med_depth = statistics.median(c.depth_b1 for c in dev_cases)
    for label, cond in (
        (f"Shallow (depth <= med {med_depth:.1f}m)", lambda c, md=med_depth: c.depth_b1 <= md),
        (f"Deep    (depth >  med {med_depth:.1f}m)", lambda c, md=med_depth: c.depth_b1 > md),
        ("Shallow (depth <= 20.0m)", lambda c: c.depth_b1 <= 20.0),
        ("Deep    (depth >  20.0m)", lambda c: c.depth_b1 > 20.0),
    ):
        sub = [c for c in dev_cases if cond(c)]
        n_dates_sub = len({c.date for c in sub})
        if n_dates_sub >= 3 and sum(c.y for c in sub) >= 5 and sum(1 - c.y for c in sub) >= 5:
            rs1 = lodo_eval(sub, base_fn, turn1_fn, lam=10.0)
            rs3 = lodo_eval(sub, base_fn, steady3_fn, lam=10.0)
            print(f"  {label:28s} (n={len(sub):3d}, y1={sum(c.y for c in sub):3d}, d={n_dates_sub}): "
                  f"+turn Br_gain={rs1['eq_brier_gain']:+.6f} (beta={rs1['full_betas_raw'][0]:+.4f}) | "
                  f"+3feat Br_gain={rs3['eq_brier_gain']:+.6f}")

    # 5d. Unspaced anchors.
    unsp_dev, _ = collect(DEV_PRIMARY, spacing=False)
    unsp_lat, _ = collect(LATER_PRIMARY, spacing=False)
    ru1 = lodo_eval(unsp_dev, base_fn, turn1_fn, lam=10.0)
    ru3 = lodo_eval(unsp_dev, base_fn, steady3_fn, lam=10.0)
    lu1 = eval_transfer(ru1["full_models"], unsp_lat, base_fn, turn1_fn)
    print(f"  Unspaced DEV (n={len(unsp_dev)}, y1={sum(c.y for c in unsp_dev)}): "
          f"+turn Br_gain={ru1['eq_brier_gain']:+.6f} (beta={ru1['full_betas_raw'][0]:+.5f}) | "
          f"+3feat Br_gain={ru3['eq_brier_gain']:+.6f} | unspaced LATER +turn Br_gain={lu1['eq_brier_gain']:+.6f}")

    # 5e. Regularization lambda grid.
    for lam_v in (1.0, 10.0, 50.0):
        rl1 = lodo_eval(dev_cases, base_fn, turn1_fn, lam=lam_v)
        rl3 = lodo_eval(dev_cases, base_fn, steady3_fn, lam=lam_v)
        print(f"  Lambda={lam_v:4.1f}: +turn Br_gain={rl1['eq_brier_gain']:+.6f} (beta={rl1['full_betas_raw'][0]:+.5f}) | "
              f"+3feat Br_gain={rl3['eq_brier_gain']:+.6f}")

    # 5f. Clean-entry subset & IPI-verified distinct-caller subset.
    clean_sub = [c for c in dev_cases if c.prior_a_clicking == 0]
    rc1 = lodo_eval(clean_sub, base_fn, turn1_fn, lam=10.0)
    rc3 = lodo_eval(clean_sub, base_fn, steady3_fn, lam=10.0)
    print(f"  Clean entry (prior_a_clicking=0, n={len(clean_sub)}, y1={sum(c.y for c in clean_sub)}): "
          f"+turn Br_gain={rc1['eq_brier_gain']:+.6f} (beta={rc1['full_betas_raw'][0]:+.5f}) | "
          f"+3feat Br_gain={rc3['eq_brier_gain']:+.6f}")

    ipi_sub = [c for c in dev_cases if c.y == 0 or (c.ipi_diff_ms is not None and c.ipi_diff_ms >= 0.15)]
    ri1 = lodo_eval(ipi_sub, base_fn, turn1_fn, lam=10.0)
    ri3 = lodo_eval(ipi_sub, base_fn, steady3_fn, lam=10.0)
    print(f"  IPI-verified Y=1 (|dIPI|>=0.15 ms, n={len(ipi_sub)}, y1={sum(c.y for c in ipi_sub)}): "
          f"+turn Br_gain={ri1['eq_brier_gain']:+.6f} (beta={ri1['full_betas_raw'][0]:+.5f}) | "
          f"+3feat Br_gain={ri3['eq_brier_gain']:+.6f}")

    # 6. FROZEN GATE EVALUATION.
    later_mixed = sum(1 for v in lat_prim["per_date"].values() if v["n_y1"] >= 1 and v["n_y0"] >= 1)
    later_floor = (later_mixed >= 3 and lat_y1 >= 15)

    def eval_gates(name: str, res: dict, neg_folds: int, jk_min: float, p_rot: float, lat_res: dict) -> tuple[bool, dict]:
        g1 = support_ok
        g2 = (res["eq_brier_gain"] >= 0.002 and res["rel_brier_gain"] >= 0.01)
        g3 = (neg_folds >= 5 and res["full_betas_raw"][0] < 0.0)
        g4 = (jk_min > 0.0)
        g5 = (p_rot < 0.05)
        g6 = (lat_res["eq_brier_gain"] > 0.0) if later_floor else True
        passed = g1 and g2 and g3 and g4 and g5 and g6
        print(f"\n=== FROZEN PLAN GATES: {name} ===")
        print(f"  Gate 1 (support):  {'PASS' if g1 else 'FAIL'} (dev N={len(dev_cases)} {dev_y1}/{dev_y0}, mixed={mixed_dev}/7)")
        print(f"  Gate 2 (Brier):    {'PASS' if g2 else 'FAIL'} (gain={res['eq_brier_gain']:+.6f}, rel={100*res['rel_brier_gain']:+.2f}%)")
        print(f"  Gate 3 (sign):     {'PASS' if g3 else 'FAIL'} (neg_folds={neg_folds}/7, full_beta_turn={res['full_betas_raw'][0]:+.5f})")
        print(f"  Gate 4 (jk):       {'PASS' if g4 else 'FAIL'} (min_jk_gain={jk_min:+.6f})")
        print(f"  Gate 5 (rot):      {'PASS' if g5 else 'FAIL'} (p_rot={p_rot:.4f})")
        print(f"  Gate 6 (later):    {'PASS' if g6 else 'FAIL'} (later_floor={later_floor}, later_gain={lat_res['eq_brier_gain']:+.6f})")
        return passed, {"g1": g1, "g2": g2, "g3": g3, "g4": g4, "g5": g5, "g6": g6}

    prim_pass, _ = eval_gates("PRIMARY (+ prior_turn_5s)", prim, prim_neg_folds, jk_prim_min, p_rot_prim, lat_prim)
    sec3_pass, _ = eval_gates("SECONDARY (+ 3-feature steadiness)", sec3, sec3_neg_folds, jk_sec3_min, p_rot_sec3, lat_sec3)

    if not support_ok:
        verdict = "INCONCLUSIVE (underpowered)"
    elif prim_pass:
        if post1["eq_brier_gain"] >= prim["eq_brier_gain"] * 0.8 or inc_prior_over_post["eq_brier_gain"] <= 0.0:
            verdict = "CANDIDATE POSITIVE (prospective predictability PASS; symmetric steady-bout-state mechanism)"
        else:
            verdict = "CANDIDATE POSITIVE (prospective predictability PASS; pre-call steadiness leads post-call)"
    else:
        verdict = "FAILED (primary + prior_turn_5s retired)" + (" [secondary 3-feat passed]" if sec3_pass else "")
    print(f"\nOVERALL VERDICT: {verdict}")
    print(f"Total runtime: {time.monotonic() - t0:.2f}s")

    if args.details:
        print("\n=== FULL-FIT MODEL COEFFICIENTS (7-DATE DEV) ===")
        mb_f, mm_f = prim["full_models"]
        print("  Primary (+ prior_turn_5s):")
        print(f"    intercept = {mm_f.intercept:+.5f}")
        for nm, br, bs in zip(BASE_NAMES + ("prior_turn_5s",), mm_f.betas_raw, mm_f.betas_std):
            print(f"    {nm:18s}: raw={br:+.6f}, std={bs:+.6f}")
        _, mm3_f = sec3["full_models"]
        print("  Secondary (+ 3-feature steadiness):")
        print(f"    intercept = {mm3_f.intercept:+.5f}")
        for nm, br, bs in zip(BASE_NAMES + STEADY_NAMES, mm3_f.betas_raw, mm3_f.betas_std):
            print(f"    {nm:18s}: raw={br:+.6f}, std={bs:+.6f}")

        # Largest individual wins and misses on primary model.
        scored = []
        for c in dev_cases:
            pb, pm = prim["preds"][(c.tag, c.row_id)]
            dg = (c.y - pb) ** 2 - (c.y - pm) ** 2
            scored.append((dg, c, pb, pm))
        scored.sort(key=lambda x: x[0])
        print("\n=== LARGEST MISSES (Primary + prior_turn_5s hurt most) ===")
        for dg, c, pb, pm in scored[:8]:
            print(f"  {c.date} {c.tag} row={c.row_id:5d} Y={c.y} pre={c.theta_pre:5.1f} post={c.theta_post:5.1f} deg "
                  f"depth={c.depth_b1:5.1f}m | p_b={pb:.4f} p_m={pm:.4f} | dBrier={dg:+.5f}")
        print("\n=== LARGEST WINS (Primary + prior_turn_5s helped most) ===")
        for dg, c, pb, pm in reversed(scored[-8:]):
            print(f"  {c.date} {c.tag} row={c.row_id:5d} Y={c.y} pre={c.theta_pre:5.1f} post={c.theta_post:5.1f} deg "
                  f"depth={c.depth_b1:5.1f}m | p_b={pb:.4f} p_m={pm:.4f} | dBrier={dg:+.5f}")


if __name__ == "__main__":
    main()
