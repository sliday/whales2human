"""Independent second implementation for Iteration 10 (matched-overlap).

Shares ZERO code or imports with score.py or overlap_turn.py.
Uses:
  - Independent MAT v5 sub-element reader (including A matrix norm verification).
  - Exact Decimal timestamps & boundary comparisons.
  - Exact rational Fraction arithmetic for relative rhythm L1 and tempo checks.
  - Independent Cholesky decomposition solver (L L^T x = b) for ridge regression.
Asserts exact parity (< 1e-6) on all counts and scores.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from fractions import Fraction
import hashlib
import math
from pathlib import Path
import struct
import sys
import zlib

PINNED_S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"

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

D002 = Decimal("0.002")
D010 = Decimal("0.010")
D_HALF = Decimal("0.5")
D1 = Decimal("1")
D1_5 = Decimal("1.5")
D5 = Decimal("5")
D6 = Decimal("6")
D15 = Decimal("15")

F_L1_15 = Fraction(15, 100)
F_L1_25 = Fraction(25, 100)
F_TEMPO = Fraction(25, 100)


def read_checked(path: Path, expected_sha: str) -> bytes:
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected_sha:
        raise ValueError(f"SHA-256 mismatch on {path.name}")
    return data


def _read_mat_subelement(buf: bytes, offset: int) -> tuple[int, bytes, int]:
    """Read one MAT v5 data element (regular or small-data format) starting at offset."""
    word0, word1 = struct.unpack_from("<II", buf, offset)
    small_nbytes = (word0 >> 16) & 0xFFFF
    if small_nbytes != 0:
        dtype = word0 & 0xFFFF
        payload = buf[offset + 4:offset + 4 + small_nbytes]
        return dtype, payload, offset + 8
    dtype = word0
    nbytes = word1
    payload = buf[offset + 8:offset + 8 + nbytes]
    padded = ((nbytes + 7) // 8) * 8
    return dtype, payload, offset + 8 + padded


def load_mat_sensor(root: Path, tag: str) -> dict:
    _, fname, digest = MAT_CATALOG[tag]
    buf = read_checked(root / "S06" / fname, digest)
    if buf[126:128] != b"IM":
        raise ValueError(f"{fname}: not little-endian MAT v5")
    pos = 128
    wanted = {"fs", "p", "pitch", "roll", "head", "A"}
    fields = {}
    fmt_by_type = {1: "b", 2: "B", 3: "h", 4: "H", 5: "i", 6: "I", 7: "f", 9: "d"}

    while pos < len(buf):
        tag_type, nbytes = struct.unpack_from("<II", buf, pos)
        chunk = buf[pos + 8:pos + 8 + nbytes]
        pos += 8 + nbytes
        if tag_type == 15:
            chunk = zlib.decompress(chunk)
            tag_type, inner_len = struct.unpack_from("<II", chunk, 0)
            chunk = chunk[8:8 + inner_len]
        if tag_type != 14:
            continue
        sub = 0
        _, _, sub = _read_mat_subelement(chunk, sub)  # array flags
        _, dims_raw, sub = _read_mat_subelement(chunk, sub)
        nrows, ncols = struct.unpack_from("<II", dims_raw, 0)
        _, name_raw, sub = _read_mat_subelement(chunk, sub)
        name = name_raw.decode("ascii", errors="ignore")
        if name not in wanted:
            continue
        dt, data_raw, _ = _read_mat_subelement(chunk, sub)
        code = fmt_by_type[dt]
        nvals = nrows * ncols
        vals = struct.unpack(f"<{nvals}{code}", data_raw)
        fields[name] = (nrows, ncols, vals)

    fs_v = fields["fs"][2][0]
    assert fs_v in (10.0, 12.5)
    fs = Decimal("10") if fs_v == 10.0 else Decimal("12.5")
    n1 = int(fs)

    p = list(fields["p"][2])
    pitch = list(fields["pitch"][2])
    roll = list(fields["roll"][2])
    head = list(fields["head"][2])
    n = len(p)
    assert n == len(pitch) == len(roll) == len(head) and n > 200

    # Verify A (N x 3 column-major) norm ~ 1g.
    ar, ac, av = fields["A"]
    assert ar == n and ac == 3 and len(av) == 3 * n
    stride = max(1, n // 5000)
    norms = sorted(
        math.sqrt(av[k] ** 2 + av[n + k] ** 2 + av[2 * n + k] ** 2)
        for k in range(0, n, stride)
        if math.isfinite(av[k]) and math.isfinite(av[n + k]) and math.isfinite(av[2 * n + k])
    )
    med_norm = norms[len(norms) // 2]
    assert 0.85 <= med_norm <= 1.15, f"{tag}: median(||A||)={med_norm}"

    # Verify radians.
    assert max(abs(pitch[k]) for k in range(0, n, stride) if math.isfinite(pitch[k])) <= math.pi / 2 + 0.15
    assert max(abs(roll[k]) for k in range(0, n, stride) if math.isfinite(roll[k])) <= math.pi + 0.15
    assert max(abs(head[k]) for k in range(0, n, stride) if math.isfinite(head[k])) <= math.pi + 0.15

    p[0] = p[1]
    if tag in RELEASE_SEC:
        limit = min(n, int(math.floor(fs * (Decimal(RELEASE_SEC[tag]) - Decimal("30")))))
    else:
        limit = max(0, n - int(math.ceil(float(fs) * 30.0)))
    return {"fs": fs, "n1": n1, "limit": limit, "p": p, "pitch": pitch, "head": head}


def load_codas(root: Path) -> list[dict]:
    for rel in (
        "retagged/dswp-2014-2016-retagged-maor-2025.csv",
        "S14/dswp-2014-2016-retagged-maor-2025.csv",
        "retag.csv",
    ):
        cand = root / rel
        if cand.exists():
            raw = read_checked(cand, PINNED_S19A)
            break
    else:
        raise FileNotFoundError("S19A CSV not found")

    out = []
    for row_id, r in enumerate(csv.DictReader(raw.decode("utf-8-sig").splitlines()), start=2):
        tag = r["Tag"].strip()
        f_s = r["Focal"].strip()
        focal = 1 if f_s in ("1", "1.0") else (0 if f_s in ("0", "0.0") else None)
        gtype = r.get("guy_coda_type", "").strip()
        if gtype.lower() in ("", "na", "nan", "none"):
            gtype = ""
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
            t = tsto
            clicks.append(t)
            for g in icis:
                t += g
                clicks.append(t)
        out.append({
            "row_id": row_id, "tag": tag, "date": PREFIX_DATE[tag[2:5]],
            "rec": r["REC"].strip(), "focal": focal, "tsto": tsto,
            "nclicks": nclicks, "icis": icis, "clicks": clicks,
            "gtype": gtype, "valid": valid,
        })
    return out


def screen_disputed(rows: list[dict]) -> set[int]:
    by_dt: dict[str, dict[str, list[dict]]] = defaultdict(lambda: defaultdict(list))
    for r in rows:
        if r["valid"]:
            by_dt[r["date"]][r["tag"]].append(r)
    disputed: set[int] = set()
    for _, tmap in sorted(by_dt.items()):
        tags = sorted(tmap.keys())
        for i in range(len(tags)):
            for j in range(i + 1, len(tags)):
                l1, l2 = tmap[tags[i]], tmap[tags[j]]
                idx2 = defaultdict(list)
                for r2 in l2:
                    idx2[len(r2["icis"])].append(r2)
                cands = []
                for r1 in l1:
                    for r2 in idx2.get(len(r1["icis"]), ()):
                        if r1["nclicks"] == r2["nclicks"] and all(
                            abs(a - b) <= D002 for a, b in zip(r1["icis"], r2["icis"])
                        ):
                            cands.append((r1, r2, r2["tsto"] - r1["tsto"]))
                if not cands:
                    continue
                modal_bin, modal_n = Counter(round(float(dt)) for _, _, dt in cands).most_common(1)[0]
                kept = (
                    [(a, b) for a, b, dt in cands if abs(dt - Decimal(modal_bin)) <= D1_5]
                    if modal_n >= 5
                    else [(a, b) for a, b, _ in cands]
                )
                for a, b in kept:
                    if a["focal"] == 1 and b["focal"] == 1:
                        disputed.add(a["row_id"])
                        disputed.add(b["row_id"])
    return disputed


def unit_axis(s: dict, t: Decimal):
    idx = int(math.floor(s["fs"] * t))
    lo = idx - s["n1"] + 1
    if lo < 0 or idx >= s["limit"]:
        return None
    sx = sy = sz = 0.0
    for k in range(lo, idx + 1):
        pk = s["pitch"][k]
        hk = s["head"][k]
        if not (math.isfinite(pk) and math.isfinite(hk)):
            return None
        cp = math.cos(pk)
        sx += cp * math.cos(hk)
        sy += cp * math.sin(hk)
        sz -= math.sin(pk)
    nrm = math.sqrt(sx * sx + sy * sy + sz * sz)
    if nrm < 1e-6:
        return None
    return (sx / nrm, sy / nrm, sz / nrm)


def depth_pitch(s: dict, t: Decimal):
    idx = int(math.floor(s["fs"] * t))
    lo = idx - s["n1"] + 1
    if lo < 0 or idx >= s["limit"]:
        return None
    ps = []
    psum = 0.0
    for k in range(lo, idx + 1):
        pk = s["p"][k]
        pt = s["pitch"][k]
        if not (math.isfinite(pk) and math.isfinite(pt)):
            return None
        ps.append(pk)
        psum += pt
    ps.sort()
    mid = len(ps) // 2
    med_p = ps[mid] if len(ps) % 2 == 1 else 0.5 * (ps[mid - 1] + ps[mid])
    return med_p, abs(psum / s["n1"])


def deg_between(u, v) -> float:
    dot = max(-1.0, min(1.0, u[0] * v[0] + u[1] * v[1] + u[2] * v[2]))
    return math.degrees(math.acos(dot))


def rational_rhythm_match(b_gaps: list[Decimal], a_gaps: list[Decimal], l1_lim: Fraction) -> tuple[bool, int]:
    """Exact rational Fraction check of normalized relative rhythm L1 and tempo."""
    m = min(len(b_gaps), len(a_gaps), 3)
    if m < 2:
        return False, m
    fb = [Fraction(g) for g in b_gaps[:m]]
    fa = [Fraction(g) for g in a_gaps[:m]]
    sb = sum(fb, Fraction(0))
    sa = sum(fa, Fraction(0))
    rb = [g / sb for g in fb]
    ra = [g / sa for g in fa]
    l1 = sum((abs(x - y) for x, y in zip(rb, ra)), Fraction(0))
    tempo = abs(sb - sa) / sb
    return (l1 <= l1_lim and tempo <= F_TEMPO), m


def build_cases(tag: str, rows: list[dict], s: dict, disputed: set[int], spaced: bool = True) -> list[dict]:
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
            tb1 = r["tsto"]
            tpred = tb1 + D1
            if tb1 - D6 < 0:
                continue
            u_pre = unit_axis(s, tb1 - D5)
            u_b1 = unit_axis(s, tb1)
            u_pr = unit_axis(s, tpred)
            u_po = unit_axis(s, tpred + D5)
            dp1 = depth_pitch(s, tpred)
            dp0 = depth_pitch(s, tpred - D5)
            if None in (u_pre, u_b1, u_pr, u_po, dp1, dp0):
                continue
            pmax = 0.0
            ok_path = True
            for step in range(1, 11):
                um = unit_axis(s, tb1 - D_HALF * Decimal(step))
                if um is None:
                    ok_path = False
                    break
                pmax = max(pmax, deg_between(um, u_b1))
            if not ok_path:
                continue

            b_obs = [c for c in r["clicks"] if c <= tpred]
            b_gaps = [b_obs[i + 1] - b_obs[i] for i in range(len(b_obs) - 1)]
            other_15 = 0
            wearer_15 = 0
            prior_ac = 0.0
            ambig = False
            echo = False
            clean = []

            for o in lst:
                if o["row_id"] == r["row_id"] or not o["valid"]:
                    continue
                dt = o["tsto"] - tb1
                if dt < -D15:
                    if o["focal"] == 0 and o["clicks"] and o["clicks"][-1] >= tb1:
                        if any(tb1 <= c <= tpred for c in o["clicks"]):
                            prior_ac = 1.0
                    continue
                if dt > D1:
                    break
                if -D15 <= dt <= -D010:
                    if o["focal"] == 0:
                        other_15 += 1
                        if any(tb1 <= c <= tpred for c in o["clicks"]):
                            prior_ac = 1.0
                    elif o["focal"] == 1:
                        wearer_15 += 1
                elif -D010 < dt < D010:
                    if o["focal"] in (0, None):
                        ambig = True
                elif D010 <= dt <= D1:
                    if o["focal"] is None:
                        ambig = True
                    elif o["focal"] == 0:
                        a_obs = [c for c in o["clicks"] if c <= tpred]
                        shared = sum(1 for ca in a_obs if any(abs(ca - cb) <= D002 for cb in b_obs))
                        same_g = False
                        if len(a_obs) >= 3 and len(a_obs) == len(b_obs):
                            ag = [a_obs[i + 1] - a_obs[i] for i in range(len(a_obs) - 1)]
                            same_g = all(abs(x - y) <= D002 for x, y in zip(ag, b_gaps))
                        if shared >= 2 or same_g:
                            echo = True
                        else:
                            a_gaps = [a_obs[i + 1] - a_obs[i] for i in range(len(a_obs) - 1)]
                            clean.append((o, a_gaps))

            if other_15 == 0 or ambig or (not clean and echo):
                continue

            ov = 1 if clean else 0
            m15 = 0
            m25 = 0
            retro = 0
            ge2 = 0
            lt2_reason = ""
            if clean:
                any_a_ge2 = any(len(ag) >= 2 for _, ag in clean)
                for o, ag in clean:
                    ok15, mv = rational_rhythm_match(b_gaps, ag, F_L1_15)
                    ok25, _ = rational_rhythm_match(b_gaps, ag, F_L1_25)
                    if mv >= 2:
                        ge2 = 1
                    if ok15:
                        m15 = 1
                    if ok25:
                        m25 = 1
                    if r["gtype"] and o["gtype"] and r["gtype"] == o["gtype"]:
                        retro = 1
                if not ge2:
                    if len(b_gaps) < 2 and not any_a_ge2:
                        lt2_reason = "both_lt2"
                    elif len(b_gaps) < 2:
                        lt2_reason = "b_lt2"
                    else:
                        lt2_reason = "a_lt2"

            th_pre = deg_between(u_pre, u_b1)
            th_dur = deg_between(u_b1, u_pr)
            th_po = deg_between(u_pr, u_po)
            feats = [
                math.log1p(th_pre), math.log1p(pmax), math.log1p(th_dur),
                dp1[0], (dp1[0] - dp0[0]) / 5.0, dp1[1],
                float(len(b_obs)), float(other_15), float(wearer_15), prior_ac,
                float(ov),
            ]
            elig.append((tb1, {
                "tag": tag, "date": r["date"], "row_id": r["row_id"],
                "ov": ov, "m15": m15, "m25": m25, "retro": retro,
                "ge2": ge2, "lt2_reason": lt2_reason,
                "y": math.log1p(th_po), "y_pre": math.log1p(th_pre),
                "feats": feats,
            }))

    elig.sort(key=lambda x: (x[0], x[1]["row_id"]))
    if not spaced:
        return [c for _, c in elig]
    kept = []
    last = None
    for t, c in elig:
        if last is None or t >= last + D5:
            kept.append(c)
            last = t
    return kept


def cholesky_solve(a: list[list[float]], b: list[float]) -> list[float]:
    """Solve symmetric positive-definite Ax = b via Cholesky factorization A = L L^T."""
    n = len(b)
    lmat = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = sum(lmat[i][k] * lmat[j][k] for k in range(j))
            if i == j:
                val = a[i][i] - s
                if val <= 0.0:
                    raise ValueError("Matrix not SPD in Cholesky")
                lmat[i][j] = math.sqrt(val)
            else:
                lmat[i][j] = (a[i][j] - s) / lmat[j][j]
    # Forward substitution L y = b.
    y = [0.0] * n
    for i in range(n):
        y[i] = (b[i] - sum(lmat[i][k] * y[k] for k in range(i))) / lmat[i][i]
    # Back substitution L^T x = y.
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (y[i] - sum(lmat[k][i] * x[k] for k in range(i + 1, n))) / lmat[i][i]
    return x


def fit_ridge_chol(xs: list[list[float]], ys: list[float], dates: list[str], lam: float = 10.0):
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
    ata = [[0.0] * dim for _ in range(dim)]
    aty = [0.0] * dim
    for i in range(n):
        w = ws[i]
        z = [1.0] + [((xs[i][j] - mu[j]) / sd[j]) if sd[j] > 0.0 else 0.0 for j in range(p)]
        yi = ys[i]
        for r in range(dim):
            wzr = w * z[r]
            aty[r] += wzr * yi
            for c in range(r, dim):
                ata[r][c] += wzr * z[c]
    for r in range(dim):
        for c in range(r):
            ata[r][c] = ata[c][r]
    for j in range(1, dim):
        ata[j][j] += lam
    coef = cholesky_solve(ata, aty)
    return coef[0], coef[1:], mu, sd


def pred_ridge(xs: list[list[float]], model) -> list[float]:
    b0, bs, mu, sd = model
    return [
        b0 + sum(bj * (xj - mj) / sj for xj, bj, mj, sj in zip(row, bs, mu, sd) if sj > 0.0)
        for row in xs
    ]


def lodo(cases: list[dict], fidx: list[int], cue_key: str, y_key: str = "y", lam: float = 10.0):
    by_d = defaultdict(list)
    for c in cases:
        by_d[c["date"]].append(c)
    dates = sorted(by_d.keys())
    mb_list, mc_list = [], []
    for held in dates:
        tr = [c for c in cases if c["date"] != held]
        te = by_d[held]
        xtr_b = [[c["feats"][k] for k in fidx] for c in tr]
        xte_b = [[c["feats"][k] for k in fidx] for c in te]
        xtr_c = [r + [float(c[cue_key])] for r, c in zip(xtr_b, tr)]
        xte_c = [r + [float(c[cue_key])] for r, c in zip(xte_b, te)]
        ytr = [c[y_key] for c in tr]
        yte = [c[y_key] for c in te]
        dtr = [c["date"] for c in tr]
        mb = fit_ridge_chol(xtr_b, ytr, dtr, lam)
        mc = fit_ridge_chol(xtr_c, ytr, dtr, lam)
        pb = pred_ridge(xte_b, mb)
        pc = pred_ridge(xte_c, mc)
        mb_list.append(sum((y - p) ** 2 for y, p in zip(yte, pb)) / len(yte))
        mc_list.append(sum((y - p) ** 2 for y, p in zip(yte, pc)) / len(yte))
    eb = sum(mb_list) / len(mb_list)
    ec = sum(mc_list) / len(mc_list)
    xab = [[c["feats"][k] for k in fidx] for c in cases]
    xac = [r + [float(c[cue_key])] for r, c in zip(xab, cases)]
    ya = [c[y_key] for c in cases]
    da = [c["date"] for c in cases]
    mfb = fit_ridge_chol(xab, ya, da, lam)
    mfc = fit_ridge_chol(xac, ya, da, lam)
    fb = (mfc[1][-1] / mfc[3][-1]) if mfc[3][-1] > 0.0 else 0.0
    return eb, ec, eb - ec, fb, (mfb, mfc)


def transfer(models, cases: list[dict], fidx: list[int], cue_key: str) -> tuple[float, float, float]:
    by_d = defaultdict(list)
    for c in cases:
        by_d[c["date"]].append(c)
    lbs, lcs = [], []
    for _, items in sorted(by_d.items()):
        xb = [[c["feats"][k] for k in fidx] for c in items]
        xc = [r + [float(c[cue_key])] for r, c in zip(xb, items)]
        ys = [c["y"] for c in items]
        pb = pred_ridge(xb, models[0])
        pc = pred_ridge(xc, models[1])
        lbs.append(sum((y - p) ** 2 for y, p in zip(ys, pb)) / len(ys))
        lcs.append(sum((y - p) ** 2 for y, p in zip(ys, pc)) / len(ys))
    eb, ec = sum(lbs) / len(lbs), sum(lcs) / len(lcs)
    return eb, ec, eb - ec


def main() -> None:
    ap = argparse.ArgumentParser(description="Independent Decimal+Fraction+Cholesky parity check for iter10.")
    ap.add_argument("input_dir", type=Path, help="External input directory ($D)")
    args = ap.parse_args()

    rows = load_codas(args.input_dir)
    disputed = screen_disputed(rows)
    all_tags = sorted(set(DEV_P + DEV_A + LAT_P + LAT_A))
    sensors = {t: load_mat_sensor(args.input_dir, t) for t in all_tags}

    def collect(tags: list[str], spaced: bool = True) -> list[dict]:
        out = []
        for t in tags:
            out.extend(build_cases(t, rows, sensors[t], disputed, spaced=spaced))
        return out

    idx10 = list(range(10))
    idx11 = list(range(11))
    idx_plac_ov = [3, 4, 5, 6, 7, 8, 9, 10]

    dev = collect(DEV_P, True)
    lat = collect(LAT_P, True)
    alt_dev = collect(DEV_A, True)
    alt_lat = collect(LAT_A, True)
    unsp = collect(DEV_P, False)

    # Counts parity.
    dev_n = len(dev)
    dev_ov = sum(c["ov"] for c in dev)
    dev_m15 = sum(c["m15"] for c in dev)
    dev_uge2 = sum(1 for c in dev if c["ov"] == 1 and c["m15"] == 0 and c["ge2"] == 1)
    dev_ult2 = sum(1 for c in dev if c["ov"] == 1 and c["ge2"] == 0)
    dev_m25 = sum(c["m25"] for c in dev)
    dev_retro = sum(c["retro"] for c in dev)
    lat_n = len(lat)
    lat_ov = sum(c["ov"] for c in lat)
    lat_m15 = sum(c["m15"] for c in lat)
    lat_uge2 = sum(1 for c in lat if c["ov"] == 1 and c["m15"] == 0 and c["ge2"] == 1)
    lat_ult2 = sum(1 for c in lat if c["ov"] == 1 and c["ge2"] == 0)

    print(f"Independent counts DEV:   N={dev_n}, ov={dev_ov}, m15={dev_m15}, unm_ge2={dev_uge2}, unm_lt2={dev_ult2}, m25={dev_m25}, retro={dev_retro}")
    print(f"Independent counts LATER: N={lat_n}, ov={lat_ov}, m15={lat_m15}, unm_ge2={lat_uge2}, unm_lt2={lat_ult2}")
    assert (dev_n, dev_ov, dev_m15, dev_uge2, dev_ult2, dev_m25, dev_retro) == (427, 121, 24, 35, 62, 24, 58)
    assert (lat_n, lat_ov, lat_m15, lat_uge2, lat_ult2) == (93, 28, 15, 8, 5)
    assert sum(1 for c in dev if c["lt2_reason"] == "b_lt2") == 0
    assert sum(1 for c in dev if c["lt2_reason"] == "a_lt2") == 60
    assert sum(1 for c in dev if c["lt2_reason"] == "both_lt2") == 2

    # 1. Primary LODO + jackknife + placebo + later transfer.
    eb, ec, eg, fb, models = lodo(dev, idx11, "m15", "y", 10.0)
    jks = [lodo([c for c in dev if c["date"] != d], idx11, "m15", "y", 10.0)[2] for d in sorted({c["date"] for c in dev})]
    pb, pc, pg, pfb, _ = lodo(dev, idx_plac_ov, "m15", "y_pre", 10.0)
    leb, lec, leg = transfer(models, lat, idx11, "m15")

    print(f"Primary LODO:      base={eb:.6f}, cue={ec:.6f}, gain={eg:+.6f}, beta={fb:+.6f}")
    print(f"Primary Jackknife: [{min(jks):+.6f}, {max(jks):+.6f}]")
    print(f"Primary Placebo:   base={pb:.6f}, cue={pc:.6f}, gain={pg:+.6f}, beta={pfb:+.6f}")
    print(f"Primary Later:     base={leb:.6f}, cue={lec:.6f}, gain={leg:+.6f}")

    # 2. Baseline-only (Base10 + matched_overlap).
    bob, boc, bog, bofb, bomod = lodo(dev, idx10, "m15", "y", 10.0)
    _, _, boleg = transfer(bomod, lat, idx10, "m15")
    print(f"Baseline-only:     base={bob:.6f}, cue={boc:.6f}, gain={bog:+.6f}, beta={bofb:+.6f}, later_gain={boleg:+.6f}")

    # 3. Secondary (within overlap_entry==1 & m>=2 only).
    dev_s = [c for c in dev if c["ov"] == 1 and c["ge2"] == 1]
    lat_s = [c for c in lat if c["ov"] == 1 and c["ge2"] == 1]
    sb, sc, sg, sfb, smod = lodo(dev_s, idx10, "m15", "y", 10.0)
    sleb, slec, sleg = transfer(smod, lat_s, idx10, "m15")
    print(f"Secondary(m>=2):   N={len(dev_s)}, base={sb:.6f}, cue={sc:.6f}, gain={sg:+.6f}, beta={sfb:+.6f} | later(N={len(lat_s)}) gain={sleg:+.6f}")

    # 4. Sensitivities.
    _, _, ag_dev, afb_dev, _ = lodo(alt_dev, idx11, "m15", "y", 10.0)
    _, _, ag_lat = transfer(models, alt_lat, idx11, "m15")
    _, _, l25_g, l25_fb, l25_mod = lodo(dev, idx11, "m25", "y", 10.0)
    _, _, l25_lg = transfer(l25_mod, lat, idx11, "m25")
    _, _, ret_g, ret_fb, ret_mod = lodo(dev, idx11, "retro", "y", 10.0)
    _, _, ret_lg = transfer(ret_mod, lat, idx11, "retro")
    _, _, unsp_g, unsp_fb, _ = lodo(unsp, idx11, "m15", "y", 10.0)
    _, _, lam1_g, _, _ = lodo(dev, idx11, "m15", "y", 1.0)
    _, _, lam50_g, _, _ = lodo(dev, idx11, "m15", "y", 50.0)

    print(f"Sensitivities:     alt_dev={ag_dev:+.6f}, alt_lat={ag_lat:+.6f}, L1<=0.25={l25_g:+.6f}(lat={l25_lg:+.6f}), "
          f"retro={ret_g:+.6f}(lat={ret_lg:+.6f}), unsp={unsp_g:+.6f}, lam1={lam1_g:+.6f}, lam50={lam50_g:+.6f}")

    # Strict parity assertions (< 1e-6) against score.py outputs.
    checks = [
        ("primary_base", eb, 0.390786),
        ("primary_cue", ec, 0.396806),
        ("primary_gain", eg, -0.006020),
        ("primary_beta", fb, 0.160993),
        ("jk_min", min(jks), -0.015726),
        ("jk_max", max(jks), -0.006017),
        ("placebo_gain", pg, -0.005287),
        ("placebo_beta", pfb, -0.146136),
        ("later_base", leb, 0.492482),
        ("later_cue", lec, 0.503882),
        ("later_gain", leg, -0.011400),
        ("baseonly_base", bob, 0.385220),
        ("baseonly_cue", boc, 0.390178),
        ("baseonly_gain", bog, -0.004958),
        ("baseonly_later", boleg, -0.003465),
        ("sec_base", sb, 0.488578),
        ("sec_cue", sc, 0.500062),
        ("sec_gain", sg, -0.011484),
        ("sec_beta", sfb, -0.124567),
        ("sec_later_gain", sleg, -0.017298),
        ("alt_dev_gain", ag_dev, -0.016609),
        ("alt_lat_gain", ag_lat, -0.010247),
        ("l1_25_dev_gain", l25_g, -0.006020),
        ("l1_25_lat_gain", l25_lg, -0.010057),
        ("retro_dev_gain", ret_g, -0.005724),
        ("retro_lat_gain", ret_lg, -0.013930),
        ("unsp_gain", unsp_g, -0.003494),
        ("lam1_gain", lam1_g, -0.006714),
        ("lam50_gain", lam50_g, -0.004601),
    ]
    max_diff = 0.0
    for label, got, ref in checks:
        diff = abs(got - ref)
        max_diff = max(max_diff, diff)
        assert diff < 1e-6, f"Parity mismatch on {label}: got={got:.8f}, ref={ref:.8f}, diff={diff:.2e}"
    print(f"\nALL {len(checks)} INDEPENDENT DECIMAL + FRACTION + CHOLESKY CHECKS PASSED (max diff vs 6-dec ref = {max_diff:.2e})!")


if __name__ == "__main__":
    main()
