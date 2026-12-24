"""Independent verification of experiments/overlap_turn.py from the frozen plan.

Shares no code with overlap_turn.py. Uses Decimal timestamps and exact decimal
boundary comparisons, an independent MAT v5 reader, and a Cholesky solver for
date-equal-weighted standardized ridge regression.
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

PINNED_S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
PINNED_S01 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"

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
LAT_A = ["sw091a", "sw097a", "sw100a", "sw103a", "sw115b", "sw133a", "sw134a"]

D002 = Decimal("0.002")
D010 = Decimal("0.010")
D1 = Decimal("1")
D1_5 = Decimal("1.5")
D5 = Decimal("5")
D6 = Decimal("6")
D15 = Decimal("15")
D_HALF = Decimal("0.5")


def read_checked(path: Path, digest: str) -> bytes:
    buf = path.read_bytes()
    if hashlib.sha256(buf).hexdigest() != digest:
        raise ValueError(f"Digest mismatch on {path}")
    return buf


def read_mat_fields(root: Path, tag: str) -> dict:
    _, fname, digest = MAT_FILES[tag]
    buf = read_checked(root / "S06" / fname, digest)
    assert buf[126:128] == b"IM"
    pos = 128
    out = {}
    while pos < len(buf):
        dtype_tag, nbytes = struct.unpack_from("<II", buf, pos)
        payload = buf[pos + 8:pos + 8 + nbytes]
        pos += 8 + nbytes
        if dtype_tag == 15:
            payload = zlib.decompress(payload)
            dtype_tag, nbytes = struct.unpack_from("<II", payload, 0)
            payload = payload[8:8 + nbytes]
        if dtype_tag != 14:
            continue
        # Sub-element 1: flags (8 + 8 bytes), Sub-element 2: dims (8 + 8 bytes), Sub-element 3: name.
        sub = 0
        _, fl_len = struct.unpack_from("<II", payload, sub)
        sub += 8 + ((fl_len + 7) & ~7)
        _, dm_len = struct.unpack_from("<II", payload, sub)
        nrows, ncols = struct.unpack_from("<II", payload, sub + 8)
        sub += 8 + ((dm_len + 7) & ~7)
        # Name (may be small data element).
        t_hi = struct.unpack_from("<H", payload, sub + 2)[0]
        if t_hi:
            name = payload[sub + 4:sub + 4 + t_hi].decode("ascii", errors="ignore")
            sub += 8
        else:
            nm_len = struct.unpack_from("<I", payload, sub + 4)[0]
            name = payload[sub + 8:sub + 8 + nm_len].decode("ascii", errors="ignore")
            sub += 8 + ((nm_len + 7) & ~7)
        if name not in {"fs", "p", "pitch", "head"}:
            continue
        # Real data element.
        s_hi = struct.unpack_from("<H", payload, sub + 2)[0]
        if s_hi:
            dt_code = struct.unpack_from("<H", payload, sub)[0]
            raw_vals = payload[sub + 4:sub + 4 + s_hi]
        else:
            dt_code, v_len = struct.unpack_from("<II", payload, sub)
            raw_vals = payload[sub + 8:sub + 8 + v_len]
        fmt_ch = {1: "b", 2: "B", 3: "h", 4: "H", 5: "i", 6: "I", 7: "f", 9: "d"}[dt_code]
        count = nrows * ncols
        vals = list(struct.unpack(f"<{count}{fmt_ch}", raw_vals))
        out[name] = vals
    fs = Decimal(str(out["fs"][0]))
    assert fs in (Decimal("10"), Decimal("10.0"), Decimal("12.5"))
    fs_d = Decimal("10") if fs == Decimal("10") else Decimal("12.5")
    n1 = 10 if fs_d == Decimal("10") else 12
    p = out["p"]
    p[0] = p[1]
    pitch = out["pitch"]
    head = out["head"]
    assert len(p) == len(pitch) == len(head)
    if tag in RELEASE_SEC:
        end_idx = min(len(p), int(fs_d * (Decimal(RELEASE_SEC[tag]) - Decimal(30))))
    else:
        end_idx = max(0, len(p) - int(math.ceil(float(fs_d) * 30.0)))
    return {"fs": fs_d, "n1": n1, "end_idx": end_idx, "p": p, "pitch": pitch, "head": head}


def parse_s19a_decimal(root: Path) -> list[dict]:
    for rel in ("retagged/dswp-2014-2016-retagged-maor-2025.csv",
                "S14/dswp-2014-2016-retagged-maor-2025.csv", "retag.csv"):
        p = root / rel
        if p.exists():
            raw = read_checked(p, PINNED_S19A)
            break
    else:
        raise FileNotFoundError("S19A CSV not found")
    rows = []
    for line_no, rec in enumerate(csv.DictReader(raw.decode("utf-8-sig").splitlines()), start=2):
        tag = rec["Tag"].strip()
        date = PREFIX_DATE[tag[2:5]]
        f_s = rec["Focal"].strip()
        focal = 1 if f_s in ("1", "1.0") else (0 if f_s in ("0", "0.0") else None)
        valid = True
        try:
            tsto = Decimal(rec["TsTo"].strip())
            nc = int(Decimal(rec["nClicks"].strip()))
            if nc < 3:
                valid = False
        except Exception:
            tsto, nc, valid = Decimal("0"), 0, False
        icis = []
        if valid:
            for k in range(1, min(nc - 1, 40) + 1):
                s = rec[f"ICI{k}"].strip()
                if not s:
                    valid = False
                    break
                try:
                    g = Decimal(s)
                except Exception:
                    valid = False
                    break
                if g <= 0:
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
            s = rec.get(f"IPI{k}", "").strip()
            if s:
                try:
                    v = float(s)
                    if math.isfinite(v) and 0.0 < v < 65535.0:
                        ipis.append(v)
                except ValueError:
                    pass
        ipis.sort()
        if not ipis:
            ipi_med = None
        elif len(ipis) % 2 == 1:
            ipi_med = ipis[len(ipis) // 2]
        else:
            ipi_med = 0.5 * (ipis[len(ipis) // 2 - 1] + ipis[len(ipis) // 2])
        rows.append({
            "row": line_no, "tag": tag, "date": date, "rec": rec["REC"].strip(),
            "focal": focal, "tsto": tsto, "nc": nc, "icis": tuple(icis),
            "clicks": tuple(clicks), "ipi_med": ipi_med, "valid": valid,
        })
    return rows


def find_disputes_decimal(rows: list[dict]) -> set[int]:
    by_dt: dict[str, dict[str, list[dict]]] = defaultdict(lambda: defaultdict(list))
    for r in rows:
        if r["valid"]:
            by_dt[r["date"]][r["tag"]].append(r)
    disputed = set()
    for _, tmap in sorted(by_dt.items()):
        tags = sorted(tmap)
        for i in range(len(tags)):
            for j in range(i + 1, len(tags)):
                a, b = tmap[tags[i]], tmap[tags[j]]
                cands = []
                b_by_nc = defaultdict(list)
                for rb in b:
                    b_by_nc[(rb["nc"], len(rb["icis"]))].append(rb)
                for ra in a:
                    for rb in b_by_nc.get((ra["nc"], len(ra["icis"])), ()):
                        if all(abs(x - y) <= D002 for x, y in zip(ra["icis"], rb["icis"])):
                            cands.append((ra, rb, rb["tsto"] - ra["tsto"]))
                if not cands:
                    continue
                bins = Counter(round(float(d)) for _, _, d in cands)
                mb, mn = bins.most_common(1)[0]
                if mn >= 5:
                    kept = [(ra, rb) for ra, rb, d in cands if abs(d - Decimal(mb)) <= D1_5]
                else:
                    kept = [(ra, rb) for ra, rb, _ in cands]
                for ra, rb in kept:
                    if ra["focal"] == 1 and rb["focal"] == 1:
                        disputed.add(ra["row"])
                        disputed.add(rb["row"])
    return disputed


def axis_at(s: dict, t: Decimal):
    idx = int(math.floor(s["fs"] * t))
    lo = idx - s["n1"] + 1
    if lo < 0 or idx >= s["end_idx"]:
        return None
    vx = vy = vz = 0.0
    for k in range(lo, idx + 1):
        pt = s["pitch"][k]
        hd = s["head"][k]
        if not (math.isfinite(pt) and math.isfinite(hd)):
            return None
        c = math.cos(pt)
        vx += c * math.cos(hd)
        vy += c * math.sin(hd)
        vz -= math.sin(pt)
    nrm = math.hypot(vx, vy, vz)
    if nrm < 1e-6:
        return None
    return (vx / nrm, vy / nrm, vz / nrm)


def depth_pitch_at(s: dict, t: Decimal):
    idx = int(math.floor(s["fs"] * t))
    lo = idx - s["n1"] + 1
    if lo < 0 or idx >= s["end_idx"]:
        return None
    ps = []
    pt_sum = 0.0
    for k in range(lo, idx + 1):
        pk = s["p"][k]
        pt = s["pitch"][k]
        if not (math.isfinite(pk) and math.isfinite(pt)):
            return None
        ps.append(pk)
        pt_sum += pt
    ps.sort()
    mid = len(ps) // 2
    med = ps[mid] if len(ps) % 2 == 1 else 0.5 * (ps[mid - 1] + ps[mid])
    return med, abs(pt_sum / s["n1"])


def ang_deg(u, v) -> float:
    d = max(-1.0, min(1.0, u[0] * v[0] + u[1] * v[1] + u[2] * v[2]))
    return math.degrees(math.acos(d))


def build_cases(tag: str, rows: list[dict], sensor: dict, disputed: set[int], spaced: bool = True):
    trows = [r for r in rows if r["tag"] == tag]
    by_rec = defaultdict(list)
    for r in trows:
        by_rec[r["rec"]].append(r)
    for lst in by_rec.values():
        lst.sort(key=lambda r: (r["tsto"], r["row"]))
    cnt = Counter()
    elig = []
    for rec, lst in sorted(by_rec.items()):
        for r in lst:
            if r["focal"] != 1:
                continue
            cnt["wear"] += 1
            if not r["valid"]:
                cnt["short"] += 1
                continue
            if r["row"] in disputed:
                cnt["disp"] += 1
                continue
            tb1 = r["tsto"]
            tpred = tb1 + D1
            if tb1 - D6 < 0:
                cnt["cov"] += 1
                continue
            u_pre = axis_at(sensor, tb1 - D5)
            u_b1 = axis_at(sensor, tb1)
            u_pr = axis_at(sensor, tpred)
            u_po = axis_at(sensor, tpred + D5)
            dp0 = depth_pitch_at(sensor, tpred)
            dp5 = depth_pitch_at(sensor, tpred - D5)
            if None in (u_pre, u_b1, u_pr, u_po, dp0, dp5):
                cnt["cov"] += 1
                continue
            pmax = 0.0
            ok = True
            for m in range(1, 11):
                um = axis_at(sensor, tb1 - D_HALF * Decimal(m))
                if um is None:
                    ok = False
                    break
                pmax = max(pmax, ang_deg(um, u_b1))
            if not ok:
                cnt["cov"] += 1
                continue

            o15 = w15 = 0
            prior_ac = 0.0
            amb = False
            clean = []
            echo = False
            b_obs = [c for c in r["clicks"] if c <= tpred]
            for o in lst:
                if o["row"] == r["row"] or not o["valid"]:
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
                        o15 += 1
                        if any(tb1 <= c <= tpred for c in o["clicks"]):
                            prior_ac = 1.0
                    elif o["focal"] == 1:
                        w15 += 1
                elif -D010 < dt < D010:
                    if o["focal"] in (0, None):
                        amb = True
                elif D010 <= dt <= D1:
                    if o["focal"] is None:
                        amb = True
                    elif o["focal"] == 0:
                        a_obs = [c for c in o["clicks"] if c <= tpred]
                        sh = sum(1 for ca in a_obs if any(abs(ca - cb) <= D002 for cb in b_obs))
                        sg = False
                        if len(a_obs) >= 3 and len(a_obs) == len(b_obs):
                            ag = [a_obs[i + 1] - a_obs[i] for i in range(len(a_obs) - 1)]
                            bg = [b_obs[i + 1] - b_obs[i] for i in range(len(b_obs) - 1)]
                            sg = all(abs(x - y) <= D002 for x, y in zip(ag, bg))
                        if sh >= 2 or sg:
                            echo = True
                        else:
                            clean.append(o)
            if o15 == 0:
                cnt["noex"] += 1
                continue
            if amb or (not clean and echo):
                cnt["amb"] += 1
                continue
            cue = 1 if clean else 0
            ipi_diff = None
            if clean and r["ipi_med"] is not None and clean[0]["ipi_med"] is not None:
                ipi_diff = abs(clean[0]["ipi_med"] - r["ipi_med"])
            th_pre = ang_deg(u_pre, u_b1)
            th_dur = ang_deg(u_b1, u_pr)
            th_po = ang_deg(u_pr, u_po)
            feats = [
                math.log1p(th_pre), math.log1p(pmax), math.log1p(th_dur),
                dp0[0], (dp0[0] - dp5[0]) / 5.0, dp0[1],
                float(len(b_obs)), float(o15), float(w15), prior_ac,
            ]
            elig.append({
                "tag": tag, "date": r["date"], "row": r["row"], "t": tb1,
                "cue": cue, "ipi_diff": ipi_diff,
                "y": math.log1p(th_po), "y_pre": math.log1p(th_pre), "y_dur": math.log1p(th_dur),
                "feats": feats,
            })
    elig.sort(key=lambda x: (x["t"], x["row"]))
    if not spaced:
        cnt["kept"] = len(elig)
        return elig, cnt
    kept = []
    last_t = None
    for x in elig:
        if last_t is None or x["t"] >= last_t + D5:
            kept.append(x)
            last_t = x["t"]
        else:
            cnt["spac"] += 1
    cnt["kept"] = len(kept)
    return kept, cnt


def cholesky_solve(a: list[list[float]], b: list[float]) -> list[float]:
    """Solve symmetric positive-definite Ax = b via Cholesky factorization."""
    n = len(b)
    L = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = sum(L[i][k] * L[j][k] for k in range(j))
            if i == j:
                val = a[i][i] - s
                if val <= 0.0:
                    raise ValueError("Matrix not SPD in Cholesky")
                L[i][j] = math.sqrt(val)
            else:
                L[i][j] = (a[i][j] - s) / L[j][j]
    # Forward substitution Ly = b.
    y = [0.0] * n
    for i in range(n):
        y[i] = (b[i] - sum(L[i][k] * y[k] for k in range(i))) / L[i][i]
    # Backward substitution L^T x = y.
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (y[i] - sum(L[k][i] * x[k] for k in range(i + 1, n))) / L[i][i]
    return x


def fit_cholesky_ridge(xs, ys, dates, lam=10.0):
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
    d = p + 1
    ata = [[0.0] * d for _ in range(d)]
    aty = [0.0] * d
    for i in range(n):
        z = [1.0] + [((xs[i][j] - mu[j]) / sd[j]) if sd[j] > 0 else 0.0 for j in range(p)]
        w = ws[i]
        for r in range(d):
            aty[r] += w * z[r] * ys[i]
            for c in range(d):
                ata[r][c] += w * z[r] * z[c]
    for j in range(1, d):
        ata[j][j] += lam
    beta = cholesky_solve(ata, aty)
    return beta[0], beta[1:], mu, sd


def pred_ridge(xs, m):
    b0, bs, mu, sd = m
    return [b0 + sum(b * (x - u) / s for x, b, u, s in zip(row, bs, mu, sd) if s > 0) for row in xs]


def lodo(cases, fidx, ykey="y", lam=10.0):
    by_d = defaultdict(list)
    for c in cases:
        by_d[c["date"]].append(c)
    per = {}
    for held in sorted(by_d):
        tr = [c for c in cases if c["date"] != held]
        te = by_d[held]
        xb_tr = [[c["feats"][k] for k in fidx] for c in tr]
        xb_te = [[c["feats"][k] for k in fidx] for c in te]
        xc_tr = [r + [float(c["cue"])] for r, c in zip(xb_tr, tr)]
        xc_te = [r + [float(c["cue"])] for r, c in zip(xb_te, te)]
        y_tr = [c[ykey] for c in tr]
        y_te = [c[ykey] for c in te]
        d_tr = [c["date"] for c in tr]
        mb = fit_cholesky_ridge(xb_tr, y_tr, d_tr, lam)
        mc = fit_cholesky_ridge(xc_tr, y_tr, d_tr, lam)
        pb = pred_ridge(xb_te, mb)
        pc = pred_ridge(xc_te, mc)
        ms_b = sum((y - p) ** 2 for y, p in zip(y_te, pb)) / len(y_te)
        ms_c = sum((y - p) ** 2 for y, p in zip(y_te, pc)) / len(y_te)
        braw = mc[1][-1] / mc[3][-1] if mc[3][-1] > 0 else 0.0
        per[held] = (len(te), sum(c["cue"] for c in te), ms_b, ms_c, ms_b - ms_c, braw)
    eb = sum(v[2] for v in per.values()) / len(per)
    ec = sum(v[3] for v in per.values()) / len(per)
    # Full model.
    xb_a = [[c["feats"][k] for k in fidx] for c in cases]
    xc_a = [r + [float(c["cue"])] for r, c in zip(xb_a, cases)]
    ya = [c[ykey] for c in cases]
    da = [c["date"] for c in cases]
    mfb = fit_cholesky_ridge(xb_a, ya, da, lam)
    mfc = fit_cholesky_ridge(xc_a, ya, da, lam)
    fb = mfc[1][-1] / mfc[3][-1] if mfc[3][-1] > 0 else 0.0
    return per, eb, ec, eb - ec, fb, (mfb, mfc)


def main():
    ap = argparse.ArgumentParser(description="Independent Decimal+Cholesky verification.")
    ap.add_argument("input_dir", type=Path)
    args = ap.parse_args()

    rows = parse_s19a_decimal(args.input_dir)
    disputed = find_disputes_decimal(rows)
    print(f"Independent S19A rows={len(rows)}, disputed={len(disputed)}")
    assert len(rows) == 3933 and len(disputed) == 102

    sensors = {t: read_mat_fields(args.input_dir, t) for t in sorted(set(DEV_P + DEV_A + LAT_P + LAT_A))}

    dev_cases = []
    for t in DEV_P:
        cs, _ = build_cases(t, rows, sensors[t], disputed, spaced=True)
        dev_cases.extend(cs)
    print(f"Independent Dev primary: N={len(dev_cases)}, cue1={sum(c['cue'] for c in dev_cases)}, cue0={sum(1 - c['cue'] for c in dev_cases)}")

    idx10 = list(range(10))
    per, eb, ec, eg, fb, models = lodo(dev_cases, idx10, "y", 10.0)
    print(f"Independent Primary LODO: base={eb:.6f}, cue={ec:.6f}, gain={eg:+.6f}, full_beta={fb:+.6f}")
    for d, (n, c1, mb, mc, g, b) in sorted(per.items()):
        print(f"  {d}: N={n:3d} cue1={c1:2d} base={mb:.6f} cue={mc:.6f} gain={g:+.6f} beta={b:+.5f}")

    # Jackknife.
    jks = []
    for dd in sorted({c["date"] for c in dev_cases}):
        _, _, _, g, _, _ = lodo([c for c in dev_cases if c["date"] != dd], idx10, "y", 10.0)
        jks.append(g)
    print(f"Independent Jackknife range: [{min(jks):+.6f}, {max(jks):+.6f}]")

    # Pre-cue placebo.
    _, pb, pc, pg, pfb, _ = lodo(dev_cases, [3, 4, 5, 6, 7, 8, 9], "y_pre", 10.0)
    print(f"Independent Pre-cue placebo: base={pb:.6f}, cue={pc:.6f}, gain={pg:+.6f}, beta={pfb:+.6f}")

    # Held-out later dates.
    lat_cases = []
    for t in LAT_P:
        cs, _ = build_cases(t, rows, sensors[t], disputed, spaced=True)
        lat_cases.extend(cs)
    by_ld = defaultdict(list)
    for c in lat_cases:
        by_ld[c["date"]].append(c)
    lbs, lcs = [], []
    for d, items in sorted(by_ld.items()):
        xb = [[c["feats"][k] for k in idx10] for c in items]
        xc = [r + [float(c["cue"])] for r, c in zip(xb, items)]
        ys = [c["y"] for c in items]
        mb_p = pred_ridge(xb, models[0])
        mc_p = pred_ridge(xc, models[1])
        lbs.append(sum((y - p) ** 2 for y, p in zip(ys, mb_p)) / len(ys))
        lcs.append(sum((y - p) ** 2 for y, p in zip(ys, mc_p)) / len(ys))
    leb, lec = sum(lbs) / len(lbs), sum(lcs) / len(lcs)
    print(f"Independent Later primary (N={len(lat_cases)}, cue1={sum(c['cue'] for c in lat_cases)}): "
          f"base={leb:.6f}, cue={lec:.6f}, gain={leb - lec:+.6f}")

    # Key sensitivities.
    alt_dev = sum((build_cases(t, rows, sensors[t], disputed, True)[0] for t in DEV_A), [])
    _, ab, ac, ag, afb, _ = lodo(alt_dev, idx10, "y", 10.0)
    print(f"Independent Alt dev (N={len(alt_dev)}, cue1={sum(c['cue'] for c in alt_dev)}): gain={ag:+.6f}, beta={afb:+.5f}")

    unsp = sum((build_cases(t, rows, sensors[t], disputed, False)[0] for t in DEV_P), [])
    _, _, _, ug, ufb, _ = lodo(unsp, idx10, "y", 10.0)
    print(f"Independent Unspaced dev (N={len(unsp)}, cue1={sum(c['cue'] for c in unsp)}): gain={ug:+.6f}, beta={ufb:+.5f}")

    # Cross-check against exact primary scorer results (Decimal timestamps).
    assert len(dev_cases) == 427 and sum(c["cue"] for c in dev_cases) == 121
    assert len(lat_cases) == 93 and sum(c["cue"] for c in lat_cases) == 28
    assert abs(eb - 0.385220) < 1e-6 and abs(ec - 0.390786) < 1e-6 and abs(eg - (-0.005567)) < 1e-6
    assert abs(fb - (-0.118189)) < 1e-6
    assert abs(pg - 0.011187) < 1e-6
    assert abs((leb - lec) - (-0.009139)) < 1e-6
    assert abs(ag - (-0.002123)) < 1e-6
    assert abs(ug - (-0.003064)) < 1e-6
    print("ALL INDEPENDENT DECIMAL + CHOLESKY CHECKS MATCHED TO 6 DECIMALS!")


if __name__ == "__main__":
    main()
