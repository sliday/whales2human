"""Independent second implementation (checker) for Iteration 08 (reverse-causality).

Zero imports from score.py or overlap_turn.py. Uses an independent MATLAB v5
stream reader, exact Decimal arithmetic for all timestamps and window bounds,
and an independent row-oriented Cholesky-factorized damped Newton (IRLS) solver
for date-equal-weighted L2-regularized logistic regression.

Asserts exact integer parity on anchor counts and < 1e-6 numerical parity on
all primary, secondary, jackknife, future-placebo, sensitivity, and later-date
transfer scores.
"""
from __future__ import annotations

import argparse
from array import array
from collections import Counter, defaultdict
import csv
from decimal import Decimal
import hashlib
import math
from pathlib import Path
import statistics
import struct
import sys
import zlib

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

DEV_PRIM = ("sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a")
DEV_ALT = ("sw106b", "sw114b", "sw119b", "sw061b", "sw078c", "sw085a", "sw090b")
LAT_PRIM = ("sw091b", "sw097a", "sw100b", "sw103a", "sw115b", "sw133b", "sw134a")
LAT_ALT = ("sw091a", "sw097a", "sw100a", "sw103a", "sw115b", "sw133a", "sw134a")


def read_verified(path: Path, digest: str) -> bytes:
    blob = path.read_bytes()
    actual = hashlib.sha256(blob).hexdigest()
    if actual != digest:
        raise RuntimeError(f"Digest mismatch on {path.name}: {actual} != {digest}")
    return blob


# ---------------------------------------------------------------------------
# Independent MATLAB v5 parser (explicit subelement walker)
# ---------------------------------------------------------------------------

MI_TYPES = {
    1: ("b", 1),   # miINT8
    2: ("B", 1),   # miUINT8
    3: ("h", 2),   # miINT16
    4: ("H", 2),   # miUINT16
    5: ("i", 4),   # miINT32
    6: ("I", 4),   # miUINT32
    7: ("f", 4),   # miSINGLE
    9: ("d", 8),   # miDOUBLE
}


def read_subelement(buf: bytes, offset: int) -> tuple[int, bytes, int]:
    """Read one MATLAB v5 subelement (handling small-data-element format)."""
    first_word, second_word = struct.unpack_from("<II", buf, offset)
    small_bytes = (first_word >> 16) & 0xFFFF
    if small_bytes != 0:
        dtype = first_word & 0xFFFF
        payload = buf[offset + 4:offset + 4 + small_bytes]
        return dtype, payload, offset + 8
    dtype = first_word
    nbytes = second_word
    payload = buf[offset + 8:offset + 8 + nbytes]
    padded = 8 * ((nbytes + 7) // 8)
    return dtype, payload, offset + 8 + padded


def parse_mat_file(root: Path, tag: str) -> dict:
    _, fname, digest = MAT_FILES[tag]
    raw = read_verified(root / "S06" / fname, digest)
    if len(raw) < 128 or raw[126:128] != b"IM":
        raise ValueError(f"{fname}: not a little-endian MATLAB v5 file")

    vars_out: dict[str, tuple[tuple[int, int], array]] = {}
    pos = 128
    needed = {"fs", "p", "pitch", "head", "A"}
    while pos < len(raw):
        dtype, nbytes = struct.unpack_from("<II", raw, pos)
        body = raw[pos + 8:pos + 8 + nbytes]
        pos += 8 + nbytes
        if dtype == 15:  # miCOMPRESSED
            body = zlib.decompress(body)
            elem_type, elem_len = struct.unpack_from("<II", body, 0)
            if elem_type != 14:
                continue
            mat_body = body[8:8 + elem_len]
        elif dtype == 14:  # miMATRIX
            mat_body = body
            # Pad to 8-byte boundary for uncompressed top-level elements.
            rem = nbytes % 8
            if rem:
                pos += 8 - rem
        else:
            continue

        # Walk subelements inside miMATRIX: flags, dims, name, real data.
        cur = 0
        _, _flags, cur = read_subelement(mat_body, cur)
        _, dims_raw, cur = read_subelement(mat_body, cur)
        dims = struct.unpack(f"<{len(dims_raw) // 4}i", dims_raw)
        _, name_raw, cur = read_subelement(mat_body, cur)
        vname = name_raw.decode("ascii", errors="ignore")
        if vname not in needed:
            continue
        if len(dims) != 2:
            raise ValueError(f"{fname}:{vname} unexpected ndims={dims}")
        val_type, val_raw, _ = read_subelement(mat_body, cur)
        fmt_ch, item_sz = MI_TYPES[val_type]
        if len(val_raw) != dims[0] * dims[1] * item_sz:
            raise ValueError(f"{fname}:{vname} size mismatch")
        arr = array(fmt_ch)
        arr.frombytes(val_raw)
        if sys.byteorder != "little":
            arr.byteswap()
        vars_out[vname] = ((dims[0], dims[1]), arr)

    fs_val = float(vars_out["fs"][1][0])
    if fs_val == 10.0:
        fs = Decimal("10")
    elif fs_val == 12.5:
        fs = Decimal("12.5")
    else:
        raise ValueError(f"{fname}: invalid fs={fs_val}")

    p = array("d", vars_out["p"][1])
    pitch = array("d", vars_out["pitch"][1])
    head = array("d", vars_out["head"][1])
    n = len(p)
    assert len(pitch) == n and len(head) == n

    a_dims, a_raw = vars_out["A"]
    assert a_dims == (n, 3), f"{fname}: A shape {a_dims} != ({n}, 3)"
    a_d = array("d", a_raw)
    ax, ay, az = a_d[0:n], a_d[n:2 * n], a_d[2 * n:3 * n]

    stride = max(1, n // 4000)
    norms = [
        math.sqrt(ax[i] ** 2 + ay[i] ** 2 + az[i] ** 2)
        for i in range(0, n, stride)
        if math.isfinite(ax[i]) and math.isfinite(ay[i]) and math.isfinite(az[i])
    ]
    med_a = statistics.median(norms)
    assert 0.85 <= med_a <= 1.15, f"{fname}: ||A|| median {med_a}"
    max_pt = max(abs(pitch[i]) for i in range(0, n, stride) if math.isfinite(pitch[i]))
    max_hd = max(abs(head[i]) for i in range(0, n, stride) if math.isfinite(head[i]))
    assert max_pt <= math.pi / 2 + 0.15 and max_hd <= math.pi + 0.15

    p[0] = p[1]
    if tag in RELEASE_SEC:
        cutoff = min(n, int(math.floor(fs * (Decimal(RELEASE_SEC[tag]) - Decimal("30")))))
    else:
        cutoff = max(0, n - int(math.ceil(float(fs) * 30.0)))

    return {
        "tag": tag, "fs": fs, "n1": int(fs), "n5": int(fs * Decimal("5")),
        "cutoff": cutoff, "p": p, "pitch": pitch, "head": head,
        "ax": ax, "ay": ay, "az": az,
    }


# ---------------------------------------------------------------------------
# Independent S19A parser and anchor builder
# ---------------------------------------------------------------------------

def parse_s19a(root: Path) -> list[dict]:
    for rel in (
        Path("retagged/dswp-2014-2016-retagged-maor-2025.csv"),
        Path("S14/dswp-2014-2016-retagged-maor-2025.csv"),
        Path("retag.csv"),
    ):
        cand = root / rel
        if cand.exists():
            raw = read_verified(cand, S19A_DIGEST)
            break
    else:
        raise FileNotFoundError("S19A CSV not found")

    out = []
    rdr = csv.DictReader(raw.decode("utf-8-sig").splitlines())
    for row_num, rec in enumerate(rdr, start=2):
        tag = rec["Tag"].strip()
        date = PREFIX_DATE[tag[2:5]]
        f_txt = rec["Focal"].strip()
        focal = 1 if f_txt in ("1", "1.0") else (0 if f_txt in ("0", "0.0") else None)
        valid = True
        try:
            t0 = Decimal(rec["TsTo"].strip())
            nc = int(Decimal(rec["nClicks"].strip()))
            if not t0.is_finite() or nc < 3:
                valid = False
        except Exception:
            t0, nc, valid = Decimal("0"), 0, False

        icis: list[Decimal] = []
        if valid:
            for k in range(1, min(nc - 1, 40) + 1):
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

        clicks: list[Decimal] = []
        if valid:
            cur = t0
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
        out.append({
            "row_id": row_num, "tag": tag, "date": date, "rec": rec["REC"].strip(),
            "focal": focal, "tsto": t0, "nclicks": nc,
            "icis": tuple(icis), "clicks": tuple(clicks),
            "ipi_med": statistics.median(ipis) if ipis else None,
            "valid": valid,
        })
    return out


def screen_disputed(rows: list[dict]) -> set[int]:
    grouped: dict[str, dict[str, list[dict]]] = defaultdict(lambda: defaultdict(list))
    for r in rows:
        if r["valid"]:
            grouped[r["date"]][r["tag"]].append(r)
    disputed: set[int] = set()
    tol_ici = Decimal("0.002")
    tol_off = Decimal("1.5")
    for date, tmap in sorted(grouped.items()):
        tlist = sorted(tmap.keys())
        for i in range(len(tlist)):
            for j in range(i + 1, len(tlist)):
                l1, l2 = tmap[tlist[i]], tmap[tlist[j]]
                idx2: dict[tuple[int, int], list[dict]] = defaultdict(list)
                for r2 in l2:
                    idx2[(r2["nclicks"], len(r2["icis"]))].append(r2)
                matches = []
                for r1 in l1:
                    for r2 in idx2.get((r1["nclicks"], len(r1["icis"])), ()):
                        if all(abs(a - b) <= tol_ici for a, b in zip(r1["icis"], r2["icis"])):
                            matches.append((r1, r2, r2["tsto"] - r1["tsto"]))
                if not matches:
                    continue
                hist = Counter(round(float(dt)) for _, _, dt in matches)
                mode_bin, mode_cnt = hist.most_common(1)[0]
                if mode_cnt >= 5:
                    kept = [(a, b) for a, b, dt in matches if abs(dt - Decimal(mode_bin)) <= tol_off]
                else:
                    kept = [(a, b) for a, b, _ in matches]
                for a, b in kept:
                    if a["focal"] == 1 and b["focal"] == 1:
                        disputed.add(a["row_id"])
                        disputed.add(b["row_id"])
    return disputed


def unit_axis(s: dict, t: Decimal) -> tuple[float, float, float] | None:
    hi = int(math.floor(s["fs"] * t))
    lo = hi - s["n1"] + 1
    if lo < 0 or hi >= s["cutoff"]:
        return None
    vx = vy = vz = 0.0
    for k in range(lo, hi + 1):
        pt, hd = s["pitch"][k], s["head"][k]
        if not (math.isfinite(pt) and math.isfinite(hd)):
            return None
        c = math.cos(pt)
        vx += c * math.cos(hd)
        vy += c * math.sin(hd)
        vz -= math.sin(pt)
    nm = math.hypot(vx, vy, vz)
    if nm < 1e-6:
        return None
    return (vx / nm, vy / nm, vz / nm)


def depth_pitch(s: dict, t: Decimal) -> tuple[float, float] | None:
    hi = int(math.floor(s["fs"] * t))
    lo = hi - s["n1"] + 1
    if lo < 0 or hi >= s["cutoff"]:
        return None
    ps = []
    psum = 0.0
    for k in range(lo, hi + 1):
        pk, pt = s["p"][k], s["pitch"][k]
        if not (math.isfinite(pk) and math.isfinite(pt)):
            return None
        ps.append(pk)
        psum += pt
    return statistics.median(ps), abs(psum / s["n1"])


def odba_window(s: dict, t_end: Decimal) -> float | None:
    hi = int(math.floor(s["fs"] * t_end))
    lo = hi - s["n5"] + 1
    if lo < 0 or hi >= s["cutoff"]:
        return None
    ax, ay, az = s["ax"], s["ay"], s["az"]
    xs, ys, zs = [], [], []
    for k in range(lo, hi + 1):
        a, b, c = ax[k], ay[k], az[k]
        if not (math.isfinite(a) and math.isfinite(b) and math.isfinite(c)):
            return None
        xs.append(a)
        ys.append(b)
        zs.append(c)
    mx = sum(xs) / len(xs)
    my = sum(ys) / len(ys)
    mz = sum(zs) / len(zs)
    return sum(abs(a - mx) + abs(b - my) + abs(c - mz) for a, b, c in zip(xs, ys, zs)) / len(xs)


def angle_deg(u: tuple[float, float, float], v: tuple[float, float, float]) -> float:
    dot = max(-1.0, min(1.0, u[0] * v[0] + u[1] * v[1] + u[2] * v[2]))
    return math.degrees(math.acos(dot))


def build_anchors(tags: tuple[str, ...], rows: list[dict], sensors: dict[str, dict], disputed: set[int], space: bool = True) -> list[dict]:
    d002 = Decimal("0.002")
    d010 = Decimal("0.010")
    d05 = Decimal("0.5")
    d1 = Decimal("1")
    d5 = Decimal("5")
    d6 = Decimal("6")
    d15 = Decimal("15")
    all_out = []

    for tag in tags:
        s = sensors[tag]
        by_rec: dict[str, list[dict]] = defaultdict(list)
        for r in rows:
            if r["tag"] == tag:
                by_rec[r["rec"]].append(r)
        for lst in by_rec.values():
            lst.sort(key=lambda r: (r["tsto"], r["row_id"]))

        elig = []
        for rec, lst in sorted(by_rec.items()):
            for r in lst:
                if r["focal"] != 1 or not r["valid"] or r["row_id"] in disputed:
                    continue
                tb = r["tsto"]
                tp = tb + d1
                if tb - d6 < 0:
                    continue
                u_pre = unit_axis(s, tb - d5)
                u_b = unit_axis(s, tb)
                u_p = unit_axis(s, tp)
                u_post = unit_axis(s, tp + d5)
                dp_b = depth_pitch(s, tb)
                dp_b5 = depth_pitch(s, tb - d5)
                dp_p = depth_pitch(s, tp)
                dp_p5 = depth_pitch(s, tp - d5)
                od_pre = odba_window(s, tb)
                od_post = odba_window(s, tp + d5)
                if None in (u_pre, u_b, u_p, u_post, dp_b, dp_b5, dp_p, dp_p5, od_pre, od_post):
                    continue
                pmax_pre = 0.0
                pmax_post = 0.0
                ok = True
                for m in range(1, 11):
                    ua = unit_axis(s, tb - d05 * Decimal(m))
                    ub = unit_axis(s, tp + d05 * Decimal(m))
                    if ua is None or ub is None:
                        ok = False
                        break
                    pmax_pre = max(pmax_pre, angle_deg(ua, u_b))
                    pmax_post = max(pmax_post, angle_deg(u_p, ub))
                if not ok:
                    continue

                oth15 = wr15 = prior_ac = 0
                ambig = False
                echo_seen = False
                cleans = []
                b_obs = [c for c in r["clicks"] if c <= tp]
                for o in lst:
                    if o["row_id"] == r["row_id"] or not o["valid"]:
                        continue
                    dt = o["tsto"] - tb
                    if dt < -d15:
                        if o["focal"] == 0 and o["clicks"] and o["clicks"][-1] >= tb:
                            if any(tb <= c <= tp for c in o["clicks"]):
                                prior_ac = 1
                        continue
                    if dt > d1:
                        break
                    if -d15 <= dt <= -d010:
                        if o["focal"] == 0:
                            oth15 += 1
                            if any(tb <= c <= tp for c in o["clicks"]):
                                prior_ac = 1
                        elif o["focal"] == 1:
                            wr15 += 1
                    elif -d010 < dt < d010:
                        if o["focal"] in (0, None):
                            ambig = True
                    elif d010 <= dt <= d1:
                        if o["focal"] is None:
                            ambig = True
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
                                echo_seen = True
                            else:
                                cleans.append(o)
                if oth15 == 0 or ambig or (not cleans and echo_seen):
                    continue

                y = 1 if cleans else 0
                ipi_d = None
                if cleans and r["ipi_med"] is not None and cleans[0]["ipi_med"] is not None:
                    ipi_d = abs(cleans[0]["ipi_med"] - r["ipi_med"])
                depth_b1, pitch_b1 = dp_b
                vspeed = (depth_b1 - dp_b5[0]) / 5.0
                th_pre = angle_deg(u_pre, u_b)
                th_post = angle_deg(u_p, u_post)
                elig.append((tb, {
                    "tag": tag, "date": r["date"], "row_id": r["row_id"], "y": y,
                    "depth_b1": depth_b1, "prior_a_clicking": prior_ac, "ipi_diff": ipi_d,
                    "base": (depth_b1, vspeed, pitch_b1, float(oth15), float(wr15)),
                    "steady": (math.log1p(th_pre), math.log1p(pmax_pre), math.log(0.01 + od_pre)),
                    "post": (math.log1p(th_post), math.log1p(pmax_post), math.log(0.01 + od_post)),
                }))

        elig.sort(key=lambda item: (item[0], item[1]["row_id"]))
        if not space:
            all_out.extend(item[1] for item in elig)
        else:
            prev_t: Decimal | None = None
            for tb, rec in elig:
                if prev_t is None or tb >= prev_t + d5:
                    all_out.append(rec)
                    prev_t = tb
    return all_out


# ---------------------------------------------------------------------------
# Independent solver: row-oriented Cholesky-factorized damped Newton (IRLS)
# ---------------------------------------------------------------------------

def cholesky_solve(a: list[list[float]], b: list[float]) -> list[float]:
    """Solve symmetric positive-definite A x = b via lower Cholesky L L^T = A."""
    n = len(b)
    l = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = sum(l[i][k] * l[j][k] for k in range(j))
            if i == j:
                val = a[i][i] - s
                if val <= 0.0:
                    raise ValueError(f"Non-SPD Hessian at diag {i}: {val}")
                l[i][j] = math.sqrt(val)
            else:
                l[i][j] = (a[i][j] - s) / l[j][j]
    # Forward solve L y = b.
    y = [0.0] * n
    for i in range(n):
        y[i] = (b[i] - sum(l[i][k] * y[k] for k in range(i))) / l[i][i]
    # Backward solve L^T x = y.
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (y[i] - sum(l[k][i] * x[k] for k in range(i + 1, n))) / l[i][i]
    return x


def logistic_fit_cholesky(rows_x: list[tuple[float, ...]], ys: list[int], dates: list[str], lam: float = 10.0) -> dict:
    n = len(ys)
    p = len(rows_x[0])
    d_cnt = Counter(dates)
    nd = len(d_cnt)
    ws = [(n / nd) / d_cnt[d] for d in dates]
    wsum = math.fsum(ws)

    means = [math.fsum(ws[i] * rows_x[i][j] for i in range(n)) / wsum for j in range(p)]
    sds = []
    for j in range(p):
        v = math.fsum(ws[i] * (rows_x[i][j] - means[j]) ** 2 for i in range(n)) / wsum
        sd = math.sqrt(v)
        sds.append(sd if sd > 1e-12 else 0.0)

    z_rows = [
        [1.0] + [((rows_x[i][j] - means[j]) / sds[j]) if sds[j] > 0.0 else 0.0 for j in range(p)]
        for i in range(n)
    ]

    dim = p + 1
    theta = [0.0] * dim

    def obj(th: list[float]) -> float:
        tot = 0.0
        for i in range(n):
            eta = sum(th[k] * z_rows[i][k] for k in range(dim))
            sp = eta + math.log1p(math.exp(-eta)) if eta >= 0.0 else math.log1p(math.exp(eta))
            tot += ws[i] * (sp - ys[i] * eta)
        return tot + 0.5 * lam * sum(th[k] ** 2 for k in range(1, dim))

    gnorm = float("inf")
    for _ in range(60):
        grad = [0.0] * dim
        hess = [[0.0] * dim for _ in range(dim)]
        for i in range(n):
            zi = z_rows[i]
            eta = sum(theta[k] * zi[k] for k in range(dim))
            pr = (1.0 / (1.0 + math.exp(-eta))) if eta >= 0.0 else (math.exp(eta) / (1.0 + math.exp(eta)))
            wd = ws[i] * (pr - ys[i])
            wt = ws[i] * pr * (1.0 - pr)
            for r in range(dim):
                grad[r] += wd * zi[r]
                wzr = wt * zi[r]
                for c in range(r, dim):
                    hess[r][c] += wzr * zi[c]
        for r in range(dim):
            for c in range(r):
                hess[r][c] = hess[c][r]
        hess[0][0] += 1e-12
        for j in range(1, dim):
            grad[j] += lam * theta[j]
            hess[j][j] += lam

        gnorm = math.sqrt(sum(g * g for g in grad))
        if gnorm < 1e-11:
            break

        step = cholesky_solve(hess, grad)
        cur_f = obj(theta)
        slope = sum(g * s for g, s in zip(grad, step))
        alpha = 1.0
        for _ in range(30):
            cand = [t - alpha * s for t, s in zip(theta, step)]
            if obj(cand) <= cur_f - 1e-4 * alpha * slope + 1e-12 * (1.0 + abs(cur_f)):
                theta = cand
                break
            alpha *= 0.5
        else:
            theta = [t - alpha * s for t, s in zip(theta, step)]

    assert gnorm < 1e-10, f"Cholesky-Newton failed to converge: {gnorm}"
    b_std = theta[1:]
    b_raw = [(b / s) if s > 0.0 else 0.0 for b, s in zip(b_std, sds)]
    return {"b0": theta[0], "b_std": b_std, "b_raw": b_raw, "means": means, "sds": sds, "gnorm": gnorm}


def logistic_pred(rows_x: list[tuple[float, ...]], mod: dict) -> list[float]:
    out = []
    for row in rows_x:
        eta = mod["b0"]
        for x, b, m, s in zip(row, mod["b_std"], mod["means"], mod["sds"]):
            if s > 0.0:
                eta += b * (x - m) / s
        p = (1.0 / (1.0 + math.exp(-eta))) if eta >= 0.0 else (math.exp(eta) / (1.0 + math.exp(eta)))
        out.append(p)
    return out


def calc_auc(ys: list[int], ps: list[float]) -> float | None:
    p1 = [p for y, p in zip(ys, ps) if y == 1]
    p0 = [p for y, p in zip(ys, ps) if y == 0]
    if not p1 or not p0:
        return None
    w = sum((1.0 if a > b else (0.5 if a == b else 0.0)) for a in p1 for b in p0)
    return w / (len(p1) * len(p0))


def eval_lodo(cases: list[dict], f_base, f_extra, lam: float = 10.0) -> dict:
    by_d: dict[str, list[dict]] = defaultdict(list)
    for c in cases:
        by_d[c["date"]].append(c)
    dates = sorted(by_d.keys())
    br_bs, br_ms, ll_bs, ll_ms, auc_bs, auc_ms = [], [], [], [], [], []
    all_y, all_pb, all_pm = [], [], []
    fold_b0 = []
    for held in dates:
        tr = [c for c in cases if c["date"] != held]
        te = by_d[held]
        xb_tr = [f_base(c) for c in tr]
        xb_te = [f_base(c) for c in te]
        xm_tr = [f_base(c) + f_extra(c) for c in tr]
        xm_te = [f_base(c) + f_extra(c) for c in te]
        y_tr = [c["y"] for c in tr]
        y_te = [c["y"] for c in te]
        d_tr = [c["date"] for c in tr]
        mb = logistic_fit_cholesky(xb_tr, y_tr, d_tr, lam=lam)
        mm = logistic_fit_cholesky(xm_tr, y_tr, d_tr, lam=lam)
        pb = logistic_pred(xb_te, mb)
        pm = logistic_pred(xm_te, mm)
        br_bs.append(sum((y - p) ** 2 for y, p in zip(y_te, pb)) / len(y_te))
        br_ms.append(sum((y - p) ** 2 for y, p in zip(y_te, pm)) / len(y_te))
        ll_bs.append(-sum((math.log2(p) if y else math.log2(1.0 - p)) for y, p in zip(y_te, pb)) / len(y_te))
        ll_ms.append(-sum((math.log2(p) if y else math.log2(1.0 - p)) for y, p in zip(y_te, pm)) / len(y_te))
        ab = calc_auc(y_te, pb)
        am = calc_auc(y_te, pm)
        if ab is not None:
            auc_bs.append(ab)
            auc_ms.append(am)
        fold_b0.append(mm["b_raw"][len(xb_tr[0])])
        all_y.extend(y_te)
        all_pb.extend(pb)
        all_pm.extend(pm)

    mb_full = logistic_fit_cholesky([f_base(c) for c in cases], [c["y"] for c in cases], [c["date"] for c in cases], lam=lam)
    mm_full = logistic_fit_cholesky([f_base(c) + f_extra(c) for c in cases], [c["y"] for c in cases], [c["date"] for c in cases], lam=lam)
    nb = len(f_base(cases[0]))
    eq_b = sum(br_bs) / len(dates)
    eq_m = sum(br_ms) / len(dates)
    return {
        "brier_base": eq_b, "brier_mod": eq_m, "brier_gain": eq_b - eq_m,
        "ll_gain": (sum(ll_bs) - sum(ll_ms)) / len(dates),
        "eq_auc_b": sum(auc_bs) / len(auc_bs), "eq_auc_m": sum(auc_ms) / len(auc_ms),
        "pool_auc_b": calc_auc(all_y, all_pb), "pool_auc_m": calc_auc(all_y, all_pm),
        "neg_folds": sum(1 for b in fold_b0 if b < 0.0),
        "full_b_raw": mm_full["b_raw"][nb:], "full_b_std": mm_full["b_std"][nb:],
        "models": (mb_full, mm_full),
    }


def eval_frozen(models: tuple[dict, dict], cases: list[dict], f_base, f_extra) -> dict:
    mb, mm = models
    by_d: dict[str, list[dict]] = defaultdict(list)
    for c in cases:
        by_d[c["date"]].append(c)
    br_bs, br_ms, ll_bs, ll_ms, auc_bs, auc_ms = [], [], [], [], [], []
    all_y, all_pb, all_pm = [], [], []
    for d in sorted(by_d.keys()):
        items = by_d[d]
        ys = [c["y"] for c in items]
        pb = logistic_pred([f_base(c) for c in items], mb)
        pm = logistic_pred([f_base(c) + f_extra(c) for c in items], mm)
        br_bs.append(sum((y - p) ** 2 for y, p in zip(ys, pb)) / len(ys))
        br_ms.append(sum((y - p) ** 2 for y, p in zip(ys, pm)) / len(ys))
        ll_bs.append(-sum((math.log2(p) if y else math.log2(1.0 - p)) for y, p in zip(ys, pb)) / len(ys))
        ll_ms.append(-sum((math.log2(p) if y else math.log2(1.0 - p)) for y, p in zip(ys, pm)) / len(ys))
        ab, am = calc_auc(ys, pb), calc_auc(ys, pm)
        if ab is not None:
            auc_bs.append(ab)
            auc_ms.append(am)
        all_y.extend(ys)
        all_pb.extend(pb)
        all_pm.extend(pm)
    eq_b = sum(br_bs) / len(br_bs)
    eq_m = sum(br_ms) / len(br_ms)
    return {
        "brier_base": eq_b, "brier_mod": eq_m, "brier_gain": eq_b - eq_m,
        "ll_gain": (sum(ll_bs) - sum(ll_ms)) / len(ll_bs),
        "eq_auc_b": sum(auc_bs) / len(auc_bs), "eq_auc_m": sum(auc_ms) / len(auc_ms),
        "pool_auc_b": calc_auc(all_y, all_pb), "pool_auc_m": calc_auc(all_y, all_pm),
    }


def check_close(label: str, got: float, ref: float, tol: float = 1e-6) -> None:
    diff = abs(got - ref)
    status = "PASS" if diff <= tol else "FAIL"
    print(f"  [{status}] {label:38s}: check={got:+.6f}  ref={ref:+.6f}  |diff|={diff:.2e}")
    if diff > tol:
        raise AssertionError(f"Parity failure on {label}: {got} vs {ref} (diff={diff})")


def main() -> None:
    ap = argparse.ArgumentParser(description="Independent checker for Iteration 08.")
    ap.add_argument("input_dir", type=Path, help="External verified input directory ($D)")
    args = ap.parse_args()

    rows = parse_s19a(args.input_dir)
    disputed = screen_disputed(rows)
    sensors = {t: parse_mat_file(args.input_dir, t) for t in sorted(MAT_FILES.keys())}

    dev = build_anchors(DEV_PRIM, rows, sensors, disputed, space=True)
    lat = build_anchors(LAT_PRIM, rows, sensors, disputed, space=True)
    dev_alt = build_anchors(DEV_ALT, rows, sensors, disputed, space=True)
    lat_alt = build_anchors(LAT_ALT, rows, sensors, disputed, space=True)
    unsp_dev = build_anchors(DEV_PRIM, rows, sensors, disputed, space=False)

    print("=== INDEPENDENT CHECKER PARITY REPORT (Cholesky-IRLS + stream MAT v5) ===")
    assert len(rows) == 3933
    assert len(disputed) == 102
    assert (len(dev), sum(c["y"] for c in dev)) == (427, 121), f"Dev count mismatch: {len(dev)}"
    assert (len(lat), sum(c["y"] for c in lat)) == (93, 28), f"Later count mismatch: {len(lat)}"
    assert (len(dev_alt), sum(c["y"] for c in dev_alt)) == (355, 108)
    assert (len(lat_alt), sum(c["y"] for c in lat_alt)) == (85, 25)
    assert (len(unsp_dev), sum(c["y"] for c in unsp_dev)) == (686, 217)
    print(f"  [PASS] Exact counts verified: dev=427 (121/306), later=93 (28/65), dev_alt=355 (108/247), unspaced=686 (217/469)")

    fb = lambda c: c["base"]
    f1 = lambda c: (c["steady"][0],)
    f3 = lambda c: c["steady"]
    fp1 = lambda c: (c["post"][0],)

    r1 = eval_lodo(dev, fb, f1, lam=10.0)
    r3 = eval_lodo(dev, fb, f3, lam=10.0)
    l1 = eval_frozen(r1["models"], lat, fb, f1)
    l3 = eval_frozen(r3["models"], lat, fb, f3)
    rp1 = eval_lodo(dev, fb, fp1, lam=10.0)
    lp1 = eval_frozen(rp1["models"], lat, fb, fp1)
    inc_pr = eval_lodo(dev, lambda c: c["base"] + (c["post"][0],), f1, lam=10.0)

    jk1 = [
        eval_lodo([c for c in dev if c["date"] != d], fb, f1, lam=10.0)["brier_gain"]
        for d in sorted({c["date"] for c in dev})
    ]
    ra1 = eval_lodo(dev_alt, fb, f1, lam=10.0)
    la1 = eval_frozen(r1["models"], lat_alt, fb, f1)
    sh20 = eval_lodo([c for c in dev if c["depth_b1"] <= 20.0], fb, f1, lam=10.0)
    dp20 = eval_lodo([c for c in dev if c["depth_b1"] > 20.0], fb, f1, lam=10.0)
    ru1 = eval_lodo(unsp_dev, fb, f1, lam=10.0)
    rcl = eval_lodo([c for c in dev if c["prior_a_clicking"] == 0], fb, f1, lam=10.0)
    rip = eval_lodo([c for c in dev if c["y"] == 0 or (c["ipi_diff"] is not None and c["ipi_diff"] >= 0.15)], fb, f1, lam=10.0)

    assert r1["neg_folds"] == 7
    assert r3["neg_folds"] == 0

    check_close("Primary dev Brier base", r1["brier_base"], 0.212025, 1e-6)
    check_close("Primary dev Brier mod", r1["brier_mod"], 0.207548, 1e-6)
    check_close("Primary dev Brier gain", r1["brier_gain"], 0.004477, 1e-6)
    check_close("Primary dev LogLoss gain (bits)", r1["ll_gain"], 0.013361, 1e-6)
    check_close("Primary dev eq AUC mod", r1["eq_auc_m"], 0.626438, 1e-6)
    check_close("Primary dev pool AUC mod", r1["pool_auc_m"], 0.602847, 1e-6)
    check_close("Primary full beta_turn (raw)", r1["full_b_raw"][0], -0.484004, 1e-6)
    check_close("Primary full beta_turn (std)", r1["full_b_std"][0], -0.313714, 1e-6)
    check_close("Primary jackknife min gain", min(jk1), 0.002221, 1e-6)
    check_close("Primary jackknife max gain", max(jk1), 0.006356, 1e-6)
    check_close("Primary later Brier base", l1["brier_base"], 0.189859, 1e-6)
    check_close("Primary later Brier mod", l1["brier_mod"], 0.186583, 1e-6)
    check_close("Primary later Brier gain", l1["brier_gain"], 0.003276, 1e-6)
    check_close("Primary later LogLoss gain (bits)", l1["ll_gain"], 0.013652, 1e-6)

    check_close("Secondary 3-feat dev Brier gain", r3["brier_gain"], 0.006913, 1e-6)
    check_close("Secondary 3-feat dev LL gain", r3["ll_gain"], 0.022479, 1e-6)
    check_close("Secondary 3-feat later Brier gain", l3["brier_gain"], -0.008113, 1e-6)

    check_close("Future placebo post_turn dev gain", rp1["brier_gain"], -0.008443, 1e-6)
    check_close("Future placebo post_turn later gain", lp1["brier_gain"], -0.001376, 1e-6)
    check_close("Incremental prior over post gain", inc_pr["brier_gain"], 0.003736, 1e-6)

    check_close("Sens: Alt dev tags +turn gain", ra1["brier_gain"], 0.002037, 1e-6)
    check_close("Sens: Alt later tags +turn gain", la1["brier_gain"], -0.002002, 1e-6)
    check_close("Sens: Shallow (<=20m) +turn gain", sh20["brier_gain"], 0.007276, 1e-6)
    check_close("Sens: Deep (>20m) +turn gain", dp20["brier_gain"], -0.006989, 1e-6)
    check_close("Sens: Unspaced dev +turn gain", ru1["brier_gain"], 0.010447, 1e-6)
    check_close("Sens: Clean entry +turn gain", rcl["brier_gain"], 0.003130, 1e-6)
    check_close("Sens: IPI-verified +turn gain", rip["brier_gain"], 0.000126, 1e-6)

    print("=== ALL INDEPENDENT PARITY CHECKS PASSED (< 1e-6) ===")


if __name__ == "__main__":
    main()
