"""Iteration 09 (overlap-timing-dose): test tight overlap entry & overlap click dose.

Implements the frozen plan in experiments/overlap-suite/iter09/plan.md using only
the Python 3.12 standard library. Verifies pinned SHA-256 digests before reading
S19A and S06 inputs from an external directory ($D).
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
from operator import mul
from pathlib import Path
import random
import statistics
import struct
import sys
import time
import zlib

# Pinned SHA-256 digests (kept external to the checkout).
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

BASE_NAMES = [
    "prior_turn_5s", "prior_path_5s", "during_turn_1s",
    "depth", "vspeed_5s", "abs_pitch",
    "b_clicks_1s", "other_calls_15s", "wearer_calls_15s", "prior_a_clicking",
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
    ax: array
    ay: array
    az: array


@dataclass(frozen=True)
class AnchorCase:
    tag: str
    date: str
    rec: str
    row_id: int
    t_b1: float
    t_pred: float
    overlap_entry: int        # Iter 1 binary indicator (any clean entry in [0.010, 1.000])
    tight_entry: int          # Primary cue: clean entry in [0.010, 0.350]
    n_other_clicks_1s: int    # Clicks <= t_pred from clean entries starting in [0.010, 1.000]
    overlap_click_dose: float # Secondary cue: ln(1 + n_other_clicks_1s)
    first_entry_row_id: int | None
    first_entry_lag_s: float | None
    n_clean_entries: int
    y_post: float
    theta_post: float
    y_pre: float
    theta_pre: float
    y_during: float
    theta_during: float
    odba_pre: float | None
    odba_during: float | None
    odba_post: float | None
    y_odba_post: float | None
    features: tuple[float, ...]       # 10 Iteration 1 baseline features
    odba_features: tuple[float, ...] | None  # 12 features (10 base + log pre/during ODBA)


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
    if length != rows * cols * struct.calcsize("<" + dtype):
        raise ValueError(f"Byte length mismatch for {name!r}: {length} vs {rows}x{cols} ({dtype})")
    if name != b"A" and 1 not in (rows, cols):
        raise ValueError(f"Expected 1D vector for {name!r}: got {rows}x{cols}")
    if name == b"A" and cols != 3:
        raise ValueError(f"Expected Nx3 matrix for A: got {rows}x{cols}")
    vals = array(dtype)
    vals.frombytes(raw)
    if sys.byteorder != "little":
        vals.byteswap()
    return name.decode("ascii"), rows, cols, vals


def load_sensor(root: Path, tag: str) -> TagSensor:
    _, mat_name, expected_sha = TAG_INFO[tag]
    raw = check_sha(root / "S06" / mat_name, expected_sha)
    if raw[126:128] != b"IM":
        raise ValueError(f"{mat_name}: expected little-endian MATLAB v5")
    cursor = 128
    found: dict[str, tuple[int, int, array]] = {}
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
        parsed = _parse_mat_v5_field(rec)
        if parsed is not None:
            name, r_dim, c_dim, vals = parsed
            found[name] = (r_dim, c_dim, vals)
        cursor += 8 + count

    fs_vals = list(found.pop("fs")[2])
    if len(fs_vals) != 1 or fs_vals[0] not in (10.0, 12.5):
        raise ValueError(f"{mat_name}: unexpected fs={fs_vals}")
    fs = Decimal("10") if fs_vals[0] == 10.0 else Decimal("12.5")
    n1 = int(fs)

    p = array("d", found["p"][2])
    pitch = array("d", found["pitch"][2])
    head = array("d", found["head"][2])
    a_rows, a_cols, a_flat = found["A"]
    n = len(p)
    if not (n == len(pitch) == len(head) == a_rows and a_cols == 3 and n > 200):
        raise ValueError(f"{mat_name}: mismatched sensor lengths")

    # MATLAB column-major order for N x 3 matrix A.
    ax = array("d", a_flat[0:n])
    ay = array("d", a_flat[n:2 * n])
    az = array("d", a_flat[2 * n:3 * n])

    # Unit checks: radians for pitch/head, ~1 g norm for A.
    step = max(1, n // 5000)
    max_p = max(abs(pitch[i]) for i in range(0, n, step) if math.isfinite(pitch[i]))
    max_h = max(abs(head[i]) for i in range(0, n, step) if math.isfinite(head[i]))
    if max_p > math.pi / 2 + 0.15 or max_h > math.pi + 0.15:
        raise ValueError(f"{mat_name}: orientation not in radians (max_p={max_p}, max_h={max_h})")
    a_norms = [
        math.sqrt(ax[i] * ax[i] + ay[i] * ay[i] + az[i] * az[i])
        for i in range(0, n, step)
        if math.isfinite(ax[i]) and math.isfinite(ay[i]) and math.isfinite(az[i])
    ]
    med_a = statistics.median(a_norms)
    if not (0.85 <= med_a <= 1.15):
        raise ValueError(f"{mat_name}: unexpected median(||A||)={med_a:.4f}")

    p[0] = p[1]
    if tag in W02_RELEASE:
        end_idx = min(n, int(math.floor(fs * (Decimal(W02_RELEASE[tag]) - Decimal("30")))))
    else:
        end_idx = max(0, n - int(math.ceil(float(fs) * 30.0)))
    return TagSensor(tag=tag, fs=fs, n1=n1, end_idx=end_idx, p=p, pitch=pitch, head=head, ax=ax, ay=ay, az=az)


def load_s19a(root: Path) -> list[CodaRow]:
    candidates = [
        root / "retagged" / "dswp-2014-2016-retagged-maor-2025.csv",
        root / "S14" / "dswp-2014-2016-retagged-maor-2025.csv",
        root / "retag.csv",
    ]
    path = next((p for p in candidates if p.exists()), None)
    if path is None:
        raise FileNotFoundError("S19A CSV not found under input_dir")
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
        rows.append(CodaRow(
            row_id=idx, tag=tag, date=date, rec=rec, focal=focal, whale=whale,
            tsto=tsto, nclicks=nclicks, icis=tuple(icis_list),
            clicks=tuple(clicks_list), valid=valid,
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
    d1_5 = Decimal("1.5")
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
                    kept = [(r1, r2) for r1, r2, d in cands if abs(d - Decimal(modal_bin)) <= d1_5]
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


def window_odba(sensor: TagSensor, t0: Decimal, t1: Decimal) -> float | None:
    """Window-local ODBA over k in [floor(fs*t0)+1, floor(fs*t1)] with clamped ±N1 static mean."""
    a = int(math.floor(sensor.fs * t0)) + 1
    b = int(math.floor(sensor.fs * t1))
    if a < 0 or b >= sensor.end_idx or a > b:
        return None
    ax, ay, az = sensor.ax, sensor.ay, sensor.az
    m = b - a + 1
    px = [0.0] * (m + 1)
    py = [0.0] * (m + 1)
    pz = [0.0] * (m + 1)
    for i in range(m):
        k = a + i
        xk, yk, zk = ax[k], ay[k], az[k]
        if not (math.isfinite(xk) and math.isfinite(yk) and math.isfinite(zk)):
            return None
        px[i + 1] = px[i] + xk
        py[i + 1] = py[i] + yk
        pz[i + 1] = pz[i] + zk
    hw = sensor.n1
    total = 0.0
    for i in range(m):
        lo = i - hw if i > hw else 0
        hi = i + hw if i + hw < m else m - 1
        cnt = hi - lo + 1
        sx = (px[hi + 1] - px[lo]) / cnt
        sy = (py[hi + 1] - py[lo]) / cnt
        sz = (pz[hi + 1] - pz[lo]) / cnt
        k = a + i
        total += abs(ax[k] - sx) + abs(ay[k] - sy) + abs(az[k] - sz)
    return total / m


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
    d350 = Decimal("0.350")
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
            for m in range(1, 11):
                um = trailing_axis(sensor, t_b1 - d05 * Decimal(m))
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

            # Cues (strictly causal <= t_pred).
            overlap_entry = 1 if clean_entries else 0
            tight_entry = 1 if any(d010 <= (o.tsto - t_b1) <= d350 for o in clean_entries) else 0
            n_other_clicks_1s = sum(
                sum(1 for c in o.clicks if c <= t_pred)
                for o in clean_entries
            )
            overlap_click_dose = math.log1p(n_other_clicks_1s)
            first_entry = clean_entries[0] if clean_entries else None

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
            )

            # Secondary target ODBA (never alters primary eligibility).
            odba_pre = window_odba(sensor, t_b1 - d5, t_b1)
            odba_dur = window_odba(sensor, t_b1, t_pred)
            odba_post = window_odba(sensor, t_pred, t_pred + d5)
            if None not in (odba_pre, odba_dur, odba_post):
                y_odba_post = math.log(1e-3 + odba_post)
                odba_feats = feats + (math.log(1e-3 + odba_pre), math.log(1e-3 + odba_dur))
            else:
                y_odba_post = None
                odba_feats = None

            eligible.append((t_b1, AnchorCase(
                tag=tag, date=r.date, rec=rec, row_id=r.row_id,
                t_b1=float(t_b1), t_pred=float(t_pred),
                overlap_entry=overlap_entry,
                tight_entry=tight_entry,
                n_other_clicks_1s=n_other_clicks_1s,
                overlap_click_dose=overlap_click_dose,
                first_entry_row_id=first_entry.row_id if first_entry else None,
                first_entry_lag_s=float(first_entry.tsto - t_b1) if first_entry else None,
                n_clean_entries=len(clean_entries),
                y_post=math.log1p(theta_post), theta_post=theta_post,
                y_pre=math.log1p(theta_pre), theta_pre=theta_pre,
                y_during=math.log1p(theta_during), theta_during=theta_during,
                odba_pre=odba_pre, odba_during=odba_dur, odba_post=odba_post,
                y_odba_post=y_odba_post,
                features=feats, odba_features=odba_feats,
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
    cue_attr: str,
    target_attr: str = "y_post",
    feat_attr: str = "features",
    cue_override: dict[tuple[str, int], float] | None = None,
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
        x_tr_b = [[getattr(c, feat_attr)[k] for k in feature_idx] for c in train]
        x_te_b = [[getattr(c, feat_attr)[k] for k in feature_idx] for c in test]
        c_tr = [float(cue_override[(c.tag, c.row_id)]) if cue_override else float(getattr(c, cue_attr)) for c in train]
        c_te = [float(cue_override[(c.tag, c.row_id)]) if cue_override else float(getattr(c, cue_attr)) for c in test]
        x_tr_c = [row + [cv] for row, cv in zip(x_tr_b, c_tr)]
        x_te_c = [row + [cv] for row, cv in zip(x_te_b, c_te)]
        y_tr = [float(getattr(c, target_attr)) for c in train]
        y_te = [float(getattr(c, target_attr)) for c in test]
        d_tr = [c.date for c in train]

        m_b = fit_ridge(x_tr_b, y_tr, d_tr, lam=lam)
        m_c = fit_ridge(x_tr_c, y_tr, d_tr, lam=lam)
        p_b = predict_ridge(x_te_b, m_b)
        p_c = predict_ridge(x_te_c, m_c)

        mse_b = sum((y - p) ** 2 for y, p in zip(y_te, p_b)) / len(y_te)
        mse_c = sum((y - p) ** 2 for y, p in zip(y_te, p_c)) / len(y_te)
        b_std = m_c[1][-1]
        sd_cue = m_c[3][-1]
        b_raw = (b_std / sd_cue) if sd_cue > 0.0 else 0.0
        fold_betas[held] = b_raw
        n_pos = sum(1 for v in c_te if v > 0.0)
        per_date[held] = {
            "n": len(test),
            "n_pos": n_pos,
            "n_zero": len(test) - n_pos,
            "mse_base": mse_b,
            "mse_cue": mse_c,
            "gain": mse_b - mse_c,
            "beta_cue": b_raw,
            "beta_std": b_std,
        }
        for c, pb, pc in zip(test, p_b, p_c):
            preds_all[(c.tag, c.row_id)] = (pb, pc)

    eq_base = sum(v["mse_base"] for v in per_date.values()) / len(per_date)
    eq_cue = sum(v["mse_cue"] for v in per_date.values()) / len(per_date)
    eq_gain = eq_base - eq_cue
    rel_gain = (eq_gain / eq_base) if eq_base > 0 else 0.0

    x_all_b = [[getattr(c, feat_attr)[k] for k in feature_idx] for c in cases]
    c_all = [float(cue_override[(c.tag, c.row_id)]) if cue_override else float(getattr(c, cue_attr)) for c in cases]
    x_all_c = [row + [cv] for row, cv in zip(x_all_b, c_all)]
    y_all = [float(getattr(c, target_attr)) for c in cases]
    d_all = [c.date for c in cases]
    m_full_b = fit_ridge(x_all_b, y_all, d_all, lam=lam)
    m_full_c = fit_ridge(x_all_c, y_all, d_all, lam=lam)
    full_beta_cue = (m_full_c[1][-1] / m_full_c[3][-1]) if m_full_c[3][-1] > 0.0 else 0.0
    full_beta_std = m_full_c[1][-1]

    return {
        "per_date": per_date,
        "eq_base": eq_base,
        "eq_cue": eq_cue,
        "eq_gain": eq_gain,
        "rel_gain": rel_gain,
        "fold_betas": fold_betas,
        "full_beta_cue": full_beta_cue,
        "full_beta_std": full_beta_std,
        "full_models": (m_full_b, m_full_c),
        "preds": preds_all,
    }


def eval_transfer(
    train_models: tuple,
    cases: list[AnchorCase],
    feature_idx: list[int],
    cue_attr: str,
    target_attr: str = "y_post",
    feat_attr: str = "features",
) -> dict:
    m_b, m_c = train_models
    by_date: dict[str, list[AnchorCase]] = defaultdict(list)
    for c in cases:
        by_date[c.date].append(c)
    per_date = {}
    for d, items in sorted(by_date.items()):
        xb = [[getattr(c, feat_attr)[k] for k in feature_idx] for c in items]
        cv = [float(getattr(c, cue_attr)) for c in items]
        xc = [row + [v] for row, v in zip(xb, cv)]
        ys = [float(getattr(c, target_attr)) for c in items]
        pb = predict_ridge(xb, m_b)
        pc = predict_ridge(xc, m_c)
        mse_b = sum((y - p) ** 2 for y, p in zip(ys, pb)) / len(ys)
        mse_c = sum((y - p) ** 2 for y, p in zip(ys, pc)) / len(ys)
        n_pos = sum(1 for v in cv if v > 0.0)
        per_date[d] = {
            "n": len(items),
            "n_pos": n_pos,
            "n_zero": len(items) - n_pos,
            "mse_base": mse_b,
            "mse_cue": mse_c,
            "gain": mse_b - mse_c,
        }
    if not per_date:
        return {"per_date": {}, "eq_base": math.nan, "eq_cue": math.nan, "eq_gain": math.nan}
    eq_b = sum(v["mse_base"] for v in per_date.values()) / len(per_date)
    eq_c = sum(v["mse_cue"] for v in per_date.values()) / len(per_date)
    return {"per_date": per_date, "eq_base": eq_b, "eq_cue": eq_c, "eq_gain": eq_b - eq_c}


class FastRotationEngine:
    """Precomputed LODO ridge engine for fast exact cyclic rotations of a single cue."""

    def __init__(
        self,
        cases: list[AnchorCase],
        feature_idx: list[int],
        target_attr: str = "y_post",
        feat_attr: str = "features",
        lam: float = 10.0,
    ) -> None:
        self.cases = cases
        self.lam = lam
        self.p = len(feature_idx)
        self.dim_b = self.p + 1
        self.dim_c = self.p + 2

        by_date_idx: dict[str, list[int]] = defaultdict(list)
        for idx, c in enumerate(cases):
            by_date_idx[c.date].append(idx)
        self.dates = sorted(by_date_idx.keys())
        self.folds = []

        for held in self.dates:
            tr_idx = [i for i, c in enumerate(cases) if c.date != held]
            te_idx = by_date_idx[held]
            n_tr = len(tr_idx)
            d_tr = [cases[i].date for i in tr_idx]
            d_counts = Counter(d_tr)
            n_d = len(d_counts)
            ws = [(n_tr / n_d) / d_counts[d] for d in d_tr]
            w_sum = math.fsum(ws)

            x_tr_b = [[getattr(cases[i], feat_attr)[k] for k in feature_idx] for i in tr_idx]
            x_te_b = [[getattr(cases[i], feat_attr)[k] for k in feature_idx] for i in te_idx]
            y_tr = [float(getattr(cases[i], target_attr)) for i in tr_idx]
            y_te = [float(getattr(cases[i], target_attr)) for i in te_idx]

            means = [math.fsum(ws[i] * x_tr_b[i][j] for i in range(n_tr)) / w_sum for j in range(self.p)]
            sds = []
            for j in range(self.p):
                var = math.fsum(ws[i] * (x_tr_b[i][j] - means[j]) ** 2 for i in range(n_tr)) / w_sum
                sd = math.sqrt(var)
                sds.append(sd if sd > 1e-12 else 0.0)

            z_tr = [
                [1.0] + [((x_tr_b[i][j] - means[j]) / sds[j]) if sds[j] > 0.0 else 0.0 for j in range(self.p)]
                for i in range(n_tr)
            ]
            z_te = [
                [1.0] + [((x_te_b[i][j] - means[j]) / sds[j]) if sds[j] > 0.0 else 0.0 for j in range(self.p)]
                for i in range(len(te_idx))
            ]

            wz_cols = [[ws[i] * z_tr[i][r] for i in range(n_tr)] for r in range(self.dim_b)]
            wy_tr = [ws[i] * y_tr[i] for i in range(n_tr)]

            ata_b = [[0.0] * self.dim_b for _ in range(self.dim_b)]
            aty_b = [0.0] * self.dim_b
            for r in range(self.dim_b):
                aty_b[r] = math.fsum(map(mul, wz_cols[r], y_tr))
                for c in range(r, self.dim_b):
                    val = math.fsum(wz_cols[r][i] * z_tr[i][c] for i in range(n_tr))
                    ata_b[r][c] = val
                    ata_b[c][r] = val
            for j in range(1, self.dim_b):
                ata_b[j][j] += lam

            beta_b = solve_linear(ata_b, aty_b)
            mse_b = sum(
                (y_te[k] - sum(map(mul, z_te[k], beta_b))) ** 2
                for k in range(len(te_idx))
            ) / len(te_idx)

            self.folds.append((tr_idx, te_idx, ws, w_sum, wz_cols, wy_tr, ata_b, aty_b, z_te, y_te, mse_b))

        # Tag ordering for within-tag cyclic shifts.
        by_tag_idx: dict[str, list[int]] = defaultdict(list)
        for idx, c in enumerate(cases):
            by_tag_idx[c.tag].append(idx)
        self.tag_orders: list[tuple[str, list[int]]] = []
        for tag, idxs in by_tag_idx.items():
            idxs.sort(key=lambda i: (cases[i].t_b1, cases[i].row_id))
            self.tag_orders.append((tag, idxs))

    def score_cue_vector(self, cue_vec: list[float]) -> float:
        dim_b = self.dim_b
        dim_c = self.dim_c
        lam = self.lam
        gain_sum = 0.0
        for tr_idx, te_idx, ws, w_sum, wz_cols, wy_tr, ata_b, aty_b, z_te, y_te, mse_b in self.folds:
            c_tr = [cue_vec[i] for i in tr_idx]
            mc = math.fsum(map(mul, ws, c_tr)) / w_sum
            var_c = math.fsum(w * (v - mc) * (v - mc) for w, v in zip(ws, c_tr)) / w_sum
            sc = math.sqrt(var_c)
            ata = [row[:] + [0.0] for row in ata_b]
            ata.append([0.0] * dim_c)
            aty = aty_b[:] + [0.0]
            if sc > 1e-12:
                inv_sc = 1.0 / sc
                zc = [(v - mc) * inv_sc for v in c_tr]
                for r in range(dim_b):
                    v = math.fsum(map(mul, wz_cols[r], zc))
                    ata[r][dim_b] = v
                    ata[dim_b][r] = v
                ata[dim_b][dim_b] = math.fsum(w * z * z for w, z in zip(ws, zc)) + lam
                aty[dim_b] = math.fsum(map(mul, wy_tr, zc))
            else:
                ata[dim_b][dim_b] = lam
                inv_sc = 0.0

            beta = solve_linear(ata, aty)
            b_cue = beta[dim_b]
            b_base = beta[:dim_b]
            se = 0.0
            for k, i_te in enumerate(te_idx):
                pred = sum(map(mul, z_te[k], b_base))
                if inv_sc > 0.0:
                    pred += b_cue * (cue_vec[i_te] - mc) * inv_sc
                diff = y_te[k] - pred
                se += diff * diff
            mse_c = se / len(te_idx)
            gain_sum += (mse_b - mse_c)
        return gain_sum / len(self.folds)

    def run_rotations(
        self,
        cue_attr: str,
        obs_gain: float,
        n_rot: int = 1000,
        seed: int = 20261221,
    ) -> tuple[float, float, float]:
        rng = random.Random(seed)
        base_vec = [float(getattr(c, cue_attr)) for c in self.cases]
        tag_cues = [(idxs, [base_vec[i] for i in idxs]) for _, idxs in self.tag_orders]
        n = len(self.cases)
        rot_vec = [0.0] * n
        gains = []
        ge_count = 0
        for _ in range(n_rot):
            for idxs, cues in tag_cues:
                m = len(idxs)
                shift = rng.randrange(1, m) if m > 1 else 0
                for pos, orig_idx in enumerate(idxs):
                    rot_vec[orig_idx] = cues[(pos + shift) % m]
            g = self.score_cue_vector(rot_vec)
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
    # 1. Linear solver accuracy.
    a = [[4.0, 1.0, 0.5], [1.0, 3.0, 0.2], [0.5, 0.2, 2.0]]
    true_x = [1.5, -0.75, 2.25]
    b = [sum(a[i][j] * true_x[j] for j in range(3)) for i in range(3)]
    got_x = solve_linear(a, b)
    err = max(abs(g - t) for g, t in zip(got_x, true_x))
    assert err < 1e-12, f"Linear solver error {err}"
    print(f"[PASS] Linear solver accuracy: max err = {err:.2e}")

    # 2. Bit-for-bit zero future leakage on p, pitch, head, A, and future clicks > t_pred.
    fs = Decimal("10")
    n_samp = 2000
    p = array("d", [5.0 + 0.001 * i for i in range(n_samp)])
    pitch = array("d", [0.1 * math.sin(i / 50.0) for i in range(n_samp)])
    head = array("d", [0.3 * math.cos(i / 70.0) for i in range(n_samp)])
    ax = array("d", [0.05 * math.sin(i / 5.0) for i in range(n_samp)])
    ay = array("d", [0.04 * math.cos(i / 4.0) for i in range(n_samp)])
    az = array("d", [1.0 + 0.02 * math.sin(i / 6.0) for i in range(n_samp)])
    s_clean = TagSensor("sw_syn", fs, 10, n_samp - 300, p, pitch, head, ax, ay, az)

    # Perturb EVERY sensor strictly AFTER t_pred = 51.0 (index > 510).
    p2, pitch2, head2 = array("d", p), array("d", pitch), array("d", head)
    ax2, ay2, az2 = array("d", ax), array("d", ay), array("d", az)
    for k in range(511, n_samp):
        p2[k] += 50.0
        pitch2[k] += 0.9
        head2[k] += 1.2
        ax2[k] += 0.8 * (1 if k % 2 == 0 else -1)
        ay2[k] -= 0.6 * (1 if k % 3 == 0 else -1)
        az2[k] += 0.5
    s_pert = TagSensor("sw_syn", fs, 10, n_samp - 300, p2, pitch2, head2, ax2, ay2, az2)

    d = Decimal
    # Note: overlapping coda A starts at 50.30 (tight <= 0.350) with clicks at 50.30, 50.55, 50.80, 51.05, 51.30.
    # Only the 3 clicks <= 51.00 may count in n_other_clicks_1s!
    syn_rows_a = [
        CodaRow(2, "sw_syn", "2099-01-01", "rec1", 0, 2, d("45.0"), 5, (d("0.2"),) * 4,
                (d("45.0"), d("45.2"), d("45.4"), d("45.6"), d("45.8")), True),
        CodaRow(3, "sw_syn", "2099-01-01", "rec1", 1, 1, d("50.0"), 5, (d("0.2"),) * 4,
                (d("50.0"), d("50.2"), d("50.4"), d("50.6"), d("50.8")), True),
        CodaRow(4, "sw_syn", "2099-01-01", "rec1", 0, 2, d("50.30"), 5, (d("0.25"),) * 4,
                (d("50.30"), d("50.55"), d("50.80"), d("51.05"), d("51.30")), True),
    ]
    # Add extra future clicks > t_pred and an extra future coda at 51.001 s.
    syn_rows_b = syn_rows_a[:2] + [
        CodaRow(4, "sw_syn", "2099-01-01", "rec1", 0, 2, d("50.30"), 7, (d("0.25"),) * 6,
                (d("50.30"), d("50.55"), d("50.80"), d("51.05"), d("51.30"), d("51.55"), d("51.80")), True),
        CodaRow(5, "sw_syn", "2099-01-01", "rec1", 0, 2, d("51.001"), 5, (d("0.1"),) * 4,
                (d("51.001"), d("51.101"), d("51.201"), d("51.301"), d("51.401")), True),
    ]
    c_clean, _ = extract_tag_cases("sw_syn", syn_rows_a, s_clean, set())
    c_pert, _ = extract_tag_cases("sw_syn", syn_rows_b, s_pert, set())
    assert len(c_clean) == 1 and len(c_pert) == 1
    assert c_clean[0].features == c_pert[0].features, "Future sensor/click leakage in baseline features!"
    assert c_clean[0].odba_features == c_pert[0].odba_features, "Future A leakage in ODBA baseline features!"
    assert c_clean[0].tight_entry == c_pert[0].tight_entry == 1
    assert c_clean[0].n_other_clicks_1s == c_pert[0].n_other_clicks_1s == 3
    assert c_clean[0].overlap_click_dose == c_pert[0].overlap_click_dose == math.log1p(3)
    assert c_clean[0].y_post != c_pert[0].y_post
    assert c_clean[0].y_odba_post != c_pert[0].y_odba_post
    # Also test boundary at exact 0.350 vs 0.351 s.
    syn_rows_late = syn_rows_a[:2] + [
        CodaRow(4, "sw_syn", "2099-01-01", "rec1", 0, 2, d("50.351"), 4, (d("0.25"),) * 3,
                (d("50.351"), d("50.601"), d("50.851"), d("51.101")), True),
    ]
    c_late, _ = extract_tag_cases("sw_syn", syn_rows_late, s_clean, set())
    assert c_late[0].overlap_entry == 1 and c_late[0].tight_entry == 0 and c_late[0].n_other_clicks_1s == 3
    print("[PASS] Zero future sensor/click leakage (p/pitch/head/A/clicks) & exact 0.350 s boundary verified")

    # 3. Synthetic planted responses (tight_entry and overlap_click_dose) vs shared-state null,
    #    plus exact parity between FastRotationEngine and full lodo_score.
    def make_synthetic(planted_tight_deg: float, planted_dose_deg: float, shared_confound: float, seed: int) -> list[AnchorCase]:
        r = random.Random(seed)
        out = []
        for d_i in range(7):
            date = f"2099-01-{d_i + 1:02d}"
            tag = f"sw99{d_i}"
            for k in range(60):
                state = r.gauss(0.0, 1.0)
                p_ov = 1.0 / (1.0 + math.exp(-(shared_confound * state - 0.1)))
                ov = 1 if r.random() < p_ov else 0
                if ov:
                    tight = 1 if r.random() < 0.45 else 0
                    n_clicks = r.randint(3, 7) if tight else r.randint(1, 3)
                else:
                    tight = 0
                    n_clicks = 0
                dose = math.log1p(n_clicks)
                pre_deg = max(0.5, 10.0 + 4.0 * shared_confound * state + r.gauss(0.0, 3.0))
                during_deg = max(0.2, 3.0 + 1.0 * shared_confound * state + r.gauss(0.0, 1.0))
                post_deg = max(
                    0.5,
                    10.0 + 4.0 * shared_confound * state
                    + planted_tight_deg * tight
                    + planted_dose_deg * dose
                    + r.gauss(0.0, 3.0),
                )
                feats = (
                    math.log1p(pre_deg), math.log1p(pre_deg * 1.2), math.log1p(during_deg),
                    15.0 + 5.0 * r.gauss(0, 1), r.gauss(0, 0.3), abs(r.gauss(0, 0.3)),
                    5.0, float(max(1, int(3 + shared_confound * state))), 2.0, 0.0,
                )
                out.append(AnchorCase(
                    tag=tag, date=date, rec="r1", row_id=k + 2,
                    t_b1=10.0 * k, t_pred=10.0 * k + 1.0,
                    overlap_entry=ov, tight_entry=tight,
                    n_other_clicks_1s=n_clicks, overlap_click_dose=dose,
                    first_entry_row_id=None, first_entry_lag_s=0.2 if tight else (0.7 if ov else None),
                    n_clean_entries=1 if ov else 0,
                    y_post=math.log1p(post_deg), theta_post=post_deg,
                    y_pre=math.log1p(pre_deg), theta_pre=pre_deg,
                    y_during=math.log1p(during_deg), theta_during=during_deg,
                    odba_pre=0.05, odba_during=0.05, odba_post=0.05, y_odba_post=math.log(0.051),
                    features=feats, odba_features=feats + (math.log(0.051), math.log(0.051)),
                ))
        return out

    idx_all = list(range(len(BASE_NAMES)))

    # Planted tight_entry positive + fast-vs-full engine exact parity check.
    syn_tight = make_synthetic(planted_tight_deg=12.0, planted_dose_deg=0.0, shared_confound=0.5, seed=101)
    res_t = lodo_score(syn_tight, idx_all, "tight_entry")
    eng_t = FastRotationEngine(syn_tight, idx_all)
    fast_obs_t = eng_t.score_cue_vector([float(c.tight_entry) for c in syn_tight])
    assert abs(fast_obs_t - res_t["eq_gain"]) < 1e-12, f"Fast engine mismatch: {fast_obs_t} vs {res_t['eq_gain']}"
    p_t, _, _ = eng_t.run_rotations("tight_entry", res_t["eq_gain"], n_rot=200, seed=102)
    pos_t = sum(1 for b in res_t["fold_betas"].values() if b > 0)
    assert res_t["eq_gain"] > 0.005 and pos_t == 7 and p_t < 0.05
    print(f"[PASS] Synthetic planted tight_entry (+12 deg): gain={res_t['eq_gain']:+.5f}, folds={pos_t}/7, p_rot={p_t:.4f} (fast parity err={abs(fast_obs_t - res_t['eq_gain']):.2e})")

    # Planted overlap_click_dose positive.
    syn_dose = make_synthetic(planted_tight_deg=0.0, planted_dose_deg=7.0, shared_confound=0.5, seed=151)
    res_d = lodo_score(syn_dose, idx_all, "overlap_click_dose")
    eng_d = FastRotationEngine(syn_dose, idx_all)
    fast_obs_d = eng_d.score_cue_vector([float(c.overlap_click_dose) for c in syn_dose])
    assert abs(fast_obs_d - res_d["eq_gain"]) < 1e-12
    p_d, _, _ = eng_d.run_rotations("overlap_click_dose", res_d["eq_gain"], n_rot=200, seed=152)
    pos_d = sum(1 for b in res_d["fold_betas"].values() if b > 0)
    assert res_d["eq_gain"] > 0.005 and pos_d == 7 and p_d < 0.05
    print(f"[PASS] Synthetic planted overlap_click_dose (+7*dose deg): gain={res_d['eq_gain']:+.5f}, folds={pos_d}/7, p_rot={p_d:.4f}")

    # Shared-state null for both cues.
    syn_null = make_synthetic(planted_tight_deg=0.0, planted_dose_deg=0.0, shared_confound=1.5, seed=201)
    eng_n = FastRotationEngine(syn_null, idx_all)
    for cname in ("tight_entry", "overlap_click_dose"):
        res_n = lodo_score(syn_null, idx_all, cname)
        p_n, _, _ = eng_n.run_rotations(cname, res_n["eq_gain"], n_rot=200, seed=202)
        assert res_n["eq_gain"] < 0.005 or p_n >= 0.05, f"Shared-state null FP on {cname}: {res_n['eq_gain']}, p={p_n}"
        print(f"[PASS] Synthetic shared-state null ({cname}): gain={res_n['eq_gain']:+.5f}, p_rot={p_n:.4f}")

    print("=== ALL SELF-TESTS PASSED ===")


def print_table(title: str, res: dict) -> None:
    print(f"\n--- {title} ---")
    print(f"{'Date':10s} {'N':>4s} {'Pos':>5s} {'Zero':>5s} {'MSE_base':>10s} {'MSE_cue':>10s} {'Gain':>10s} {'Beta_cue':>10s}")
    for d, v in sorted(res["per_date"].items()):
        b = v.get("beta_cue", float("nan"))
        b_s = f"{b:+.5f}" if math.isfinite(b) else "      —"
        print(f"{d:10s} {v['n']:4d} {v['n_pos']:5d} {v['n_zero']:5d} {v['mse_base']:10.6f} {v['mse_cue']:10.6f} {v['gain']:+10.6f} {b_s:>10s}")
    rel = (100.0 * res["eq_gain"] / res["eq_base"]) if res["eq_base"] > 0 else 0.0
    print(f"Equal-date MSE: base={res['eq_base']:.6f}, cue={res['eq_cue']:.6f}, gain={res['eq_gain']:+.6f} ({rel:+.2f}%)")
    if "full_beta_cue" in res:
        print(f"Full-fit beta_cue: unstd={res['full_beta_cue']:+.6f}, std={res['full_beta_std']:+.6f}")


def evaluate_cue_full(
    label: str,
    cue_attr: str,
    dev_cases: list[AnchorCase],
    later_cases: list[AnchorCase],
    dev_alt_cases: list[AnchorCase],
    later_alt_cases: list[AnchorCase],
    unspaced_cases: list[AnchorCase],
    n_rot: int,
    details: bool,
) -> dict:
    idx_all = list(range(len(BASE_NAMES)))
    idx_placebo = [3, 4, 5, 6, 7, 8, 9]
    idx_nob1 = [0, 1, 3, 4, 5, 6, 7, 8, 9]
    idx_odba12 = list(range(12))

    print(f"\n=================================================================")
    print(f"  EVALUATING CUE: {label} ({cue_attr})")
    print(f"=================================================================")

    # Support floor check.
    dates = sorted({c.date for c in dev_cases})
    tot_pos = sum(1 for c in dev_cases if float(getattr(c, cue_attr)) > 0.0)
    tot_zero = len(dev_cases) - tot_pos
    mixed_dates = sum(
        1 for d in dates
        if sum(1 for c in dev_cases if c.date == d and float(getattr(c, cue_attr)) > 0.0) >= 3
        and sum(1 for c in dev_cases if c.date == d and float(getattr(c, cue_attr)) == 0.0) >= 3
    )
    support_ok = (mixed_dates >= 4 and tot_pos >= 25 and tot_zero >= 30)
    print(f"Support floor: mixed_dates(>=[3,3])={mixed_dates}/7 (need >=4), pos={tot_pos} (>=25), zero={tot_zero} (>=30) -> {'PASS' if support_ok else 'UNDERPOWERED'}")

    # Primary LODO.
    primary = lodo_score(dev_cases, idx_all, cue_attr, lam=10.0)
    print_table(f"DEV PRIMARY LODO ({cue_attr}, lambda=10.0)", primary)
    pos_folds = sum(1 for b in primary["fold_betas"].values() if b > 0)
    print(f"Positive beta_cue folds: {pos_folds}/{len(primary['fold_betas'])}")

    # Delete-one-date jackknife.
    print(f"\n--- DELETE-ONE-DATE JACKKNIFE ({cue_attr}) ---")
    jk_gains = []
    for drop_d in dates:
        sub = [c for c in dev_cases if c.date != drop_d]
        r_jk = lodo_score(sub, idx_all, cue_attr, lam=10.0)
        jk_gains.append((drop_d, r_jk["eq_gain"]))
        print(f"  omit {drop_d}: eq_gain = {r_jk['eq_gain']:+.6f} (base={r_jk['eq_base']:.6f}, cue={r_jk['eq_cue']:.6f})")
    jk_min = min(g for _, g in jk_gains)
    jk_max = max(g for _, g in jk_gains)
    print(f"Jackknife gain range: [{jk_min:+.6f}, {jk_max:+.6f}]")

    # Within-tag cyclic rotation (fast precomputed exact engine).
    t0 = time.perf_counter()
    eng = FastRotationEngine(dev_cases, idx_all, lam=10.0)
    p_rot, rot_mean, rot_p95 = eng.run_rotations(cue_attr, primary["eq_gain"], n_rot=n_rot, seed=20261221)
    dt_rot = time.perf_counter() - t0
    print(f"\n--- WITHIN-TAG CYCLIC ROTATION ({cue_attr}, {n_rot} draws, {dt_rot:.2f} s) ---")
    print(f"Observed gain={primary['eq_gain']:+.6f}, rot_mean={rot_mean:+.6f}, rot_p95={rot_p95:+.6f}, one-sided p_rot={p_rot:.4f}")

    # Pre-cue placebo.
    placebo = lodo_score(dev_cases, idx_placebo, cue_attr, target_attr="y_pre", lam=10.0)
    print_table(f"PRE-CUE PLACEBO ({cue_attr}, target=prior_turn_5s)", placebo)

    # Held-out later dates (frozen full dev model scored once).
    later_res = eval_transfer(primary["full_models"], later_cases, idx_all, cue_attr)
    print_table(f"HELD-OUT LATER DATES ({cue_attr}, frozen 7-date dev model)", later_res)
    later_mixed = sum(1 for v in later_res["per_date"].values() if v["n_pos"] >= 1 and v["n_zero"] >= 1)
    later_pos = sum(v["n_pos"] for v in later_res["per_date"].values())
    later_floor = (later_mixed >= 3 and later_pos >= 15)

    # Sensitivities.
    print(f"\n--- SENSITIVITIES ({cue_attr}) ---")
    # 1. Within overlap_entry == 1 only.
    ov_only = [c for c in dev_cases if c.overlap_entry == 1]
    ov_dates = sorted({c.date for c in ov_only})
    ov_t1 = sum(c.tight_entry for c in ov_only)
    ov_t0 = len(ov_only) - ov_t1
    if len(ov_dates) >= 2:
        res_ov = lodo_score(ov_only, idx_all, cue_attr, lam=10.0)
        print(f"1. Within overlap_entry==1 only (n={len(ov_only)}, dates={len(ov_dates)}, tight={ov_t1}, late={ov_t0}): "
              f"base={res_ov['eq_base']:.6f}, cue={res_ov['eq_cue']:.6f}, gain={res_ov['eq_gain']:+.6f}, "
              f"beta={res_ov['full_beta_cue']:+.6f}, pos_folds={sum(1 for b in res_ov['fold_betas'].values() if b > 0)}/{len(ov_dates)}")
    else:
        res_ov = None

    # 2. Alternate dev & later tags.
    res_alt = lodo_score(dev_alt_cases, idx_all, cue_attr, lam=10.0)
    alt_pos = sum(1 for c in dev_alt_cases if float(getattr(c, cue_attr)) > 0.0)
    print(f"2. Alternate dev tags (n={len(dev_alt_cases)}, pos={alt_pos}): "
          f"base={res_alt['eq_base']:.6f}, cue={res_alt['eq_cue']:.6f}, gain={res_alt['eq_gain']:+.6f}, beta={res_alt['full_beta_cue']:+.5f}")
    res_later_alt = eval_transfer(primary["full_models"], later_alt_cases, idx_all, cue_attr)
    lalt_pos = sum(1 for c in later_alt_cases if float(getattr(c, cue_attr)) > 0.0)
    print(f"   Alternate later tags (n={len(later_alt_cases)}, pos={lalt_pos}): "
          f"base={res_later_alt['eq_base']:.6f}, cue={res_later_alt['eq_cue']:.6f}, gain={res_later_alt['eq_gain']:+.6f}")

    # 3. Secondary movement target: ODBA_post_5s.
    odba_cases = [c for c in dev_cases if c.y_odba_post is not None and c.odba_features is not None]
    res_odba12 = lodo_score(odba_cases, idx_odba12, cue_attr, target_attr="y_odba_post", feat_attr="odba_features", lam=10.0)
    res_odba10 = lodo_score(odba_cases, idx_all, cue_attr, target_attr="y_odba_post", feat_attr="features", lam=10.0)
    print(f"3. ODBA_post_5s (12-feat base, n={len(odba_cases)}): "
          f"base={res_odba12['eq_base']:.6f}, cue={res_odba12['eq_cue']:.6f}, gain={res_odba12['eq_gain']:+.6f}, beta={res_odba12['full_beta_cue']:+.5f}")
    print(f"   ODBA_post_5s (10-feat base, n={len(odba_cases)}): "
          f"base={res_odba10['eq_base']:.6f}, cue={res_odba10['eq_cue']:.6f}, gain={res_odba10['eq_gain']:+.6f}, beta={res_odba10['full_beta_cue']:+.5f}")

    # 4. Unspaced anchors.
    res_unsp = lodo_score(unspaced_cases, idx_all, cue_attr, lam=10.0)
    unsp_pos = sum(1 for c in unspaced_cases if float(getattr(c, cue_attr)) > 0.0)
    print(f"4. Unspaced dev anchors (n={len(unspaced_cases)}, pos={unsp_pos}): "
          f"base={res_unsp['eq_base']:.6f}, cue={res_unsp['eq_cue']:.6f}, gain={res_unsp['eq_gain']:+.6f}, beta={res_unsp['full_beta_cue']:+.5f}")

    # 5. Ridge lambda grid.
    lam_grid = {}
    for lam in (1.0, 10.0, 50.0):
        rl = lodo_score(dev_cases, idx_all, cue_attr, lam=lam)
        lam_grid[lam] = rl
        print(f"5. Ridge lambda={lam:4.1f}: base={rl['eq_base']:.6f}, cue={rl['eq_cue']:.6f}, gain={rl['eq_gain']:+.6f}, beta={rl['full_beta_cue']:+.5f}")

    # 6. Pre-B1 baseline (drop during_turn_1s) & immediate-turn target during [t_B1, t_pred].
    res_nob1 = lodo_score(dev_cases, idx_nob1, cue_attr, lam=10.0)
    res_dur = lodo_score(dev_cases, idx_nob1, cue_attr, target_attr="y_during", lam=10.0)
    print(f"6. Drop during_turn_1s (target=y_post): base={res_nob1['eq_base']:.6f}, cue={res_nob1['eq_cue']:.6f}, "
          f"gain={res_nob1['eq_gain']:+.6f}, beta={res_nob1['full_beta_cue']:+.5f}")
    print(f"   Immediate turn target [t_B1, t_pred]: base={res_dur['eq_base']:.6f}, cue={res_dur['eq_cue']:.6f}, "
          f"gain={res_dur['eq_gain']:+.6f}, beta={res_dur['full_beta_cue']:+.5f}")

    # Gate evaluation.
    g1 = (primary["eq_gain"] >= 0.005 and primary["rel_gain"] >= 0.01)
    g2 = (pos_folds >= 5 and primary["full_beta_cue"] > 0.0)
    g3 = (jk_min > 0.0)
    g4 = (p_rot < 0.05)
    g5_placebo = (placebo["eq_gain"] < primary["eq_gain"])
    g5_later = (later_res["eq_gain"] > 0.0) if later_floor else True

    if not support_ok:
        verdict = "INCONCLUSIVE (underpowered)"
    elif g1 and g2 and g3 and g4 and g5_placebo and g5_later:
        verdict = "CANDIDATE POSITIVE (exploratory on reused dates)"
    else:
        verdict = "FAILED (retire prediction)"

    print(f"\n=== FROZEN PLAN VERDICT ({label}) ===")
    print(f"Support floor:   {'PASS' if support_ok else 'FAIL'} (mixed={mixed_dates}/7, pos={tot_pos}, zero={tot_zero})")
    print(f"Gate 1 (gain):   {'PASS' if g1 else 'FAIL'} (gain={primary['eq_gain']:+.6f}, rel={100*primary['rel_gain']:+.2f}%)")
    print(f"Gate 2 (sign):   {'PASS' if g2 else 'FAIL'} (pos_folds={pos_folds}/7, full_beta={primary['full_beta_cue']:+.6f})")
    print(f"Gate 3 (jk):     {'PASS' if g3 else 'FAIL'} (range=[{jk_min:+.6f}, {jk_max:+.6f}])")
    print(f"Gate 4 (rot):    {'PASS' if g4 else 'FAIL'} (p_rot={p_rot:.4f})")
    print(f"Gate 5a (plac):  {'PASS' if g5_placebo else 'FAIL'} (placebo_gain={placebo['eq_gain']:+.6f})")
    print(f"Gate 5b (later): {'PASS' if g5_later else 'FAIL'} (later_floor={later_floor} [mixed={later_mixed}, pos={later_pos}], later_gain={later_res['eq_gain']:+.6f})")
    print(f"VERDICT ({cue_attr}): {verdict}")

    if details:
        scored_rows = []
        for c in dev_cases:
            pb, pc = primary["preds"][(c.tag, c.row_id)]
            eb = (c.y_post - pb) ** 2
            ec = (c.y_post - pc) ** 2
            scored_rows.append((eb - ec, c, pb, pc))
        scored_rows.sort(key=lambda x: x[0])
        print(f"\n--- LARGEST MISSES ({cue_attr}, cue hurt most) ---")
        for dg, c, pb, pc in scored_rows[:6]:
            lag_s = f"{c.first_entry_lag_s:.3f}s" if c.first_entry_lag_s is not None else "  none"
            print(f"  {c.date} {c.tag} row={c.row_id} ov={c.overlap_entry} tight={c.tight_entry} nclk={c.n_other_clicks_1s:2d} lag={lag_s} "
                  f"pre={c.theta_pre:5.1f} post={c.theta_post:5.1f} deg | pred_b={math.expm1(pb):5.1f} pred_c={math.expm1(pc):5.1f} | dSE={dg:+.5f}")
        print(f"--- LARGEST WINS ({cue_attr}, cue helped most) ---")
        for dg, c, pb, pc in reversed(scored_rows[-6:]):
            lag_s = f"{c.first_entry_lag_s:.3f}s" if c.first_entry_lag_s is not None else "  none"
            print(f"  {c.date} {c.tag} row={c.row_id} ov={c.overlap_entry} tight={c.tight_entry} nclk={c.n_other_clicks_1s:2d} lag={lag_s} "
                  f"pre={c.theta_pre:5.1f} post={c.theta_post:5.1f} deg | pred_b={math.expm1(pb):5.1f} pred_c={math.expm1(pc):5.1f} | dSE={dg:+.5f}")

    return {
        "verdict": verdict,
        "support_ok": support_ok,
        "primary": primary,
        "jk_min": jk_min,
        "jk_max": jk_max,
        "p_rot": p_rot,
        "placebo": placebo,
        "later_res": later_res,
        "later_floor": later_floor,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Score Iteration 09 (overlap-timing-dose).")
    ap.add_argument("input_dir", nargs="?", type=Path, help="External input directory ($D)")
    ap.add_argument("--selftest", action="store_true", help="Run synthetic and leakage self-tests")
    ap.add_argument("--details", action="store_true", help="Print descriptive bins and extreme wins/misses")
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

    sensors: dict[str, TagSensor] = {}
    all_tags = sorted(set(DEV_PRIMARY + DEV_ALT + LATER_PRIMARY + LATER_ALT))
    for t in all_tags:
        sensors[t] = load_sensor(root, t)

    def collect(tag_list: list[str], spacing: bool = True) -> tuple[list[AnchorCase], dict[str, Counter]]:
        out = []
        cnts = {}
        for t in tag_list:
            cs, cnt = extract_tag_cases(t, rows, sensors[t], disputed, apply_spacing=spacing)
            out.extend(cs)
            cnts[t] = cnt
        return out, cnts

    dev_cases, dev_cnts = collect(DEV_PRIMARY, spacing=True)
    later_cases, later_cnts = collect(LATER_PRIMARY, spacing=True)
    dev_alt_cases, _ = collect(DEV_ALT, spacing=True)
    later_alt_cases, _ = collect(LATER_ALT, spacing=True)
    unspaced_cases, _ = collect(DEV_PRIMARY, spacing=False)

    print("\n=== DEVELOPMENT PRIMARY ANCHOR & CUE BREAKDOWN (7 dates) ===")
    print(f"{'Tag':7s} {'Kept':>5s} {'Ov1':>5s} {'Tight':>5s} {'Late':>5s} {'Ov0':>5s} {'MeanClk|Ov':>10s} {'MaxClk':>6s}")
    for t in DEV_PRIMARY:
        cs = [x for x in dev_cases if x.tag == t]
        ov1 = [x for x in cs if x.overlap_entry == 1]
        t1 = sum(x.tight_entry for x in cs)
        late = len(ov1) - t1
        ov0 = len(cs) - len(ov1)
        mclk = statistics.mean(x.n_other_clicks_1s for x in ov1) if ov1 else 0.0
        mxclk = max((x.n_other_clicks_1s for x in ov1), default=0)
        print(f"{t:7s} {len(cs):5d} {len(ov1):5d} {t1:5d} {late:5d} {ov0:5d} {mclk:10.2f} {mxclk:6d}")
    tot_ov1 = [x for x in dev_cases if x.overlap_entry == 1]
    tot_t1 = sum(x.tight_entry for x in dev_cases)
    tot_late = len(tot_ov1) - tot_t1
    tot_ov0 = len(dev_cases) - len(tot_ov1)
    tot_mclk = statistics.mean(x.n_other_clicks_1s for x in tot_ov1) if tot_ov1 else 0.0
    tot_mxclk = max((x.n_other_clicks_1s for x in tot_ov1), default=0)
    print(f"{'TOTAL':7s} {len(dev_cases):5d} {len(tot_ov1):5d} {tot_t1:5d} {tot_late:5d} {tot_ov0:5d} {tot_mclk:10.2f} {tot_mxclk:6d}")

    print("\n=== LATER PRIMARY ANCHOR & CUE BREAKDOWN (7 dates) ===")
    print(f"{'Tag':7s} {'Kept':>5s} {'Ov1':>5s} {'Tight':>5s} {'Late':>5s} {'Ov0':>5s}")
    for t in LATER_PRIMARY:
        cs = [x for x in later_cases if x.tag == t]
        ov1 = sum(x.overlap_entry for x in cs)
        t1 = sum(x.tight_entry for x in cs)
        print(f"{t:7s} {len(cs):5d} {ov1:5d} {t1:5d} {ov1 - t1:5d} {len(cs) - ov1:5d}")
    lov1 = sum(x.overlap_entry for x in later_cases)
    lt1 = sum(x.tight_entry for x in later_cases)
    print(f"{'TOTAL':7s} {len(later_cases):5d} {lov1:5d} {lt1:5d} {lov1 - lt1:5d} {len(later_cases) - lov1:5d}")

    if args.details:
        print("\n=== DESCRIPTIVE MOVEMENT BY TIMING & CLICK DOSE (DEV PRIMARY) ===")
        groups = [
            ("No overlap (ov=0)", [c for c in dev_cases if c.overlap_entry == 0]),
            ("Tight overlap (0.010-0.350s)", [c for c in dev_cases if c.tight_entry == 1]),
            ("Late overlap (0.350-1.000s)", [c for c in dev_cases if c.overlap_entry == 1 and c.tight_entry == 0]),
            ("Dose 0 clicks", [c for c in dev_cases if c.n_other_clicks_1s == 0]),
            ("Dose 1-2 clicks", [c for c in dev_cases if 1 <= c.n_other_clicks_1s <= 2]),
            ("Dose 3-4 clicks", [c for c in dev_cases if 3 <= c.n_other_clicks_1s <= 4]),
            ("Dose 5+ clicks", [c for c in dev_cases if c.n_other_clicks_1s >= 5]),
        ]
        for gname, sub in groups:
            if sub:
                odbas = [c.odba_post for c in sub if c.odba_post is not None]
                odba_m = statistics.mean(odbas) if odbas else float("nan")
                print(
                    f"  {gname:30s} (n={len(sub):3d}): "
                    f"pre={statistics.mean(c.theta_pre for c in sub):5.2f} deg, "
                    f"dur={statistics.mean(c.theta_during for c in sub):5.2f} deg, "
                    f"post={statistics.mean(c.theta_post for c in sub):5.2f} deg "
                    f"(med={statistics.median(c.theta_post for c in sub):5.2f}), "
                    f"ODBA_post={odba_m:.4f} g"
                )

    evaluate_cue_full(
        "PRIMARY: tight_entry [0.010, 0.350] s",
        "tight_entry",
        dev_cases, later_cases, dev_alt_cases, later_alt_cases, unspaced_cases,
        n_rot=args.rotations, details=args.details,
    )

    evaluate_cue_full(
        "SECONDARY: overlap_click_dose ln(1 + n_other_clicks_1s)",
        "overlap_click_dose",
        dev_cases, later_cases, dev_alt_cases, later_alt_cases, unspaced_cases,
        n_rot=args.rotations, details=args.details,
    )


if __name__ == "__main__":
    main()
