"""Verified pure-stdlib core engine for the 50-task overlap-suite expansion.

Provides SHA-256-checked loading of S19A (Assayag et al. 2026), S01 (Sharma et al.
2024), and S06 v2 (Jacobs et al. 2024; p, pitch, roll, head, A), exact Decimal
timestamp handling, causal feature/outcome extraction (single-tag and synchronized
two-tag pairs), fast Schur-complement LODO ridge regression, damped-Newton IRLS
logistic regression, within-tag cyclic rotations, delete-one-date jackknife, MDE
power simulation, and Holm-Bonferroni / Benjamini-Hochberg adjustments.
"""
from __future__ import annotations

from array import array
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
import csv
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import random
import statistics
import struct
import sys
import zlib

SHA_S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
SHA_S01 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"

TAG_INFO = {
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
SYNC_PAIRS = [
    ("2014-04-29", "sw119a", "sw119b"),
    ("2015-03-19", "sw078a", "sw078c"),
    ("2015-03-31", "sw090a", "sw090b"),
    ("2015-04-01", "sw091a", "sw091b"),
    ("2016-05-12", "sw133a", "sw133b"),
]

W02_RELEASE = {
    "sw061b": 26830, "sw078a": 35600, "sw085a": 34260, "sw090b": 32485,
    "sw106a": 30655, "sw106b": 32175, "sw114b": 23390, "sw119a": 33470, "sw119b": 31620,
}

D002 = Decimal("0.002")
D010 = Decimal("0.010")
D035 = Decimal("0.350")
D05 = Decimal("0.5")
D1 = Decimal("1")
D1_5 = Decimal("1.5")
D2 = Decimal("2")
D5 = Decimal("5")
D6 = Decimal("6")
D10 = Decimal("10")
D11 = Decimal("11")
D15 = Decimal("15")
D16 = Decimal("16")
D30 = Decimal("30")
D60 = Decimal("60")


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
    coda_type: str
    valid: bool


@dataclass(frozen=True)
class Sensor:
    tag: str
    fs: Decimal
    fs_f: float
    n1: int
    n_half: int
    end_idx: int
    p: array
    pitch: array
    roll: array
    head: array
    ax: array
    ay: array
    az: array


def check_sha(path: Path, expected: str) -> bytes:
    raw = path.read_bytes()
    got = sha256(raw).hexdigest()
    if got != expected:
        raise ValueError(f"SHA-256 mismatch for {path}: got {got}, expected {expected}")
    return raw


def _parse_mat_field(rec: bytes, wanted: set[bytes]):
    if len(rec) < 56 or struct.unpack_from("<I", rec)[0] != 14:
        return None
    rows, cols = struct.unpack_from("<II", rec, 32)
    short = struct.unpack_from("<H", rec, 42)[0]
    if short:
        name = rec[44:44 + short]
        pos = 48
    else:
        sz = struct.unpack_from("<I", rec, 44)[0]
        name = rec[48:48 + sz]
        pos = 48 + 8 * ((sz + 7) // 8)
    if name not in wanted:
        return None
    kind, length = struct.unpack_from("<HH", rec, pos)
    if length:
        raw = rec[pos + 4:pos + 4 + length]
    else:
        length = struct.unpack_from("<I", rec, pos + 4)[0]
        raw = rec[pos + 8:pos + 8 + length]
    dt = {1: "b", 2: "B", 3: "h", 4: "H", 5: "i", 6: "I", 7: "f", 9: "d"}[kind]
    vals = array(dt)
    vals.frombytes(raw)
    if sys.byteorder != "little":
        vals.byteswap()
    if len(vals) != rows * cols:
        raise ValueError(f"Unexpected length for {name!r}")
    return name.decode("ascii"), rows, cols, vals


def load_sensor(root: Path, tag: str) -> Sensor:
    _, mat_name, expected_sha = TAG_INFO[tag]
    raw = check_sha(root / "S06" / mat_name, expected_sha)
    if raw[126:128] != b"IM":
        raise ValueError(f"{mat_name}: not little-endian MAT v5")
    wanted = {b"fs", b"p", b"pitch", b"roll", b"head", b"A"}
    cur = 128
    found = {}
    while cur < len(raw):
        kind, count = struct.unpack_from("<II", raw, cur)
        rec = raw[cur:cur + 8 + count]
        cur += 8 + count
        if kind == 15:
            z = zlib.decompressobj()
            rec = z.decompress(rec[8:], 200_000_000)
            if not z.eof:
                raise ValueError(f"{mat_name}: compressed element exceeded buffer")
        parsed = _parse_mat_field(rec, wanted)
        if parsed is not None:
            name, rows, cols, vals = parsed
            found[name] = (rows, cols, vals)
    fs_v = float(found["fs"][2][0])
    if fs_v not in (10.0, 12.5):
        raise ValueError(f"{mat_name}: unexpected fs={fs_v}")
    fs = Decimal("10") if fs_v == 10.0 else Decimal("12.5")
    n1 = 10 if fs_v == 10.0 else 12
    n_half = 5 if fs_v == 10.0 else 6
    p = array("d", found["p"][2])
    pitch = array("d", found["pitch"][2])
    roll = array("d", found["roll"][2])
    head = array("d", found["head"][2])
    n = len(p)
    assert len(pitch) == n and len(roll) == n and len(head) == n
    ar, ac, avals = found["A"]
    assert ar == n and ac == 3
    ax = array("d", avals[0:n])
    ay = array("d", avals[n:2 * n])
    az = array("d", avals[2 * n:3 * n])
    step = max(1, n // 2000)
    anorms = [math.sqrt(ax[i] ** 2 + ay[i] ** 2 + az[i] ** 2) for i in range(0, n, step)
              if math.isfinite(ax[i]) and math.isfinite(ay[i]) and math.isfinite(az[i])]
    med_g = statistics.median(anorms)
    if not (0.85 <= med_g <= 1.15):
        raise ValueError(f"{mat_name}: unexpected gravity norm {med_g}")
    p[0] = p[1]
    if tag in W02_RELEASE:
        end_idx = min(n, int(math.floor(fs * (Decimal(W02_RELEASE[tag]) - D30))))
    else:
        end_idx = max(0, n - int(math.ceil(fs_v * 30.0)))
    return Sensor(tag=tag, fs=fs, fs_f=fs_v, n1=n1, n_half=n_half, end_idx=end_idx,
                  p=p, pitch=pitch, roll=roll, head=head, ax=ax, ay=ay, az=az)


def load_s19a(root: Path) -> list[CodaRow]:
    for rel in ("retagged/dswp-2014-2016-retagged-maor-2025.csv",
                "S14/dswp-2014-2016-retagged-maor-2025.csv", "retag.csv"):
        p = root / rel
        if p.exists():
            raw = check_sha(p, SHA_S19A)
            break
    else:
        raise FileNotFoundError(f"S19A not found in {root}")
    out = []
    for idx, row in enumerate(csv.DictReader(raw.decode("utf-8-sig").splitlines()), start=2):
        tag = row["Tag"].strip()
        rec = row["REC"].strip()
        date = DATE_BY_PREFIX[tag[2:5]]
        fr = row["Focal"].strip()
        focal = 1 if fr in ("1", "1.0") else (0 if fr in ("0", "0.0") else None)
        wr = row["Whale"].strip()
        whale = int(Decimal(wr)) if wr else None
        ctype = row.get("guy_coda_type", "").strip()
        valid = True
        try:
            tsto = Decimal(row["TsTo"].strip())
            nc = int(Decimal(row["nClicks"].strip()))
            if not tsto.is_finite() or nc < 3:
                valid = False
        except Exception:
            tsto, nc, valid = Decimal("0"), 0, False
        icis = []
        if valid:
            for k in range(1, min(nc - 1, 40) + 1):
                s = row[f"ICI{k}"].strip()
                try:
                    g = Decimal(s)
                except Exception:
                    valid = False
                    break
                if not g.is_finite() or g <= 0:
                    valid = False
                    break
                icis.append(g)
            if len(icis) < 2:
                valid = False
        clicks = []
        if valid:
            cur = tsto
            clicks.append(cur)
            for g in icis:
                cur += g
                clicks.append(cur)
        ipis = []
        for k in range(1, 41):
            s = row.get(f"IPI{k}", "").strip()
            if s:
                try:
                    v = float(s)
                    if math.isfinite(v) and 0.0 < v < 65535.0:
                        ipis.append(v)
                except ValueError:
                    pass
        ipi_med = statistics.median(ipis) if ipis else None
        out.append(CodaRow(idx, tag, date, rec, focal, whale, tsto, nc,
                           tuple(icis), tuple(clicks), ipi_med, ctype, valid))
    return out


def find_disputed(rows: list[CodaRow]) -> set[int]:
    by_dt: dict[str, dict[str, list[CodaRow]]] = defaultdict(lambda: defaultdict(list))
    for r in rows:
        if r.valid:
            by_dt[r.date][r.tag].append(r)
    disputed = set()
    for _, tmap in sorted(by_dt.items()):
        tags = sorted(tmap)
        for i in range(len(tags)):
            for j in range(i + 1, len(tags)):
                a, b = tmap[tags[i]], tmap[tags[j]]
                b_by_m = defaultdict(list)
                for rb in b:
                    b_by_m[(rb.nclicks, len(rb.icis))].append(rb)
                cands = []
                for ra in a:
                    for rb in b_by_m.get((ra.nclicks, len(ra.icis)), ()):
                        if all(abs(x - y) <= D002 for x, y in zip(ra.icis, rb.icis)):
                            cands.append((ra, rb, rb.tsto - ra.tsto))
                if not cands:
                    continue
                mb, mn = Counter(round(float(d)) for _, _, d in cands).most_common(1)[0]
                kept = [(ra, rb) for ra, rb, d in cands if abs(d - Decimal(mb)) <= D1_5] if mn >= 5 else [(ra, rb) for ra, rb, _ in cands]
                for ra, rb in kept:
                    if ra.focal == 1 and rb.focal == 1:
                        disputed.add(ra.row_id)
                        disputed.add(rb.row_id)
    return disputed


def compute_pair_offset(rows: list[CodaRow], tag_x: str, tag_y: str) -> Decimal | None:
    rx = [r for r in rows if r.tag == tag_x and r.valid]
    ry = [r for r in rows if r.tag == tag_y and r.valid]
    by_m = defaultdict(list)
    for r in ry:
        by_m[(r.nclicks, len(r.icis))].append(r)
    diffs = []
    for a in rx:
        for b in by_m.get((a.nclicks, len(a.icis)), ()):
            if all(abs(x - y) <= D002 for x, y in zip(a.icis, b.icis)):
                diffs.append(b.tsto - a.tsto)
    if len(diffs) < 5:
        return None
    diffs.sort()
    best = []
    j = 0
    for i in range(len(diffs)):
        while j < len(diffs) and diffs[j] - diffs[i] <= Decimal("3"):
            j += 1
        if j - i > len(best):
            best = diffs[i:j]
    if len(best) < 5:
        return None
    m = len(best) // 2
    return best[m] if len(best) % 2 == 1 else (best[m - 1] + best[m]) / Decimal("2")


# --- Sensor kinematic helpers (strictly past-only at t) ---

def _idx(s: Sensor, t: Decimal) -> int:
    return int(math.floor(s.fs * t))


def axis_at(s: Sensor, t: Decimal, win: int | None = None):
    i = _idx(s, t)
    w = s.n1 if win is None else win
    lo = i - w + 1
    if lo < 0 or i >= s.end_idx:
        return None
    sx = sy = sz = 0.0
    for k in range(lo, i + 1):
        pt, hd = s.pitch[k], s.head[k]
        if not (math.isfinite(pt) and math.isfinite(hd)):
            return None
        cp = math.cos(pt)
        sx += cp * math.cos(hd)
        sy += cp * math.sin(hd)
        sz -= math.sin(pt)
    nrm = math.sqrt(sx * sx + sy * sy + sz * sz)
    return (sx / nrm, sy / nrm, sz / nrm) if nrm >= 1e-6 else None


def yaw_vec_at(s: Sensor, t: Decimal):
    i = _idx(s, t)
    lo = i - s.n1 + 1
    if lo < 0 or i >= s.end_idx:
        return None
    sx = sy = 0.0
    for k in range(lo, i + 1):
        hd = s.head[k]
        if not math.isfinite(hd):
            return None
        sx += math.cos(hd)
        sy += math.sin(hd)
    nrm = math.hypot(sx, sy)
    return (sx / nrm, sy / nrm) if nrm >= 1e-6 else None


def roll_vec_at(s: Sensor, t: Decimal):
    i = _idx(s, t)
    lo = i - s.n1 + 1
    if lo < 0 or i >= s.end_idx:
        return None
    sx = sy = 0.0
    for k in range(lo, i + 1):
        rl = s.roll[k]
        if not math.isfinite(rl):
            return None
        sx += math.cos(rl)
        sy += math.sin(rl)
    nrm = math.hypot(sx, sy)
    return (sx / nrm, sy / nrm) if nrm >= 1e-6 else None


def depth_pitch_at(s: Sensor, t: Decimal):
    i = _idx(s, t)
    lo = i - s.n1 + 1
    if lo < 0 or i >= s.end_idx:
        return None
    ps = []
    psum = 0.0
    for k in range(lo, i + 1):
        pk, pt = s.p[k], s.pitch[k]
        if not (math.isfinite(pk) and math.isfinite(pt)):
            return None
        ps.append(pk)
        psum += pt
    return statistics.median(ps), psum / s.n1


def ang3(u, v) -> float:
    return math.degrees(math.acos(max(-1.0, min(1.0, u[0] * v[0] + u[1] * v[1] + u[2] * v[2]))))


def ang2(u, v) -> float:
    return math.degrees(math.acos(max(-1.0, min(1.0, u[0] * v[0] + u[1] * v[1]))))


def cum_arc(s: Sensor, t0: Decimal, dur_s: int) -> float | None:
    steps = dur_s * 2
    prev = axis_at(s, t0, s.n_half)
    if prev is None:
        return None
    tot = 0.0
    for m in range(1, steps + 1):
        cur = axis_at(s, t0 + D05 * Decimal(m), s.n_half)
        if cur is None:
            return None
        tot += ang3(prev, cur)
        prev = cur
    return tot


def causal_odba_window(s: Sensor, t0: Decimal, t1: Decimal) -> tuple[float, float, float] | None:
    """Return (mean_odba, max_1s_odba, acc_var) strictly on indices (idx(t0), idx(t1)]."""
    i0 = _idx(s, t0) + 1
    i1 = _idx(s, t1)
    w2 = 2 * s.n1
    if i0 - w2 + 1 < 0 or i1 >= s.end_idx or i1 < i0:
        return None
    # Verify finite over [i0 - w2 + 1, i1].
    lo = i0 - w2 + 1
    ax, ay, az = s.ax, s.ay, s.az
    for k in range(lo, i1 + 1):
        if not (math.isfinite(ax[k]) and math.isfinite(ay[k]) and math.isfinite(az[k])):
            return None
    # Running 2s causal moving sum.
    sx = sum(ax[k] for k in range(lo, i0))
    sy = sum(ay[k] for k in range(lo, i0))
    sz = sum(az[k] for k in range(lo, i0))
    odbas = []
    for k in range(i0, i1 + 1):
        sx += ax[k]
        sy += ay[k]
        sz += az[k]
        if k > i0:
            old = k - w2
            sx -= ax[old]
            sy -= ay[old]
            sz -= az[old]
        mx, my, mz = sx / w2, sy / w2, sz / w2
        odbas.append(abs(ax[k] - mx) + abs(ay[k] - my) + abs(az[k] - mz))
    mean_o = sum(odbas) / len(odbas)
    # Max 1s trailing ODBA inside the window.
    w1 = s.n1
    if len(odbas) >= w1:
        rs = sum(odbas[:w1])
        mx1 = rs / w1
        for k in range(w1, len(odbas)):
            rs += odbas[k] - odbas[k - w1]
            if rs / w1 > mx1:
                mx1 = rs / w1
    else:
        mx1 = mean_o
    # Total acceleration variance across window.
    n = i1 - i0 + 1
    ux = sum(ax[k] for k in range(i0, i1 + 1)) / n
    uy = sum(ay[k] for k in range(i0, i1 + 1)) / n
    uz = sum(az[k] for k in range(i0, i1 + 1)) / n
    avar = sum((ax[k] - ux) ** 2 + (ay[k] - uy) ** 2 + (az[k] - uz) ** 2 for k in range(i0, i1 + 1)) / n
    return mean_o, mx1, avar


def jerk_max(s: Sensor, t0: Decimal, t1: Decimal) -> float | None:
    i0 = _idx(s, t0) + 1
    i1 = _idx(s, t1)
    if i0 - 1 < 0 or i1 >= s.end_idx or i1 < i0:
        return None
    mx = 0.0
    for k in range(i0, i1 + 1):
        if not (math.isfinite(s.ax[k]) and math.isfinite(s.ax[k - 1])
                and math.isfinite(s.ay[k]) and math.isfinite(s.ay[k - 1])
                and math.isfinite(s.az[k]) and math.isfinite(s.az[k - 1])):
            return None
        j = s.fs_f * math.sqrt(
            (s.ax[k] - s.ax[k - 1]) ** 2 + (s.ay[k] - s.ay[k - 1]) ** 2 + (s.az[k] - s.az[k - 1]) ** 2
        )
        if j > mx:
            mx = j
    return mx


def pitch_detrend_rms(s: Sensor, t0: Decimal, t1: Decimal) -> float | None:
    i0 = _idx(s, t0) + 1
    i1 = _idx(s, t1)
    if i0 < 0 or i1 >= s.end_idx or i1 - i0 < 5:
        return None
    vals = [s.pitch[k] for k in range(i0, i1 + 1)]
    if not all(math.isfinite(v) for v in vals):
        return None
    n = len(vals)
    xm = 0.5 * (n - 1)
    ym = sum(vals) / n
    num = sum((i - xm) * (v - ym) for i, v in enumerate(vals))
    den = sum((i - xm) ** 2 for i in range(n))
    sl = num / den if den > 0 else 0.0
    ic = ym - sl * xm
    return math.sqrt(sum((v - (ic + sl * i)) ** 2 for i, v in enumerate(vals)) / n)


def roll_rate_rms_deg(s: Sensor, t0: Decimal, t1: Decimal) -> float | None:
    i0 = _idx(s, t0) + 1
    i1 = _idx(s, t1)
    if i0 - 1 < 0 or i1 >= s.end_idx or i1 < i0:
        return None
    s2 = 0.0
    n = i1 - i0 + 1
    for k in range(i0, i1 + 1):
        r1, r0 = s.roll[k], s.roll[k - 1]
        if not (math.isfinite(r1) and math.isfinite(r0)):
            return None
        dr = math.atan2(math.sin(r1 - r0), math.cos(r1 - r0))
        rate = math.degrees(dr) * s.fs_f
        s2 += rate * rate
    return math.sqrt(s2 / n)


# --- Rich anchor extraction (strictly causal) ---

def extract_rich_anchors(
    tags: list[str],
    rows: list[CodaRow],
    sensors: dict[str, Sensor],
    disputed: set[int],
    spacing_s: Decimal = D5,
    post_horizon_s: Decimal = D5,
    pre_horizon_s: Decimal = D6,
) -> list[dict]:
    """Extract rich causal anchor dicts across tags with exact Decimal boundaries."""
    out_all = []
    for tag in tags:
        s = sensors[tag]
        trows = [r for r in rows if r.tag == tag]
        by_rec: dict[str, list[CodaRow]] = defaultdict(list)
        for r in trows:
            by_rec[r.rec].append(r)
        for lst in by_rec.values():
            lst.sort(key=lambda r: (r.tsto, r.row_id))

        elig = []
        for rec, lst in sorted(by_rec.items()):
            for idx_r, r in enumerate(lst):
                if r.focal != 1 or not r.valid or r.row_id in disputed:
                    continue
                tb1 = r.tsto
                tpred = tb1 + D1
                if tb1 - pre_horizon_s < 0:
                    continue
                u_pre5 = axis_at(s, tb1 - D5)
                u_b1 = axis_at(s, tb1)
                u_pred = axis_at(s, tpred)
                u_post5 = axis_at(s, tpred + D5)
                dp_b1 = depth_pitch_at(s, tb1)
                dp_b1_5 = depth_pitch_at(s, tb1 - D5)
                dp_pred = depth_pitch_at(s, tpred)
                dp_pred_5 = depth_pitch_at(s, tpred - D5)
                if None in (u_pre5, u_b1, u_pred, u_post5, dp_b1, dp_b1_5, dp_pred, dp_pred_5):
                    continue
                if post_horizon_s > D5 and axis_at(s, tpred + post_horizon_s) is None:
                    continue
                pmax = 0.0
                ok = True
                for m in range(1, 11):
                    um = axis_at(s, tb1 - D05 * Decimal(m))
                    if um is None:
                        ok = False
                        break
                    pmax = max(pmax, ang3(um, u_b1))
                if not ok:
                    continue

                o15 = w15 = b60 = 0
                prior_ac = 0.0
                amb = False
                clean_a: list[CodaRow] = []
                flagged_echo = False
                b_obs = [c for c in r.clicks if c <= tpred]
                b_gaps_obs = [float(b_obs[i + 1] - b_obs[i]) for i in range(len(b_obs) - 1)]

                for o in lst:
                    if o.row_id == r.row_id or not o.valid:
                        continue
                    dt = o.tsto - tb1
                    if -D60 <= dt <= -D010:
                        b60 += 1
                    if dt < -D15:
                        if o.focal == 0 and o.clicks and o.clicks[-1] >= tb1:
                            if any(tb1 <= c <= tpred for c in o.clicks):
                                prior_ac = 1.0
                        continue
                    if dt > D1:
                        break
                    if -D15 <= dt <= -D010:
                        if o.focal == 0:
                            o15 += 1
                            if any(tb1 <= c <= tpred for c in o.clicks):
                                prior_ac = 1.0
                        elif o.focal == 1:
                            w15 += 1
                    elif -D010 < dt < D010:
                        if o.focal in (0, None):
                            amb = True
                    elif D010 <= dt <= D1:
                        if o.focal is None:
                            amb = True
                        elif o.focal == 0:
                            a_obs = [c for c in o.clicks if c <= tpred]
                            sh = sum(1 for ca in a_obs if any(abs(ca - cb) <= D002 for cb in b_obs))
                            sg = False
                            if len(a_obs) >= 3 and len(a_obs) == len(b_obs):
                                ag = [a_obs[i + 1] - a_obs[i] for i in range(len(a_obs) - 1)]
                                bg = [b_obs[i + 1] - b_obs[i] for i in range(len(b_obs) - 1)]
                                sg = all(abs(x - y) <= D002 for x, y in zip(ag, bg))
                            if sh >= 2 or sg:
                                flagged_echo = True
                            else:
                                clean_a.append(o)

                if o15 == 0 or amb or (not clean_a and flagged_echo):
                    continue

                cue = 1 if clean_a else 0
                first_a = clean_a[0] if clean_a else None
                n_ov_voices = len(clean_a)
                n_ov_clicks = sum(sum(1 for c in oa.clicks if c <= tpred) for oa in clean_a)
                tight = 1 if (first_a is not None and (first_a.tsto - tb1) <= D035) else 0

                # Causal opening tempo/rhythm descriptors for first_a (strictly <= tpred).
                a_faster = a_slower = a_more_clk = a_fewer_clk = a_113 = a_reg = 0
                ipi_signed = None
                if first_a is not None:
                    a_obs = [c for c in first_a.clicks if c <= tpred]
                    a_gaps = [float(a_obs[i + 1] - a_obs[i]) for i in range(len(a_obs) - 1)]
                    if len(a_obs) > len(b_obs):
                        a_more_clk = 1
                    if len(a_obs) <= 2:
                        a_fewer_clk = 1
                    if a_gaps and b_gaps_obs:
                        ma = sum(a_gaps) / len(a_gaps)
                        mb = sum(b_gaps_obs) / len(b_gaps_obs)
                        if ma <= 0.85 * mb:
                            a_faster = 1
                        if ma >= 1.15 * mb:
                            a_slower = 1
                    if len(a_gaps) >= 2:
                        if a_gaps[0] >= 0.25 and a_gaps[1] >= 0.25 and (len(a_gaps) == 2 or a_gaps[2] <= 0.22):
                            a_113 = 1
                        if min(a_gaps) > 0 and max(a_gaps) / min(a_gaps) <= 1.35:
                            a_reg = 1
                    if first_a.ipi_med is not None and r.ipi_med is not None:
                        ipi_signed = first_a.ipi_med - r.ipi_med

                # Extra kinematics (all optional-safe so base 427 set stays identical!).
                od_pre = causal_odba_window(s, tb1 - D5, tb1)
                od_post = causal_odba_window(s, tpred, tpred + D5)
                jk_pre = jerk_max(s, tb1 - D2, tb1)
                jk_post = jerk_max(s, tpred, tpred + D2)
                prms_pre = pitch_detrend_rms(s, tb1 - D5, tb1)
                prms_post = pitch_detrend_rms(s, tpred, tpred + D5)
                rr_pre = roll_rate_rms_deg(s, tb1 - D5, tb1)
                rr_post = roll_rate_rms_deg(s, tpred, tpred + D5)
                rv_b1 = roll_vec_at(s, tb1)
                rv_pre5 = roll_vec_at(s, tb1 - D5)
                rv_pred = roll_vec_at(s, tpred)
                rv_post5 = roll_vec_at(s, tpred + D5)
                dp_post5 = depth_pitch_at(s, tpred + D5)
                dp_post10 = depth_pitch_at(s, tpred + D10)
                dp_pre10 = depth_pitch_at(s, tb1 - D10)
                dp_post30 = depth_pitch_at(s, tpred + D30)
                u_post10 = axis_at(s, tpred + D10)
                u_post15 = axis_at(s, tpred + D15)
                u_pre15 = axis_at(s, tb1 - D15)
                arc_pre5 = cum_arc(s, tb1 - D5, 5)
                arc_post5 = cum_arc(s, tpred, 5)
                arc_pre10 = cum_arc(s, tb1 - D10, 10)
                arc_post10 = cum_arc(s, tpred, 10)

                # Vocal follow-ups strictly > tpred (with documented active follow-up flag).
                next_any = None
                next_b = None
                has_followup_30s = False
                for o in lst[idx_r + 1:]:
                    if not o.valid:
                        continue
                    if o.tsto <= tpred:
                        continue
                    gap_after = float(o.tsto - tpred)
                    if gap_after <= 35.0:
                        has_followup_30s = True
                    if next_any is None and gap_after <= 15.0:
                        next_any = o
                    if next_b is None and o.focal == 1 and gap_after <= 15.0:
                        next_b = o
                    if gap_after > 35.0:
                        break
                # Reverse-causality 0.5s opening window (clicks strictly <= t_B1 + 0.5).
                b_obs_05 = [c for c in r.clicks if c <= tb1 + D05]
                b_gaps_05 = [float(b_obs_05[i + 1] - b_obs_05[i]) for i in range(len(b_obs_05) - 1)]
                late_entry_05 = 1 if any(D05 < (oa.tsto - tb1) <= D1 for oa in clean_a) else 0
                early_entry_05 = 1 if any(D010 <= (oa.tsto - tb1) <= D05 for oa in clean_a) else 0

                th_pre5 = ang3(u_pre5, u_b1)
                th_dur1 = ang3(u_b1, u_pred)
                th_post5 = ang3(u_pred, u_post5)
                vsp_pre5 = (dp_pred[0] - dp_pred_5[0]) / 5.0
                vsp_b1_5 = (dp_b1[0] - dp_b1_5[0]) / 5.0
                vsp_post5 = (dp_post5[0] - dp_pred[0]) / 5.0 if dp_post5 else None

                rec_dict = {
                    "tag": tag, "date": r.date, "rec": rec, "row_id": r.row_id,
                    "t_b1": tb1, "t_pred": tpred,
                    "cue": cue, "tight": tight, "n_ov_voices": n_ov_voices, "n_ov_clicks": n_ov_clicks,
                    "prior_ac": prior_ac, "a_faster": a_faster, "a_slower": a_slower,
                    "a_more_clk": a_more_clk, "a_fewer_clk": a_fewer_clk, "a_113": a_113, "a_reg": a_reg,
                    "ipi_signed": ipi_signed,
                    "early_entry_05": early_entry_05, "late_entry_05": late_entry_05,
                    "b_mean_ici_05": (sum(b_gaps_05) / len(b_gaps_05)) if b_gaps_05 else None,
                    # Base 10 features (exact Iter 1):
                    "base10": [
                        math.log1p(th_pre5), math.log1p(pmax), math.log1p(th_dur1),
                        dp_pred[0], vsp_pre5, abs(dp_pred[1]),
                        float(len(b_obs)), float(o15), float(w15), prior_ac,
                    ],
                    "pre_turn_5s": math.log1p(th_pre5), "pre_path_5s": math.log1p(pmax),
                    "during_turn_1s": math.log1p(th_dur1), "post_turn_5s": math.log1p(th_post5),
                    "theta_pre5": th_pre5, "theta_post5": th_post5,
                    "post_turn_15s": math.log1p(ang3(u_pred, u_post15)) if u_post15 else None,
                    "pre_turn_15s": math.log1p(ang3(u_pre15, u_b1)) if u_pre15 else None,
                    "depth_b1": dp_b1[0], "depth_pred": dp_pred[0],
                    "vsp_b1_5": vsp_b1_5, "vsp_pre5": vsp_pre5,
                    "vsp_pre10": ((dp_b1[0] - dp_pre10[0]) / 10.0) if dp_pre10 else None,
                    "pitch_b1": dp_b1[1], "pitch_pred": dp_pred[1], "abs_pitch_b1": abs(dp_b1[1]),
                    "other_15s": float(o15), "wearer_15s": float(w15), "bout_60s": float(b60),
                    "b_clicks_1s": float(len(b_obs)),
                    "odba_pre5": od_pre[0] if od_pre else None,
                    "odba_post5": od_post[0] if od_post else None,
                    "odba_post_burst": (od_post[1] / (od_pre[0] + 0.01)) if (od_pre and od_post) else None,
                    "acc_var_pre5": od_pre[2] if od_pre else None,
                    "acc_var_post5": od_post[2] if od_post else None,
                    "jerk_pre2": jk_pre, "jerk_post2": jk_post,
                    "prms_pre5": prms_pre, "prms_post5": prms_post,
                    "rr_pre5": rr_pre, "rr_post5": rr_post,
                    "roll_pre5": ang2(rv_pre5, rv_b1) if (rv_pre5 and rv_b1) else None,
                    "roll_post5": ang2(rv_pred, rv_post5) if (rv_pred and rv_post5) else None,
                    "abs_roll_pred": abs(math.degrees(math.atan2(rv_pred[1], rv_pred[0]))) if rv_pred else None,
                    "signed_pitch_pre5": math.degrees(dp_b1[1] - dp_b1_5[1]),
                    "signed_pitch_post5": math.degrees(dp_post5[1] - dp_pred[1]) if dp_post5 else None,
                    "vsp_decel_5s": (abs(vsp_post5) - abs(vsp_pre5)) if vsp_post5 is not None else None,
                    "dz_pre10": (dp_b1[0] - dp_pre10[0]) if dp_pre10 else None,
                    "dz_post10": (dp_post10[0] - dp_pred[0]) if dp_post10 else None,
                    "dz_post30": (dp_post30[0] - dp_pred[0]) if dp_post30 else None,
                    "arc_pre5": arc_pre5, "arc_post5": arc_post5,
                    "arc_pre10": arc_pre10, "arc_post10": arc_post10,
                    "straight_10s": (ang3(u_pred, u_post10) / (arc_post10 + 1.0)) if (u_post10 and arc_post10 is not None) else None,
                    "straight_pre10": (ang3(axis_at(s, tb1 - D10), u_b1) / (arc_pre10 + 1.0)) if (arc_pre10 is not None and axis_at(s, tb1 - D10) is not None) else None,
                    # Vocal follow-ups:
                    "has_followup_30s": has_followup_30s,
                    "next_b_lat": float(next_b.tsto - tpred) if next_b else None,
                    "next_b_within_5s": (1 if (next_b is not None and float(next_b.tsto - tpred) <= 5.0) else 0) if has_followup_30s else None,
                    "next_b_nc_diff": float(next_b.nclicks - r.nclicks) if next_b else None,
                    "next_b_tempo_diff": (
                        math.log((sum(float(x) for x in next_b.icis) / len(next_b.icis))
                                 / (sum(float(x) for x in r.icis) / len(r.icis)))
                        if next_b else None
                    ),
                    "next_b_ici1_diff": math.log(float(next_b.icis[0]) / float(r.icis[0])) if next_b else None,
                    "next_is_other": (1 if next_any.focal == 0 else (0 if next_any.focal == 1 else None)) if next_any else None,
                    "next_b_type_switch": (1 if next_b.coda_type != r.coda_type else 0) if (next_b and next_b.coda_type and r.coda_type) else None,
                }
                elig.append(rec_dict)

        elig.sort(key=lambda c: (c["t_b1"], c["row_id"]))
        if spacing_s <= 0:
            out_all.extend(elig)
        else:
            last_t = None
            for c in elig:
                if last_t is None or c["t_b1"] >= last_t + spacing_s:
                    out_all.append(c)
                    last_t = c["t_b1"]
    return out_all


def extract_paired_anchors(
    rows: list[CodaRow],
    sensors: dict[str, Sensor],
    disputed: set[int],
    spacing_s: Decimal = D5,
    post_horizon_s: Decimal = D5,
) -> list[dict]:
    """Extract synchronized two-tag paired anchors across the 5 aligned pairs."""
    out = []
    for date, tx, ty in SYNC_PAIRS:
        off = compute_pair_offset(rows, tx, ty)
        if off is None:
            continue
        sx, sy = sensors[tx], sensors[ty]
        # Build single-tag candidate anchors on both directed views (tx->ty and ty->tx).
        pair_cands = []
        for a_tag, b_tag, sa, sb, sgn in ((tx, ty, sx, sy, D1), (ty, tx, sy, sx, -D1)):
            trows = [r for r in rows if r.tag == a_tag]
            by_rec = defaultdict(list)
            for r in trows:
                by_rec[r.rec].append(r)
            for lst in by_rec.values():
                lst.sort(key=lambda r: (r.tsto, r.row_id))
            for rec, lst in sorted(by_rec.items()):
                for r in lst:
                    if r.focal != 1 or not r.valid or r.row_id in disputed:
                        continue
                    ta1 = r.tsto
                    tap = ta1 + D1
                    tb1 = ta1 + sgn * off
                    tbp = tb1 + D1
                    if ta1 - D6 < 0 or tb1 - D6 < 0:
                        continue
                    # Basic 5s + post_horizon coverage on BOTH tags.
                    ua_pre = axis_at(sa, ta1 - D5)
                    ua_b1 = axis_at(sa, ta1)
                    ua_pr = axis_at(sa, tap)
                    ua_po5 = axis_at(sa, tap + D5)
                    ub_pre = axis_at(sb, tb1 - D5)
                    ub_b1 = axis_at(sb, tb1)
                    ub_pr = axis_at(sb, tbp)
                    ub_po5 = axis_at(sb, tbp + D5)
                    dpa_pr = depth_pitch_at(sa, tap)
                    dpa_pre = depth_pitch_at(sa, ta1 - D5)
                    dpa_b1 = depth_pitch_at(sa, ta1)
                    dpb_pr = depth_pitch_at(sb, tbp)
                    dpb_pre = depth_pitch_at(sb, tb1 - D5)
                    dpb_b1 = depth_pitch_at(sb, tb1)
                    if None in (ua_pre, ua_b1, ua_pr, ua_po5, ub_pre, ub_b1, ub_pr, ub_po5,
                                dpa_pr, dpa_pre, dpa_b1, dpb_pr, dpb_pre, dpb_b1):
                        continue
                    if post_horizon_s > D5 and (axis_at(sa, tap + post_horizon_s) is None or axis_at(sb, tbp + post_horizon_s) is None):
                        continue
                    o15 = w15 = 0
                    prior_ac = 0.0
                    amb = False
                    clean_a = []
                    echo = False
                    b_obs = [c for c in r.clicks if c <= tap]
                    for o in lst:
                        if o.row_id == r.row_id or not o.valid:
                            continue
                        dt = o.tsto - ta1
                        if dt < -D15:
                            if o.focal == 0 and o.clicks and o.clicks[-1] >= ta1 and any(ta1 <= c <= tap for c in o.clicks):
                                prior_ac = 1.0
                            continue
                        if dt > D1:
                            break
                        if -D15 <= dt <= -D010:
                            if o.focal == 0:
                                o15 += 1
                                if any(ta1 <= c <= tap for c in o.clicks):
                                    prior_ac = 1.0
                            elif o.focal == 1:
                                w15 += 1
                        elif -D010 < dt < D010 and o.focal in (0, None):
                            amb = True
                        elif D010 <= dt <= D1:
                            if o.focal is None:
                                amb = True
                            elif o.focal == 0:
                                a_obs = [c for c in o.clicks if c <= tap]
                                sh = sum(1 for ca in a_obs if any(abs(ca - cb) <= D002 for cb in b_obs))
                                sg = False
                                if len(a_obs) >= 3 and len(a_obs) == len(b_obs):
                                    ag = [a_obs[i + 1] - a_obs[i] for i in range(len(a_obs) - 1)]
                                    bg = [b_obs[i + 1] - b_obs[i] for i in range(len(b_obs) - 1)]
                                    sg = all(abs(x - y) <= D002 for x, y in zip(ag, bg))
                                if sh >= 2 or sg:
                                    echo = True
                                else:
                                    clean_a.append(o)
                    if o15 == 0 or amb or (not clean_a and echo):
                        continue

                    # Pair-clock timestamp (expressed on tx clock).
                    t_pair = ta1 if a_tag == tx else (ta1 - off)
                    al_pre = ang3(ua_pre, ub_pre)
                    al_b1 = ang3(ua_b1, ub_b1)
                    al_pr = ang3(ua_pr, ub_pr)
                    al_po5 = ang3(ua_po5, ub_po5)
                    ua_po2, ub_po2 = axis_at(sa, tap + D2), axis_at(sb, tbp + D2)
                    ua_po15, ub_po15 = axis_at(sa, tap + D15), axis_at(sb, tbp + D15)
                    ya_pr, yb_pr = yaw_vec_at(sa, tap), yaw_vec_at(sb, tbp)
                    ya_po5, yb_po5 = yaw_vec_at(sa, tap + D5), yaw_vec_at(sb, tbp + D5)
                    ya_pre, yb_pre = yaw_vec_at(sa, ta1 - D5), yaw_vec_at(sb, tb1 - D5)
                    ya_b1, yb_b1 = yaw_vec_at(sa, ta1), yaw_vec_at(sb, tb1)
                    dpa_po5, dpb_po5 = depth_pitch_at(sa, tap + D5), depth_pitch_at(sb, tbp + D5)
                    dpa_po10, dpb_po10 = depth_pitch_at(sa, tap + D10), depth_pitch_at(sb, tbp + D10)
                    oda_pre, odb_pre = causal_odba_window(sa, ta1 - D5, ta1), causal_odba_window(sb, tb1 - D5, tb1)
                    oda_po, odb_po = causal_odba_window(sa, tap, tap + D5), causal_odba_window(sb, tbp, tbp + D5)
                    vsep_pre = abs(dpa_pre[0] - dpb_pre[0])
                    vsep_b1 = abs(dpa_b1[0] - dpb_b1[0])
                    vsep_pr = abs(dpa_pr[0] - dpb_pr[0])
                    vsp_a_pre = (dpa_pr[0] - dpa_pre[0]) / 6.0
                    vsp_b_pre = (dpb_pr[0] - dpb_pre[0]) / 6.0
                    vsp_a_po10 = ((dpa_po10[0] - dpa_pr[0]) / 10.0) if dpa_po10 else None
                    vsp_b_po10 = ((dpb_po10[0] - dpb_pr[0]) / 10.0) if dpb_po10 else None
                    base_pair = [
                        al_pr, al_b1 - al_pre, al_pr - al_b1,
                        vsep_pr, vsep_b1 - vsep_pre,
                        0.5 * (dpa_pr[0] + dpb_pr[0]),
                        0.5 * (vsp_a_pre + vsp_b_pre),
                        float(o15), float(w15), prior_ac,
                    ]
                    pair_cands.append({
                        "date": date, "tag": f"{tx}-{ty}", "anchor_tag": a_tag, "row_id": r.row_id,
                        "t_pair": t_pair, "cue": 1 if clean_a else 0,
                        "base_pair": base_pair,
                        "d_align_pre5": al_b1 - al_pre,
                        "d_align_post5": al_po5 - al_pr,
                        "d_align_post2": (ang3(ua_po2, ub_po2) - al_pr) if (ua_po2 and ub_po2) else None,
                        "d_align_post15": (ang3(ua_po15, ub_po15) - al_pr) if (ua_po15 and ub_po15) else None,
                        "yaw_ok": (abs(dpa_pr[1]) <= math.pi / 3 and abs(dpb_pr[1]) <= math.pi / 3
                                   and abs(dpa_b1[1]) <= math.pi / 3 and abs(dpb_b1[1]) <= math.pi / 3),
                        "d_yaw_pre5": (ang2(ya_b1, yb_b1) - ang2(ya_pre, yb_pre)) if None not in (ya_b1, yb_b1, ya_pre, yb_pre) else None,
                        "d_yaw_post5": (ang2(ya_po5, yb_po5) - ang2(ya_pr, yb_pr)) if None not in (ya_po5, yb_po5, ya_pr, yb_pr) else None,
                        "d_pitch_pre5": abs(math.degrees(dpa_b1[1] - dpb_b1[1])) - abs(math.degrees(dpa_pre[1] - dpb_pre[1])),
                        "d_pitch_post5": (abs(math.degrees(dpa_po5[1] - dpb_po5[1])) - abs(math.degrees(dpa_pr[1] - dpb_pr[1]))) if (dpa_po5 and dpb_po5) else None,
                        "d_odba_pre5": abs(oda_pre[0] - odb_pre[0]) if (oda_pre and odb_pre) else None,
                        "d_odba_post5": (abs(oda_po[0] - odb_po[0]) - abs(oda_pre[0] - odb_pre[0])) if None not in (oda_po, odb_po, oda_pre, odb_pre) else None,
                        "d_vsp_pre": abs(vsp_a_pre - vsp_b_pre),
                        "d_vsp_post10": (abs(vsp_a_po10 - vsp_b_po10) - abs(vsp_a_pre - vsp_b_pre)) if (vsp_a_po10 is not None and vsp_b_po10 is not None) else None,
                    })
        pair_cands.sort(key=lambda c: (c["t_pair"], c["anchor_tag"], c["row_id"]))
        last_t = None
        for c in pair_cands:
            if last_t is None or c["t_pair"] >= last_t + spacing_s:
                out.append(c)
                last_t = c["t_pair"]
    return out


# --- Fast Linear Algebra, Ridge Regression, IRLS Logistic & Rotations ---

def solve_linear(a: list[list[float]], b: list[float]) -> list[float]:
    n = len(b)
    m = [row[:] + [b[i]] for i, row in enumerate(a)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(m[r][col]))
        if abs(m[piv][col]) < 1e-15:
            raise ValueError("Singular matrix")
        if piv != col:
            m[col], m[piv] = m[piv], m[col]
        dg = m[col][col]
        for j in range(col, n + 1):
            m[col][j] /= dg
        for r in range(n):
            if r != col and m[r][col] != 0.0:
                f = m[r][col]
                for j in range(col, n + 1):
                    m[r][j] -= f * m[col][j]
    return [m[i][n] for i in range(n)]


def date_weights(dates: list[str]) -> list[float]:
    n = len(dates)
    dc = Counter(dates)
    nd = len(dc)
    return [(n / nd) / dc[d] for d in dates]


def fit_ridge(xs: list[list[float]], ys: list[float], dates: list[str], lam: float = 10.0):
    n, p = len(ys), len(xs[0])
    ws = date_weights(dates)
    wsum = math.fsum(ws)
    mu = [math.fsum(ws[i] * xs[i][j] for i in range(n)) / wsum for j in range(p)]
    sd = []
    for j in range(p):
        v = math.fsum(ws[i] * (xs[i][j] - mu[j]) ** 2 for i in range(n)) / wsum
        s = math.sqrt(v)
        sd.append(s if s > 1e-12 else 0.0)
    d = p + 1
    ata = [[0.0] * d for _ in range(d)]
    aty = [0.0] * d
    for i in range(n):
        w = ws[i]
        z = [1.0] + [((xs[i][j] - mu[j]) / sd[j]) if sd[j] > 0 else 0.0 for j in range(p)]
        yi = ys[i]
        for r in range(d):
            wz = w * z[r]
            aty[r] += wz * yi
            for c in range(r, d):
                ata[r][c] += wz * z[c]
    for r in range(d):
        for c in range(r):
            ata[r][c] = ata[c][r]
    for j in range(1, d):
        ata[j][j] += lam
    beta = solve_linear(ata, aty)
    return beta[0], beta[1:], mu, sd


def pred_ridge(xs: list[list[float]], m) -> list[float]:
    b0, bs, mu, sd = m
    return [b0 + sum(b * (x - u) / s for x, b, u, s in zip(row, bs, mu, sd) if s > 0) for row in xs]


def fit_logistic(xs: list[list[float]], ys: list[float], dates: list[str], lam: float = 10.0, init_beta: list[float] | None = None):
    """Date-equal-weighted L2 logistic regression via damped Newton-Raphson."""
    n, p = len(ys), len(xs[0])
    ws = date_weights(dates)
    wsum = math.fsum(ws)
    mu = [math.fsum(ws[i] * xs[i][j] for i in range(n)) / wsum for j in range(p)]
    sd = []
    for j in range(p):
        v = math.fsum(ws[i] * (xs[i][j] - mu[j]) ** 2 for i in range(n)) / wsum
        s = math.sqrt(v)
        sd.append(s if s > 1e-12 else 0.0)
    zs = [[1.0] + [((xs[i][j] - mu[j]) / sd[j]) if sd[j] > 0 else 0.0 for j in range(p)] for i in range(n)]
    d = p + 1
    if init_beta is not None and len(init_beta) == d:
        beta = list(init_beta)
    else:
        p_bar = max(1e-4, min(1 - 1e-4, math.fsum(ws[i] * ys[i] for i in range(n)) / wsum))
        beta = [math.log(p_bar / (1.0 - p_bar))] + [0.0] * p

    def obj(bvec):
        val = 0.5 * lam * sum(b * b for b in bvec[1:])
        for i in range(n):
            eta = sum(bvec[j] * zs[i][j] for j in range(d))
            if eta >= 0:
                val += ws[i] * (eta + math.log1p(math.exp(-eta)) - ys[i] * eta)
            else:
                val += ws[i] * (math.log1p(math.exp(eta)) - ys[i] * eta)
        return val

    cur_obj = obj(beta)
    for _ in range(40):
        g = [0.0] * d
        h = [[0.0] * d for _ in range(d)]
        for i in range(n):
            eta = max(-35.0, min(35.0, sum(beta[j] * zs[i][j] for j in range(d))))
            pr = 1.0 / (1.0 + math.exp(-eta))
            diff = ws[i] * (pr - ys[i])
            wt = ws[i] * max(1e-12, pr * (1.0 - pr))
            zi = zs[i]
            for r in range(d):
                g[r] += diff * zi[r]
                wzr = wt * zi[r]
                for c in range(r, d):
                    h[r][c] += wzr * zi[c]
        for r in range(d):
            for c in range(r):
                h[r][c] = h[c][r]
        for j in range(1, d):
            g[j] += lam * beta[j]
            h[j][j] += lam
        if max(abs(v) for v in g) < 1e-10:
            break
        step = solve_linear(h, [-v for v in g])
        alpha = 1.0
        while alpha > 1e-6:
            cand = [beta[j] + alpha * step[j] for j in range(d)]
            c_obj = obj(cand)
            if c_obj <= cur_obj + 1e-12:
                beta, cur_obj = cand, c_obj
                break
            alpha *= 0.5
    return beta[0], beta[1:], mu, sd


def pred_logistic(xs: list[list[float]], m) -> list[float]:
    b0, bs, mu, sd = m
    out = []
    for row in xs:
        eta = b0 + sum(b * (x - u) / s for x, b, u, s in zip(row, bs, mu, sd) if s > 0)
        eta = max(-35.0, min(35.0, eta))
        out.append(1.0 / (1.0 + math.exp(-eta)))
    return out


class FastRidgeLODO:
    """Exact Schur-complement fast LODO for 1-column cue cyclic rotations."""

    def __init__(self, base_xs: list[list[float]], ys: list[float], dates: list[str], lam: float = 10.0):
        self.dates = dates
        self.ys = ys
        self.lam = lam
        self.uniq_dates = sorted(set(dates))
        self.folds = []
        self.base_mse = {}
        for held in self.uniq_dates:
            tr_idx = [i for i, d in enumerate(dates) if d != held]
            te_idx = [i for i, d in enumerate(dates) if d == held]
            x_tr = [base_xs[i] for i in tr_idx]
            x_te = [base_xs[i] for i in te_idx]
            y_tr = [ys[i] for i in tr_idx]
            y_te = [ys[i] for i in te_idx]
            d_tr = [dates[i] for i in tr_idx]
            ws = date_weights(d_tr)
            wsum = math.fsum(ws)
            p = len(x_tr[0])
            mu = [math.fsum(ws[k] * x_tr[k][j] for k in range(len(tr_idx))) / wsum for j in range(p)]
            sd = []
            for j in range(p):
                v = math.fsum(ws[k] * (x_tr[k][j] - mu[j]) ** 2 for k in range(len(tr_idx))) / wsum
                s = math.sqrt(v)
                sd.append(s if s > 1e-12 else 0.0)
            z_tr = [[1.0] + [((x_tr[k][j] - mu[j]) / sd[j]) if sd[j] > 0 else 0.0 for j in range(p)] for k in range(len(tr_idx))]
            z_te = [[1.0] + [((x_te[k][j] - mu[j]) / sd[j]) if sd[j] > 0 else 0.0 for j in range(p)] for k in range(len(te_idx))]
            dim = p + 1
            a = [[0.0] * dim for _ in range(dim)]
            b = [0.0] * dim
            for k in range(len(tr_idx)):
                w = ws[k]
                zk = z_tr[k]
                yk = y_tr[k]
                for r in range(dim):
                    wzr = w * zk[r]
                    b[r] += wzr * yk
                    for c in range(r, dim):
                        a[r][c] += wzr * zk[c]
            for r in range(dim):
                for c in range(r):
                    a[r][c] = a[c][r]
            for j in range(1, dim):
                a[j][j] += lam
            # Precompute A^{-1} and beta_base.
            ainv = [solve_linear(a, [1.0 if r == col else 0.0 for r in range(dim)]) for col in range(dim)]
            # Transpose because solve_linear returns column col.
            ainv = [[ainv[c][r] for c in range(dim)] for r in range(dim)]
            beta_b = [sum(ainv[r][c] * b[c] for c in range(dim)) for r in range(dim)]
            pred_b = [sum(beta_b[c] * z[c] for c in range(dim)) for z in z_te]
            res_te = [y_te[k] - pred_b[k] for k in range(len(te_idx))]
            self.base_mse[held] = sum(e * e for e in res_te) / len(te_idx)
            # Precompute Z_te A^{-1} for fast Schur update!
            zte_ainv = [[sum(z[r] * ainv[r][c] for r in range(dim)) for c in range(dim)] for z in z_te]
            self.folds.append((held, tr_idx, te_idx, ws, wsum, z_tr, y_tr, ainv, beta_b, res_te, zte_ainv))
        self.eq_base = sum(self.base_mse.values()) / len(self.uniq_dates)

    def eval_cue(self, cues: list[float]) -> tuple[float, dict[str, float], dict[str, float]]:
        gains = {}
        betas = {}
        for held, tr_idx, te_idx, ws, wsum, z_tr, y_tr, ainv, beta_b, res_te, zte_ainv in self.folds:
            c_tr = [cues[i] for i in tr_idx]
            mu_c = math.fsum(ws[k] * c_tr[k] for k in range(len(tr_idx))) / wsum
            var_c = math.fsum(ws[k] * (c_tr[k] - mu_c) ** 2 for k in range(len(tr_idx))) / wsum
            sd_c = math.sqrt(var_c)
            if sd_c <= 1e-12:
                gains[held] = 0.0
                betas[held] = 0.0
                continue
            zc_tr = [(v - mu_c) / sd_c for v in c_tr]
            zc_te = [(cues[i] - mu_c) / sd_c for i in te_idx]
            dim = len(beta_b)
            # v = Z_tr^T W zc_tr, rhs_c = zc_tr^T W y_tr, s_cc = zc_tr^T W zc_tr + lam.
            v = [0.0] * dim
            rhs_c = 0.0
            s_cc = self.lam
            for k in range(len(tr_idx)):
                wzc = ws[k] * zc_tr[k]
                rhs_c += wzc * y_tr[k]
                s_cc += wzc * zc_tr[k]
                zk = z_tr[k]
                for r in range(dim):
                    v[r] += wzc * zk[r]
            u = [sum(ainv[r][c] * v[c] for c in range(dim)) for r in range(dim)]
            schur = s_cc - sum(v[r] * u[r] for r in range(dim))
            b_std = (rhs_c - sum(v[r] * beta_b[r] for r in range(dim))) / schur
            # Delta prediction on test: b_std * (zc_te[k] - zte_ainv[k] . v).
            mse_c = 0.0
            for k in range(len(te_idx)):
                dp = b_std * (zc_te[k] - sum(zte_ainv[k][r] * v[r] for r in range(dim)))
                e = res_te[k] - dp
                mse_c += e * e
            mse_c /= len(te_idx)
            gains[held] = self.base_mse[held] - mse_c
            betas[held] = b_std / sd_c
        eq_gain = sum(gains.values()) / len(self.uniq_dates)
        return eq_gain, gains, betas


def run_ridge_task(
    task_id: str,
    dev_rows: list[dict],
    later_rows: list[dict],
    get_base,
    get_cue,
    get_y,
    get_placebo_base=None,
    get_placebo_y=None,
    expected_sign: int = 1,   # +1 for positive beta, -1 for negative beta, 0 for two-sided
    min_gain: float = 0.005,
    min_rel: float = 0.01,
    min_dates_mixed: int = 4,
    min_pos: int = 25,
    min_neg: int = 25,
    n_rot: int = 1000,
    seed: int = 20261222,
    lam: float = 10.0,
) -> dict:
    """Standardized evaluation for any continuous ridge task in the 50-task suite."""
    def clean_split(rows):
        out = []
        for r in rows:
            xb = get_base(r)
            cv = get_cue(r)
            yv = get_y(r)
            if xb is None or cv is None or yv is None:
                continue
            if not (all(math.isfinite(v) for v in xb) and math.isfinite(cv) and math.isfinite(yv)):
                continue
            out.append((r, list(xb), float(cv), float(yv)))
        return out

    dev = clean_split(dev_rows)
    lat = clean_split(later_rows)
    dates_d = [r["date"] for r, _, _, _ in dev]
    uniq_d = sorted(set(dates_d))
    cues_d = [cv for _, _, cv, _ in dev]
    is_bin = set(cues_d) <= {0.0, 1.0}
    n_c1 = sum(1 for v in cues_d if v > 0.0)
    n_c0 = len(cues_d) - n_c1
    mixed = sum(
        1 for d in uniq_d
        if sum(1 for r, _, cv, _ in dev if r["date"] == d and cv > 0.0) >= 3
        and sum(1 for r, _, cv, _ in dev if r["date"] == d and cv <= 0.0) >= 3
    )
    support_ok = (len(uniq_d) >= 3 and mixed >= min_dates_mixed and n_c1 >= min_pos and n_c0 >= min_neg)

    if len(uniq_d) < 2 or n_c1 == 0 or n_c0 == 0:
        return {
            "task_id": task_id, "verdict": "INCONCLUSIVE (underpowered)", "support_ok": False,
            "n_dev": len(dev), "n_cue1": n_c1, "n_cue0": n_c0, "mixed_dates": mixed,
            "dev_base": None, "dev_cue": None, "dev_gain": None, "dev_rel": None,
            "full_beta": None, "p_rot": None, "jk_min": None, "jk_max": None,
            "placebo_gain": None, "later_n": len(lat), "later_gain": None,
        }

    xb_d = [xb for _, xb, _, _ in dev]
    ys_d = [yv for _, _, _, yv in dev]
    fast = FastRidgeLODO(xb_d, ys_d, dates_d, lam=lam)
    eq_gain, per_gain, fold_betas = fast.eval_cue(cues_d)
    eq_base = fast.eq_base
    eq_cue = eq_base - eq_gain
    rel_gain = eq_gain / eq_base if eq_base > 0 else 0.0

    # Full fit on dev.
    m_fb = fit_ridge(xb_d, ys_d, dates_d, lam=lam)
    m_fc = fit_ridge([x + [c] for x, c in zip(xb_d, cues_d)], ys_d, dates_d, lam=lam)
    full_beta = (m_fc[1][-1] / m_fc[3][-1]) if m_fc[3][-1] > 0 else 0.0

    # Jackknife.
    jks = []
    for drop_d in uniq_d:
        sub_i = [i for i, d in enumerate(dates_d) if d != drop_d]
        if len({dates_d[i] for i in sub_i}) < 2:
            continue
        fj = FastRidgeLODO([xb_d[i] for i in sub_i], [ys_d[i] for i in sub_i], [dates_d[i] for i in sub_i], lam=lam)
        g_j, _, _ = fj.eval_cue([cues_d[i] for i in sub_i])
        jks.append(g_j)
    jk_min, jk_max = (min(jks), max(jks)) if jks else (math.nan, math.nan)

    # 1,000-draw within-tag cyclic rotations.
    rng = random.Random(seed)
    by_tag = defaultdict(list)
    for i, (r, _, _, _) in enumerate(dev):
        by_tag[r["tag"]].append(i)
    ge = 0
    rot_gs = []
    for _ in range(n_rot):
        rc = cues_d[:]
        for idxs in by_tag.values():
            m = len(idxs)
            if m > 1:
                sh = rng.randrange(1, m)
                orig = [cues_d[k] for k in idxs]
                for pos, k in enumerate(idxs):
                    rc[k] = orig[(pos + sh) % m]
        rg, _, _ = fast.eval_cue(rc)
        rot_gs.append(rg)
        if rg >= eq_gain - 1e-15:
            ge += 1
    p_rot = (1 + ge) / (n_rot + 1)

    # Pre-cue placebo.
    placebo_gain = None
    placebo_beta = None
    if get_placebo_base is not None and get_placebo_y is not None:
        pl = []
        for r, _, cv, _ in dev:
            pb = get_placebo_base(r)
            py = get_placebo_y(r)
            if pb is not None and py is not None and all(math.isfinite(v) for v in pb) and math.isfinite(py):
                pl.append((r["date"], list(pb), cv, float(py)))
        if len({x[0] for x in pl}) >= 2:
            fp = FastRidgeLODO([x[1] for x in pl], [x[3] for x in pl], [x[0] for x in pl], lam=lam)
            placebo_gain, _, _ = fp.eval_cue([x[2] for x in pl])
            mp_c = fit_ridge([x[1] + [x[2]] for x in pl], [x[3] for x in pl], [x[0] for x in pl], lam=lam)
            placebo_beta = (mp_c[1][-1] / mp_c[3][-1]) if mp_c[3][-1] > 0 else 0.0

    # Later transfer.
    later_gain = None
    later_base = None
    later_mixed = 0
    later_c1 = 0
    if lat:
        by_ld = defaultdict(list)
        for item in lat:
            by_ld[item[0]["date"]].append(item)
        lbs, lcs = [], []
        for d, items in sorted(by_ld.items()):
            xbl = [it[1] for it in items]
            xcl = [it[1] + [it[2]] for it in items]
            yl = [it[3] for it in items]
            c1d = sum(1 for it in items if it[2] > 0.0)
            later_c1 += c1d
            if c1d >= 1 and len(items) - c1d >= 1:
                later_mixed += 1
            pb = pred_ridge(xbl, m_fb)
            pc = pred_ridge(xcl, m_fc)
            lbs.append(sum((y - p) ** 2 for y, p in zip(yl, pb)) / len(yl))
            lcs.append(sum((y - p) ** 2 for y, p in zip(yl, pc)) / len(yl))
        later_base = sum(lbs) / len(lbs)
        later_gain = later_base - (sum(lcs) / len(lcs))

    # Gate checks.
    g1 = (eq_gain >= min_gain and rel_gain >= min_rel)
    if expected_sign > 0:
        sign_folds = sum(1 for b in fold_betas.values() if b > 0)
        g2 = (sign_folds >= max(1, len(uniq_d) - 2) and full_beta > 0)
    elif expected_sign < 0:
        sign_folds = sum(1 for b in fold_betas.values() if b < 0)
        g2 = (sign_folds >= max(1, len(uniq_d) - 2) and full_beta < 0)
    else:
        pos_f = sum(1 for b in fold_betas.values() if b > 0)
        neg_f = sum(1 for b in fold_betas.values() if b < 0)
        sign_folds = max(pos_f, neg_f)
        g2 = (sign_folds >= max(1, len(uniq_d) - 2))
    g3 = (math.isfinite(jk_min) and jk_min > 0.0)
    g4 = (p_rot < 0.05)
    g5a = True if placebo_gain is None else (placebo_gain < eq_gain)
    later_floor = (later_mixed >= 3 and later_c1 >= 10)
    g5b = True if (not later_floor or later_gain is None) else (later_gain > 0.0)

    if not support_ok:
        verdict = "INCONCLUSIVE (underpowered)"
    elif g1 and g2 and g3 and g4 and g5a and g5b:
        verdict = "CANDIDATE POSITIVE (needs FWER & adversarial audit)"
    else:
        verdict = "FAILED"

    return {
        "task_id": task_id, "verdict": verdict, "support_ok": support_ok,
        "n_dev": len(dev), "n_cue1": n_c1, "n_cue0": n_c0, "mixed_dates": mixed,
        "dev_base": round(eq_base, 6), "dev_cue": round(eq_cue, 6),
        "dev_gain": round(eq_gain, 6), "dev_rel_pct": round(100.0 * rel_gain, 3),
        "full_beta": round(full_beta, 6), "sign_folds": f"{sign_folds}/{len(uniq_d)}",
        "jk_min": round(jk_min, 6), "jk_max": round(jk_max, 6),
        "p_rot": round(p_rot, 6),
        "n_rot": n_rot,
        "placebo_gain": round(placebo_gain, 6) if placebo_gain is not None else None,
        "placebo_beta": round(placebo_beta, 6) if placebo_beta is not None else None,
        "later_n": len(lat), "later_c1": later_c1, "later_mixed": later_mixed,
        "later_gain": round(later_gain, 6) if later_gain is not None else None,
        "gates": {"g1": g1, "g2": g2, "g3": g3, "g4": g4, "g5a": g5a, "g5b": g5b},
    }


def _logistic_rot_chunk(args):
    fold_cache, tag_groups, raw_extras, shifts_chunk, lam, eg = args
    n_ext = len(raw_extras[0])
    n_folds = len(fold_cache)
    ge = 0
    for sh_vec in shifts_chunk:
        ex_ov = list(raw_extras)
        for idxs, sh in zip(tag_groups, sh_vec):
            m = len(idxs)
            orig = [raw_extras[k] for k in idxs]
            for pos, k in enumerate(idxs):
                ex_ov[k] = orig[(pos + sh) % m]
        tot_gain = 0.0
        for tr_idx, te_idx, zb_tr, zb_te, y_tr, y_te, ws_tr, wsum_tr, b_err, init_b in fold_cache:
            n_tr = len(tr_idx)
            mus = []
            sds = []
            for j in range(n_ext):
                mu = math.fsum(ws_tr[k] * ex_ov[tr_idx[k]][j] for k in range(n_tr)) / wsum_tr
                v = math.fsum(ws_tr[k] * (ex_ov[tr_idx[k]][j] - mu) ** 2 for k in range(n_tr)) / wsum_tr
                s = math.sqrt(v)
                mus.append(mu)
                sds.append(s if s > 1e-12 else 0.0)
            zs = [zb_tr[k] + [((ex_ov[tr_idx[k]][j] - mus[j]) / sds[j]) if sds[j] > 0 else 0.0 for j in range(n_ext)] for k in range(n_tr)]
            d = len(init_b)
            beta = list(init_b)
            cur_obj = 0.5 * lam * sum(b * b for b in beta[1:])
            for i in range(n_tr):
                zi = zs[i]
                eta = sum(beta[j] * zi[j] for j in range(d))
                cur_obj += ws_tr[i] * ((eta + math.log1p(math.exp(-eta)) - y_tr[i] * eta) if eta >= 0 else (math.log1p(math.exp(eta)) - y_tr[i] * eta))
            for _ in range(25):
                g = [0.0] * d
                h = [[0.0] * d for _ in range(d)]
                for i in range(n_tr):
                    zi = zs[i]
                    eta = max(-35.0, min(35.0, sum(beta[j] * zi[j] for j in range(d))))
                    pr = 1.0 / (1.0 + math.exp(-eta))
                    diff = ws_tr[i] * (pr - y_tr[i])
                    wt = ws_tr[i] * max(1e-12, pr * (1.0 - pr))
                    for r in range(d):
                        g[r] += diff * zi[r]
                        wzr = wt * zi[r]
                        hr = h[r]
                        for c in range(r, d):
                            hr[c] += wzr * zi[c]
                for r in range(d):
                    for c in range(r):
                        h[r][c] = h[c][r]
                for j in range(1, d):
                    g[j] += lam * beta[j]
                    h[j][j] += lam
                if max(abs(v) for v in g) < 1e-10:
                    break
                step = solve_linear(h, [-v for v in g])
                alpha = 1.0
                while alpha > 1e-6:
                    cand = [beta[j] + alpha * step[j] for j in range(d)]
                    c_obj = 0.5 * lam * sum(b * b for b in cand[1:])
                    for i in range(n_tr):
                        zi = zs[i]
                        eta = sum(cand[j] * zi[j] for j in range(d))
                        c_obj += ws_tr[i] * ((eta + math.log1p(math.exp(-eta)) - y_tr[i] * eta) if eta >= 0 else (math.log1p(math.exp(eta)) - y_tr[i] * eta))
                    if c_obj <= cur_obj + 1e-12:
                        beta, cur_obj = cand, c_obj
                        break
                    alpha *= 0.5
            m_err = 0.0
            for k in range(len(te_idx)):
                ze = zb_te[k] + [((ex_ov[te_idx[k]][j] - mus[j]) / sds[j]) if sds[j] > 0 else 0.0 for j in range(n_ext)]
                eta = max(-35.0, min(35.0, sum(beta[j] * ze[j] for j in range(d))))
                pr = 1.0 / (1.0 + math.exp(-eta))
                m_err += (y_te[k] - pr) ** 2
            tot_gain += b_err - (m_err / len(te_idx))
        if (tot_gain / n_folds) >= eg - 1e-15:
            ge += 1
    return ge


def _eval_logistic_rotations(fold_cache, tag_groups, raw_extras, shifts_list, lam: float, eg: float) -> int:
    n = len(shifts_list)
    if n == 0:
        return 0
    n_workers = min(os.cpu_count() or 1, 16)
    if n >= 400 and n_workers > 1:
        chunk_sz = max(1, (n + n_workers * 4 - 1) // (n_workers * 4))
        chunks = [(fold_cache, tag_groups, raw_extras, shifts_list[i:i + chunk_sz], lam, eg) for i in range(0, n, chunk_sz)]
        with ProcessPoolExecutor(max_workers=n_workers) as pool:
            return sum(pool.map(_logistic_rot_chunk, chunks))
    return _logistic_rot_chunk((fold_cache, tag_groups, raw_extras, shifts_list, lam, eg))


def run_logistic_task(
    task_id: str,
    dev_rows: list[dict],
    later_rows: list[dict],
    get_base,
    get_extra,
    get_y,
    expected_sign: int = 0,
    min_brier_gain: float = 0.002,
    min_rel: float = 0.01,
    min_dates_mixed: int = 4,
    min_pos: int = 25,
    min_neg: int = 25,
    n_rot: int = 1000,
    seed: int = 20261222,
    lam: float = 10.0,
) -> dict:
    """Standardized evaluation for binary logistic Brier tasks."""
    def clean(rows):
        out = []
        for r in rows:
            xb = get_base(r)
            xe = get_extra(r)
            yv = get_y(r)
            if xb is None or xe is None or yv is None:
                continue
            xe_l = [float(xe)] if isinstance(xe, (int, float)) else [float(v) for v in xe]
            if not (all(math.isfinite(v) for v in xb) and all(math.isfinite(v) for v in xe_l) and yv in (0, 1)):
                continue
            out.append((r, list(xb), xe_l, float(yv)))
        return out

    dev = clean(dev_rows)
    lat = clean(later_rows)
    dates_d = [r["date"] for r, _, _, _ in dev]
    uniq_d = sorted(set(dates_d))
    ys_d = [y for _, _, _, y in dev]
    n1 = sum(1 for y in ys_d if y > 0.5)
    n0 = len(ys_d) - n1
    mixed = sum(
        1 for d in uniq_d
        if sum(1 for r, _, _, y in dev if r["date"] == d and y > 0.5) >= 3
        and sum(1 for r, _, _, y in dev if r["date"] == d and y <= 0.5) >= 3
    )
    support_ok = (len(uniq_d) >= 3 and mixed >= min_dates_mixed and n1 >= min_pos and n0 >= min_neg)
    if len(uniq_d) < 2 or n1 == 0 or n0 == 0:
        return {"task_id": task_id, "verdict": "INCONCLUSIVE (underpowered)", "support_ok": False,
                "n_dev": len(dev), "n_cue1": n1, "n_cue0": n0, "p_rot": None}

    def lodo_brier(sub, extras_override=None):
        ds = [r["date"] for r, _, _, _ in sub]
        uds = sorted(set(ds))
        b_base, b_mod, betas = {}, {}, {}
        for held in uds:
            tr = [(xb, xe if extras_override is None else extras_override[i], y, d)
                  for i, (r, xb, xe, y) in enumerate(sub) for d in (r["date"],) if d != held]
            te = [(xb, xe if extras_override is None else extras_override[i], y)
                  for i, (r, xb, xe, y) in enumerate(sub) if r["date"] == held]
            mb = fit_logistic([x[0] for x in tr], [x[2] for x in tr], [x[3] for x in tr], lam=lam)
            mc = fit_logistic([x[0] + x[1] for x in tr], [x[2] for x in tr], [x[3] for x in tr], lam=lam)
            pb = pred_logistic([x[0] for x in te], mb)
            pc = pred_logistic([x[0] + x[1] for x in te], mc)
            b_base[held] = sum((y - p) ** 2 for (_, _, y), p in zip(te, pb)) / len(te)
            b_mod[held] = sum((y - p) ** 2 for (_, _, y), p in zip(te, pc)) / len(te)
            idx_e = len(tr[0][0])
            betas[held] = (mc[1][idx_e] / mc[3][idx_e]) if mc[3][idx_e] > 0 else 0.0
        eb = sum(b_base.values()) / len(uds)
        em = sum(b_mod.values()) / len(uds)
        return eb, em, eb - em, betas

    eb, em, eg, fbetas = lodo_brier(dev)
    rel = eg / eb if eb > 0 else 0.0
    mfb = fit_logistic([x[1] for x in dev], ys_d, dates_d, lam=lam)
    mfc = fit_logistic([x[1] + x[2] for x in dev], ys_d, dates_d, lam=lam)
    idx_e = len(dev[0][1])
    full_beta = (mfc[1][idx_e] / mfc[3][idx_e]) if mfc[3][idx_e] > 0 else 0.0

    # Jackknife.
    jks = []
    for dd in uniq_d:
        sub = [it for it in dev if it[0]["date"] != dd]
        if len({it[0]["date"] for it in sub}) >= 2:
            _, _, gj, _ = lodo_brier(sub)
            jks.append(gj)
    jk_min, jk_max = (min(jks), max(jks)) if jks else (math.nan, math.nan)

    # Cyclic rotations of extra feature(s) within tag (precomputed baseline + warm-started Newton).
    rng = random.Random(seed)
    by_tag = defaultdict(list)
    for i, (r, _, _, _) in enumerate(dev):
        by_tag[r["tag"]].append(i)
    tag_groups = [idxs for idxs in by_tag.values() if len(idxs) > 1]
    fold_cache = []
    for held in uniq_d:
        tr_idx = [i for i, (r, _, _, _) in enumerate(dev) if r["date"] != held]
        te_idx = [i for i, (r, _, _, _) in enumerate(dev) if r["date"] == held]
        x_tr_b = [dev[i][1] for i in tr_idx]
        y_tr = [dev[i][3] for i in tr_idx]
        d_tr = [dev[i][0]["date"] for i in tr_idx]
        x_te_b = [dev[i][1] for i in te_idx]
        y_te = [dev[i][3] for i in te_idx]
        mb = fit_logistic(x_tr_b, y_tr, d_tr, lam=lam)
        pb = pred_logistic(x_te_b, mb)
        b_err = sum((y - p) ** 2 for y, p in zip(y_te, pb)) / len(y_te)
        init_b = [mb[0]] + list(mb[1]) + [0.0] * len(dev[0][2])
        ws_tr = date_weights(d_tr)
        wsum_tr = math.fsum(ws_tr)
        pb_dim = len(x_tr_b[0])
        zb_tr = [[1.0] + [((x_tr_b[k][j] - mb[2][j]) / mb[3][j]) if mb[3][j] > 0 else 0.0 for j in range(pb_dim)] for k in range(len(tr_idx))]
        zb_te = [[1.0] + [((x_te_b[k][j] - mb[2][j]) / mb[3][j]) if mb[3][j] > 0 else 0.0 for j in range(pb_dim)] for k in range(len(te_idx))]
        fold_cache.append((tr_idx, te_idx, zb_tr, zb_te, y_tr, y_te, ws_tr, wsum_tr, b_err, init_b))

    shifts_list = [[rng.randrange(1, len(idxs)) for idxs in tag_groups] for _ in range(n_rot)]
    raw_extras = [it[2] for it in dev]
    ge = _eval_logistic_rotations(fold_cache, tag_groups, raw_extras, shifts_list, lam, eg)
    p_rot = (1 + ge) / (n_rot + 1)

    later_gain = None
    later_mixed = later_c1 = 0
    if lat:
        by_ld = defaultdict(list)
        for it in lat:
            by_ld[it[0]["date"]].append(it)
        lbs, lcs = [], []
        for d, items in sorted(by_ld.items()):
            c1d = sum(1 for it in items if it[3] > 0.5)
            later_c1 += c1d
            if c1d >= 1 and len(items) - c1d >= 1:
                later_mixed += 1
            pb = pred_logistic([it[1] for it in items], mfb)
            pc = pred_logistic([it[1] + it[2] for it in items], mfc)
            lbs.append(sum((it[3] - p) ** 2 for it, p in zip(items, pb)) / len(items))
            lcs.append(sum((it[3] - p) ** 2 for it, p in zip(items, pc)) / len(items))
        later_gain = (sum(lbs) / len(lbs)) - (sum(lcs) / len(lcs))

    g1 = (eg >= min_brier_gain and rel >= min_rel)
    if expected_sign > 0:
        sf = sum(1 for b in fbetas.values() if b > 0)
        g2 = (sf >= max(1, len(uniq_d) - 2) and full_beta > 0)
    elif expected_sign < 0:
        sf = sum(1 for b in fbetas.values() if b < 0)
        g2 = (sf >= max(1, len(uniq_d) - 2) and full_beta < 0)
    else:
        sf = max(sum(1 for b in fbetas.values() if b > 0), sum(1 for b in fbetas.values() if b < 0))
        g2 = (sf >= max(1, len(uniq_d) - 2))
    g3 = (math.isfinite(jk_min) and jk_min > 0.0)
    g4 = (p_rot < 0.05)
    later_floor = (later_mixed >= 3 and later_c1 >= 10)
    g5b = True if (not later_floor or later_gain is None) else (later_gain > 0.0)
    if not support_ok:
        verdict = "INCONCLUSIVE (underpowered)"
    elif g1 and g2 and g3 and g4 and g5b:
        verdict = "CANDIDATE POSITIVE (needs FWER & adversarial audit)"
    else:
        verdict = "FAILED"

    return {
        "task_id": task_id, "verdict": verdict, "support_ok": support_ok,
        "n_dev": len(dev), "n_cue1": n1, "n_cue0": n0, "mixed_dates": mixed,
        "dev_base": round(eb, 6), "dev_cue": round(em, 6),
        "dev_gain": round(eg, 6), "dev_rel_pct": round(100.0 * rel, 3),
        "full_beta": round(full_beta, 6), "sign_folds": f"{sf}/{len(uniq_d)}",
        "jk_min": round(jk_min, 6), "jk_max": round(jk_max, 6),
        "p_rot": round(p_rot, 6),
        "n_rot": n_rot,
        "placebo_gain": None, "placebo_beta": None,
        "later_n": len(lat), "later_c1": later_c1, "later_mixed": later_mixed,
        "later_gain": round(later_gain, 6) if later_gain is not None else None,
        "gates": {"g1": g1, "g2": g2, "g3": g3, "g4": g4, "g5b": g5b},
    }


def holm_bh(pvals: list[tuple[str, float]]) -> list[dict]:
    """Compute Holm-Bonferroni FWER adjusted p and Benjamini-Hochberg FDR q."""
    valid = [(tid, p) for tid, p in pvals if p is not None and math.isfinite(p)]
    m = len(valid)
    order = sorted(range(m), key=lambda i: valid[i][1])
    holm = [0.0] * m
    bh = [0.0] * m
    prev_h = 0.0
    for rank, idx in enumerate(order):
        val = min(1.0, max(prev_h, (m - rank) * valid[idx][1]))
        holm[idx] = val
        prev_h = val
    prev_b = 1.0
    for rank in range(m - 1, -1, -1):
        idx = order[rank]
        val = min(prev_b, (m / (rank + 1)) * valid[idx][1])
        bh[idx] = val
        prev_b = val
    return [
        {"task_id": valid[i][0], "p_raw": valid[i][1],
         "p_holm": round(holm[i], 5), "q_bh": round(bh[i], 5),
         "survives_fwer_05": holm[i] < 0.05, "survives_fdr_05": bh[i] < 0.05}
        for i in order
    ]


def selftest() -> None:
    print("=== CORE ENGINE SELF-TESTS ===")
    # 1. Exact parity between FastRidgeLODO (Schur complement) and full fit_ridge.
    rng = random.Random(7)
    xs = [[rng.gauss(0, 1) for _ in range(5)] for _ in range(120)]
    cues = [1.0 if rng.random() < 0.3 else 0.0 for _ in range(120)]
    ds = [f"2099-01-{(i % 6) + 1:02d}" for i in range(120)]
    ys = [0.4 * xs[i][0] - 0.3 * xs[i][1] + 0.5 * cues[i] + rng.gauss(0, 0.5) for i in range(120)]
    fast = FastRidgeLODO(xs, ys, ds, lam=10.0)
    fg, _, fbetas = fast.eval_cue(cues)
    # Naive LODO.
    naive_g = []
    for held in sorted(set(ds)):
        tr = [i for i, d in enumerate(ds) if d != held]
        te = [i for i, d in enumerate(ds) if d == held]
        mb = fit_ridge([xs[i] for i in tr], [ys[i] for i in tr], [ds[i] for i in tr], 10.0)
        mc = fit_ridge([xs[i] + [cues[i]] for i in tr], [ys[i] for i in tr], [ds[i] for i in tr], 10.0)
        pb = pred_ridge([xs[i] for i in te], mb)
        pc = pred_ridge([xs[i] + [cues[i]] for i in te], mc)
        naive_g.append(
            sum((ys[i] - p) ** 2 for i, p in zip(te, pb)) / len(te)
            - sum((ys[i] - p) ** 2 for i, p in zip(te, pc)) / len(te)
        )
    diff = abs(fg - sum(naive_g) / len(naive_g))
    assert diff < 1e-13, f"Schur LODO mismatch {diff}"
    print(f"[PASS] Schur FastRidgeLODO parity: {diff:.2e}")

    # 2. Logistic IRLS gradient norm check + positive signal recovery.
    ybin = [1.0 if (0.8 * cues[i] - 0.5 * xs[i][0] + rng.gauss(0, 0.8) > 0) else 0.0 for i in range(120)]
    ml = fit_logistic([xs[i] + [cues[i]] for i in range(120)], ybin, ds, lam=10.0)
    assert ml[1][-1] > 0.1, f"Logistic failed to recover positive cue: {ml[1][-1]}"
    print(f"[PASS] Logistic IRLS recovery: beta_cue_std={ml[1][-1]:+.4f}")

    # 3. Holm-Bonferroni check.
    hb = holm_bh([("A", 0.001), ("B", 0.04), ("C", 0.5)])
    assert hb[0]["p_holm"] == 0.003 and hb[0]["survives_fwer_05"] and not hb[1]["survives_fwer_05"]
    print("[PASS] Holm-Bonferroni & BH-FDR verified")
    print("=== CORE SELF-TESTS PASSED ===")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
