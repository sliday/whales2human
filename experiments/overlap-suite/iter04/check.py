"""Independent verification script for Iteration 04 (yaw-vs-pitch).

Zero imports from score.py or experiments/overlap_turn.py.
Uses an independent MATLAB v5 parser, exact Decimal timestamps, and Cholesky
factorization for all ridge solves. Asserts exact integer parity on all counts
and < 1e-6 parity on all key metrics for both primary yaw and secondary pitch.
"""
from __future__ import annotations

import array as arr_mod
import csv
from decimal import Decimal
import hashlib
import math
from pathlib import Path
import struct
import sys
import zlib

PINNED_S19A_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"

PINNED_MAT = {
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

DEV_PRI = ("sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a")
DEV_ALT = ("sw106b", "sw114b", "sw119b", "sw061b", "sw078c", "sw085a", "sw090b")
LAT_PRI = ("sw091b", "sw097a", "sw100b", "sw103a", "sw115b", "sw133b", "sw134a")
LAT_ALT = ("sw091a", "sw097a", "sw100a", "sw103a", "sw115b", "sw133a", "sw134a")

# Reference outputs from score.py to assert strict < 1e-6 parity.
EXPECTED = {
    "yaw": {
        "n_dev": 340, "c1_dev": 90, "c0_dev": 250, "steep_dev": 210,
        "n_lat": 27, "c1_lat": 3, "c0_lat": 24, "steep_lat": 139,
        "eq_base": 0.682192, "eq_cue": 0.689193, "eq_gain": -0.007001,
        "full_beta": 0.002383, "pos_folds": 5,
        "jk_min": -0.021011, "jk_max": -0.002934,
        "placebo_gain": -0.044458,
        "later_base": 0.861134, "later_cue": 0.861119, "later_gain": 0.000015,
        "alt_dev_n": 278, "alt_dev_gain": 0.027394,
        "shallow_n": 290, "shallow_gain": -0.002818,
        "settled_n": 294, "settled_gain": -0.004032,
        "ipi_n": 295, "ipi_gain": -0.021648,
        "unspaced_n": 550, "unspaced_gain": -0.006978,
    },
    "pitch": {
        "n_dev": 427, "c1_dev": 121, "c0_dev": 306, "steep_dev": 0,
        "n_lat": 93, "c1_lat": 28, "c0_lat": 65, "steep_lat": 0,
        "eq_base": 0.455655, "eq_cue": 0.465956, "eq_gain": -0.010301,
        "full_beta": -0.240878, "pos_folds": 0,
        "jk_min": -0.020790, "jk_max": 0.013191,
        "placebo_gain": 0.001265,
        "later_base": 0.447738, "later_cue": 0.452809, "later_gain": -0.005071,
        "alt_dev_n": 355, "alt_dev_gain": -0.015009,
        "shallow_n": 297, "shallow_gain": 0.000806,
        "settled_n": 408, "settled_gain": -0.010064,
        "ipi_n": 363, "ipi_gain": -0.005193,
        "unspaced_n": 686, "unspaced_gain": -0.003795,
    },
}


def read_verified(path: Path, digest: str) -> bytes:
    blob = path.read_bytes()
    actual = hashlib.sha256(blob).hexdigest()
    if actual != digest:
        raise RuntimeError(f"Digest mismatch on {path.name}: {actual} != {digest}")
    return blob


def _read_mat_tag(buf: bytes, offset: int) -> tuple[int, bytes, int]:
    """Read a MATLAB v5 data element (normal or small-data) and return (dtype, payload, next_offset)."""
    first_u32, second_u32 = struct.unpack_from("<II", buf, offset)
    small_bytes = (first_u32 >> 16) & 0xFFFF
    if small_bytes != 0:
        dtype = first_u32 & 0xFFFF
        payload = buf[offset + 4:offset + 4 + small_bytes]
        return dtype, payload, offset + 8
    dtype = first_u32
    nbytes = second_u32
    payload = buf[offset + 8:offset + 8 + nbytes]
    padded = (nbytes + 7) & ~7
    return dtype, payload, offset + 8 + padded


def parse_mat_v5(blob: bytes, target_names: set[str]) -> dict[str, tuple[int, int, arr_mod.array]]:
    if len(blob) < 128 or blob[126:128] != b"IM":
        raise RuntimeError("Not a little-endian MATLAB v5 file")
    out: dict[str, tuple[int, int, arr_mod.array]] = {}
    pos = 128
    typecodes = {1: "b", 2: "B", 3: "h", 4: "H", 5: "i", 6: "I", 7: "f", 9: "d"}
    while pos < len(blob):
        elem_type, elem_len = struct.unpack_from("<II", blob, pos)
        body = blob[pos + 8:pos + 8 + elem_len]
        pos += 8 + ((elem_len + 7) & ~7) if elem_type != 15 else 8 + elem_len
        if elem_type == 15:
            body = zlib.decompress(body)
            elem_type, elem_len = struct.unpack_from("<II", body, 0)
            body = body[8:8 + elem_len]
        if elem_type != 14:
            continue
        # Sub-elements inside miMATRIX: flags, dims, name, real_part.
        _, _, sub = _read_mat_tag(body, 0)
        _, dims_raw, sub = _read_mat_tag(body, sub)
        nrows, ncols = struct.unpack_from("<II", dims_raw, 0)
        _, name_raw, sub = _read_mat_tag(body, sub)
        name = name_raw.decode("ascii", errors="ignore")
        if name not in target_names:
            continue
        real_type, real_raw, _ = _read_mat_tag(body, sub)
        tc = typecodes[real_type]
        a = arr_mod.array(tc)
        a.frombytes(real_raw)
        if sys.byteorder != "little":
            a.byteswap()
        out[name] = (nrows, ncols, a)
    return out


def compute_median(vals: list[float]) -> float:
    s = sorted(vals)
    m = len(s)
    if m % 2 == 1:
        return s[m // 2]
    return 0.5 * (s[m // 2 - 1] + s[m // 2])


def load_tag_mat(root: Path, tag: str) -> dict:
    _, fname, digest = PINNED_MAT[tag]
    blob = read_verified(root / "S06" / fname, digest)
    fields = parse_mat_v5(blob, {"fs", "p", "pitch", "head", "A"})
    fs_raw = float(fields["fs"][2][0])
    if fs_raw not in (10.0, 12.5):
        raise RuntimeError(f"{tag}: bad fs {fs_raw}")
    fs = Decimal("10") if fs_raw == 10.0 else Decimal("12.5")
    n1 = 10 if fs_raw == 10.0 else 12
    p = arr_mod.array("d", fields["p"][2])
    pitch = arr_mod.array("d", fields["pitch"][2])
    head = arr_mod.array("d", fields["head"][2])
    n = len(p)
    assert n == len(pitch) == len(head) and n > 200
    # Verify A median norm if present.
    if "A" in fields:
        ar, ac, av = fields["A"]
        assert ar == n and ac == 3
        stride = max(1, n // 5000)
        norms = []
        for idx in range(0, n, stride):
            x, y, z = av[idx], av[n + idx], av[2 * n + idx]
            if math.isfinite(x) and math.isfinite(y) and math.isfinite(z):
                norms.append(math.sqrt(x * x + y * y + z * z))
        med = compute_median(norms)
        assert 0.85 <= med <= 1.15, f"{tag}: bad ||A|| median {med}"
    # Verify radians.
    stride = max(1, n // 5000)
    assert max(abs(pitch[i]) for i in range(0, n, stride) if math.isfinite(pitch[i])) <= math.pi / 2.0 + 0.15
    assert max(abs(head[i]) for i in range(0, n, stride) if math.isfinite(head[i])) <= math.pi + 0.15
    p[0] = p[1]
    if tag in RELEASE_SEC:
        cutoff = min(n, int(math.floor(fs * (Decimal(RELEASE_SEC[tag]) - Decimal("30")))))
    else:
        cutoff = max(0, n - int(math.ceil(fs_raw * 30.0)))
    return {"tag": tag, "fs": fs, "n1": n1, "cutoff": cutoff, "p": p, "pitch": pitch, "head": head}


def load_codas(root: Path) -> list[dict]:
    path = None
    for rel in ("retagged/dswp-2014-2016-retagged-maor-2025.csv",
                "S14/dswp-2014-2016-retagged-maor-2025.csv", "retag.csv"):
        cand = root / rel
        if cand.exists():
            path = cand
            break
    if path is None:
        raise FileNotFoundError("S19A CSV not found")
    blob = read_verified(path, PINNED_S19A_SHA)
    rows = []
    rdr = csv.DictReader(blob.decode("utf-8-sig").splitlines())
    for rid, r in enumerate(rdr, start=2):
        tag = r["Tag"].strip()
        rec = r["REC"].strip()
        date = PREFIX_DATE[tag[2:5]]
        fs = r["Focal"].strip()
        focal = 1 if fs in ("1", "1.0") else (0 if fs in ("0", "0.0") else None)
        valid = True
        try:
            tsto = Decimal(r["TsTo"].strip())
            nc = int(Decimal(r["nClicks"].strip()))
            if not tsto.is_finite() or nc < 3:
                valid = False
        except Exception:
            tsto, nc, valid = Decimal("0"), 0, False
        icis = []
        if valid:
            for k in range(1, min(nc - 1, 40) + 1):
                try:
                    g = Decimal(r[f"ICI{k}"].strip())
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
            s = r.get(f"IPI{k}", "").strip()
            if s:
                try:
                    v = float(s)
                    if math.isfinite(v) and 0.0 < v < 65535.0:
                        ipis.append(v)
                except ValueError:
                    pass
        rows.append({
            "rid": rid, "tag": tag, "date": date, "rec": rec, "focal": focal,
            "tsto": tsto, "nc": nc, "icis": tuple(icis), "clicks": tuple(clicks),
            "ipi_med": compute_median(ipis) if ipis else None, "valid": valid,
        })
    return rows


def screen_disputed(rows: list[dict]) -> set[int]:
    by_dt: dict[str, dict[str, list[dict]]] = {}
    for r in rows:
        if r["valid"]:
            by_dt.setdefault(r["date"], {}).setdefault(r["tag"], []).append(r)
    disputed: set[int] = set()
    tol = Decimal("0.002")
    off_tol = Decimal("1.5")
    for date in sorted(by_dt):
        tags = sorted(by_dt[date])
        for i in range(len(tags)):
            for j in range(i + 1, len(tags)):
                a_list, b_list = by_dt[date][tags[i]], by_dt[date][tags[j]]
                b_by_m: dict[int, list[dict]] = {}
                for rb in b_list:
                    b_by_m.setdefault(len(rb["icis"]), []).append(rb)
                pairs = []
                for ra in a_list:
                    for rb in b_by_m.get(len(ra["icis"]), ()):
                        if ra["nc"] == rb["nc"] and all(abs(x - y) <= tol for x, y in zip(ra["icis"], rb["icis"])):
                            pairs.append((ra, rb, rb["tsto"] - ra["tsto"]))
                if not pairs:
                    continue
                hist: dict[int, int] = {}
                for _, _, diff in pairs:
                    b = round(float(diff))
                    hist[b] = hist.get(b, 0) + 1
                modal_b = max(hist, key=lambda k: hist[k])
                if hist[modal_b] >= 5:
                    kept = [(ra, rb) for ra, rb, diff in pairs if abs(diff - Decimal(modal_b)) <= off_tol]
                else:
                    kept = [(ra, rb) for ra, rb, _ in pairs]
                for ra, rb in kept:
                    if ra["focal"] == 1 and rb["focal"] == 1:
                        disputed.add(ra["rid"])
                        disputed.add(rb["rid"])
    return disputed


def trail_head(sens: dict, t: Decimal) -> tuple[float, float] | None:
    idx = int(math.floor(sens["fs"] * t))
    lo = idx - sens["n1"] + 1
    if lo < 0 or idx >= sens["cutoff"]:
        return None
    cx = cy = 0.0
    hd = sens["head"]
    for k in range(lo, idx + 1):
        v = hd[k]
        if not math.isfinite(v):
            return None
        cx += math.cos(v)
        cy += math.sin(v)
    mag = math.hypot(cx, cy)
    if mag < 1e-6:
        return None
    return cx / mag, cy / mag


def trail_pitch(sens: dict, t: Decimal) -> float | None:
    idx = int(math.floor(sens["fs"] * t))
    lo = idx - sens["n1"] + 1
    if lo < 0 or idx >= sens["cutoff"]:
        return None
    tot = 0.0
    pt = sens["pitch"]
    for k in range(lo, idx + 1):
        v = pt[k]
        if not math.isfinite(v):
            return None
        tot += v
    return tot / sens["n1"]


def trail_depth(sens: dict, t: Decimal) -> float | None:
    idx = int(math.floor(sens["fs"] * t))
    lo = idx - sens["n1"] + 1
    if lo < 0 or idx >= sens["cutoff"]:
        return None
    buf = []
    pp = sens["p"]
    for k in range(lo, idx + 1):
        v = pp[k]
        if not math.isfinite(v):
            return None
        buf.append(v)
    return compute_median(buf)


def h_deg(a: tuple[float, float], b: tuple[float, float]) -> float:
    dot = max(-1.0, min(1.0, a[0] * b[0] + a[1] * b[1]))
    return math.degrees(math.acos(dot))


def build_cases(tag: str, rows: list[dict], sens: dict, disputed: set[int], axis: str, space: bool = True) -> tuple[list[dict], int]:
    by_rec: dict[str, list[dict]] = {}
    for r in rows:
        if r["tag"] == tag:
            by_rec.setdefault(r["rec"], []).append(r)
    for lst in by_rec.values():
        lst.sort(key=lambda x: (x["tsto"], x["rid"]))

    d002 = Decimal("0.002")
    d010 = Decimal("0.010")
    d05 = Decimal("0.5")
    d1 = Decimal("1")
    d5 = Decimal("5")
    d6 = Decimal("6")
    d15 = Decimal("15")
    lim = math.pi / 3.0

    steep_excl = 0
    pool = []
    for rec in sorted(by_rec):
        lst = by_rec[rec]
        for r in lst:
            if r["focal"] != 1 or not r["valid"] or r["rid"] in disputed:
                continue
            tb1 = r["tsto"]
            tpred = tb1 + d1
            if tb1 - d6 < 0:
                continue
            dp1 = trail_depth(sens, tpred)
            dp0 = trail_depth(sens, tpred - d5)
            pb1 = trail_pitch(sens, tb1)
            ppred = trail_pitch(sens, tpred)
            if None in (dp1, dp0, pb1, ppred):
                continue

            if axis == "yaw":
                h0 = trail_head(sens, tb1 - d5)
                h1 = trail_head(sens, tb1)
                h2 = trail_head(sens, tpred)
                h3 = trail_head(sens, tpred + d5)
                if None in (h0, h1, h2, h3):
                    continue
                pmax = 0.0
                ok = True
                for m in range(1, 11):
                    hm = trail_head(sens, tb1 - d05 * Decimal(m))
                    if hm is None:
                        ok = False
                        break
                    ang = h_deg(hm, h1)
                    if ang > pmax:
                        pmax = ang
                if not ok:
                    continue
                if abs(pb1) > lim or abs(ppred) > lim:
                    steep_excl += 1
                    continue
                d_pre = h_deg(h0, h1)
                d_dur = h_deg(h1, h2)
                d_post = h_deg(h2, h3)
            else:
                p0 = trail_pitch(sens, tb1 - d5)
                p3 = trail_pitch(sens, tpred + d5)
                if None in (p0, p3):
                    continue
                pmax = 0.0
                ok = True
                for m in range(1, 11):
                    pm = trail_pitch(sens, tb1 - d05 * Decimal(m))
                    if pm is None:
                        ok = False
                        break
                    ang = math.degrees(abs(pb1 - pm))
                    if ang > pmax:
                        pmax = ang
                if not ok:
                    continue
                d_pre = math.degrees(abs(pb1 - p0))
                d_dur = math.degrees(abs(ppred - pb1))
                d_post = math.degrees(abs(p3 - ppred))

            other15 = 0
            wear15 = 0
            prior_a = 0.0
            ambig = False
            echo = False
            entries = []
            b_obs = [c for c in r["clicks"] if c <= tpred]
            for o in lst:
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
                        wear15 += 1
                elif -d010 < dt < d010:
                    if o["focal"] in (0, None):
                        ambig = True
                elif d010 <= dt <= d1:
                    if o["focal"] is None:
                        ambig = True
                    elif o["focal"] == 0:
                        a_obs = [c for c in o["clicks"] if c <= tpred]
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
            if other15 == 0 or ambig or (not entries and echo):
                continue
            cue = 1 if entries else 0
            ipi_d = None
            if entries and r["ipi_med"] is not None and entries[0]["ipi_med"] is not None:
                ipi_d = abs(entries[0]["ipi_med"] - r["ipi_med"])
            feats = (
                math.log1p(d_pre), math.log1p(pmax), math.log1p(d_dur),
                dp1, (dp1 - dp0) / 5.0, abs(ppred),
                float(len(b_obs)), float(other15), float(wear15), prior_a,
            )
            pool.append((tb1, {
                "tag": tag, "date": r["date"], "rid": r["rid"], "cue": cue,
                "ipi_d": ipi_d, "y_post": math.log1p(d_post), "y_pre": math.log1p(d_pre),
                "feats": feats,
            }))

    pool.sort(key=lambda item: (item[0], item[1]["rid"]))
    if not space:
        return [x for _, x in pool], steep_excl
    out = []
    prev_t: Decimal | None = None
    for tb1, item in pool:
        if prev_t is None or tb1 >= prev_t + d5:
            out.append(item)
            prev_t = tb1
    return out, steep_excl


def cholesky_solve(mat: list[list[float]], rhs: list[float]) -> list[float]:
    """Solve SPD system mat * x = rhs via Cholesky factorization L L^T = mat."""
    n = len(rhs)
    L = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = mat[i][j]
            for k in range(j):
                s -= L[i][k] * L[j][k]
            if i == j:
                if s <= 0.0:
                    raise RuntimeError(f"Matrix not SPD at pivot {i}: {s}")
                L[i][j] = math.sqrt(s)
            else:
                L[i][j] = s / L[j][j]
    # Forward substitution L y = rhs.
    y = [0.0] * n
    for i in range(n):
        s = rhs[i]
        for k in range(i):
            s -= L[i][k] * y[k]
        y[i] = s / L[i][i]
    # Backward substitution L^T x = y.
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        s = y[i]
        for k in range(i + 1, n):
            s -= L[k][i] * x[k]
        x[i] = s / L[i][i]
    # Verify residual.
    max_res = max(abs(sum(mat[i][j] * x[j] for j in range(n)) - rhs[i]) for i in range(n))
    if max_res > 1e-9:
        raise RuntimeError(f"Cholesky residual too large: {max_res}")
    return x


def fit_cholesky_ridge(xs: list[list[float]], ys: list[float], dates: list[str], lam: float = 10.0):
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
    ata = [[0.0] * dim for _ in range(dim)]
    aty = [0.0] * dim
    for i in range(n):
        w = ws[i]
        z = [1.0] + [((xs[i][j] - mu[j]) / sd[j]) if sd[j] > 0.0 else 0.0 for j in range(p)]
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
    coef = cholesky_solve(ata, aty)
    return coef[0], coef[1:], mu, sd


def pred_ridge(xs: list[list[float]], model) -> list[float]:
    b0, b, mu, sd = model
    res = []
    for row in xs:
        v = b0
        for xj, bj, mj, sj in zip(row, b, mu, sd):
            if sj > 0.0:
                v += bj * (xj - mj) / sj
        res.append(v)
    return res


def eval_lodo(cases: list[dict], fidx: list[int], ykey: str = "y_post", lam: float = 10.0) -> dict:
    dates = sorted({c["date"] for c in cases})
    mses_b, mses_c, betas = [], [], []
    for held in dates:
        tr = [c for c in cases if c["date"] != held]
        te = [c for c in cases if c["date"] == held]
        xb_tr = [[c["feats"][k] for k in fidx] for c in tr]
        xb_te = [[c["feats"][k] for k in fidx] for c in te]
        xc_tr = [row + [float(c["cue"])] for row, c in zip(xb_tr, tr)]
        xc_te = [row + [float(c["cue"])] for row, c in zip(xb_te, te)]
        y_tr = [c[ykey] for c in tr]
        y_te = [c[ykey] for c in te]
        d_tr = [c["date"] for c in tr]
        mb = fit_cholesky_ridge(xb_tr, y_tr, d_tr, lam)
        mc = fit_cholesky_ridge(xc_tr, y_tr, d_tr, lam)
        pb = pred_ridge(xb_te, mb)
        pc = pred_ridge(xc_te, mc)
        mses_b.append(sum((y - p) ** 2 for y, p in zip(y_te, pb)) / len(y_te))
        mses_c.append(sum((y - p) ** 2 for y, p in zip(y_te, pc)) / len(y_te))
        b_raw = (mc[1][-1] / mc[3][-1]) if mc[3][-1] > 0.0 else 0.0
        betas.append(b_raw)
    eq_b = sum(mses_b) / len(dates)
    eq_c = sum(mses_c) / len(dates)

    xb_all = [[c["feats"][k] for k in fidx] for c in cases]
    xc_all = [row + [float(c["cue"])] for row, c in zip(xb_all, cases)]
    y_all = [c[ykey] for c in cases]
    d_all = [c["date"] for c in cases]
    mfb = fit_cholesky_ridge(xb_all, y_all, d_all, lam)
    mfc = fit_cholesky_ridge(xc_all, y_all, d_all, lam)
    full_b = (mfc[1][-1] / mfc[3][-1]) if mfc[3][-1] > 0.0 else 0.0
    return {
        "eq_base": eq_b, "eq_cue": eq_c, "eq_gain": eq_b - eq_c,
        "full_beta": full_b, "pos_folds": sum(1 for b in betas if b > 0.0),
        "models": (mfb, mfc),
    }


def eval_frozen(models, cases: list[dict], fidx: list[int]) -> dict:
    mb, mc = models
    by_d: dict[str, list[dict]] = {}
    for c in cases:
        by_d.setdefault(c["date"], []).append(c)
    mb_list, mc_list = [], []
    for d in sorted(by_d):
        grp = by_d[d]
        xb = [[c["feats"][k] for k in fidx] for c in grp]
        xc = [row + [float(c["cue"])] for row, c in zip(xb, grp)]
        ys = [c["y_post"] for c in grp]
        pb = pred_ridge(xb, mb)
        pc = pred_ridge(xc, mc)
        mb_list.append(sum((y - p) ** 2 for y, p in zip(ys, pb)) / len(ys))
        mc_list.append(sum((y - p) ** 2 for y, p in zip(ys, pc)) / len(ys))
    eb = sum(mb_list) / len(mb_list)
    ec = sum(mc_list) / len(mc_list)
    return {"base": eb, "cue": ec, "gain": eb - ec}


def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: python3 -I check.py <input_dir>", file=sys.stderr)
        sys.exit(2)
    root = Path(sys.argv[1])
    rows = load_codas(root)
    disputed = screen_disputed(rows)
    assert len(rows) == 3933 and len(disputed) == 102, f"Row/dispute mismatch: {len(rows)}, {len(disputed)}"

    all_tags = sorted(set(DEV_PRI + DEV_ALT + LAT_PRI + LAT_ALT))
    sensors = {t: load_tag_mat(root, t) for t in all_tags}

    f_all = list(range(10))
    f_plac = [3, 4, 5, 6, 7, 8, 9]
    max_float_diff = 0.0

    for axis in ("yaw", "pitch"):
        exp = EXPECTED[axis]

        def gather(tags, space=True):
            cs = []
            st = 0
            for t in tags:
                c_t, s_t = build_cases(t, rows, sensors[t], disputed, axis=axis, space=space)
                cs.extend(c_t)
                st += s_t
            return cs, st

        dev, st_dev = gather(DEV_PRI, True)
        lat, st_lat = gather(LAT_PRI, True)
        c1_dev = sum(c["cue"] for c in dev)
        c0_dev = len(dev) - c1_dev
        c1_lat = sum(c["cue"] for c in lat)
        c0_lat = len(lat) - c1_lat

        res = eval_lodo(dev, f_all, "y_post", 10.0)
        jk = [eval_lodo([c for c in dev if c["date"] != d], f_all, "y_post", 10.0)["eq_gain"]
              for d in sorted({c["date"] for c in dev})]
        plac = eval_lodo(dev, f_plac, "y_pre", 10.0)
        lat_res = eval_frozen(res["models"], lat, f_all)

        alt_dev, _ = gather(DEV_ALT, True)
        res_alt = eval_lodo(alt_dev, f_all, "y_post", 10.0)
        shallow = [c for c in dev if c["feats"][3] <= 50.0]
        res_sh = eval_lodo(shallow, f_all, "y_post", 10.0)
        settled = [c for c in dev if c["feats"][1] <= math.log1p(15.0)]
        res_set = eval_lodo(settled, f_all, "y_post", 10.0)
        ipi = [c for c in dev if c["cue"] == 0 or (c["ipi_d"] is not None and c["ipi_d"] >= 0.15)]
        res_ipi = eval_lodo(ipi, f_all, "y_post", 10.0)
        unsp, _ = gather(DEV_PRI, False)
        res_unsp = eval_lodo(unsp, f_all, "y_post", 10.0)

        got = {
            "n_dev": len(dev), "c1_dev": c1_dev, "c0_dev": c0_dev, "steep_dev": st_dev,
            "n_lat": len(lat), "c1_lat": c1_lat, "c0_lat": c0_lat, "steep_lat": st_lat,
            "eq_base": res["eq_base"], "eq_cue": res["eq_cue"], "eq_gain": res["eq_gain"],
            "full_beta": res["full_beta"], "pos_folds": res["pos_folds"],
            "jk_min": min(jk), "jk_max": max(jk),
            "placebo_gain": plac["eq_gain"],
            "later_base": lat_res["base"], "later_cue": lat_res["cue"], "later_gain": lat_res["gain"],
            "alt_dev_n": len(alt_dev), "alt_dev_gain": res_alt["eq_gain"],
            "shallow_n": len(shallow), "shallow_gain": res_sh["eq_gain"],
            "settled_n": len(settled), "settled_gain": res_set["eq_gain"],
            "ipi_n": len(ipi), "ipi_gain": res_ipi["eq_gain"],
            "unspaced_n": len(unsp), "unspaced_gain": res_unsp["eq_gain"],
        }

        print(f"=== INDEPENDENT CHOLESKY CHECK: {axis.upper()} ===")
        for k, ev in exp.items():
            gv = got[k]
            if isinstance(ev, int):
                assert gv == ev, f"{axis}.{k}: got {gv} != expected {ev}"
            else:
                diff = abs(round(gv, 6) - ev)
                raw_diff = abs(gv - ev)
                max_float_diff = max(max_float_diff, diff)
                assert diff < 1e-6 and raw_diff < 1e-6, f"{axis}.{k}: got {gv:.8f}, expected {ev:.6f} (diff={raw_diff:.2e})"
        print(f"  Counts: dev N={got['n_dev']} (c1={got['c1_dev']}, c0={got['c0_dev']}, steep={got['steep_dev']}); "
              f"later N={got['n_lat']} (c1={got['c1_lat']}, c0={got['c0_lat']}, steep={got['steep_lat']})")
        print(f"  LODO:   base={got['eq_base']:.6f}, cue={got['eq_cue']:.6f}, gain={got['eq_gain']:+.6f}, "
              f"beta={got['full_beta']:+.6f}, pos_folds={got['pos_folds']}/7")
        print(f"  Guards: jk=[{got['jk_min']:+.6f}, {got['jk_max']:+.6f}], placebo={got['placebo_gain']:+.6f}, "
              f"later_gain={got['later_gain']:+.6f}")
        print(f"  [PASS] All {len(exp)} integer & floating-point assertions matched score.py (< 1e-6)")

    print(f"\nINDEPENDENT CHECKER PARITY: PASS (max rounded diff = {max_float_diff:.2e})")


if __name__ == "__main__":
    main()
