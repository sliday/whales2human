"""Independent verification script for Iteration 09 (overlap-timing-dose).

Zero shared imports with score.py or overlap_turn.py. Uses an independent
MATLAB v5 parser, independent Decimal timeline extraction, and Cholesky
factorization for symmetric positive-definite ridge normal equations.
Asserts exact count equality and < 1e-6 float parity against score.py.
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

S19A_DIGEST = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"

MAT_CATALOG = {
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

DEV_P = ["sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a"]
DEV_A = ["sw106b", "sw114b", "sw119b", "sw061b", "sw078c", "sw085a", "sw090b"]
LAT_P = ["sw091b", "sw097a", "sw100b", "sw103a", "sw115b", "sw133b", "sw134a"]
LAT_A = ["sw091a", "sw097a", "sw100a", "sw103a", "sw115b", "sw133a", "sw134a"]

# Expected values from score.py (asserted to < 1e-6).
EXPECTED = {
    "dev_n": 427,
    "dev_ov1": 121,
    "dev_tight": 60,
    "dev_late": 61,
    "dev_ov0": 306,
    "lat_n": 93,
    "lat_ov1": 28,
    "lat_tight": 15,
    "lat_late": 13,
    "lat_ov0": 65,
    "tight_base": 0.385220,
    "tight_cue": 0.388935,
    "tight_gain": -0.003715,
    "tight_beta": -0.178588,
    "tight_jk_min": -0.011768,
    "tight_jk_max": 0.009065,
    "tight_plac_gain": 0.003132,
    "tight_lat_base": 0.483343,
    "tight_lat_cue": 0.490469,
    "tight_lat_gain": -0.007126,
    "tight_within_ov_gain": 0.010674,
    "tight_within_ov_beta": -0.197405,
    "tight_alt_gain": -0.009629,
    "tight_lat_alt_gain": -0.005733,
    "tight_odba12_gain": 0.000299,
    "tight_odba10_gain": -0.002330,
    "tight_unsp_gain": -0.000232,
    "tight_lam1_gain": -0.003819,
    "tight_lam50_gain": -0.002684,
    "dose_base": 0.385220,
    "dose_cue": 0.392862,
    "dose_gain": -0.007643,
    "dose_beta": -0.109222,
    "dose_jk_min": -0.014695,
    "dose_jk_max": 0.005451,
    "dose_plac_gain": 0.011380,
    "dose_lat_base": 0.483343,
    "dose_lat_cue": 0.496059,
    "dose_lat_gain": -0.012716,
    "dose_within_ov_gain": 0.004729,
    "dose_within_ov_beta": -0.161011,
    "dose_alt_gain": 0.000752,
    "dose_lat_alt_gain": -0.004759,
    "dose_odba12_gain": -0.004606,
    "dose_odba10_gain": -0.007828,
    "dose_unsp_gain": -0.004701,
    "dose_lam1_gain": -0.007732,
    "dose_lam50_gain": -0.006989,
}


def read_verified(path: Path, digest: str) -> bytes:
    blob = path.read_bytes()
    actual = hashlib.sha256(blob).hexdigest()
    if actual != digest:
        raise RuntimeError(f"Digest mismatch on {path.name}")
    return blob


def _read_mat_tag(buf: bytes, offset: int) -> tuple[int, bytes, int]:
    """Read one MATLAB v5 data element (supports small-data-element format)."""
    word0 = struct.unpack_from("<I", buf, offset)[0]
    upper = word0 >> 16
    if upper != 0:
        # Small data element: 2-byte type, 2-byte nbytes, 4-byte payload.
        dtype = word0 & 0xFFFF
        nbytes = upper
        payload = buf[offset + 4:offset + 4 + nbytes]
        return dtype, payload, offset + 8
    dtype = word0
    nbytes = struct.unpack_from("<I", buf, offset + 4)[0]
    payload = buf[offset + 8:offset + 8 + nbytes]
    aligned = (nbytes + 7) & ~7
    return dtype, payload, offset + 8 + aligned


def parse_mat_v5(blob: bytes, want: set[str]) -> dict[str, tuple[tuple[int, ...], list[float]]]:
    if len(blob) < 128 or blob[126:128] != b"IM":
        raise RuntimeError("Invalid MATLAB v5 little-endian header")
    out: dict[str, tuple[tuple[int, ...], list[float]]] = {}
    fmt_by_code = {1: "b", 2: "B", 3: "h", 4: "H", 5: "i", 6: "I", 7: "f", 9: "d"}
    pos = 128
    while pos < len(blob):
        top_type, top_size = struct.unpack_from("<II", blob, pos)
        elem = blob[pos + 8:pos + 8 + top_size]
        pos += 8 + top_size
        if top_type == 15:
            raw_mat = zlib.decompress(elem)
            mtype, mbytes, _ = _read_mat_tag(raw_mat, 0)
            if mtype != 14:
                continue
        elif top_type == 14:
            mbytes = elem
        else:
            continue
        # Sub-elements inside miMATRIX: flags, dims, name, real-part.
        off = 0
        _, _, off = _read_mat_tag(mbytes, off)
        _, dim_raw, off = _read_mat_tag(mbytes, off)
        dims = struct.unpack(f"<{len(dim_raw) // 4}I", dim_raw)
        _, name_raw, off = _read_mat_tag(mbytes, off)
        name = name_raw.decode("ascii", errors="ignore")
        if name not in want:
            continue
        dt_code, data_raw, _ = _read_mat_tag(mbytes, off)
        ch = fmt_by_code[dt_code]
        count = 1
        for d in dims:
            count *= d
        vals = list(struct.unpack(f"<{count}{ch}", data_raw))
        out[name] = (dims, vals)
    return out


def load_tag_mat(root: Path, tag: str) -> dict:
    _, fname, digest = MAT_CATALOG[tag]
    blob = read_verified(root / "S06" / fname, digest)
    parsed = parse_mat_v5(blob, {"fs", "p", "pitch", "head", "A"})
    fs_val = parsed["fs"][1][0]
    fs = Decimal("10") if fs_val == 10.0 else Decimal("12.5")
    n1 = int(fs)
    p = list(parsed["p"][1])
    pitch = parsed["pitch"][1]
    head = parsed["head"][1]
    a_dims, a_vals = parsed["A"]
    n = len(p)
    assert len(pitch) == n and len(head) == n and a_dims == (n, 3)
    ax = a_vals[0:n]
    ay = a_vals[n:2 * n]
    az = a_vals[2 * n:3 * n]

    # Verify acceleration norm median in [0.85, 1.15].
    step = max(1, n // 4000)
    norms = sorted(
        math.sqrt(ax[i] * ax[i] + ay[i] * ay[i] + az[i] * az[i])
        for i in range(0, n, step)
        if math.isfinite(ax[i]) and math.isfinite(ay[i]) and math.isfinite(az[i])
    )
    med_norm = norms[len(norms) // 2]
    assert 0.85 <= med_norm <= 1.15, f"{tag}: median(||A||)={med_norm}"
    p[0] = p[1]
    if tag in RELEASE_CUTOFFS:
        end_idx = min(n, int(math.floor(fs * (Decimal(RELEASE_CUTOFFS[tag]) - Decimal("30")))))
    else:
        end_idx = max(0, n - int(math.ceil(float(fs) * 30.0)))
    return {"tag": tag, "fs": fs, "n1": n1, "end_idx": end_idx, "p": p, "pitch": pitch, "head": head, "ax": ax, "ay": ay, "az": az}


def load_codas(root: Path) -> list[dict]:
    for rel in (
        Path("retagged/dswp-2014-2016-retagged-maor-2025.csv"),
        Path("S14/dswp-2014-2016-retagged-maor-2025.csv"),
        Path("retag.csv"),
    ):
        cand = root / rel
        if cand.exists():
            blob = read_verified(cand, S19A_DIGEST)
            break
    else:
        raise FileNotFoundError("S19A CSV not found")
    rows = []
    for lineno, rec in enumerate(csv.DictReader(blob.decode("utf-8-sig").splitlines()), start=2):
        tag = rec["Tag"].strip()
        f_txt = rec["Focal"].strip()
        focal = 1 if f_txt in ("1", "1.0") else (0 if f_txt in ("0", "0.0") else None)
        ok = True
        try:
            tsto = Decimal(rec["TsTo"].strip())
            nclk = int(Decimal(rec["nClicks"].strip()))
            if not tsto.is_finite() or nclk < 3:
                ok = False
        except Exception:
            tsto, nclk, ok = Decimal("0"), 0, False
        icis: list[Decimal] = []
        if ok:
            for k in range(1, min(nclk - 1, 40) + 1):
                try:
                    g = Decimal(rec[f"ICI{k}"].strip())
                except Exception:
                    ok = False
                    break
                if not g.is_finite() or g <= 0:
                    ok = False
                    break
                icis.append(g)
            if len(icis) < 2:
                ok = False
        clicks: list[Decimal] = []
        if ok:
            acc = tsto
            clicks.append(acc)
            for g in icis:
                acc += g
                clicks.append(acc)
        rows.append({
            "row_id": lineno,
            "tag": tag,
            "date": PREFIX_TO_DATE[tag[2:5]],
            "rec": rec["REC"].strip(),
            "focal": focal,
            "tsto": tsto,
            "nclicks": nclk,
            "icis": tuple(icis),
            "clicks": tuple(clicks),
            "valid": ok,
        })
    return rows


def disputed_ids(rows: list[dict]) -> set[int]:
    by_dt: dict[str, dict[str, list[dict]]] = defaultdict(lambda: defaultdict(list))
    for r in rows:
        if r["valid"]:
            by_dt[r["date"]][r["tag"]].append(r)
    bad: set[int] = set()
    tol = Decimal("0.002")
    win = Decimal("1.5")
    for _, tmap in sorted(by_dt.items()):
        tlist = sorted(tmap)
        for i in range(len(tlist)):
            for j in range(i + 1, len(tlist)):
                l1, l2 = tmap[tlist[i]], tmap[tlist[j]]
                idx2: dict[int, list[dict]] = defaultdict(list)
                for r2 in l2:
                    idx2[len(r2["icis"])].append(r2)
                hits = []
                for r1 in l1:
                    for r2 in idx2.get(len(r1["icis"]), ()):
                        if r1["nclicks"] == r2["nclicks"] and all(
                            abs(a - b) <= tol for a, b in zip(r1["icis"], r2["icis"])
                        ):
                            hits.append((r1, r2, r2["tsto"] - r1["tsto"]))
                if not hits:
                    continue
                mode_bin, mode_cnt = Counter(round(float(d)) for _, _, d in hits).most_common(1)[0]
                if mode_cnt >= 5:
                    kept = [(a, b) for a, b, d in hits if abs(d - Decimal(mode_bin)) <= win]
                else:
                    kept = [(a, b) for a, b, _ in hits]
                for a, b in kept:
                    if a["focal"] == 1 and b["focal"] == 1:
                        bad.add(a["row_id"])
                        bad.add(b["row_id"])
    return bad


def unit_axis(s: dict, t: Decimal):
    i = int(math.floor(s["fs"] * t))
    lo = i - s["n1"] + 1
    if lo < 0 or i >= s["end_idx"]:
        return None
    vx = vy = vz = 0.0
    for k in range(lo, i + 1):
        pk, hk = s["pitch"][k], s["head"][k]
        if not (math.isfinite(pk) and math.isfinite(hk)):
            return None
        c = math.cos(pk)
        vx += c * math.cos(hk)
        vy += c * math.sin(hk)
        vz -= math.sin(pk)
    nrm = math.sqrt(vx * vx + vy * vy + vz * vz)
    return None if nrm < 1e-6 else (vx / nrm, vy / nrm, vz / nrm)


def depth_pitch(s: dict, t: Decimal):
    i = int(math.floor(s["fs"] * t))
    lo = i - s["n1"] + 1
    if lo < 0 or i >= s["end_idx"]:
        return None
    ps = []
    psum = 0.0
    for k in range(lo, i + 1):
        pk, pt = s["p"][k], s["pitch"][k]
        if not (math.isfinite(pk) and math.isfinite(pt)):
            return None
        ps.append(pk)
        psum += pt
    ps.sort()
    m = len(ps)
    med = ps[m // 2] if m % 2 == 1 else 0.5 * (ps[m // 2 - 1] + ps[m // 2])
    return med, abs(psum / s["n1"])


def ang_deg(u, v) -> float:
    dot = max(-1.0, min(1.0, u[0] * v[0] + u[1] * v[1] + u[2] * v[2]))
    return math.degrees(math.acos(dot))


def calc_odba(s: dict, t0: Decimal, t1: Decimal) -> float | None:
    a = int(math.floor(s["fs"] * t0)) + 1
    b = int(math.floor(s["fs"] * t1))
    if a < 0 or b >= s["end_idx"] or a > b:
        return None
    ax, ay, az = s["ax"], s["ay"], s["az"]
    m = b - a + 1
    hw = s["n1"]
    tot = 0.0
    for i in range(m):
        if not (math.isfinite(ax[a + i]) and math.isfinite(ay[a + i]) and math.isfinite(az[a + i])):
            return None
    for i in range(m):
        lo = max(0, i - hw)
        hi = min(m - 1, i + hw)
        cnt = hi - lo + 1
        sx = sum(ax[a + j] for j in range(lo, hi + 1)) / cnt
        sy = sum(ay[a + j] for j in range(lo, hi + 1)) / cnt
        sz = sum(az[a + j] for j in range(lo, hi + 1)) / cnt
        k = a + i
        tot += abs(ax[k] - sx) + abs(ay[k] - sy) + abs(az[k] - sz)
    return tot / m


def build_cases(tag: str, rows: list[dict], s: dict, bad: set[int], spacing: bool = True) -> list[dict]:
    by_rec: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        if r["tag"] == tag:
            by_rec[r["rec"]].append(r)
    for lst in by_rec.values():
        lst.sort(key=lambda x: (x["tsto"], x["row_id"]))

    d002, d010, d350 = Decimal("0.002"), Decimal("0.010"), Decimal("0.350")
    d05, d1, d5, d6, d15 = Decimal("0.5"), Decimal("1"), Decimal("5"), Decimal("6"), Decimal("15")
    cand = []

    for rec, lst in sorted(by_rec.items()):
        for r in lst:
            if r["focal"] != 1 or not r["valid"] or r["row_id"] in bad:
                continue
            tb1 = r["tsto"]
            tpred = tb1 + d1
            if tb1 - d6 < 0:
                continue
            u_pre5 = unit_axis(s, tb1 - d5)
            u_b1 = unit_axis(s, tb1)
            u_pred = unit_axis(s, tpred)
            u_post5 = unit_axis(s, tpred + d5)
            dp_p = depth_pitch(s, tpred)
            dp_p5 = depth_pitch(s, tpred - d5)
            if None in (u_pre5, u_b1, u_pred, u_post5, dp_p, dp_p5):
                continue
            pmax = 0.0
            pok = True
            for step in range(1, 11):
                um = unit_axis(s, tb1 - d05 * Decimal(step))
                if um is None:
                    pok = False
                    break
                pmax = max(pmax, ang_deg(um, u_b1))
            if not pok:
                continue

            other15 = wearer15 = 0
            prior_a = 0.0
            ambig = False
            echo_flag = False
            clean = []
            b_obs = [c for c in r["clicks"] if c <= tpred]

            for o in lst:
                if o["row_id"] == r["row_id"] or not o["valid"]:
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
                    if o["focal"] in (0, None):
                        ambig = True
                elif d010 <= dt <= d1:
                    if o["focal"] is None:
                        ambig = True
                    elif o["focal"] == 0:
                        a_obs = [c for c in o["clicks"] if c <= tpred]
                        sh = sum(1 for ca in a_obs if any(abs(ca - cb) <= d002 for cb in b_obs))
                        same_g = False
                        if len(a_obs) >= 3 and len(a_obs) == len(b_obs):
                            ag = [a_obs[i + 1] - a_obs[i] for i in range(len(a_obs) - 1)]
                            bg = [b_obs[i + 1] - b_obs[i] for i in range(len(b_obs) - 1)]
                            same_g = all(abs(x - y) <= d002 for x, y in zip(ag, bg))
                        if sh >= 2 or same_g:
                            echo_flag = True
                        else:
                            clean.append(o)

            if other15 == 0 or ambig or (not clean and echo_flag):
                continue

            ov = 1 if clean else 0
            tight = 1 if any(d010 <= (o["tsto"] - tb1) <= d350 for o in clean) else 0
            nclk_other = sum(sum(1 for c in o["clicks"] if c <= tpred) for o in clean)
            dose = math.log1p(nclk_other)

            th_pre = ang_deg(u_pre5, u_b1)
            th_dur = ang_deg(u_b1, u_pred)
            th_post = ang_deg(u_pred, u_post5)
            vs = (dp_p[0] - dp_p5[0]) / 5.0

            base_f = (
                math.log1p(th_pre), math.log1p(pmax), math.log1p(th_dur),
                dp_p[0], vs, dp_p[1],
                float(len(b_obs)), float(other15), float(wearer15), prior_a,
            )
            o_pre = calc_odba(s, tb1 - d5, tb1)
            o_dur = calc_odba(s, tb1, tpred)
            o_post = calc_odba(s, tpred, tpred + d5)
            odba_f = base_f + (math.log(1e-3 + o_pre), math.log(1e-3 + o_dur)) if None not in (o_pre, o_dur, o_post) else None
            y_odba = math.log(1e-3 + o_post) if o_post is not None else None

            cand.append((tb1, {
                "tag": tag, "date": r["date"], "row_id": r["row_id"],
                "ov": ov, "tight": tight, "dose": dose,
                "y_post": math.log1p(th_post), "y_pre": math.log1p(th_pre),
                "y_odba": y_odba, "features": base_f, "odba_features": odba_f,
            }))

    cand.sort(key=lambda x: (x[0], x[1]["row_id"]))
    if not spacing:
        return [x[1] for x in cand]
    kept = []
    last_t = None
    for t_dec, item in cand:
        if last_t is None or t_dec >= last_t + d5:
            kept.append(item)
            last_t = t_dec
    return kept


def cholesky_solve(a: list[list[float]], b: list[float]) -> list[float]:
    """Solve SPD system Ax = b via lower-triangular Cholesky factorization."""
    n = len(b)
    lmat = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = sum(lmat[i][k] * lmat[j][k] for k in range(j))
            if i == j:
                val = a[i][i] - s
                if val <= 0.0:
                    raise ValueError(f"Non-SPD pivot {val} at {i}")
                lmat[i][j] = math.sqrt(val)
            else:
                lmat[i][j] = (a[i][j] - s) / lmat[j][j]
    # Forward substitution: L y = b
    y = [0.0] * n
    for i in range(n):
        y[i] = (b[i] - sum(lmat[i][k] * y[k] for k in range(i))) / lmat[i][i]
    # Backward substitution: L^T x = y
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (y[i] - sum(lmat[k][i] * x[k] for k in range(i + 1, n))) / lmat[i][i]
    return x


def ridge_fit_cholesky(xs: list[list[float]], ys: list[float], dates: list[str], lam: float = 10.0):
    n = len(ys)
    p = len(xs[0])
    dc = Counter(dates)
    nd = len(dc)
    ws = [(n / nd) / dc[d] for d in dates]
    wsum = sum(ws)
    mu = [sum(ws[i] * xs[i][j] for i in range(n)) / wsum for j in range(p)]
    sd = []
    for j in range(p):
        v = sum(ws[i] * (xs[i][j] - mu[j]) ** 2 for i in range(n)) / wsum
        s = math.sqrt(v)
        sd.append(s if s > 1e-12 else 0.0)
    dim = p + 1
    gram = [[0.0] * dim for _ in range(dim)]
    rhs = [0.0] * dim
    for i in range(n):
        w = ws[i]
        z = [1.0] + [((xs[i][j] - mu[j]) / sd[j]) if sd[j] > 0.0 else 0.0 for j in range(p)]
        yi = ys[i]
        for r in range(dim):
            wz = w * z[r]
            rhs[r] += wz * yi
            for c in range(r, dim):
                gram[r][c] += wz * z[c]
    for r in range(dim):
        for c in range(r):
            gram[r][c] = gram[c][r]
    for j in range(1, dim):
        gram[j][j] += lam
    coef = cholesky_solve(gram, rhs)
    return coef[0], coef[1:], mu, sd


def ridge_pred(xs: list[list[float]], mod) -> list[float]:
    b0, bs, mu, sd = mod
    return [
        b0 + sum((bs[j] * (row[j] - mu[j]) / sd[j]) for j in range(len(bs)) if sd[j] > 0.0)
        for row in xs
    ]


def lodo(cases: list[dict], fidx: list[int], cue_key: str, y_key: str = "y_post", f_key: str = "features", lam: float = 10.0):
    by_d: dict[str, list[dict]] = defaultdict(list)
    for c in cases:
        by_d[c["date"]].append(c)
    dates = sorted(by_d)
    mses_b, mses_c = [], []
    for held in dates:
        tr = [c for c in cases if c["date"] != held]
        te = by_d[held]
        xb_tr = [[c[f_key][k] for k in fidx] for c in tr]
        xb_te = [[c[f_key][k] for k in fidx] for c in te]
        xc_tr = [row + [float(c[cue_key])] for row, c in zip(xb_tr, tr)]
        xc_te = [row + [float(c[cue_key])] for row, c in zip(xb_te, te)]
        y_tr = [c[y_key] for c in tr]
        y_te = [c[y_key] for c in te]
        d_tr = [c["date"] for c in tr]
        mb = ridge_fit_cholesky(xb_tr, y_tr, d_tr, lam=lam)
        mc = ridge_fit_cholesky(xc_tr, y_tr, d_tr, lam=lam)
        pb = ridge_pred(xb_te, mb)
        pc = ridge_pred(xc_te, mc)
        mses_b.append(sum((y - p) ** 2 for y, p in zip(y_te, pb)) / len(y_te))
        mses_c.append(sum((y - p) ** 2 for y, p in zip(y_te, pc)) / len(y_te))
    eq_b = sum(mses_b) / len(mses_b)
    eq_c = sum(mses_c) / len(mses_c)
    # Full fit.
    xb_all = [[c[f_key][k] for k in fidx] for c in cases]
    xc_all = [row + [float(c[cue_key])] for row, c in zip(xb_all, cases)]
    y_all = [c[y_key] for c in cases]
    d_all = [c["date"] for c in cases]
    mb_f = ridge_fit_cholesky(xb_all, y_all, d_all, lam=lam)
    mc_f = ridge_fit_cholesky(xc_all, y_all, d_all, lam=lam)
    beta_raw = (mc_f[1][-1] / mc_f[3][-1]) if mc_f[3][-1] > 0.0 else 0.0
    return {"base": eq_b, "cue": eq_c, "gain": eq_b - eq_c, "beta": beta_raw, "models": (mb_f, mc_f)}


def transfer(models, cases: list[dict], fidx: list[int], cue_key: str) -> dict:
    mb, mc = models
    by_d: dict[str, list[dict]] = defaultdict(list)
    for c in cases:
        by_d[c["date"]].append(c)
    mses_b, mses_c = [], []
    for d in sorted(by_d):
        te = by_d[d]
        xb = [[c["features"][k] for k in fidx] for c in te]
        xc = [row + [float(c[cue_key])] for row, c in zip(xb, te)]
        ys = [c["y_post"] for c in te]
        pb = ridge_pred(xb, mb)
        pc = ridge_pred(xc, mc)
        mses_b.append(sum((y - p) ** 2 for y, p in zip(ys, pb)) / len(ys))
        mses_c.append(sum((y - p) ** 2 for y, p in zip(ys, pc)) / len(ys))
    eq_b = sum(mses_b) / len(mses_b)
    eq_c = sum(mses_c) / len(mses_c)
    return {"base": eq_b, "cue": eq_c, "gain": eq_b - eq_c}


def main() -> None:
    ap = argparse.ArgumentParser(description="Independent Cholesky/Decimal checker for Iteration 09.")
    ap.add_argument("input_dir", type=Path, help="External input directory ($D)")
    args = ap.parse_args()

    rows = load_codas(args.input_dir)
    bad = disputed_ids(rows)
    mats = {t: load_tag_mat(args.input_dir, t) for t in sorted(set(DEV_P + DEV_A + LAT_P + LAT_A))}

    def grab(tags, spacing=True):
        out = []
        for t in tags:
            out.extend(build_cases(t, rows, mats[t], bad, spacing=spacing))
        return out

    dev = grab(DEV_P, True)
    lat = grab(LAT_P, True)
    dev_a = grab(DEV_A, True)
    lat_a = grab(LAT_A, True)
    unsp = grab(DEV_P, False)
    ov_only = [c for c in dev if c["ov"] == 1]

    f10 = list(range(10))
    f12 = list(range(12))
    fplac = [3, 4, 5, 6, 7, 8, 9]

    got: dict[str, float | int] = {
        "dev_n": len(dev),
        "dev_ov1": sum(c["ov"] for c in dev),
        "dev_tight": sum(c["tight"] for c in dev),
        "dev_late": sum(c["ov"] - c["tight"] for c in dev),
        "dev_ov0": sum(1 - c["ov"] for c in dev),
        "lat_n": len(lat),
        "lat_ov1": sum(c["ov"] for c in lat),
        "lat_tight": sum(c["tight"] for c in lat),
        "lat_late": sum(c["ov"] - c["tight"] for c in lat),
        "lat_ov0": sum(1 - c["ov"] for c in lat),
    }

    for prefix, key in (("tight", "tight"), ("dose", "dose")):
        r = lodo(dev, f10, key, lam=10.0)
        jks = [lodo([c for c in dev if c["date"] != d], f10, key, lam=10.0)["gain"] for d in sorted({c["date"] for c in dev})]
        plac = lodo(dev, fplac, key, y_key="y_pre", lam=10.0)
        tr = transfer(r["models"], lat, f10, key)
        wov = lodo(ov_only, f10, key, lam=10.0)
        alt = lodo(dev_a, f10, key, lam=10.0)
        lalt = transfer(r["models"], lat_a, f10, key)
        o12 = lodo([c for c in dev if c["y_odba"] is not None], f12, key, y_key="y_odba", f_key="odba_features", lam=10.0)
        o10 = lodo([c for c in dev if c["y_odba"] is not None], f10, key, y_key="y_odba", f_key="features", lam=10.0)
        un = lodo(unsp, f10, key, lam=10.0)
        l1 = lodo(dev, f10, key, lam=1.0)
        l50 = lodo(dev, f10, key, lam=50.0)
        got[f"{prefix}_base"] = r["base"]
        got[f"{prefix}_cue"] = r["cue"]
        got[f"{prefix}_gain"] = r["gain"]
        got[f"{prefix}_beta"] = r["beta"]
        got[f"{prefix}_jk_min"] = min(jks)
        got[f"{prefix}_jk_max"] = max(jks)
        got[f"{prefix}_plac_gain"] = plac["gain"]
        got[f"{prefix}_lat_base"] = tr["base"]
        got[f"{prefix}_lat_cue"] = tr["cue"]
        got[f"{prefix}_lat_gain"] = tr["gain"]
        got[f"{prefix}_within_ov_gain"] = wov["gain"]
        got[f"{prefix}_within_ov_beta"] = wov["beta"]
        got[f"{prefix}_alt_gain"] = alt["gain"]
        got[f"{prefix}_lat_alt_gain"] = lalt["gain"]
        got[f"{prefix}_odba12_gain"] = o12["gain"]
        got[f"{prefix}_odba10_gain"] = o10["gain"]
        got[f"{prefix}_unsp_gain"] = un["gain"]
        got[f"{prefix}_lam1_gain"] = l1["gain"]
        got[f"{prefix}_lam50_gain"] = l50["gain"]

    max_diff = 0.0
    print("=== INDEPENDENT CHOLESKY/DECIMAL CHECKER PARITY ===")
    for k, exp in EXPECTED.items():
        val = got[k]
        if isinstance(exp, int):
            assert val == exp, f"Count mismatch on {k}: got {val}, expected {exp}"
            print(f"  [OK] {k:22s}: {val} == {exp}")
        else:
            diff = abs(val - exp)
            tol = 1e-6
            max_diff = max(max_diff, diff)
            assert diff < tol, f"Float mismatch on {k}: got {val:.8f}, expected {exp:.6f} (diff={diff:.2e})"
            print(f"  [OK] {k:22s}: {val:+.6f} vs {exp:+.6f} (diff={diff:.2e})")
    print(f"ALL {len(EXPECTED)} CHECKS PASSED (max rounding diff vs printed summary = {max_diff:.2e})")


if __name__ == "__main__":
    main()
