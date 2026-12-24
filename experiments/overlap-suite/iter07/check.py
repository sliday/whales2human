"""Independent second implementation for Iteration 07 (vertical-shift).

Zero imports from score.py or overlap_turn.py. Uses an independent MATLAB v5
binary reader, exact Decimal arithmetic for all coda timestamps and window
comparisons, and Cholesky factorization (LL^T) with forward/back substitution
for ridge regression. Asserts exact parity (< 1e-6) against score.py outputs.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal
import hashlib
import math
from pathlib import Path
import struct
import sys
import zlib

EXPECTED_S19A_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
EXPECTED_S01_SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"

S06_MANIFEST = {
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

RELEASE_CUTOFFS = {
    "sw061b": 26830, "sw078a": 35600, "sw085a": 34260, "sw090b": 32485,
    "sw106a": 30655, "sw106b": 32175, "sw114b": 23390, "sw119a": 33470, "sw119b": 31620,
}

DEV_PRIM = ["sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a"]
DEV_ALT = ["sw106b", "sw114b", "sw119b", "sw061b", "sw078c", "sw085a", "sw090b"]
LAT_PRIM = ["sw091b", "sw097a", "sw100b", "sw103a", "sw115b", "sw133b", "sw134a"]
LAT_ALT = ["sw091a", "sw097a", "sw100a", "sw103a", "sw115b", "sw133a", "sw134a"]


def verify_and_read(path: Path, digest: str) -> bytes:
    blob = path.read_bytes()
    actual = hashlib.sha256(blob).hexdigest()
    if actual != digest:
        raise RuntimeError(f"Digest check failed for {path.name}: {actual}")
    return blob


def read_subelement(buf: bytes, offset: int) -> tuple[int, bytes, int]:
    """Read one MATLAB v5 data element (handles small-data-element format)."""
    first_u32 = struct.unpack_from("<I", buf, offset)[0]
    upper_bytes = (first_u32 >> 16) & 0xFFFF
    if upper_bytes != 0:
        dtype = first_u32 & 0xFFFF
        nbytes = upper_bytes
        payload = buf[offset + 4:offset + 4 + nbytes]
        return dtype, payload, offset + 8
    dtype = first_u32
    nbytes = struct.unpack_from("<I", buf, offset + 4)[0]
    payload = buf[offset + 8:offset + 8 + nbytes]
    padded = 8 * ((nbytes + 7) // 8)
    return dtype, payload, offset + 8 + padded


def parse_mat_v5(blob: bytes, want: set[str]) -> dict[str, tuple[tuple[int, int], list[float]]]:
    """Independent MATLAB v5 parser decoding subelements sequentially."""
    if len(blob) < 128 or blob[126:128] != b"IM":
        raise RuntimeError("Invalid MAT v5 header (expected little-endian 'IM')")
    out: dict[str, tuple[tuple[int, int], list[float]]] = {}
    fmt_map = {1: "b", 2: "B", 3: "h", 4: "H", 5: "i", 6: "I", 7: "f", 9: "d"}
    pos = 128
    while pos < len(blob):
        tag_type, tag_bytes = struct.unpack_from("<II", blob, pos)
        elem_data = blob[pos + 8:pos + 8 + tag_bytes]
        pos += 8 + 8 * ((tag_bytes + 7) // 8) if tag_type != 15 else 8 + tag_bytes
        if tag_type == 15:
            elem = zlib.decompress(elem_data)
            inner_type, inner_len = struct.unpack_from("<II", elem, 0)
            if inner_type != 14:
                continue
            mat_body = elem[8:8 + inner_len]
        elif tag_type == 14:
            mat_body = elem_data
        else:
            continue

        # Inside miMATRIX: array flags, dimensions, array name, real part.
        off = 0
        _, _flags, off = read_subelement(mat_body, off)
        _, dim_bytes, off = read_subelement(mat_body, off)
        dims = struct.unpack("<" + "i" * (len(dim_bytes) // 4), dim_bytes)
        _, name_bytes, off = read_subelement(mat_body, off)
        var_name = name_bytes.decode("ascii", errors="ignore")
        if var_name not in want:
            continue
        real_type, real_bytes, _ = read_subelement(mat_body, off)
        code = fmt_map[real_type]
        count = len(real_bytes) // struct.calcsize("<" + code)
        vals = list(struct.unpack("<" + code * count, real_bytes))
        out[var_name] = ((dims[0], dims[1]), [float(v) for v in vals])
    return out


def load_tag_mat(root: Path, tag: str) -> dict:
    _, fname, sha = S06_MANIFEST[tag]
    blob = verify_and_read(root / "S06" / fname, sha)
    fields = parse_mat_v5(blob, {"fs", "p", "pitch", "head", "A"})
    fs_val = fields["fs"][1][0]
    if fs_val not in (10.0, 12.5):
        raise RuntimeError(f"{tag}: bad fs={fs_val}")
    fs_dec = Decimal("10") if fs_val == 10.0 else Decimal("12.5")
    n1 = int(fs_dec)

    p = fields["p"][1]
    pitch = fields["pitch"][1]
    head = fields["head"][1]
    n = len(p)
    assert n == len(pitch) == len(head) and n > 200

    # Radians check.
    assert max(abs(x) for x in pitch[::max(1, n // 4000)] if math.isfinite(x)) <= math.pi / 2 + 0.15
    assert max(abs(x) for x in head[::max(1, n // 4000)] if math.isfinite(x)) <= math.pi + 0.15

    # Accelerometer column-major N x 3 norm check.
    a_dims, a_flat = fields["A"]
    assert a_dims == (n, 3), f"{tag}: A shape {a_dims}"
    stride = max(1, n // 8000)
    norms = []
    for k in range(0, n, stride):
        ax, ay, az = a_flat[k], a_flat[n + k], a_flat[2 * n + k]
        if math.isfinite(ax) and math.isfinite(ay) and math.isfinite(az):
            norms.append(math.hypot(ax, ay, az))
    norms.sort()
    med_a = norms[len(norms) // 2]
    assert 0.85 <= med_a <= 1.15, f"{tag}: median(||A||)={med_a}"

    p[0] = p[1]
    if tag in RELEASE_CUTOFFS:
        end_idx = min(n, math.floor(fs_dec * (Decimal(RELEASE_CUTOFFS[tag]) - Decimal("30"))))
    else:
        end_idx = max(0, n - math.ceil(fs_val * 30.0))
    return {"tag": tag, "fs": fs_dec, "n1": n1, "end_idx": end_idx, "p": p, "pitch": pitch, "head": head}


def median_exact(vals: list[float]) -> float:
    s = sorted(vals)
    m = len(s)
    mid = m // 2
    if m % 2 == 1:
        return s[mid]
    return 0.5 * (s[mid - 1] + s[mid])


def load_codas(root: Path) -> list[dict]:
    for rel in (
        Path("retagged/dswp-2014-2016-retagged-maor-2025.csv"),
        Path("S14/dswp-2014-2016-retagged-maor-2025.csv"),
        Path("retag.csv"),
    ):
        cand = root / rel
        if cand.exists():
            path = cand
            break
    else:
        raise FileNotFoundError("Missing S19A CSV")
    raw = verify_and_read(path, EXPECTED_S19A_SHA)
    rows = []
    for line_no, rec in enumerate(csv.DictReader(raw.decode("utf-8-sig").splitlines()), start=2):
        tag = rec["Tag"].strip()
        date = PREFIX_DATE[tag[2:5]]
        f_txt = rec["Focal"].strip()
        focal = 1 if f_txt in ("1", "1.0") else (0 if f_txt in ("0", "0.0") else None)
        valid = True
        try:
            tsto = Decimal(rec["TsTo"].strip())
            ncl = int(Decimal(rec["nClicks"].strip()))
            if not tsto.is_finite() or ncl < 3:
                valid = False
        except Exception:
            tsto, ncl, valid = Decimal("0"), 0, False
        icis = []
        if valid:
            for k in range(1, min(ncl - 1, 40) + 1):
                try:
                    g = Decimal(rec[f"ICI{k}"].strip())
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
            acc = tsto
            clicks.append(acc)
            for g in icis:
                acc += g
                clicks.append(acc)
        ipis = []
        for k in range(1, 41):
            v_txt = rec.get(f"IPI{k}", "").strip()
            if v_txt:
                try:
                    v = float(v_txt)
                    if math.isfinite(v) and 0.0 < v < 65535.0:
                        ipis.append(v)
                except ValueError:
                    pass
        ipi_med = median_exact(ipis) if ipis else None
        rows.append({
            "row_id": line_no, "tag": tag, "date": date, "rec": rec["REC"].strip(),
            "focal": focal, "tsto": tsto, "nclicks": ncl,
            "icis": tuple(icis), "clicks": tuple(clicks), "ipi_med": ipi_med, "valid": valid,
        })
    return rows


def screen_disputes(rows: list[dict]) -> set[int]:
    grouped: dict[str, dict[str, list[dict]]] = defaultdict(lambda: defaultdict(list))
    for r in rows:
        if r["valid"]:
            grouped[r["date"]][r["tag"]].append(r)
    disputed = set()
    tol = Decimal("0.002")
    win = Decimal("1.5")
    for date, tmap in sorted(grouped.items()):
        tlist = sorted(tmap.keys())
        for i in range(len(tlist)):
            for j in range(i + 1, len(tlist)):
                a_rows = tmap[tlist[i]]
                b_rows = tmap[tlist[j]]
                b_by_m = defaultdict(list)
                for rb in b_rows:
                    b_by_m[(rb["nclicks"], len(rb["icis"]))].append(rb)
                matches = []
                for ra in a_rows:
                    key = (ra["nclicks"], len(ra["icis"]))
                    for rb in b_by_m.get(key, ()):
                        if all(abs(x - y) <= tol for x, y in zip(ra["icis"], rb["icis"])):
                            matches.append((ra, rb, rb["tsto"] - ra["tsto"]))
                if not matches:
                    continue
                hist = Counter(round(float(dt)) for _, _, dt in matches)
                mode_bin, mode_cnt = hist.most_common(1)[0]
                if mode_cnt >= 5:
                    kept = [(ra, rb) for ra, rb, dt in matches if abs(dt - Decimal(mode_bin)) <= win]
                else:
                    kept = [(ra, rb) for ra, rb, _ in matches]
                for ra, rb in kept:
                    if ra["focal"] == 1 and rb["focal"] == 1:
                        disputed.add(ra["row_id"])
                        disputed.add(rb["row_id"])
    return disputed


def get_depth(s: dict, t: Decimal) -> float:
    idx = math.floor(s["fs"] * t)
    return median_exact(s["p"][idx - s["n1"] + 1:idx + 1])


def get_pitch_mean(s: dict, t: Decimal) -> float:
    idx = math.floor(s["fs"] * t)
    sl = s["pitch"][idx - s["n1"] + 1:idx + 1]
    return math.fsum(sl) / s["n1"]


def get_axis(s: dict, t: Decimal) -> tuple[float, float, float] | None:
    idx = math.floor(s["fs"] * t)
    sx = sy = sz = 0.0
    for k in range(idx - s["n1"] + 1, idx + 1):
        pt = s["pitch"][k]
        hd = s["head"][k]
        cp = math.cos(pt)
        sx += cp * math.cos(hd)
        sy += cp * math.sin(hd)
        sz -= math.sin(pt)
    nm = math.sqrt(sx * sx + sy * sy + sz * sz)
    if nm < 1e-6:
        return None
    return (sx / nm, sy / nm, sz / nm)


def extract_cases(tag: str, rows: list[dict], sensor: dict, disputed: set[int], space_10s: bool = True) -> tuple[list[dict], Counter]:
    t_rows = [r for r in rows if r["tag"] == tag]
    recs = defaultdict(list)
    for r in t_rows:
        recs[r["rec"]].append(r)
    for lst in recs.values():
        lst.sort(key=lambda r: (r["tsto"], r["row_id"]))

    D = Decimal
    d002, d010, d1, d5, d10, d11, d15 = D("0.002"), D("0.010"), D("1"), D("5"), D("10"), D("11"), D("15")
    cnt = Counter()
    cnt["all"] = len(t_rows)
    eligs = []

    for rec, lst in sorted(recs.items()):
        for r in lst:
            if r["focal"] != 1:
                continue
            cnt["wearer"] += 1
            if not r["valid"]:
                cnt["short"] += 1
                continue
            if r["row_id"] in disputed:
                cnt["disp"] += 1
                continue
            tb1 = r["tsto"]
            tpred = tb1 + d1
            if tb1 - d11 < 0:
                cnt["cov"] += 1
                continue
            i_lo = math.floor(sensor["fs"] * (tb1 - d11))
            i_hi = math.floor(sensor["fs"] * (tpred + d10))
            if i_lo < 0 or i_hi >= sensor["end_idx"]:
                cnt["cov"] += 1
                continue
            ok = True
            for k in range(i_lo, i_hi + 1):
                if not (math.isfinite(sensor["p"][k]) and math.isfinite(sensor["pitch"][k]) and math.isfinite(sensor["head"][k])):
                    ok = False
                    break
            if not ok:
                cnt["cov"] += 1
                continue
            u_m5 = get_axis(sensor, tb1 - d5)
            u_0 = get_axis(sensor, tb1)
            if u_m5 is None or u_0 is None:
                cnt["cov"] += 1
                continue

            other_15 = 0
            wearer_15 = 0
            prior_a_click = 0.0
            ambig = False
            clean = []
            echo_flag = False
            b_obs = [c for c in r["clicks"] if c <= tpred]

            for o in lst:
                if o["row_id"] == r["row_id"] or not o["valid"]:
                    continue
                dt = o["tsto"] - tb1
                if dt < -d15:
                    if o["focal"] == 0 and o["clicks"] and o["clicks"][-1] >= tb1:
                        if any(tb1 <= c <= tpred for c in o["clicks"]):
                            prior_a_click = 1.0
                    continue
                if dt > d1:
                    break
                if -d15 <= dt <= -d010:
                    if o["focal"] == 0:
                        other_15 += 1
                        if any(tb1 <= c <= tpred for c in o["clicks"]):
                            prior_a_click = 1.0
                    elif o["focal"] == 1:
                        wearer_15 += 1
                elif -d010 < dt < d010:
                    if o["focal"] == 0 or o["focal"] is None:
                        ambig = True
                elif d010 <= dt <= d1:
                    if o["focal"] is None:
                        ambig = True
                    elif o["focal"] == 0:
                        a_obs = [c for c in o["clicks"] if c <= tpred]
                        n_shared = sum(1 for ca in a_obs if any(abs(ca - cb) <= d002 for cb in b_obs))
                        same_g = False
                        if len(a_obs) >= 3 and len(a_obs) == len(b_obs):
                            ag = [a_obs[i + 1] - a_obs[i] for i in range(len(a_obs) - 1)]
                            bg = [b_obs[i + 1] - b_obs[i] for i in range(len(b_obs) - 1)]
                            same_g = all(abs(x - y) <= d002 for x, y in zip(ag, bg))
                        if n_shared >= 2 or same_g:
                            echo_flag = True
                        else:
                            clean.append(o)

            if other_15 == 0:
                cnt["noex"] += 1
                continue
            if ambig or (not clean and echo_flag):
                cnt["amb"] += 1
                continue

            cue = 1 if clean else 0
            ipi_diff = None
            if clean and r["ipi_med"] is not None and clean[0]["ipi_med"] is not None:
                ipi_diff = abs(clean[0]["ipi_med"] - r["ipi_med"])

            d_m10 = get_depth(sensor, tb1 - d10)
            d_m5 = get_depth(sensor, tb1 - d5)
            d_b1 = get_depth(sensor, tb1)
            d_pm5 = get_depth(sensor, tpred - d5)
            d_p = get_depth(sensor, tpred)
            d_p10 = get_depth(sensor, tpred + d10)

            vs5 = (d_p - d_pm5) / 5.0
            vs10 = (d_b1 - d_m10) / 10.0
            vs1 = d_p - d_b1
            mpitch = get_pitch_mean(sensor, tpred)
            apitch = abs(mpitch)
            dot = max(-1.0, min(1.0, u_m5[0] * u_0[0] + u_m5[1] * u_0[1] + u_m5[2] * u_0[2]))
            pturn = math.log1p(math.degrees(math.acos(dot)))

            y_dz = d_p10 - d_p
            y_dv = math.log(0.05 + abs((y_dz / 10.0) - vs5))
            y_dz_pre = d_b1 - d_m10
            y_dv_pre = math.log(0.05 + abs(((d_b1 - d_m5) / 5.0) - ((d_m5 - d_m10) / 5.0)))

            eligs.append((tb1, r["row_id"], {
                "tag": tag, "date": r["date"], "row_id": r["row_id"], "tb1_dec": tb1,
                "cue": cue, "ipi_diff": ipi_diff,
                "y_dz": y_dz, "y_dv": y_dv, "y_dz_pre": y_dz_pre, "y_dv_pre": y_dv_pre,
                "x": [
                    d_p, vs5, vs10, vs1, mpitch, apitch, pturn,
                    float(len(b_obs)), float(other_15), float(wearer_15), prior_a_click,
                ],
            }))

    eligs.sort(key=lambda z: (z[0], z[1]))
    if not space_10s:
        cnt["kept"] = len(eligs)
        return [z[2] for z in eligs], cnt

    out = []
    prev_t: Decimal | None = None
    for tb1, _, item in eligs:
        if prev_t is None or tb1 >= prev_t + d10:
            out.append(item)
            prev_t = tb1
        else:
            cnt["spac"] += 1
    # Verify exact non-overlapping 10 s spacing invariant.
    for i in range(1, len(out)):
        assert out[i]["tb1_dec"] - out[i - 1]["tb1_dec"] >= d10
    cnt["kept"] = len(out)
    return out, cnt


def cholesky_solve(a: list[list[float]], b: list[float]) -> list[float]:
    """Independent SPD linear solver via Cholesky factorization A = L L^T."""
    n = len(b)
    L = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = math.fsum(L[i][k] * L[j][k] for k in range(j))
            if i == j:
                val = a[i][i] - s
                if val <= 0.0:
                    raise RuntimeError(f"Matrix not SPD at diag {i}: {val}")
                L[i][j] = math.sqrt(val)
            else:
                L[i][j] = (a[i][j] - s) / L[j][j]
    # Forward solve L y = b.
    y = [0.0] * n
    for i in range(n):
        y[i] = (b[i] - math.fsum(L[i][k] * y[k] for k in range(i))) / L[i][i]
    # Backward solve L^T x = y.
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (y[i] - math.fsum(L[k][i] * x[k] for k in range(i + 1, n))) / L[i][i]
    # Verify residual accuracy.
    max_res = max(abs(math.fsum(a[i][j] * x[j] for j in range(n)) - b[i]) for i in range(n))
    assert max_res < 1e-9, f"Cholesky residual too large: {max_res}"
    return x


def fit_ridge_chol(xs: list[list[float]], ys: list[float], dates: list[str], lam: float = 10.0) -> dict:
    n = len(ys)
    p = len(xs[0])
    dc = Counter(dates)
    nd = len(dc)
    ws = [(n / nd) / dc[d] for d in dates]
    wsum = math.fsum(ws)
    mu = [math.fsum(ws[i] * xs[i][j] for i in range(n)) / wsum for j in range(p)]
    sd = []
    for j in range(p):
        v = math.fsum(ws[i] * (xs[i][j] - mu[j]) ** 2 for i in range(n)) / wsum
        s = math.sqrt(v)
        sd.append(s if s > 1e-12 else 0.0)
    dim = p + 1
    gram = [[0.0] * dim for _ in range(dim)]
    rhs = [0.0] * dim
    for i in range(n):
        wi = ws[i]
        zi = [1.0] + [((xs[i][j] - mu[j]) / sd[j]) if sd[j] > 0.0 else 0.0 for j in range(p)]
        yi = ys[i]
        for r in range(dim):
            wzr = wi * zi[r]
            rhs[r] += wzr * yi
            for c in range(dim):
                gram[r][c] += wzr * zi[c]
    for j in range(1, dim):
        gram[j][j] += lam
    coef = cholesky_solve(gram, rhs)
    return {"b0": coef[0], "b": coef[1:], "mu": mu, "sd": sd}


def pred_ridge_chol(xs: list[list[float]], m: dict) -> list[float]:
    return [
        m["b0"] + math.fsum(
            bj * (xj - mj) / sj for xj, bj, mj, sj in zip(row, m["b"], m["mu"], m["sd"]) if sj > 0.0
        )
        for row in xs
    ]


def lodo_chol(cases: list[dict], feat_idx: list[int], y_key: str, lam: float = 10.0) -> dict:
    by_d = defaultdict(list)
    for c in cases:
        by_d[c["date"]].append(c)
    dates = sorted(by_d.keys())
    per_d = {}
    for held in dates:
        tr = [c for c in cases if c["date"] != held]
        te = by_d[held]
        xb_tr = [[c["x"][k] for k in feat_idx] for c in tr]
        xb_te = [[c["x"][k] for k in feat_idx] for c in te]
        xc_tr = [row + [float(c["cue"])] for row, c in zip(xb_tr, tr)]
        xc_te = [row + [float(c["cue"])] for row, c in zip(xb_te, te)]
        y_tr = [c[y_key] for c in tr]
        y_te = [c[y_key] for c in te]
        d_tr = [c["date"] for c in tr]
        mb = fit_ridge_chol(xb_tr, y_tr, d_tr, lam=lam)
        mc = fit_ridge_chol(xc_tr, y_tr, d_tr, lam=lam)
        pb = pred_ridge_chol(xb_te, mb)
        pc = pred_ridge_chol(xc_te, mc)
        mse_b = math.fsum((y - p) ** 2 for y, p in zip(y_te, pb)) / len(y_te)
        mse_c = math.fsum((y - p) ** 2 for y, p in zip(y_te, pc)) / len(y_te)
        b_cue = (mc["b"][-1] / mc["sd"][-1]) if mc["sd"][-1] > 0.0 else 0.0
        per_d[held] = {
            "n": len(te), "c1": sum(c["cue"] for c in te),
            "mse_b": mse_b, "mse_c": mse_c, "gain": mse_b - mse_c, "beta": b_cue,
        }
    eq_b = math.fsum(v["mse_b"] for v in per_d.values()) / len(per_d)
    eq_c = math.fsum(v["mse_c"] for v in per_d.values()) / len(per_d)
    xb_all = [[c["x"][k] for k in feat_idx] for c in cases]
    xc_all = [row + [float(c["cue"])] for row, c in zip(xb_all, cases)]
    y_all = [c[y_key] for c in cases]
    d_all = [c["date"] for c in cases]
    mb_all = fit_ridge_chol(xb_all, y_all, d_all, lam=lam)
    mc_all = fit_ridge_chol(xc_all, y_all, d_all, lam=lam)
    full_beta = (mc_all["b"][-1] / mc_all["sd"][-1]) if mc_all["sd"][-1] > 0.0 else 0.0
    return {
        "per_d": per_d, "eq_b": eq_b, "eq_c": eq_c, "gain": eq_b - eq_c,
        "full_beta": full_beta, "models": (mb_all, mc_all),
    }


def transfer_chol(models: tuple[dict, dict], cases: list[dict], feat_idx: list[int], y_key: str) -> dict:
    mb, mc = models
    by_d = defaultdict(list)
    for c in cases:
        by_d[c["date"]].append(c)
    per_d = {}
    for d, items in sorted(by_d.items()):
        xb = [[c["x"][k] for k in feat_idx] for c in items]
        xc = [row + [float(c["cue"])] for row, c in zip(xb, items)]
        ys = [c[y_key] for c in items]
        pb = pred_ridge_chol(xb, mb)
        pc = pred_ridge_chol(xc, mc)
        mse_b = math.fsum((y - p) ** 2 for y, p in zip(ys, pb)) / len(ys)
        mse_c = math.fsum((y - p) ** 2 for y, p in zip(ys, pc)) / len(ys)
        per_d[d] = {"n": len(items), "c1": sum(c["cue"] for c in items), "mse_b": mse_b, "mse_c": mse_c, "gain": mse_b - mse_c}
    eq_b = math.fsum(v["mse_b"] for v in per_d.values()) / len(per_d)
    eq_c = math.fsum(v["mse_c"] for v in per_d.values()) / len(per_d)
    return {"per_d": per_d, "eq_b": eq_b, "eq_c": eq_c, "gain": eq_b - eq_c}


def assert_close(label: str, got: float, expected: float, tol: float = 1e-6) -> None:
    diff = abs(got - expected)
    if diff >= tol:
        raise AssertionError(f"PARITY FAIL [{label}]: got={got:.8f}, expected={expected:.8f}, diff={diff:.3e}")
    print(f"  [OK] {label:32s}: got={got:+.6f}, ref={expected:+.6f}, diff={diff:.2e}")


def main() -> None:
    ap = argparse.ArgumentParser(description="Independent Cholesky checker for iter07 vertical-shift.")
    ap.add_argument("input_dir", type=Path, help="External input directory ($D)")
    args = ap.parse_args()
    root = args.input_dir

    rows = load_codas(root)
    disputed = screen_disputes(rows)
    assert len(rows) == 3933, f"Expected 3933 rows, got {len(rows)}"
    assert len(disputed) == 102, f"Expected 102 disputed rows, got {len(disputed)}"

    all_tags = sorted(set(DEV_PRIM + DEV_ALT + LAT_PRIM + LAT_ALT))
    sensors = {t: load_tag_mat(root, t) for t in all_tags}

    def gather(tags: list[str], space: bool = True):
        out, cnts = [], {}
        for t in tags:
            cs, c = extract_cases(t, rows, sensors[t], disputed, space_10s=space)
            out.extend(cs)
            cnts[t] = c
        return out, cnts

    dev_cases, _ = gather(DEV_PRIM, space=True)
    lat_cases, _ = gather(LAT_PRIM, space=True)
    alt_dev, _ = gather(DEV_ALT, space=True)
    alt_lat, _ = gather(LAT_ALT, space=True)
    unsp_dev, _ = gather(DEV_PRIM, space=False)

    assert len(dev_cases) == 293, f"dev N={len(dev_cases)}"
    assert sum(c["cue"] for c in dev_cases) == 83
    assert len(lat_cases) == 65, f"later N={len(lat_cases)}"
    assert sum(c["cue"] for c in lat_cases) == 19
    assert len(alt_dev) == 245 and sum(c["cue"] for c in alt_dev) == 76
    assert len(alt_lat) == 59 and sum(c["cue"] for c in alt_lat) == 17
    assert len(unsp_dev) == 686 and sum(c["cue"] for c in unsp_dev) == 217
    print("All sample & exclusion counts match score.py EXACTLY.")

    idx_all = list(range(11))
    idx_plac = [0, 4, 5, 6, 7, 8, 9, 10]

    dz = lodo_chol(dev_cases, idx_all, "y_dz", lam=10.0)
    dz_plac = lodo_chol(dev_cases, idx_plac, "y_dz_pre", lam=10.0)
    dz_lat = transfer_chol(dz["models"], lat_cases, idx_all, "y_dz")
    dz_jk = [lodo_chol([c for c in dev_cases if c["date"] != d], idx_all, "y_dz", lam=10.0)["gain"]
             for d in sorted({c["date"] for c in dev_cases})]

    dv = lodo_chol(dev_cases, idx_all, "y_dv", lam=10.0)
    dv_plac = lodo_chol(dev_cases, idx_plac, "y_dv_pre", lam=10.0)
    dv_lat = transfer_chol(dv["models"], lat_cases, idx_all, "y_dv")
    dv_jk = [lodo_chol([c for c in dev_cases if c["date"] != d], idx_all, "y_dv", lam=10.0)["gain"]
             for d in sorted({c["date"] for c in dev_cases})]

    print("\n=== PARITY CHECKS (< 1e-6 vs score.py) ===")
    assert_close("Y_dz dev eq_base", dz["eq_b"], 0.982020)
    assert_close("Y_dz dev eq_cue", dz["eq_c"], 1.010052)
    assert_close("Y_dz dev eq_gain", dz["gain"], -0.028032)
    assert_close("Y_dz dev full_beta", dz["full_beta"], -0.058932)
    assert_close("Y_dz jackknife min", min(dz_jk), -0.047047)
    assert_close("Y_dz jackknife max", max(dz_jk), -0.016099)
    assert_close("Y_dz placebo eq_gain", dz_plac["gain"], +0.030297)
    assert_close("Y_dz later eq_base", dz_lat["eq_b"], 2.626655)
    assert_close("Y_dz later eq_cue", dz_lat["eq_c"], 2.624844)
    assert_close("Y_dz later eq_gain", dz_lat["gain"], +0.001811)

    assert_close("Y_dv dev eq_base", dv["eq_b"], 0.221879)
    assert_close("Y_dv dev eq_cue", dv["eq_c"], 0.230091)
    assert_close("Y_dv dev eq_gain", dv["gain"], -0.008211)
    assert_close("Y_dv dev full_beta", dv["full_beta"], +0.013950)
    assert_close("Y_dv jackknife min", min(dv_jk), -0.012191)
    assert_close("Y_dv jackknife max", max(dv_jk), -0.003112)
    assert_close("Y_dv placebo eq_gain", dv_plac["gain"], -0.007416)
    assert_close("Y_dv later eq_base", dv_lat["eq_b"], 0.216254)
    assert_close("Y_dv later eq_cue", dv_lat["eq_c"], 0.217029)
    assert_close("Y_dv later eq_gain", dv_lat["gain"], -0.000775)

    # Diagnostic breakdown of shallow-only and deep-only sensitivities for Y_dz.
    shallow = [c for c in dev_cases if c["x"][0] <= 20.0]
    deep = [c for c in dev_cases if c["x"][0] > 20.0]
    dz_sh = lodo_chol(shallow, idx_all, "y_dz", lam=10.0)
    dz_dp = lodo_chol(deep, idx_all, "y_dz", lam=10.0)
    assert_close("Y_dz shallow eq_gain", dz_sh["gain"], +0.15965, tol=1e-5)
    assert_close("Y_dz deep eq_gain", dz_dp["gain"], +0.33294, tol=1e-5)

    print("\n=== SHALLOW/DEEP SUBSET PER-DATE DIAGNOSTIC (Y_dz) ===")
    for label, res in [("Shallow (depth <= 20 m)", dz_sh), ("Deep (depth > 20 m)", dz_dp)]:
        print(f"  {label}: eq_base={res['eq_b']:.5f}, eq_cue={res['eq_c']:.5f}, eq_gain={res['gain']:+.5f}, full_beta={res['full_beta']:+.5f}")
        for d, v in sorted(res["per_d"].items()):
            print(f"    {d}: n={v['n']:3d} (c1={v['c1']:2d}), base={v['mse_b']:8.4f}, cue={v['mse_c']:8.4f}, gain={v['gain']:+8.4f}, beta={v['beta']:+.4f}")

    print("\nALL INDEPENDENT CHECKER PARITY ASSERTIONS PASSED (< 1e-6).")


if __name__ == "__main__":
    main()
