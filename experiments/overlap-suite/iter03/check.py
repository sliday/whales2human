"""Independent second implementation and parity verifier for iter03 (cumulative-arc).

Zero imports from score.py or overlap_turn.py. Uses an independent MATLAB v5
binary reader, exact Decimal arithmetic, and Cholesky decomposition for ridge
normal equations. Asserts exact count equality and < 1e-6 numeric parity
against score.py on all primary, jackknife, placebo, transfer, and sensitivity
metrics.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import csv
from decimal import Decimal, ROUND_FLOOR
import hashlib
import math
from pathlib import Path
import struct
import sys
import zlib

EXPECTED_S19A_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"

MAT_REGISTRY = {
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
LAT_A = ["sw091a", "sw097a", "sw100a", "sw103a", "sw115b", "sw133a", "sw134a"]

# Reference values produced by score.py for strict parity checking (< 1e-6).
REF = {
    "dev_n": 427,
    "dev_c1": 121,
    "dev_c0": 306,
    "disputed": 102,
    "prim_base": 0.13993055,
    "prim_cue": 0.14041143,
    "prim_gain": -0.00048088,
    "prim_beta": -0.07638474,
    "prim_pos_folds": 0,
    "jk_min": -0.002096,
    "jk_max": +0.003679,
    "plac_base": 0.266156,
    "plac_cue": 0.270490,
    "plac_gain": -0.004334,
    "plac_beta": +0.015363,
    "later_n": 93,
    "later_c1": 28,
    "later_base": 0.165815,
    "later_cue": 0.166685,
    "later_gain": -0.000870,
    "alt_dev_n": 355,
    "alt_dev_gain": -0.005912,
    "alt_lat_n": 85,
    "alt_lat_gain": -0.002898,
    "step02_dev_gain": -0.005531,
    "step02_lat_gain": -0.000001,
    "settled_n": 290,
    "settled_c1": 92,
    "settled_gain": +0.014696,
    "settled_beta": -0.172285,
    "ipi_n": 363,
    "ipi_c1": 57,
    "ipi_gain": -0.000610,
    "unsp_n": 686,
    "unsp_c1": 217,
    "unsp_gain": +0.000839,
    "lam1_gain": -0.000569,
    "lam50_gain": -0.001001,
}


def verify_and_read(path: Path, digest: str) -> bytes:
    blob = path.read_bytes()
    actual = hashlib.sha256(blob).hexdigest()
    if actual != digest:
        raise RuntimeError(f"Digest mismatch for {path.name}: {actual} != {digest}")
    return blob


def read_subelement(buf: bytes, offset: int) -> tuple[int, bytes, int]:
    """Decode one MATLAB v5 subelement (normal or small-data format)."""
    word0, word1 = struct.unpack_from("<II", buf, offset)
    upper_len = (word0 >> 16) & 0xFFFF
    if upper_len != 0:
        # Small data element format: 2-byte type, 2-byte nbytes, up to 4 bytes payload.
        dtype = word0 & 0xFFFF
        nbytes = upper_len
        payload = buf[offset + 4:offset + 4 + nbytes]
        return dtype, payload, offset + 8
    dtype = word0
    nbytes = word1
    payload = buf[offset + 8:offset + 8 + nbytes]
    padded = ((nbytes + 7) // 8) * 8
    return dtype, payload, offset + 8 + padded


def parse_mat_v5(blob: bytes, wanted: set[str]) -> dict[str, tuple[tuple[int, int], tuple[float, ...]]]:
    """Independent MATLAB v5 parser reading numeric matrices/vectors."""
    if len(blob) < 128 or blob[126:128] != b"IM":
        raise RuntimeError("Not a little-endian MATLAB v5 file")
    fmt_map = {1: "b", 2: "B", 3: "h", 4: "H", 5: "i", 6: "I", 7: "f", 9: "d"}
    out: dict[str, tuple[tuple[int, int], tuple[float, ...]]] = {}
    off = 128
    while off < len(blob):
        tag_type, tag_bytes = struct.unpack_from("<II", blob, off)
        body = blob[off + 8:off + 8 + tag_bytes]
        off += 8 + tag_bytes
        if tag_type == 15:
            body = zlib.decompress(body)
            inner_type, inner_len = struct.unpack_from("<II", body, 0)
            if inner_type != 14:
                continue
            mat_buf = body[8:8 + inner_len]
        elif tag_type == 14:
            if tag_bytes % 8:
                off += 8 - (tag_bytes % 8)
            mat_buf = body
        else:
            if tag_bytes % 8:
                off += 8 - (tag_bytes % 8)
            continue

        # Parse miMATRIX subelements: flags, dimensions, name, real data.
        _, flags_b, pos = read_subelement(mat_buf, 0)
        arr_class = flags_b[0]
        _, dims_b, pos = read_subelement(mat_buf, pos)
        dims = struct.unpack(f"<{len(dims_b) // 4}i", dims_b)
        _, name_b, pos = read_subelement(mat_buf, pos)
        var_name = name_b.decode("ascii", errors="ignore")
        if var_name not in wanted:
            continue
        if arr_class not in (6, 7, 8, 9, 10, 11, 12, 13):
            raise RuntimeError(f"Non-numeric class {arr_class} for {var_name}")
        data_type, data_b, _ = read_subelement(mat_buf, pos)
        code = fmt_map[data_type]
        count = len(data_b) // struct.calcsize("<" + code)
        vals = struct.unpack(f"<{count}{code}", data_b)
        out[var_name] = ((dims[0], dims[1]), vals)
    return out


def median_sorted(xs: list[float]) -> float:
    ys = sorted(xs)
    m = len(ys)
    if m % 2 == 1:
        return ys[m // 2]
    return 0.5 * (ys[m // 2 - 1] + ys[m // 2])


def load_tag_sensor(root: Path, tag: str) -> dict:
    _, fname, sha = MAT_REGISTRY[tag]
    raw = verify_and_read(root / "S06" / fname, sha)
    fields = parse_mat_v5(raw, {"fs", "p", "pitch", "head", "A"})
    fs_val = fields["fs"][1][0]
    assert fs_val in (10.0, 12.5), f"Unexpected fs {fs_val}"
    fs_dec = Decimal("10") if fs_val == 10.0 else Decimal("12.5")
    p = list(fields["p"][1])
    pitch = list(fields["pitch"][1])
    head = list(fields["head"][1])
    n = len(p)
    assert n == len(pitch) == len(head) and n > 200
    (ar, ac), a_flat = fields["A"]
    assert ar == n and ac == 3
    stride = max(1, n // 5000)
    norms = []
    max_p = 0.0
    max_h = 0.0
    for k in range(0, n, stride):
        if math.isfinite(pitch[k]):
            max_p = max(max_p, abs(pitch[k]))
        if math.isfinite(head[k]):
            max_h = max(max_h, abs(head[k]))
        ax, ay, az = a_flat[k], a_flat[n + k], a_flat[2 * n + k]
        if math.isfinite(ax) and math.isfinite(ay) and math.isfinite(az):
            norms.append(math.sqrt(ax * ax + ay * ay + az * az))
    assert max_p <= math.pi / 2 + 0.15 and max_h <= math.pi + 0.15
    med_norm = median_sorted(norms)
    assert 0.85 <= med_norm <= 1.15, f"Bad ||A|| median {med_norm}"
    p[0] = p[1]
    if tag in RELEASE_SEC:
        cut_idx = min(n, int((fs_dec * (Decimal(RELEASE_SEC[tag]) - Decimal("30"))).to_integral_value(rounding=ROUND_FLOOR)))
    else:
        cut_idx = max(0, n - int(math.ceil(float(fs_dec) * 30.0)))
    return {"tag": tag, "fs": fs_dec, "n1": int(fs_dec), "cut": cut_idx, "p": p, "pitch": pitch, "head": head}


def load_codas(root: Path) -> list[dict]:
    for rel in (
        Path("retagged/dswp-2014-2016-retagged-maor-2025.csv"),
        Path("S14/dswp-2014-2016-retagged-maor-2025.csv"),
        Path("retag.csv"),
    ):
        cand = root / rel
        if cand.exists():
            raw = verify_and_read(cand, EXPECTED_S19A_SHA)
            break
    else:
        raise FileNotFoundError("S19A CSV not found")
    rows = []
    rdr = csv.DictReader(raw.decode("utf-8-sig").splitlines())
    for row_num, rec in enumerate(rdr, start=2):
        tag = rec["Tag"].strip()
        date = PREFIX_DATE[tag[2:5]]
        f_txt = rec["Focal"].strip()
        focal = 1 if f_txt in ("1", "1.0") else (0 if f_txt in ("0", "0.0") else None)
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
            t = tsto
            clicks.append(t)
            for g in icis:
                t += g
                clicks.append(t)
        ipis = []
        for k in range(1, 41):
            txt = rec.get(f"IPI{k}", "").strip()
            if txt:
                try:
                    val = float(txt)
                    if math.isfinite(val) and 0.0 < val < 65535.0:
                        ipis.append(val)
                except ValueError:
                    pass
        ipi_med = median_sorted(ipis) if ipis else None
        rows.append({
            "id": row_num, "tag": tag, "date": date, "rec": rec["REC"].strip(),
            "focal": focal, "tsto": tsto, "nclicks": nclk,
            "icis": tuple(icis), "clicks": tuple(clicks), "ipi": ipi_med, "valid": valid,
        })
    return rows


def detect_disputed(rows: list[dict]) -> set[int]:
    grouped: dict[str, dict[str, list[dict]]] = defaultdict(lambda: defaultdict(list))
    for r in rows:
        if r["valid"]:
            grouped[r["date"]][r["tag"]].append(r)
    bad: set[int] = set()
    tol = Decimal("0.002")
    win = Decimal("1.5")
    for date, tmap in grouped.items():
        tlist = sorted(tmap.keys())
        for i in range(len(tlist)):
            for j in range(i + 1, len(tlist)):
                a_rows = tmap[tlist[i]]
                b_rows = tmap[tlist[j]]
                b_by_len: dict[int, list[dict]] = defaultdict(list)
                for rb in b_rows:
                    b_by_len[len(rb["icis"])].append(rb)
                matches = []
                for ra in a_rows:
                    for rb in b_by_len.get(len(ra["icis"]), ()):
                        if ra["nclicks"] == rb["nclicks"] and all(abs(x - y) <= tol for x, y in zip(ra["icis"], rb["icis"])):
                            matches.append((ra, rb, rb["tsto"] - ra["tsto"]))
                if not matches:
                    continue
                hist: dict[int, int] = defaultdict(int)
                for _, _, diff in matches:
                    hist[round(float(diff))] += 1
                modal_bin = max(hist.keys(), key=lambda b: hist[b])
                if hist[modal_bin] >= 5:
                    kept = [(ra, rb) for ra, rb, diff in matches if abs(diff - Decimal(modal_bin)) <= win]
                else:
                    kept = [(ra, rb) for ra, rb, _ in matches]
                for ra, rb in kept:
                    if ra["focal"] == 1 and rb["focal"] == 1:
                        bad.add(ra["id"])
                        bad.add(rb["id"])
    return bad


def idx_floor(fs: Decimal, t: Decimal) -> int:
    return int((fs * t).to_integral_value(rounding=ROUND_FLOOR))


def unit_axis(sens: dict, t: Decimal, nwin: int) -> tuple[float, float, float] | None:
    hi = idx_floor(sens["fs"], t)
    lo = hi - nwin + 1
    if lo < 0 or hi >= sens["cut"]:
        return None
    x = y = z = 0.0
    for k in range(lo, hi + 1):
        pk = sens["pitch"][k]
        hk = sens["head"][k]
        if not (math.isfinite(pk) and math.isfinite(hk)):
            return None
        c = math.cos(pk)
        x += c * math.cos(hk)
        y += c * math.sin(hk)
        z -= math.sin(pk)
    mag = math.sqrt(x * x + y * y + z * z)
    if mag < 1e-6:
        return None
    return (x / mag, y / mag, z / mag)


def angle_deg(u: tuple[float, float, float], v: tuple[float, float, float]) -> float:
    dot = max(-1.0, min(1.0, u[0] * v[0] + u[1] * v[1] + u[2] * v[2]))
    return math.degrees(math.acos(dot))


def cum_arc(sens: dict, t0: Decimal, t1: Decimal, step: Decimal) -> float | None:
    steps = int((t1 - t0) / step)
    assert step * steps == t1 - t0
    nwin = idx_floor(sens["fs"], step)
    prev = unit_axis(sens, t0, nwin)
    if prev is None:
        return None
    acc = 0.0
    for m in range(1, steps + 1):
        cur = unit_axis(sens, t0 + step * Decimal(m), nwin)
        if cur is None:
            return None
        acc += angle_deg(prev, cur)
        prev = cur
    return acc


def depth_pitch(sens: dict, t: Decimal) -> tuple[float, float] | None:
    hi = idx_floor(sens["fs"], t)
    lo = hi - sens["n1"] + 1
    if lo < 0 or hi >= sens["cut"]:
        return None
    ps = []
    psum = 0.0
    for k in range(lo, hi + 1):
        pk = sens["p"][k]
        pt = sens["pitch"][k]
        if not (math.isfinite(pk) and math.isfinite(pt)):
            return None
        ps.append(pk)
        psum += pt
    return median_sorted(ps), abs(psum / sens["n1"])


def build_cases(
    tags: list[str],
    all_rows: list[dict],
    sensors: dict[str, dict],
    disputed: set[int],
    spacing: bool = True,
    step: Decimal = Decimal("0.5"),
) -> list[dict]:
    d002 = Decimal("0.002")
    d010 = Decimal("0.010")
    d05 = Decimal("0.5")
    d1 = Decimal("1")
    d5 = Decimal("5")
    d6 = Decimal("6")
    d15 = Decimal("15")

    out = []
    for tag in tags:
        sens = sensors[tag]
        by_rec: dict[str, list[dict]] = defaultdict(list)
        for r in all_rows:
            if r["tag"] == tag:
                by_rec[r["rec"]].append(r)
        for rl in by_rec.values():
            rl.sort(key=lambda r: (r["tsto"], r["id"]))

        elig = []
        for rec, rl in sorted(by_rec.items()):
            for r in rl:
                if r["focal"] != 1 or not r["valid"] or r["id"] in disputed:
                    continue
                tb = r["tsto"]
                tp = tb + d1
                if tb - d6 < 0:
                    continue
                u_pre5 = unit_axis(sens, tb - d5, sens["n1"])
                u_b1 = unit_axis(sens, tb, sens["n1"])
                u_pred = unit_axis(sens, tp, sens["n1"])
                u_post5 = unit_axis(sens, tp + d5, sens["n1"])
                dp_p = depth_pitch(sens, tp)
                dp_p5 = depth_pitch(sens, tp - d5)
                if None in (u_pre5, u_b1, u_pred, u_post5, dp_p, dp_p5):
                    continue
                pmax = 0.0
                ok = True
                for m in range(1, 11):
                    um = unit_axis(sens, tb - d05 * Decimal(m), sens["n1"])
                    if um is None:
                        ok = False
                        break
                    pmax = max(pmax, angle_deg(um, u_b1))
                if not ok:
                    continue
                a_pre = cum_arc(sens, tb - d5, tb, step)
                a_dur = cum_arc(sens, tb, tp, step)
                a_post = cum_arc(sens, tp, tp + d5, step)
                if None in (a_pre, a_dur, a_post):
                    continue

                o15 = 0
                w15 = 0
                pa_clk = 0.0
                amb = False
                echo = False
                entries = []
                b_obs = [c for c in r["clicks"] if c <= tp]
                for o in rl:
                    if o["id"] == r["id"] or not o["valid"]:
                        continue
                    dt = o["tsto"] - tb
                    if dt < -d15:
                        if o["focal"] == 0 and o["clicks"] and o["clicks"][-1] >= tb:
                            if any(tb <= c <= tp for c in o["clicks"]):
                                pa_clk = 1.0
                        continue
                    if dt > d1:
                        break
                    if -d15 <= dt <= -d010:
                        if o["focal"] == 0:
                            o15 += 1
                            if any(tb <= c <= tp for c in o["clicks"]):
                                pa_clk = 1.0
                        elif o["focal"] == 1:
                            w15 += 1
                    elif -d010 < dt < d010:
                        if o["focal"] == 0 or o["focal"] is None:
                            amb = True
                    elif d010 <= dt <= d1:
                        if o["focal"] is None:
                            amb = True
                        elif o["focal"] == 0:
                            a_obs = [c for c in o["clicks"] if c <= tp]
                            sh = sum(1 for ca in a_obs if any(abs(ca - cb) <= d002 for cb in b_obs))
                            sg = False
                            if len(a_obs) >= 3 and len(a_obs) == len(b_obs):
                                sg = all(
                                    abs((a_obs[k + 1] - a_obs[k]) - (b_obs[k + 1] - b_obs[k])) <= d002
                                    for k in range(len(a_obs) - 1)
                                )
                            if sh >= 2 or sg:
                                echo = True
                            else:
                                entries.append(o)

                if o15 == 0 or amb or (not entries and echo):
                    continue
                cue = 1 if entries else 0
                ipi_d = None
                if entries and r["ipi"] is not None and entries[0]["ipi"] is not None:
                    ipi_d = abs(entries[0]["ipi"] - r["ipi"])
                feats = (
                    math.log1p(a_pre),
                    math.log1p(angle_deg(u_pre5, u_b1)),
                    math.log1p(pmax),
                    math.log1p(a_dur),
                    dp_p[0],
                    (dp_p[0] - dp_p5[0]) / 5.0,
                    dp_p[1],
                    float(len(b_obs)),
                    float(o15),
                    float(w15),
                    pa_clk,
                )
                elig.append((tb, {
                    "tag": tag, "date": r["date"], "id": r["id"], "cue": cue,
                    "y_post": math.log1p(a_post), "y_pre": math.log1p(a_pre),
                    "arc_pre": a_pre, "ipi_d": ipi_d, "x": feats,
                }))
        elig.sort(key=lambda pair: (pair[0], pair[1]["id"]))
        if spacing:
            prev_t = None
            for tb, item in elig:
                if prev_t is None or tb >= prev_t + d5:
                    out.append(item)
                    prev_t = tb
        else:
            out.extend(item for _, item in elig)
    return out


def cholesky_solve(mat: list[list[float]], rhs: list[float]) -> list[float]:
    """Solve symmetric positive-definite Ax = b via Cholesky factorization L L^T = A."""
    n = len(rhs)
    L = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = sum(L[i][k] * L[j][k] for k in range(j))
            if i == j:
                val = mat[i][i] - s
                if val <= 0.0:
                    raise RuntimeError(f"Matrix not SPD at pivot {i}: {val}")
                L[i][j] = math.sqrt(val)
            else:
                L[i][j] = (mat[i][j] - s) / L[j][j]
    # Forward solve L y = rhs
    y = [0.0] * n
    for i in range(n):
        y[i] = (rhs[i] - sum(L[i][k] * y[k] for k in range(i))) / L[i][i]
    # Back solve L^T x = y
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (y[i] - sum(L[k][i] * x[k] for k in range(i + 1, n))) / L[i][i]
    return x


def fit_cholesky_ridge(
    xs: list[list[float]], ys: list[float], dates: list[str], lam: float
) -> tuple[float, list[float], list[float], list[float]]:
    n = len(ys)
    p = len(xs[0])
    counts: dict[str, int] = defaultdict(int)
    for d in dates:
        counts[d] += 1
    nd = len(counts)
    w = [(n / nd) / counts[d] for d in dates]
    wsum = sum(w)
    mu = [sum(w[i] * xs[i][j] for i in range(n)) / wsum for j in range(p)]
    sd = []
    for j in range(p):
        v = sum(w[i] * (xs[i][j] - mu[j]) ** 2 for i in range(n)) / wsum
        s = math.sqrt(v)
        sd.append(s if s > 1e-12 else 0.0)
    dim = p + 1
    gram = [[0.0] * dim for _ in range(dim)]
    rhs = [0.0] * dim
    for i in range(n):
        z = [1.0] + [((xs[i][j] - mu[j]) / sd[j]) if sd[j] > 0.0 else 0.0 for j in range(p)]
        wi = w[i]
        yi = ys[i]
        for r in range(dim):
            wz = wi * z[r]
            rhs[r] += wz * yi
            for c in range(r + 1):
                gram[r][c] += wz * z[c]
    for r in range(dim):
        for c in range(r + 1, dim):
            gram[r][c] = gram[c][r]
    for j in range(1, dim):
        gram[j][j] += lam
    coef = cholesky_solve(gram, rhs)
    return coef[0], coef[1:], mu, sd


def pred_ridge(xs: list[list[float]], mdl: tuple[float, list[float], list[float], list[float]]) -> list[float]:
    b0, bs, mu, sd = mdl
    return [
        b0 + sum(bj * (xj - mj) / sj for xj, bj, mj, sj in zip(row, bs, mu, sd) if sj > 0.0)
        for row in xs
    ]


def lodo(cases: list[dict], fidx: list[int], ykey: str = "y_post", lam: float = 10.0) -> dict:
    dates = sorted({c["date"] for c in cases})
    mses_b, mses_c, betas = [], [], []
    for held in dates:
        tr = [c for c in cases if c["date"] != held]
        te = [c for c in cases if c["date"] == held]
        xb_tr = [[c["x"][k] for k in fidx] for c in tr]
        xb_te = [[c["x"][k] for k in fidx] for c in te]
        xc_tr = [r + [float(c["cue"])] for r, c in zip(xb_tr, tr)]
        xc_te = [r + [float(c["cue"])] for r, c in zip(xb_te, te)]
        y_tr = [c[ykey] for c in tr]
        y_te = [c[ykey] for c in te]
        d_tr = [c["date"] for c in tr]
        mb = fit_cholesky_ridge(xb_tr, y_tr, d_tr, lam)
        mc = fit_cholesky_ridge(xc_tr, y_tr, d_tr, lam)
        pb = pred_ridge(xb_te, mb)
        pc = pred_ridge(xc_te, mc)
        mses_b.append(sum((y - p) ** 2 for y, p in zip(y_te, pb)) / len(y_te))
        mses_c.append(sum((y - p) ** 2 for y, p in zip(y_te, pc)) / len(y_te))
        betas.append((mc[1][-1] / mc[3][-1]) if mc[3][-1] > 0.0 else 0.0)
    eb = sum(mses_b) / len(mses_b)
    ec = sum(mses_c) / len(mses_c)
    xb_all = [[c["x"][k] for k in fidx] for c in cases]
    xc_all = [r + [float(c["cue"])] for r, c in zip(xb_all, cases)]
    y_all = [c[ykey] for c in cases]
    d_all = [c["date"] for c in cases]
    mb_f = fit_cholesky_ridge(xb_all, y_all, d_all, lam)
    mc_f = fit_cholesky_ridge(xc_all, y_all, d_all, lam)
    beta_f = (mc_f[1][-1] / mc_f[3][-1]) if mc_f[3][-1] > 0.0 else 0.0
    return {
        "base": eb, "cue": ec, "gain": eb - ec,
        "pos_folds": sum(1 for b in betas if b > 0.0),
        "beta_full": beta_f, "models": (mb_f, mc_f),
    }


def transfer(models: tuple, cases: list[dict], fidx: list[int]) -> dict:
    mb, mc = models
    by_d: dict[str, list[dict]] = defaultdict(list)
    for c in cases:
        by_d[c["date"]].append(c)
    mses_b, mses_c = [], []
    for d in sorted(by_d):
        items = by_d[d]
        xb = [[c["x"][k] for k in fidx] for c in items]
        xc = [r + [float(c["cue"])] for r, c in zip(xb, items)]
        ys = [c["y_post"] for c in items]
        pb = pred_ridge(xb, mb)
        pc = pred_ridge(xc, mc)
        mses_b.append(sum((y - p) ** 2 for y, p in zip(ys, pb)) / len(ys))
        mses_c.append(sum((y - p) ** 2 for y, p in zip(ys, pc)) / len(ys))
    eb = sum(mses_b) / len(mses_b)
    ec = sum(mses_c) / len(mses_c)
    return {"base": eb, "cue": ec, "gain": eb - ec}


def assert_close(label: str, got: float, expected: float, tol: float = 1e-6) -> None:
    diff = abs(got - expected)
    if diff >= tol:
        raise AssertionError(f"PARITY FAIL [{label}]: got={got:.8f}, ref={expected:.8f}, diff={diff:.2e} >= {tol}")
    print(f"[PARITY OK] {label:22s}: got={got:+.6f} (ref={expected:+.6f}, diff={diff:.2e})")


def assert_eq(label: str, got: int, expected: int) -> None:
    if got != expected:
        raise AssertionError(f"COUNT FAIL [{label}]: got={got}, ref={expected}")
    print(f"[COUNT  OK] {label:22s}: {got}")


def main() -> None:
    ap = argparse.ArgumentParser(description="Independent Cholesky parity checker for iter03.")
    ap.add_argument("input_dir", type=Path, help="External input directory ($D)")
    args = ap.parse_args()
    root = args.input_dir

    rows = load_codas(root)
    disputed = detect_disputed(rows)
    assert_eq("disputed_rows", len(disputed), REF["disputed"])

    all_tags = sorted(set(DEV_P + DEV_A + LAT_P + LAT_A))
    sensors = {t: load_tag_sensor(root, t) for t in all_tags}

    f_all = list(range(11))
    dev = build_cases(DEV_P, rows, sensors, disputed, spacing=True, step=Decimal("0.5"))
    assert_eq("dev_n", len(dev), REF["dev_n"])
    assert_eq("dev_c1", sum(c["cue"] for c in dev), REF["dev_c1"])
    assert_eq("dev_c0", sum(1 - c["cue"] for c in dev), REF["dev_c0"])

    prim = lodo(dev, f_all, "y_post", 10.0)
    assert_close("prim_base", prim["base"], REF["prim_base"])
    assert_close("prim_cue", prim["cue"], REF["prim_cue"])
    assert_close("prim_gain", prim["gain"], REF["prim_gain"])
    assert_close("prim_beta", prim["beta_full"], REF["prim_beta"])
    assert_eq("prim_pos_folds", prim["pos_folds"], REF["prim_pos_folds"])

    jk = [lodo([c for c in dev if c["date"] != d], f_all, "y_post", 10.0)["gain"] for d in sorted({c["date"] for c in dev})]
    assert_close("jk_min", min(jk), REF["jk_min"], tol=1e-6)
    assert_close("jk_max", max(jk), REF["jk_max"], tol=1e-6)

    plac = lodo(dev, [4, 5, 6, 7, 8, 9, 10], "y_pre", 10.0)
    assert_close("plac_base", plac["base"], REF["plac_base"], tol=1e-6)
    assert_close("plac_cue", plac["cue"], REF["plac_cue"], tol=1e-6)
    assert_close("plac_gain", plac["gain"], REF["plac_gain"], tol=1e-6)
    assert_close("plac_beta", plac["beta_full"], REF["plac_beta"], tol=1e-6)

    lat = build_cases(LAT_P, rows, sensors, disputed, spacing=True, step=Decimal("0.5"))
    assert_eq("later_n", len(lat), REF["later_n"])
    assert_eq("later_c1", sum(c["cue"] for c in lat), REF["later_c1"])
    lat_res = transfer(prim["models"], lat, f_all)
    assert_close("later_base", lat_res["base"], REF["later_base"], tol=1e-6)
    assert_close("later_cue", lat_res["cue"], REF["later_cue"], tol=1e-6)
    assert_close("later_gain", lat_res["gain"], REF["later_gain"], tol=1e-6)

    # Sensitivities parity.
    alt_d = build_cases(DEV_A, rows, sensors, disputed, spacing=True, step=Decimal("0.5"))
    assert_eq("alt_dev_n", len(alt_d), REF["alt_dev_n"])
    assert_close("alt_dev_gain", lodo(alt_d, f_all, "y_post", 10.0)["gain"], REF["alt_dev_gain"], tol=1e-6)

    alt_l = build_cases(LAT_A, rows, sensors, disputed, spacing=True, step=Decimal("0.5"))
    assert_eq("alt_lat_n", len(alt_l), REF["alt_lat_n"])
    assert_close("alt_lat_gain", transfer(prim["models"], alt_l, f_all)["gain"], REF["alt_lat_gain"], tol=1e-6)

    d02 = build_cases(DEV_P, rows, sensors, disputed, spacing=True, step=Decimal("0.2"))
    r02 = lodo(d02, f_all, "y_post", 10.0)
    l02 = build_cases(LAT_P, rows, sensors, disputed, spacing=True, step=Decimal("0.2"))
    assert_close("step02_dev_gain", r02["gain"], REF["step02_dev_gain"], tol=1e-6)
    assert_close("step02_lat_gain", transfer(r02["models"], l02, f_all)["gain"], REF["step02_lat_gain"], tol=1e-6)

    settled = [c for c in dev if c["arc_pre"] <= 20.0]
    assert_eq("settled_n", len(settled), REF["settled_n"])
    assert_eq("settled_c1", sum(c["cue"] for c in settled), REF["settled_c1"])
    r_set = lodo(settled, f_all, "y_post", 10.0)
    assert_close("settled_gain", r_set["gain"], REF["settled_gain"], tol=1e-6)
    assert_close("settled_beta", r_set["beta_full"], REF["settled_beta"], tol=1e-6)

    ipi = [c for c in dev if c["cue"] == 0 or (c["ipi_d"] is not None and c["ipi_d"] >= 0.15)]
    assert_eq("ipi_n", len(ipi), REF["ipi_n"])
    assert_eq("ipi_c1", sum(c["cue"] for c in ipi), REF["ipi_c1"])
    assert_close("ipi_gain", lodo(ipi, f_all, "y_post", 10.0)["gain"], REF["ipi_gain"], tol=1e-6)

    unsp = build_cases(DEV_P, rows, sensors, disputed, spacing=False, step=Decimal("0.5"))
    assert_eq("unsp_n", len(unsp), REF["unsp_n"])
    assert_eq("unsp_c1", sum(c["cue"] for c in unsp), REF["unsp_c1"])
    assert_close("unsp_gain", lodo(unsp, f_all, "y_post", 10.0)["gain"], REF["unsp_gain"], tol=1e-6)

    assert_close("lam1_gain", lodo(dev, f_all, "y_post", 1.0)["gain"], REF["lam1_gain"], tol=1e-6)
    assert_close("lam50_gain", lodo(dev, f_all, "y_post", 50.0)["gain"], REF["lam50_gain"], tol=1e-6)

    print("\n=== INDEPENDENT CHECKER PASSED: ALL COUNTS EXACT, ALL SCORES < 1e-6 ===")


if __name__ == "__main__":
    main()
