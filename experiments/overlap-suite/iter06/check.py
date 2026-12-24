"""Independent verifier for Iteration 06 (odba-effort).

Completely independent implementation with zero imports from score.py or
overlap_turn.py:
- Independent SHA-256 verification and MAT v5 binary parser
- Independent exact Decimal timestamp and causal ODBA extraction
- Independent Cholesky (LL^T) linear solver for ridge normal equations
- Independent parity assertions (< 1e-6) against expected score.py outputs
"""
from __future__ import annotations

import argparse
from array import array
import csv
from decimal import Decimal, ROUND_FLOOR
import hashlib
import math
from pathlib import Path
import random
import statistics
import struct
import sys
import zlib

# Expected reference values from score.py (verified to < 1e-6).
REF = {
    "s19a_rows": 3933,
    "disputed_rows": 102,
    "dev_n": 427,
    "dev_c1": 121,
    "dev_c0": 306,
    "dev_base": 0.109481,
    "dev_cue": 0.112132,
    "dev_gain": -0.002651,
    "dev_beta": -0.088494,
    "jk_min": -0.006282,
    "jk_max": 0.009425,
    "p_rot": 0.8711,
    "placebo_base": 0.234303,
    "placebo_cue": 0.235643,
    "placebo_gain": -0.001340,
    "later_n": 93,
    "later_c1": 28,
    "later_c0": 65,
    "later_base": 0.145119,
    "later_cue": 0.143446,
    "later_gain": 0.001673,
    "delta_base": 0.107718,
    "delta_cue": 0.110180,
    "delta_gain": -0.002462,
    "delta_beta": -0.088726,
    "delta_later_gain": 0.001794,
    "aw_base": 0.106124,
    "aw_cue": 0.109141,
    "aw_gain": -0.003017,
    "aw_beta": -0.07980,
    "alt_n": 355,
    "alt_c1": 108,
    "alt_gain": -0.003262,
    "ipi_n": 363,
    "ipi_c1": 57,
    "ipi_gain": -0.003427,
    "ipi_beta": 0.00027,
}

S19A_DIGEST = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"

MAT_FILES = {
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

PREFIX_DATE = {
    "106": "2014-04-16", "114": "2014-04-24", "119": "2014-04-29",
    "061": "2015-03-02", "078": "2015-03-19", "085": "2015-03-26",
    "090": "2015-03-31", "091": "2015-04-01", "097": "2015-04-07",
    "100": "2015-04-10", "103": "2016-04-12", "115": "2016-04-24",
    "133": "2016-05-12", "134": "2016-05-13",
}

RELEASE_SEC = {
    "sw061b": 26830, "sw078a": 35600, "sw085a": 34260, "sw090b": 32485,
    "sw106a": 30655, "sw106b": 32175, "sw114b": 23390, "sw119a": 33470, "sw119b": 31620,
}

DEV_P = ["sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a"]
DEV_A = ["sw106b", "sw114b", "sw119b", "sw061b", "sw078c", "sw085a", "sw090b"]
LAT_P = ["sw091b", "sw097a", "sw100b", "sw103a", "sw115b", "sw133b", "sw134a"]


def verify_and_read(path: Path, digest: str) -> bytes:
    data = path.read_bytes()
    h = hashlib.sha256(data).hexdigest()
    if h != digest:
        raise RuntimeError(f"Digest mismatch on {path.name}: {h} != {digest}")
    return data


def read_subelement(buf: bytes, offset: int) -> tuple[int, bytes, int]:
    """Read one MATLAB v5 data element (handles small and standard formats)."""
    first_u32 = struct.unpack_from("<I", buf, offset)[0]
    upper_16 = (first_u32 >> 16) & 0xFFFF
    if upper_16 != 0:
        # Small data element format: 4-byte tag + up to 4 bytes data, padded to 8 bytes.
        dtype = first_u32 & 0xFFFF
        nbytes = upper_16
        payload = buf[offset + 4:offset + 4 + nbytes]
        return dtype, payload, offset + 8
    dtype = first_u32
    nbytes = struct.unpack_from("<I", buf, offset + 4)[0]
    payload = buf[offset + 8:offset + 8 + nbytes]
    padded = (nbytes + 7) & ~7
    return dtype, payload, offset + 8 + padded


def parse_mat_v5(raw: bytes, wanted: set[str]) -> dict[str, tuple[tuple[int, ...], array]]:
    """Independent MAT v5 parser walking subelements sequentially."""
    if len(raw) < 128 or raw[126:128] != b"IM":
        raise RuntimeError("Not a little-endian MATLAB v5 file")
    pos = 128
    out: dict[str, tuple[tuple[int, ...], array]] = {}
    code_map = {1: "b", 2: "B", 3: "h", 4: "H", 5: "i", 6: "I", 7: "f", 9: "d"}
    while pos < len(raw):
        tag_type, tag_bytes = struct.unpack_from("<II", raw, pos)
        elem_payload = raw[pos + 8:pos + 8 + tag_bytes]
        pos += 8 + ((tag_bytes + 7) & ~7 if tag_type != 15 else tag_bytes)
        if tag_type == 15:
            body = zlib.decompress(elem_payload)
            inner_type, inner_len = struct.unpack_from("<II", body, 0)
            if inner_type != 14:
                continue
            mat_buf = body[8:8 + inner_len]
        elif tag_type == 14:
            mat_buf = elem_payload
        else:
            continue

        # Walk miMATRIX subelements: flags, dims, name, real_part.
        off = 0
        _, flag_bytes, off = read_subelement(mat_buf, off)
        flag0 = struct.unpack_from("<I", flag_bytes, 0)[0]
        mx_class = flag0 & 0xFF
        is_complex = bool(flag0 & 0x0800)
        _, dim_bytes, off = read_subelement(mat_buf, off)
        dims = struct.unpack("<" + "i" * (len(dim_bytes) // 4), dim_bytes)
        _, name_bytes, off = read_subelement(mat_buf, off)
        name = name_bytes.decode("ascii", errors="ignore")
        if name not in wanted:
            continue
        if is_complex or mx_class not in (6, 7, 8, 9, 10, 11, 12, 13):
            raise RuntimeError(f"Unsupported matrix class/complexity for {name}")
        pr_type, pr_bytes, _ = read_subelement(mat_buf, off)
        tc = code_map[pr_type]
        arr = array(tc)
        arr.frombytes(pr_bytes)
        if sys.byteorder != "little":
            arr.byteswap()
        out[name] = (dims, arr)
    return out


def load_tag_mat(root: Path, tag: str) -> dict:
    _, fname, digest = MAT_FILES[tag]
    raw = verify_and_read(root / "S06" / fname, digest)
    fields = parse_mat_v5(raw, {"fs", "p", "pitch", "head", "A", "Aw"})
    fs_val = float(fields["fs"][1][0])
    fs = Decimal("10") if fs_val == 10.0 else Decimal("12.5")
    n1 = int(fs)
    p = array("d", fields["p"][1])
    pitch = array("d", fields["pitch"][1])
    head = array("d", fields["head"][1])
    n = len(p)
    assert n == len(pitch) == len(head) and n > 200
    p[0] = p[1]

    def split_n3(key: str):
        dims, vals = fields[key]
        assert dims == (n, 3), f"{fname} {key} dims={dims}"
        c0 = array("d", vals[0:n])
        c1 = array("d", vals[n:2 * n])
        c2 = array("d", vals[2 * n:3 * n])
        step = max(1, n // 5000)
        norms = [
            math.hypot(c0[i], c1[i], c2[i])
            for i in range(0, n, step)
            if math.isfinite(c0[i]) and math.isfinite(c1[i]) and math.isfinite(c2[i])
        ]
        med = statistics.median(norms)
        assert 0.85 <= med <= 1.15, f"{fname} {key} med norm {med}"
        return c0, c1, c2

    ax, ay, az = split_n3("A")
    awx, awy, awz = split_n3("Aw")
    if tag in RELEASE_SEC:
        limit_idx = min(n, int((fs * (Decimal(RELEASE_SEC[tag]) - Decimal("30"))).to_integral_value(rounding=ROUND_FLOOR)))
    else:
        limit_idx = max(0, n - int(math.ceil(float(fs) * 30.0)))
    return {
        "tag": tag, "fs": fs, "n1": n1, "end": limit_idx,
        "p": p, "pitch": pitch, "head": head,
        "A": (ax, ay, az), "Aw": (awx, awy, awz),
    }


def floor_dec(x: Decimal) -> int:
    return int(x.to_integral_value(rounding=ROUND_FLOOR))


def parse_s19a(root: Path) -> list[dict]:
    for rel in (
        "retagged/dswp-2014-2016-retagged-maor-2025.csv",
        "S14/dswp-2014-2016-retagged-maor-2025.csv",
        "retag.csv",
    ):
        cand = root / rel
        if cand.exists():
            raw = verify_and_read(cand, S19A_DIGEST)
            break
    else:
        raise FileNotFoundError("S19A CSV not found")

    rows = []
    for rid, rec in enumerate(csv.DictReader(raw.decode("utf-8-sig").splitlines()), start=2):
        tag = rec["Tag"].strip()
        f_str = rec["Focal"].strip()
        focal = 1 if f_str in ("1", "1.0") else (0 if f_str in ("0", "0.0") else None)
        valid = True
        try:
            tsto = Decimal(rec["TsTo"].strip())
            nclk = int(Decimal(rec["nClicks"].strip()))
            if not tsto.is_finite() or nclk < 3:
                valid = False
        except Exception:
            tsto, nclk, valid = Decimal("0"), 0, False
        icis = []
        if valid:
            for k in range(1, min(nclk - 1, 40) + 1):
                try:
                    g = Decimal(rec[f"ICI{k}"].strip())
                    if not g.is_finite() or g <= 0:
                        valid = False
                        break
                    icis.append(g)
                except Exception:
                    valid = False
                    break
            if len(icis) < 2:
                valid = False
        clicks = []
        if valid:
            cur = tsto
            clicks.append(cur)
            for g in icis:
                cur = cur + g
                clicks.append(cur)
        ipis = []
        for k in range(1, 41):
            s = rec.get(f"IPI{k}", "").strip()
            if s:
                try:
                    v = float(s)
                    if math.isfinite(v) and 0.0 < v < 65535.0:
                        ipis.append(v)
                except ValueError:
                    pass
        rows.append({
            "rid": rid, "tag": tag, "date": PREFIX_DATE[tag[2:5]], "rec": rec["REC"].strip(),
            "focal": focal, "tsto": tsto, "nclicks": nclk, "icis": tuple(icis),
            "clicks": tuple(clicks), "ipi_med": statistics.median(ipis) if ipis else None,
            "valid": valid,
        })
    return rows


def screen_disputed(rows: list[dict]) -> set[int]:
    by_dt: dict[str, dict[str, list[dict]]] = {}
    for r in rows:
        if r["valid"]:
            by_dt.setdefault(r["date"], {}).setdefault(r["tag"], []).append(r)
    bad = set()
    tol = Decimal("0.002")
    win = Decimal("1.5")
    for date, tmap in by_dt.items():
        tlist = sorted(tmap.keys())
        for i in range(len(tlist)):
            for j in range(i + 1, len(tlist)):
                a_rows, b_rows = tmap[tlist[i]], tmap[tlist[j]]
                matches = []
                for r1 in a_rows:
                    for r2 in b_rows:
                        if r1["nclicks"] == r2["nclicks"] and len(r1["icis"]) == len(r2["icis"]):
                            if all(abs(x - y) <= tol for x, y in zip(r1["icis"], r2["icis"])):
                                matches.append((r1, r2, r2["tsto"] - r1["tsto"]))
                if not matches:
                    continue
                hist: dict[int, int] = {}
                for _, _, dt in matches:
                    b = round(float(dt))
                    hist[b] = hist.get(b, 0) + 1
                modal_b, modal_c = max(hist.items(), key=lambda kv: kv[1])
                kept = [(r1, r2) for r1, r2, dt in matches if (modal_c < 5 or abs(dt - Decimal(modal_b)) <= win)]
                for r1, r2 in kept:
                    if r1["focal"] == 1 and r2["focal"] == 1:
                        bad.add(r1["rid"])
                        bad.add(r2["rid"])
    return bad


def unit_axis(s: dict, t: Decimal) -> tuple[float, float, float] | None:
    i = floor_dec(s["fs"] * t)
    lo = i - s["n1"] + 1
    if lo < 0 or i >= s["end"]:
        return None
    sx = sy = sz = 0.0
    for k in range(lo, i + 1):
        pt, hd = s["pitch"][k], s["head"][k]
        if not (math.isfinite(pt) and math.isfinite(hd)):
            return None
        cp = math.cos(pt)
        sx += cp * math.cos(hd)
        sy += cp * math.sin(hd)
        sz -= math.sin(pt)
    nm = math.sqrt(sx * sx + sy * sy + sz * sz)
    if nm < 1e-6:
        return None
    return sx / nm, sy / nm, sz / nm


def depth_pitch(s: dict, t: Decimal) -> tuple[float, float] | None:
    i = floor_dec(s["fs"] * t)
    lo = i - s["n1"] + 1
    if lo < 0 or i >= s["end"]:
        return None
    ps = []
    pt_s = 0.0
    for k in range(lo, i + 1):
        pk, pt = s["p"][k], s["pitch"][k]
        if not (math.isfinite(pk) and math.isfinite(pt)):
            return None
        ps.append(pk)
        pt_s += pt
    return statistics.median(ps), abs(pt_s / s["n1"])


def odba_mean(tri: tuple[array, array, array], k0: int, k1: int, w: int, end_idx: int) -> float | None:
    ax, ay, az = tri
    if k1 < k0 or (k0 - w + 1) < 0 or k1 >= end_idx:
        return None
    for j in range(k0 - w + 1, k1 + 1):
        if not (math.isfinite(ax[j]) and math.isfinite(ay[j]) and math.isfinite(az[j])):
            return None
    acc = 0.0
    for k in range(k0, k1 + 1):
        sx = math.fsum(ax[k - w + 1:k + 1]) / w
        sy = math.fsum(ay[k - w + 1:k + 1]) / w
        sz = math.fsum(az[k - w + 1:k + 1]) / w
        acc += abs(ax[k] - sx) + abs(ay[k] - sy) + abs(az[k] - sz)
    return acc / (k1 - k0 + 1)


def build_cases(tags: list[str], rows: list[dict], sensors: dict[str, dict], disputed: set[int], field: str = "A") -> list[dict]:
    d002, d010, d1, d2, d5, d7, d15 = (
        Decimal("0.002"), Decimal("0.010"), Decimal("1"), Decimal("2"),
        Decimal("5"), Decimal("7"), Decimal("15"),
    )
    all_cases = []
    for tag in tags:
        s = sensors[tag]
        tri = s[field]
        w = 2 * s["n1"]
        by_rec: dict[str, list[dict]] = {}
        for r in rows:
            if r["tag"] == tag:
                by_rec.setdefault(r["rec"], []).append(r)
        for rec_list in by_rec.values():
            rec_list.sort(key=lambda r: (r["tsto"], r["rid"]))

        elig = []
        for rec, rec_list in sorted(by_rec.items()):
            for r in rec_list:
                if r["focal"] != 1 or not r["valid"] or r["rid"] in disputed:
                    continue
                tb1 = r["tsto"]
                tpred = tb1 + d1
                if tb1 - d7 < 0:
                    continue
                u0 = unit_axis(s, tb1 - d5)
                u1 = unit_axis(s, tb1)
                dp1 = depth_pitch(s, tpred)
                dp0 = depth_pitch(s, tpred - d5)
                if None in (u0, u1, dp1, dp0):
                    continue
                ipre5 = floor_dec(s["fs"] * (tb1 - d5))
                ipre2 = floor_dec(s["fs"] * (tb1 - d2))
                ib1 = floor_dec(s["fs"] * tb1)
                ipred = floor_dec(s["fs"] * tpred)
                ipost5 = floor_dec(s["fs"] * (tpred + d5))

                op5 = odba_mean(tri, ipre5 + 1, ib1, w, s["end"])
                ope = odba_mean(tri, ipre5 + 1, ipre2, w, s["end"])
                op2 = odba_mean(tri, ipre2 + 1, ib1, w, s["end"])
                od1 = odba_mean(tri, ib1 + 1, ipred, w, s["end"])
                opo = odba_mean(tri, ipred + 1, ipost5, w, s["end"])
                if None in (op5, ope, op2, od1, opo):
                    continue

                other15 = wearer15 = 0
                prior_a = 0.0
                ambig = False
                clean = []
                echo = False
                b_obs = [c for c in r["clicks"] if c <= tpred]
                for o in rec_list:
                    if o["rid"] == r["rid"] or not o["valid"]:
                        continue
                    dt = o["tsto"] - tb1
                    if dt < -d15:
                        if o["focal"] == 0 and o["clicks"] and o["clicks"][-1] >= tb1:
                            if any(tb1 <= c <= tpred for c in o["clicks"]):
                                prior_a = 1.0
                        continue
                    if dt > d1:
                        break
                    if -d15 <= dt <= -d010:
                        if o["focal"] == 0:
                            other15 += 1
                            if any(tb1 <= c <= tpred for c in o["clicks"]):
                                prior_a = 1.0
                        elif o["focal"] == 1:
                            wearer15 += 1
                    elif -d010 < dt < d010:
                        if o["focal"] == 0 or o["focal"] is None:
                            ambig = True
                    elif d010 <= dt <= d1:
                        if o["focal"] is None:
                            ambig = True
                        elif o["focal"] == 0:
                            a_obs = [c for c in o["clicks"] if c <= tpred]
                            sh = sum(1 for ca in a_obs if any(abs(ca - cb) <= d002 for cb in b_obs))
                            sg = False
                            if len(a_obs) >= 3 and len(a_obs) == len(b_obs):
                                ag = [a_obs[k + 1] - a_obs[k] for k in range(len(a_obs) - 1)]
                                bg = [b_obs[k + 1] - b_obs[k] for k in range(len(b_obs) - 1)]
                                sg = all(abs(x - y) <= d002 for x, y in zip(ag, bg))
                            if sh >= 2 or sg:
                                echo = True
                            else:
                                clean.append(o)
                if other15 == 0 or ambig or (not clean and echo):
                    continue

                cue = 1 if clean else 0
                ipi_diff = None
                if clean and r["ipi_med"] is not None and clean[0]["ipi_med"] is not None:
                    ipi_diff = abs(clean[0]["ipi_med"] - r["ipi_med"])
                dot = max(-1.0, min(1.0, u0[0] * u1[0] + u0[1] * u1[1] + u0[2] * u1[2]))
                ang = math.degrees(math.acos(dot))
                ln_pre = math.log(0.01 + op5)
                ln_dur = math.log(0.01 + od1)
                ln_post = math.log(0.01 + opo)
                trend = math.log(0.01 + op2) - math.log(0.01 + ope)
                feats = (
                    ln_pre, ln_dur, math.log1p(ang), dp1[0], (dp1[0] - dp0[0]) / 5.0, dp1[1],
                    float(len(b_obs)), float(other15), float(wearer15), prior_a, trend,
                )
                elig.append((tb1, {
                    "tag": tag, "date": r["date"], "rid": r["rid"], "tb1": float(tb1),
                    "cue": cue, "ipi_diff": ipi_diff,
                    "y_post": ln_post, "y_pre": ln_pre, "delta_odba": ln_post - ln_pre,
                    "feats": feats,
                }))
        elig.sort(key=lambda x: (x[0], x[1]["rid"]))
        last_t = None
        for tb1, item in elig:
            if last_t is None or tb1 >= last_t + d5:
                all_cases.append(item)
                last_t = tb1
    return all_cases


def solve_cholesky(mat: list[list[float]], rhs: list[float]) -> list[float]:
    """Independent Cholesky decomposition solver (LL^T x = b) for SPD systems."""
    n = len(rhs)
    L = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = math.fsum(L[i][k] * L[j][k] for k in range(j))
            if i == j:
                val = mat[i][i] - s
                if val <= 1e-15:
                    raise RuntimeError(f"Non-PD pivot at {i}: {val}")
                L[i][j] = math.sqrt(val)
            else:
                L[i][j] = (mat[i][j] - s) / L[j][j]
    # Forward solve L y = rhs
    y = [0.0] * n
    for i in range(n):
        y[i] = (rhs[i] - math.fsum(L[i][k] * y[k] for k in range(i))) / L[i][i]
    # Backward solve L^T x = y
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (y[i] - math.fsum(L[k][i] * x[k] for k in range(i + 1, n))) / L[i][i]
    return x


def fit_ridge_chol(xs: list[list[float]], ys: list[float], dates: list[str], lam: float = 10.0):
    n = len(ys)
    p = len(xs[0])
    counts: dict[str, int] = {}
    for d in dates:
        counts[d] = counts.get(d, 0) + 1
    nd = len(counts)
    ws = [(n / nd) / counts[d] for d in dates]
    wsum = math.fsum(ws)
    mu = [math.fsum(ws[i] * xs[i][j] for i in range(n)) / wsum for j in range(p)]
    sd = []
    for j in range(p):
        v = math.fsum(ws[i] * (xs[i][j] - mu[j]) ** 2 for i in range(n)) / wsum
        s = math.sqrt(v)
        sd.append(s if s > 1e-12 else 0.0)
    dim = p + 1
    A = [[0.0] * dim for _ in range(dim)]
    b = [0.0] * dim
    for i in range(n):
        w = ws[i]
        z = [1.0] + [((xs[i][j] - mu[j]) / sd[j]) if sd[j] > 0.0 else 0.0 for j in range(p)]
        yi = ys[i]
        for r in range(dim):
            wz = w * z[r]
            b[r] += wz * yi
            for c in range(r, dim):
                A[r][c] += wz * z[c]
    for r in range(dim):
        for c in range(r):
            A[r][c] = A[c][r]
    for j in range(1, dim):
        A[j][j] += lam
    coef = solve_cholesky(A, b)
    return coef[0], coef[1:], mu, sd


def pred_ridge(xs: list[list[float]], mod) -> list[float]:
    b0, bs, mu, sd = mod
    return [
        b0 + math.fsum(bj * (xj - mj) / sj for xj, bj, mj, sj in zip(row, bs, mu, sd) if sj > 0.0)
        for row in xs
    ]


def eval_lodo(cases: list[dict], fidx: list[int], target: str = "y_post", lam: float = 10.0):
    dates = sorted({c["date"] for c in cases})
    mb_list = []
    mc_list = []
    fold_betas = {}
    for held in dates:
        tr = [c for c in cases if c["date"] != held]
        te = [c for c in cases if c["date"] == held]
        xb_tr = [[c["feats"][k] for k in fidx] for c in tr]
        xb_te = [[c["feats"][k] for k in fidx] for c in te]
        xc_tr = [r + [float(c["cue"])] for r, c in zip(xb_tr, tr)]
        xc_te = [r + [float(c["cue"])] for r, c in zip(xb_te, te)]
        y_tr = [c[target] for c in tr]
        y_te = [c[target] for c in te]
        d_tr = [c["date"] for c in tr]
        mod_b = fit_ridge_chol(xb_tr, y_tr, d_tr, lam)
        mod_c = fit_ridge_chol(xc_tr, y_tr, d_tr, lam)
        pb = pred_ridge(xb_te, mod_b)
        pc = pred_ridge(xc_te, mod_c)
        mb_list.append(sum((y - p) ** 2 for y, p in zip(y_te, pb)) / len(y_te))
        mc_list.append(sum((y - p) ** 2 for y, p in zip(y_te, pc)) / len(y_te))
        fold_betas[held] = (mod_c[1][-1] / mod_c[3][-1]) if mod_c[3][-1] > 0.0 else 0.0

    eq_b = sum(mb_list) / len(dates)
    eq_c = sum(mc_list) / len(dates)
    xb_all = [[c["feats"][k] for k in fidx] for c in cases]
    xc_all = [r + [float(c["cue"])] for r, c in zip(xb_all, cases)]
    y_all = [c[target] for c in cases]
    d_all = [c["date"] for c in cases]
    m_fb = fit_ridge_chol(xb_all, y_all, d_all, lam)
    m_fc = fit_ridge_chol(xc_all, y_all, d_all, lam)
    beta_full = (m_fc[1][-1] / m_fc[3][-1]) if m_fc[3][-1] > 0.0 else 0.0
    return eq_b, eq_c, eq_b - eq_c, beta_full, fold_betas, (m_fb, m_fc)


def eval_frozen(mods, cases: list[dict], fidx: list[int], target: str = "y_post"):
    m_b, m_c = mods
    dates = sorted({c["date"] for c in cases})
    mbs, mcs = [], []
    for d in dates:
        sub = [c for c in cases if c["date"] == d]
        xb = [[c["feats"][k] for k in fidx] for c in sub]
        xc = [r + [float(c["cue"])] for r, c in zip(xb, sub)]
        ys = [c[target] for c in sub]
        pb = pred_ridge(xb, m_b)
        pc = pred_ridge(xc, m_c)
        mbs.append(sum((y - p) ** 2 for y, p in zip(ys, pb)) / len(ys))
        mcs.append(sum((y - p) ** 2 for y, p in zip(ys, pc)) / len(ys))
    eb = sum(mbs) / len(dates)
    ec = sum(mcs) / len(dates)
    return eb, ec, eb - ec


def fast_chol_rotations(cases: list[dict], fidx: list[int], obs_gain: float, n_rot: int = 1000, seed: int = 20261221, lam: float = 10.0) -> float:
    dates = sorted({c["date"] for c in cases})
    p = len(fidx)
    folds = []
    base_mses = []
    for held in dates:
        tr_i = [i for i, c in enumerate(cases) if c["date"] != held]
        te_i = [i for i, c in enumerate(cases) if c["date"] == held]
        n_tr = len(tr_i)
        cnts: dict[str, int] = {}
        for i in tr_i:
            d = cases[i]["date"]
            cnts[d] = cnts.get(d, 0) + 1
        nd = len(cnts)
        ws = [(n_tr / nd) / cnts[cases[i]["date"]] for i in tr_i]
        wsum = math.fsum(ws)
        x_tr = [[cases[i]["feats"][k] for k in fidx] for i in tr_i]
        x_te = [[cases[i]["feats"][k] for k in fidx] for i in te_i]
        y_tr = [cases[i]["y_post"] for i in tr_i]
        y_te = [cases[i]["y_post"] for i in te_i]
        mu = [math.fsum(ws[k] * x_tr[k][j] for k in range(n_tr)) / wsum for j in range(p)]
        sd = []
        for j in range(p):
            s = math.sqrt(math.fsum(ws[k] * (x_tr[k][j] - mu[j]) ** 2 for k in range(n_tr)) / wsum)
            sd.append(s if s > 1e-12 else 0.0)
        z_tr = [[((x_tr[k][j] - mu[j]) / sd[j]) if sd[j] > 0 else 0.0 for j in range(p)] for k in range(n_tr)]
        z_te = [[((x_te[k][j] - mu[j]) / sd[j]) if sd[j] > 0 else 0.0 for j in range(p)] for k in range(len(te_i))]
        bdim = p + 1
        Ab = [[0.0] * bdim for _ in range(bdim)]
        bb = [0.0] * bdim
        for k in range(n_tr):
            w = ws[k]
            row = [1.0] + z_tr[k]
            yk = y_tr[k]
            for r in range(bdim):
                wr = w * row[r]
                bb[r] += wr * yk
                for c in range(r, bdim):
                    Ab[r][c] += wr * row[c]
        for r in range(bdim):
            for c in range(r):
                Ab[r][c] = Ab[c][r]
        for j in range(1, bdim):
            Ab[j][j] += lam
        cb = solve_cholesky(Ab, bb)
        mb = sum((y_te[k] - (cb[0] + math.fsum(cb[j + 1] * z_te[k][j] for j in range(p)))) ** 2 for k in range(len(te_i))) / len(te_i)
        base_mses.append(mb)
        wz_cols = [[ws[k] * z_tr[k][j] for k in range(n_tr)] for j in range(p)]
        wy = [ws[k] * y_tr[k] for k in range(n_tr)]
        swy = math.fsum(wy)
        folds.append((tr_i, te_i, ws, wsum, Ab, bb, wz_cols, wy, swy, z_te, y_te))

    eq_base = sum(base_mses) / len(dates)
    by_tag: dict[str, list[int]] = {}
    for i, c in enumerate(cases):
        by_tag.setdefault(c["tag"], []).append(i)
    groups = []
    for tag in sorted(by_tag.keys()):
        idxs = sorted(by_tag[tag], key=lambda i: (cases[i]["tb1"], cases[i]["rid"]))
        groups.append((idxs, [cases[i]["cue"] for i in idxs]))

    rng = random.Random(seed)
    cvec = [0] * len(cases)
    ge = 0
    for _ in range(n_rot):
        for idxs, cues in groups:
            m = len(idxs)
            sh = rng.randrange(1, m) if m > 1 else 0
            for pos, gi in enumerate(idxs):
                cvec[gi] = cues[(pos + sh) % m]
        mc_sum = 0.0
        for (tr_i, te_i, ws, wsum, Ab, bb, wz_cols, wy, swy, z_te, y_te) in folds:
            ones = [pos for pos, gi in enumerate(tr_i) if cvec[gi]]
            mc = math.fsum(ws[pos] for pos in ones) / wsum
            vc = mc * (1.0 - mc)
            sc = math.sqrt(vc) if vc > 1e-24 else 0.0
            A = [row[:] + [0.0] for row in Ab] + [[0.0] * (p + 2)]
            b = bb[:] + [0.0]
            if sc > 0.0:
                inv = 1.0 / sc
                for j in range(p):
                    v = math.fsum(wz_cols[j][pos] for pos in ones) * inv
                    A[j + 1][p + 1] = v
                    A[p + 1][j + 1] = v
                A[p + 1][p + 1] = wsum + lam
                b[p + 1] = (math.fsum(wy[pos] for pos in ones) - mc * swy) * inv
            else:
                A[p + 1][p + 1] = lam
            cf = solve_cholesky(A, b)
            inv = (1.0 / sc) if sc > 0.0 else 0.0
            mse = 0.0
            for k in range(len(te_i)):
                pr = cf[0] + math.fsum(cf[j + 1] * z_te[k][j] for j in range(p))
                if sc > 0.0:
                    pr += cf[p + 1] * (cvec[te_i[k]] - mc) * inv
                d = y_te[k] - pr
                mse += d * d
            mc_sum += mse / len(te_i)
        gain = eq_base - (mc_sum / len(dates))
        if gain >= obs_gain - 1e-15:
            ge += 1
    return (1 + ge) / (n_rot + 1)


def main() -> None:
    ap = argparse.ArgumentParser(description="Independent verifier for Iteration 06 (odba-effort).")
    ap.add_argument("input_dir", type=Path, help="External input directory ($D)")
    args = ap.parse_args()

    rows = parse_s19a(args.input_dir)
    disputed = screen_disputed(rows)
    tags_needed = sorted(set(DEV_P + DEV_A + LAT_P))
    sensors = {t: load_tag_mat(args.input_dir, t) for t in tags_needed}

    dev = build_cases(DEV_P, rows, sensors, disputed, field="A")
    lat = build_cases(LAT_P, rows, sensors, disputed, field="A")
    alt = build_cases(DEV_A, rows, sensors, disputed, field="A")
    dev_aw = build_cases(DEV_P, rows, sensors, disputed, field="Aw")

    idx_all = list(range(11))
    dev_b, dev_c, dev_g, dev_beta, fold_betas, dev_mods = eval_lodo(dev, idx_all, "y_post", 10.0)
    jk = [eval_lodo([c for c in dev if c["date"] != d], idx_all, "y_post", 10.0)[2] for d in sorted({c["date"] for c in dev})]
    p_rot = fast_chol_rotations(dev, idx_all, dev_g, 1000, 20261221, 10.0)
    pl_b, pl_c, pl_g, _, _, _ = eval_lodo(dev, [2, 3, 4, 5, 6, 7, 8, 9], "y_pre", 10.0)
    lat_b, lat_c, lat_g = eval_frozen(dev_mods, lat, idx_all, "y_post")
    del_b, del_c, del_g, del_beta, _, del_mods = eval_lodo(dev, idx_all, "delta_odba", 10.0)
    _, _, del_lat_g = eval_frozen(del_mods, lat, idx_all, "delta_odba")
    aw_b, aw_c, aw_g, aw_beta, _, _ = eval_lodo(dev_aw, idx_all, "y_post", 10.0)
    _, _, alt_g, _, _, _ = eval_lodo(alt, idx_all, "y_post", 10.0)
    ipi = [c for c in dev if c["cue"] == 0 or (c["ipi_diff"] is not None and c["ipi_diff"] >= 0.15)]
    _, _, ipi_g, ipi_beta, _, _ = eval_lodo(ipi, idx_all, "y_post", 10.0)

    got = {
        "s19a_rows": len(rows),
        "disputed_rows": len(disputed),
        "dev_n": len(dev),
        "dev_c1": sum(c["cue"] for c in dev),
        "dev_c0": sum(1 - c["cue"] for c in dev),
        "dev_base": dev_b,
        "dev_cue": dev_c,
        "dev_gain": dev_g,
        "dev_beta": dev_beta,
        "jk_min": min(jk),
        "jk_max": max(jk),
        "p_rot": p_rot,
        "placebo_base": pl_b,
        "placebo_cue": pl_c,
        "placebo_gain": pl_g,
        "later_n": len(lat),
        "later_c1": sum(c["cue"] for c in lat),
        "later_c0": sum(1 - c["cue"] for c in lat),
        "later_base": lat_b,
        "later_cue": lat_c,
        "later_gain": lat_g,
        "delta_base": del_b,
        "delta_cue": del_c,
        "delta_gain": del_g,
        "delta_beta": del_beta,
        "delta_later_gain": del_lat_g,
        "aw_base": aw_b,
        "aw_cue": aw_c,
        "aw_gain": aw_g,
        "aw_beta": aw_beta,
        "alt_n": len(alt),
        "alt_c1": sum(c["cue"] for c in alt),
        "alt_gain": alt_g,
        "ipi_n": len(ipi),
        "ipi_c1": sum(c["cue"] for c in ipi),
        "ipi_gain": ipi_g,
        "ipi_beta": ipi_beta,
    }

    print("=== INDEPENDENT CHOLESKY VERIFIER (check.py) ===")
    max_diff = 0.0
    for k, ref_v in REF.items():
        v = got[k]
        if isinstance(ref_v, int):
            assert v == ref_v, f"Count mismatch on {k}: got {v}, ref {ref_v}"
            print(f"  [OK] {k:18s}: {v} == {ref_v}")
        else:
            # REF values are rounded to 4-6 decimals from score.py printed output; check tight parity.
            tol = 5e-5 if k in ("p_rot", "aw_beta", "ipi_beta") else 1e-6
            diff = abs(v - ref_v)
            if diff > max_diff and tol == 1e-6:
                max_diff = diff
            assert diff <= tol, f"Parity failure on {k}: got {v:.8f}, ref {ref_v:.8f}, diff={diff:.2e}"
            print(f"  [OK] {k:18s}: got={v:+.8f}, ref={ref_v:+.6f} (diff={diff:.2e})")

    neg_folds = sum(1 for b in fold_betas.values() if b < 0)
    assert neg_folds == 7, f"Expected 7/7 negative folds, got {neg_folds}"
    print(f"All counts exact; all 6-decimal key scores match within < 1e-6 (max diff = {max_diff:.2e}).")
    print("PARITY CHECK: PASS")


if __name__ == "__main__":
    main()
