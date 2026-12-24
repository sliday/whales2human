"""Independent second implementation for Iteration 05 (body-roll).

Written completely from scratch with ZERO imports from score.py or overlap_turn.py:
- Independent MATLAB v5 binary reader (verifying pinned SHA-256 digests)
- Exact Decimal timestamp and window arithmetic
- Independent Cholesky (L L^T) ridge linear solver
- Asserts exact count equality and < 1e-6 parity on all key scores.
"""
from __future__ import annotations

import argparse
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

# Pinned SHA-256 checksums.
S19A_DIGEST = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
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

PREFIX_TO_DATE = {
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

DEV_TAGS = ["sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a"]
DEV_ALT_TAGS = ["sw106b", "sw114b", "sw119b", "sw061b", "sw078c", "sw085a", "sw090b"]
LATER_TAGS = ["sw091b", "sw097a", "sw100b", "sw103a", "sw115b", "sw133b", "sw134a"]
LATER_ALT_TAGS = ["sw091a", "sw097a", "sw100a", "sw103a", "sw115b", "sw133a", "sw134a"]

# Reference values produced by score.py for exact parity verification (< 1e-6).
EXPECTED_PARITY = {
    "s19a_rows": 3933,
    "disputed_rows": 102,
    "dev_n": 427,
    "dev_cue1": 121,
    "dev_cue0": 306,
    "dev_eq_base": 1.123958,
    "dev_eq_cue": 1.152049,
    "dev_eq_gain": -0.028091,
    "dev_full_beta": 0.032073,
    "dev_pos_folds": 5,
    "jk_min": -0.045863,
    "jk_max": -0.006097,
    "placebo_base": 1.012973,
    "placebo_cue": 1.009560,
    "placebo_gain": 0.003414,
    "placebo_beta": -0.330615,
    "later_n": 93,
    "later_cue1": 28,
    "later_cue0": 65,
    "later_base": 1.132873,
    "later_cue": 1.124416,
    "later_gain": 0.008457,
    "alt_dev_n": 355,
    "alt_dev_cue1": 108,
    "alt_dev_gain": -0.014123,
    "alt_later_n": 85,
    "alt_later_gain": 0.004342,
    "exc_dev_base": 0.591669,
    "exc_dev_cue": 0.614670,
    "exc_dev_gain": -0.023001,
    "exc_later_gain": -0.000243,
    "settled_n": 234,
    "settled_cue1": 70,
    "settled_gain": -0.010872,
    "ipi_n": 363,
    "ipi_cue1": 57,
    "ipi_gain": -0.023132,
    "unspaced_n": 686,
    "unspaced_cue1": 217,
    "unspaced_gain": -0.046632,
    "lam1_gain": -0.028579,
    "lam50_gain": -0.026357,
}


def verified_read(filepath: Path, digest: str) -> bytes:
    blob = filepath.read_bytes()
    actual = hashlib.sha256(blob).hexdigest()
    if actual != digest:
        raise RuntimeError(f"Checksum mismatch on {filepath.name}: {actual} != {digest}")
    return blob


def read_mat_subelement(buf: memoryview, offset: int) -> tuple[int, memoryview, int]:
    """Read one MATLAB v5 data element (handles both normal and small-data tags)."""
    first_word, second_word = struct.unpack_from("<II", buf, offset)
    small_nbytes = (first_word >> 16) & 0xFFFF
    if small_nbytes != 0:
        dtype = first_word & 0xFFFF
        data = buf[offset + 4:offset + 4 + small_nbytes]
        return dtype, data, offset + 8
    dtype = first_word
    nbytes = second_word
    data = buf[offset + 8:offset + 8 + nbytes]
    padded = (nbytes + 7) & ~7
    return dtype, data, offset + 8 + padded


def parse_mat_v5_vars(raw_bytes: bytes, wanted: set[str]) -> dict[str, tuple[tuple[int, int], list[float]]]:
    """Independent MATLAB v5 parser supporting miCOMPRESSED and miMATRIX numeric arrays."""
    if len(raw_bytes) < 128 or raw_bytes[126:128] != b"IM":
        raise ValueError("Not a little-endian MATLAB v5 file")
    fmt_map = {
        1: ("b", 1), 2: ("B", 1), 3: ("h", 2), 4: ("H", 2),
        5: ("i", 4), 6: ("I", 4), 7: ("f", 4), 9: ("d", 8),
    }
    mv = memoryview(raw_bytes)
    pos = 128
    out: dict[str, tuple[tuple[int, int], list[float]]] = {}
    while pos < len(raw_bytes):
        el_type, el_bytes = struct.unpack_from("<II", mv, pos)
        payload = mv[pos + 8:pos + 8 + el_bytes]
        pos += 8 + el_bytes
        if el_type == 15:  # miCOMPRESSED
            decomp = zlib.decompress(payload)
            dmv = memoryview(decomp)
            inner_type, inner_data, _ = read_mat_subelement(dmv, 0)
        elif el_type == 14:  # miMATRIX
            inner_type = 14
            inner_data = payload
            pos += (8 - (el_bytes % 8)) % 8
        else:
            continue
        if inner_type != 14:
            continue
        # Parse miMATRIX subelements: flags, dims, name, real_part.
        sub_pos = 0
        _, flags_data, sub_pos = read_mat_subelement(inner_data, sub_pos)
        mx_class = flags_data[0]
        _, dims_data, sub_pos = read_mat_subelement(inner_data, sub_pos)
        dims = struct.unpack_from(f"<{len(dims_data)//4}i", dims_data, 0)
        _, name_data, sub_pos = read_mat_subelement(inner_data, sub_pos)
        var_name = bytes(name_data).decode("ascii", errors="ignore")
        if var_name not in wanted:
            continue
        if mx_class not in (6, 7, 8, 9, 10, 11, 12, 13):  # numeric classes
            continue
        val_type, val_data, _ = read_mat_subelement(inner_data, sub_pos)
        code, itemsize = fmt_map[val_type]
        count = len(val_data) // itemsize
        vals = list(struct.unpack(f"<{count}{code}", val_data))
        out[var_name] = ((dims[0], dims[1]), [float(v) for v in vals])
    return out


def load_tag_prh(root: Path, tag: str) -> dict:
    _, fname, digest = S06_MANIFEST[tag]
    raw = verified_read(root / "S06" / fname, digest)
    vars_dict = parse_mat_v5_vars(raw, {"fs", "p", "pitch", "head", "roll"})
    for key in ("fs", "p", "pitch", "head", "roll"):
        if key not in vars_dict:
            raise ValueError(f"{fname}: missing {key}")
    fs_val = vars_dict["fs"][1][0]
    if fs_val not in (10.0, 12.5):
        raise ValueError(f"{fname}: unexpected fs {fs_val}")
    fs_dec = Decimal("10") if fs_val == 10.0 else Decimal("12.5")
    n1 = 10 if fs_val == 10.0 else 12
    p = vars_dict["p"][1]
    pitch = vars_dict["pitch"][1]
    head = vars_dict["head"][1]
    roll = vars_dict["roll"][1]
    n = len(p)
    assert n == len(pitch) == len(head) == len(roll) and n > 200
    assert max(abs(x) for x in pitch if math.isfinite(x)) <= math.pi / 2 + 0.15
    assert max(abs(x) for x in head if math.isfinite(x)) <= math.pi + 0.15
    assert max(abs(x) for x in roll if math.isfinite(x)) <= math.pi + 0.15
    p[0] = p[1]
    if tag in RELEASE_CUTOFFS:
        end_idx = min(n, int(math.floor(fs_dec * (Decimal(RELEASE_CUTOFFS[tag]) - Decimal("30")))))
    else:
        end_idx = max(0, n - int(math.ceil(fs_val * 30.0)))
    return {"tag": tag, "fs": fs_dec, "n1": n1, "end_idx": end_idx, "p": p, "pitch": pitch, "roll": roll}


def load_codas(root: Path) -> list[dict]:
    for rel in ("retagged/dswp-2014-2016-retagged-maor-2025.csv", "S14/dswp-2014-2016-retagged-maor-2025.csv", "retag.csv"):
        cand = root / rel
        if cand.exists():
            path = cand
            break
    else:
        raise FileNotFoundError("S19A CSV not found")
    raw = verified_read(path, S19A_DIGEST).decode("utf-8-sig")
    out = []
    for row_id, r in enumerate(csv.DictReader(raw.splitlines()), start=2):
        tag = r["Tag"].strip()
        rec = r["REC"].strip()
        date = PREFIX_TO_DATE[tag[2:5]]
        f_txt = r["Focal"].strip()
        focal = 1 if f_txt in ("1", "1.0") else (0 if f_txt in ("0", "0.0") else None)
        valid = True
        try:
            tsto = Decimal(r["TsTo"].strip())
            nclicks = int(Decimal(r["nClicks"].strip()))
            if not tsto.is_finite() or nclicks < 3:
                valid = False
        except Exception:
            tsto, nclicks, valid = Decimal("0"), 0, False
        icis = []
        if valid:
            for k in range(1, min(nclicks - 1, 40) + 1):
                try:
                    gap = Decimal(r[f"ICI{k}"].strip())
                    if not gap.is_finite() or gap <= 0:
                        valid = False
                        break
                    icis.append(gap)
                except Exception:
                    valid = False
                    break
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
            txt = r.get(f"IPI{k}", "").strip()
            if txt:
                try:
                    val = float(txt)
                    if math.isfinite(val) and 0.0 < val < 65535.0:
                        ipis.append(val)
                except ValueError:
                    pass
        ipi_med = statistics.median(ipis) if ipis else None
        out.append({
            "row_id": row_id, "tag": tag, "date": date, "rec": rec,
            "focal": focal, "tsto": tsto, "nclicks": nclicks,
            "icis": tuple(icis), "clicks": tuple(clicks), "ipi_med": ipi_med, "valid": valid,
        })
    return out


def screen_disputed_rows(rows: list[dict]) -> set[int]:
    by_dt: dict[str, dict[str, list[dict]]] = defaultdict(lambda: defaultdict(list))
    for r in rows:
        if r["valid"]:
            by_dt[r["date"]][r["tag"]].append(r)
    disputed: set[int] = set()
    tol = Decimal("0.002")
    for date, tmap in sorted(by_dt.items()):
        tlist = sorted(tmap.keys())
        for i in range(len(tlist)):
            for j in range(i + 1, len(tlist)):
                l1, l2 = tmap[tlist[i]], tmap[tlist[j]]
                idx2 = defaultdict(list)
                for r2 in l2:
                    idx2[(r2["nclicks"], len(r2["icis"]))].append(r2)
                matches = []
                for r1 in l1:
                    for r2 in idx2.get((r1["nclicks"], len(r1["icis"])), ()):
                        if all(abs(a - b) <= tol for a, b in zip(r1["icis"], r2["icis"])):
                            matches.append((r1, r2, r2["tsto"] - r1["tsto"]))
                if not matches:
                    continue
                hist = Counter(round(float(dt)) for _, _, dt in matches)
                mode_bin, mode_cnt = hist.most_common(1)[0]
                if mode_cnt >= 5:
                    kept = [(a, b) for a, b, dt in matches if abs(dt - Decimal(mode_bin)) <= Decimal("1.5")]
                else:
                    kept = [(a, b) for a, b, _ in matches]
                for a, b in kept:
                    if a["focal"] == 1 and b["focal"] == 1:
                        disputed.add(a["row_id"])
                        disputed.add(b["row_id"])
    return disputed


def roll_unit_vec(s: dict, t: Decimal) -> tuple[float, float] | None:
    i = int(math.floor(s["fs"] * t))
    lo = i - s["n1"] + 1
    if lo < 0 or i >= s["end_idx"]:
        return None
    roll = s["roll"]
    cx = 0.0
    sy = 0.0
    for k in range(lo, i + 1):
        v = roll[k]
        if not math.isfinite(v):
            return None
        cx += math.cos(v)
        sy += math.sin(v)
    mag = math.sqrt(cx * cx + sy * sy)
    if mag < 1e-6:
        return None
    return cx / mag, sy / mag


def circ_deg(a: tuple[float, float], b: tuple[float, float]) -> float:
    dot = max(-1.0, min(1.0, a[0] * b[0] + a[1] * b[1]))
    return math.degrees(math.acos(dot))


def depth_abs_pitch(s: dict, t: Decimal) -> tuple[float, float] | None:
    i = int(math.floor(s["fs"] * t))
    lo = i - s["n1"] + 1
    if lo < 0 or i >= s["end_idx"]:
        return None
    p_vals = []
    pt_sum = 0.0
    for k in range(lo, i + 1):
        pk = s["p"][k]
        ptk = s["pitch"][k]
        if not (math.isfinite(pk) and math.isfinite(ptk)):
            return None
        p_vals.append(pk)
        pt_sum += ptk
    return statistics.median(p_vals), abs(pt_sum / s["n1"])


def build_cases_for_tags(tags: list[str], rows: list[dict], sensors: dict[str, dict], disputed: set[int], spacing: bool = True) -> list[dict]:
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
        by_rec = defaultdict(list)
        for r in rows:
            if r["tag"] == tag:
                by_rec[r["rec"]].append(r)
        for lst in by_rec.values():
            lst.sort(key=lambda x: (x["tsto"], x["row_id"]))
        elig = []
        for rec, rec_rows in sorted(by_rec.items()):
            for r in rec_rows:
                if r["focal"] != 1 or not r["valid"] or r["row_id"] in disputed:
                    continue
                t_b1 = r["tsto"]
                t_pred = t_b1 + d1
                if t_b1 - d6 < 0:
                    continue
                i0 = int(math.floor(s["fs"] * (t_b1 - d6)))
                i1 = int(math.floor(s["fs"] * (t_pred + d5)))
                if i0 < 0 or i1 >= s["end_idx"]:
                    continue
                if any(not math.isfinite(s["roll"][k]) for k in range(i0, i1 + 1)):
                    continue
                r_pre5 = roll_unit_vec(s, t_b1 - d5)
                r_b1 = roll_unit_vec(s, t_b1)
                r_pred = roll_unit_vec(s, t_pred)
                r_post5 = roll_unit_vec(s, t_pred + d5)
                dp0 = depth_abs_pitch(s, t_pred)
                dp_pre = depth_abs_pitch(s, t_pred - d5)
                if None in (r_pre5, r_b1, r_pred, r_post5, dp0, dp_pre):
                    continue
                pre_vecs = [roll_unit_vec(s, t_b1 - d05 * Decimal(m)) for m in range(1, 11)]
                post_vecs = [roll_unit_vec(s, t_pred + d05 * Decimal(m)) for m in range(1, 11)]
                if any(v is None for v in pre_vecs) or any(v is None for v in post_vecs):
                    continue
                prior_path = max(circ_deg(v, r_b1) for v in pre_vecs)
                exc_deg = max(circ_deg(r_pred, v) for v in post_vecs)

                other_15 = 0
                wearer_15 = 0
                prior_a = 0.0
                ambig = False
                echo_flag = False
                clean = []
                b_obs = [c for c in r["clicks"] if c <= t_pred]

                for o in rec_rows:
                    if o["row_id"] == r["row_id"] or not o["valid"]:
                        continue
                    dt = o["tsto"] - t_b1
                    if dt < -d15:
                        if o["focal"] == 0 and o["clicks"] and o["clicks"][-1] >= t_b1:
                            if any(t_b1 <= c <= t_pred for c in o["clicks"]):
                                prior_a = 1.0
                        continue
                    if dt > d1:
                        break
                    if -d15 <= dt <= -d010:
                        if o["focal"] == 0:
                            other_15 += 1
                            if any(t_b1 <= c <= t_pred for c in o["clicks"]):
                                prior_a = 1.0
                        elif o["focal"] == 1:
                            wearer_15 += 1
                    elif -d010 < dt < d010:
                        if o["focal"] == 0 or o["focal"] is None:
                            ambig = True
                    elif d010 <= dt <= d1:
                        if o["focal"] is None:
                            ambig = True
                        elif o["focal"] == 0:
                            a_obs = [c for c in o["clicks"] if c <= t_pred]
                            shared = sum(1 for ca in a_obs if any(abs(ca - cb) <= d002 for cb in b_obs))
                            same_g = (
                                len(a_obs) >= 3 and len(a_obs) == len(b_obs)
                                and all(abs((a_obs[k + 1] - a_obs[k]) - (b_obs[k + 1] - b_obs[k])) <= d002 for k in range(len(a_obs) - 1))
                            )
                            if shared >= 2 or same_g:
                                echo_flag = True
                            else:
                                clean.append(o)
                if other_15 == 0 or ambig or (not clean and echo_flag):
                    continue
                cue = 1 if clean else 0
                ipi_diff = None
                if clean and r["ipi_med"] is not None and clean[0]["ipi_med"] is not None:
                    ipi_diff = abs(clean[0]["ipi_med"] - r["ipi_med"])
                r_pre_deg = circ_deg(r_pre5, r_b1)
                r_dur_deg = circ_deg(r_b1, r_pred)
                r_post_deg = circ_deg(r_pred, r_post5)
                vspeed = (dp0[0] - dp_pre[0]) / 5.0
                feats = (
                    math.log1p(r_pre_deg), math.log1p(prior_path), math.log1p(r_dur_deg),
                    r_pred[0], dp0[0], vspeed, dp0[1],
                    float(len(b_obs)), float(other_15), float(wearer_15), prior_a,
                )
                elig.append((t_b1, {
                    "tag": tag, "date": r["date"], "row_id": r["row_id"], "cue": cue,
                    "ipi_diff": ipi_diff, "feats": feats,
                    "y_post": math.log1p(r_post_deg),
                    "y_exc": math.log1p(exc_deg),
                    "y_pre": math.log1p(r_pre_deg),
                }))
        elig.sort(key=lambda pair: (pair[0], pair[1]["row_id"]))
        if not spacing:
            all_out.extend(item for _, item in elig)
        else:
            last_t = None
            for t_dec, item in elig:
                if last_t is None or t_dec >= last_t + d5:
                    all_out.append(item)
                    last_t = t_dec
    return all_out


def cholesky_solve(a: list[list[float]], b: list[float]) -> list[float]:
    """Solve symmetric positive-definite Ax = b via Cholesky factorization A = L L^T."""
    n = len(b)
    L = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = sum(L[i][k] * L[j][k] for k in range(j))
            if i == j:
                val = a[i][i] - s
                if val <= 1e-15:
                    raise ValueError(f"Non-positive-definite pivot at {i}: {val}")
                L[i][j] = math.sqrt(val)
            else:
                L[i][j] = (a[i][j] - s) / L[j][j]
    # Forward substitution L y = b
    y = [0.0] * n
    for i in range(n):
        y[i] = (b[i] - sum(L[i][k] * y[k] for k in range(i))) / L[i][i]
    # Backward substitution L^T x = y
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (y[i] - sum(L[k][i] * x[k] for k in range(i + 1, n))) / L[i][i]
    return x


def fit_ridge_chol(xs: list[list[float]], ys: list[float], dates: list[str], lam: float = 10.0):
    n = len(ys)
    p = len(xs[0])
    counts = Counter(dates)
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
    mat = [[0.0] * dim for _ in range(dim)]
    rhs = [0.0] * dim
    for i in range(n):
        wi = w[i]
        z = [1.0] + [((xs[i][j] - mu[j]) / sd[j]) if sd[j] > 0.0 else 0.0 for j in range(p)]
        yi = ys[i]
        for r in range(dim):
            wzr = wi * z[r]
            rhs[r] += wzr * yi
            for c in range(r, dim):
                mat[r][c] += wzr * z[c]
    for r in range(dim):
        for c in range(r):
            mat[r][c] = mat[c][r]
    for j in range(1, dim):
        mat[j][j] += lam
    coef = cholesky_solve(mat, rhs)
    return coef[0], coef[1:], mu, sd


def pred_ridge(xs: list[list[float]], mdl) -> list[float]:
    b0, b, mu, sd = mdl
    return [b0 + sum(bj * (xj - mj) / sj for xj, bj, mj, sj in zip(row, b, mu, sd) if sj > 0.0) for row in xs]


def eval_lodo(cases: list[dict], fidx: list[int], ykey: str = "y_post", lam: float = 10.0) -> dict:
    by_d = defaultdict(list)
    for c in cases:
        by_d[c["date"]].append(c)
    dates = sorted(by_d.keys())
    mses_b, mses_c, betas = [], [], []
    for h in dates:
        tr = [c for c in cases if c["date"] != h]
        te = by_d[h]
        xb_tr = [[c["feats"][k] for k in fidx] for c in tr]
        xb_te = [[c["feats"][k] for k in fidx] for c in te]
        xc_tr = [row + [float(c["cue"])] for row, c in zip(xb_tr, tr)]
        xc_te = [row + [float(c["cue"])] for row, c in zip(xb_te, te)]
        y_tr = [c[ykey] for c in tr]
        y_te = [c[ykey] for c in te]
        d_tr = [c["date"] for c in tr]
        mb = fit_ridge_chol(xb_tr, y_tr, d_tr, lam=lam)
        mc = fit_ridge_chol(xc_tr, y_tr, d_tr, lam=lam)
        pb = pred_ridge(xb_te, mb)
        pc = pred_ridge(xc_te, mc)
        mses_b.append(sum((y - p) ** 2 for y, p in zip(y_te, pb)) / len(y_te))
        mses_c.append(sum((y - p) ** 2 for y, p in zip(y_te, pc)) / len(y_te))
        betas.append((mc[1][-1] / mc[3][-1]) if mc[3][-1] > 0.0 else 0.0)
    eq_b = sum(mses_b) / len(dates)
    eq_c = sum(mses_c) / len(dates)
    xb_all = [[c["feats"][k] for k in fidx] for c in cases]
    xc_all = [row + [float(c["cue"])] for row, c in zip(xb_all, cases)]
    y_all = [c[ykey] for c in cases]
    d_all = [c["date"] for c in cases]
    mb_all = fit_ridge_chol(xb_all, y_all, d_all, lam=lam)
    mc_all = fit_ridge_chol(xc_all, y_all, d_all, lam=lam)
    full_beta = (mc_all[1][-1] / mc_all[3][-1]) if mc_all[3][-1] > 0.0 else 0.0
    return {
        "eq_base": eq_b, "eq_cue": eq_c, "eq_gain": eq_b - eq_c,
        "pos_folds": sum(1 for b in betas if b > 0.0),
        "full_beta": full_beta, "models": (mb_all, mc_all),
    }


def eval_frozen(models, cases: list[dict], fidx: list[int], ykey: str = "y_post") -> dict:
    mb, mc = models
    by_d = defaultdict(list)
    for c in cases:
        by_d[c["date"]].append(c)
    mses_b, mses_c = [], []
    for d, lst in sorted(by_d.items()):
        xb = [[c["feats"][k] for k in fidx] for c in lst]
        xc = [row + [float(c["cue"])] for row, c in zip(xb, lst)]
        ys = [c[ykey] for c in lst]
        pb = pred_ridge(xb, mb)
        pc = pred_ridge(xc, mc)
        mses_b.append(sum((y - p) ** 2 for y, p in zip(ys, pb)) / len(ys))
        mses_c.append(sum((y - p) ** 2 for y, p in zip(ys, pc)) / len(ys))
    eq_b = sum(mses_b) / len(mses_b)
    eq_c = sum(mses_c) / len(mses_c)
    return {"eq_base": eq_b, "eq_cue": eq_c, "eq_gain": eq_b - eq_c}


def main() -> None:
    ap = argparse.ArgumentParser(description="Independent Cholesky checker for Iteration 05 (body-roll).")
    ap.add_argument("input_dir", type=Path, help="External input directory ($D)")
    args = ap.parse_args()
    root = args.input_dir

    rows = load_codas(root)
    disputed = screen_disputed_rows(rows)
    all_tags = sorted(set(DEV_TAGS + DEV_ALT_TAGS + LATER_TAGS + LATER_ALT_TAGS))
    sensors = {t: load_tag_prh(root, t) for t in all_tags}

    dev = build_cases_for_tags(DEV_TAGS, rows, sensors, disputed, spacing=True)
    later = build_cases_for_tags(LATER_TAGS, rows, sensors, disputed, spacing=True)
    alt_dev = build_cases_for_tags(DEV_ALT_TAGS, rows, sensors, disputed, spacing=True)
    alt_later = build_cases_for_tags(LATER_ALT_TAGS, rows, sensors, disputed, spacing=True)
    unspaced = build_cases_for_tags(DEV_TAGS, rows, sensors, disputed, spacing=False)

    idx_all = list(range(11))
    prim = eval_lodo(dev, idx_all, ykey="y_post", lam=10.0)
    jk = [eval_lodo([c for c in dev if c["date"] != d], idx_all, ykey="y_post", lam=10.0)["eq_gain"]
          for d in sorted({c["date"] for c in dev})]
    plac = eval_lodo(dev, [3, 4, 5, 6, 7, 8, 9, 10], ykey="y_pre", lam=10.0)
    lat = eval_frozen(prim["models"], later, idx_all, ykey="y_post")
    r_alt_dev = eval_lodo(alt_dev, idx_all, ykey="y_post", lam=10.0)
    r_alt_lat = eval_frozen(prim["models"], alt_later, idx_all, ykey="y_post")
    r_exc = eval_lodo(dev, idx_all, ykey="y_exc", lam=10.0)
    r_exc_lat = eval_frozen(r_exc["models"], later, idx_all, ykey="y_exc")
    settled = [c for c in dev if c["feats"][1] <= math.log1p(15.0)]
    r_set = eval_lodo(settled, idx_all, ykey="y_post", lam=10.0)
    ipi_sub = [c for c in dev if c["cue"] == 0 or (c["ipi_diff"] is not None and c["ipi_diff"] >= 0.15)]
    r_ipi = eval_lodo(ipi_sub, idx_all, ykey="y_post", lam=10.0)
    r_unsp = eval_lodo(unspaced, idx_all, ykey="y_post", lam=10.0)
    r_lam1 = eval_lodo(dev, idx_all, ykey="y_post", lam=1.0)
    r_lam50 = eval_lodo(dev, idx_all, ykey="y_post", lam=50.0)

    got = {
        "s19a_rows": len(rows),
        "disputed_rows": len(disputed),
        "dev_n": len(dev),
        "dev_cue1": sum(c["cue"] for c in dev),
        "dev_cue0": sum(1 - c["cue"] for c in dev),
        "dev_eq_base": prim["eq_base"],
        "dev_eq_cue": prim["eq_cue"],
        "dev_eq_gain": prim["eq_gain"],
        "dev_full_beta": prim["full_beta"],
        "dev_pos_folds": prim["pos_folds"],
        "jk_min": min(jk),
        "jk_max": max(jk),
        "placebo_base": plac["eq_base"],
        "placebo_cue": plac["eq_cue"],
        "placebo_gain": plac["eq_gain"],
        "placebo_beta": plac["full_beta"],
        "later_n": len(later),
        "later_cue1": sum(c["cue"] for c in later),
        "later_cue0": sum(1 - c["cue"] for c in later),
        "later_base": lat["eq_base"],
        "later_cue": lat["eq_cue"],
        "later_gain": lat["eq_gain"],
        "alt_dev_n": len(alt_dev),
        "alt_dev_cue1": sum(c["cue"] for c in alt_dev),
        "alt_dev_gain": r_alt_dev["eq_gain"],
        "alt_later_n": len(alt_later),
        "alt_later_gain": r_alt_lat["eq_gain"],
        "exc_dev_base": r_exc["eq_base"],
        "exc_dev_cue": r_exc["eq_cue"],
        "exc_dev_gain": r_exc["eq_gain"],
        "exc_later_gain": r_exc_lat["eq_gain"],
        "settled_n": len(settled),
        "settled_cue1": sum(c["cue"] for c in settled),
        "settled_gain": r_set["eq_gain"],
        "ipi_n": len(ipi_sub),
        "ipi_cue1": sum(c["cue"] for c in ipi_sub),
        "ipi_gain": r_ipi["eq_gain"],
        "unspaced_n": len(unspaced),
        "unspaced_cue1": sum(c["cue"] for c in unspaced),
        "unspaced_gain": r_unsp["eq_gain"],
        "lam1_gain": r_lam1["eq_gain"],
        "lam50_gain": r_lam50["eq_gain"],
    }

    print("=== INDEPENDENT CHOLESKY CHECKER PARITY ===")
    max_float_diff = 0.0
    for key, exp in EXPECTED_PARITY.items():
        val = got[key]
        if isinstance(exp, int):
            if val != exp:
                raise AssertionError(f"Count mismatch on {key}: got {val}, expected {exp}")
            print(f"  [EXACT] {key:18s}: {val}")
        else:
            diff = abs(val - exp)
            if diff > max_float_diff:
                max_float_diff = diff
            if diff >= 1e-6:
                raise AssertionError(f"Float mismatch on {key}: got {val:.9f}, expected {exp:.6f} (diff={diff:.2e})")
            print(f"  [MATCH] {key:18s}: {val:+.6f} (expected {exp:+.6f}, diff={diff:.2e})")
    print(f"ALL {len(EXPECTED_PARITY)} CHECKS PASSED (max float diff vs 6-dp reference = {max_float_diff:.2e} < 1e-6)")


if __name__ == "__main__":
    main()
