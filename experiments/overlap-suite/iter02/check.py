"""Independent verification of Iteration 02 (turn-horizons) from the frozen plan.

Shares zero code with score.py or overlap_turn.py. Uses an independent MAT v5
sub-element parser (with SHA-256, radian, and accelerometer gravity-norm
checks), exact Decimal timestamps and boundary comparisons, and a Cholesky
decomposition solver for date-equal-weighted standardized ridge regression.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal, ROUND_FLOOR
import hashlib
import math
from pathlib import Path
import statistics
import struct
import sys
import zlib

PINNED_S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"

MAT_SPEC = {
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

RELEASE_CUTOFF = {
    "sw061b": 26830, "sw078a": 35600, "sw085a": 34260, "sw090b": 32485,
    "sw106a": 30655, "sw106b": 32175, "sw114b": 23390, "sw119a": 33470, "sw119b": 31620,
}

DEV_P = ["sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a"]
DEV_A = ["sw106b", "sw114b", "sw119b", "sw061b", "sw078c", "sw085a", "sw090b"]
LAT_P = ["sw091b", "sw097a", "sw100b", "sw103a", "sw115b", "sw133b", "sw134a"]
LAT_A = ["sw091a", "sw097a", "sw100a", "sw103a", "sw115b", "sw133a", "sw134a"]

D002 = Decimal("0.002")
D010 = Decimal("0.010")
D05 = Decimal("0.5")
D1 = Decimal("1")
D1_5 = Decimal("1.5")
D5 = Decimal("5")
D15 = Decimal("15")


def verify_and_read(path: Path, expected_sha: str) -> bytes:
    data = path.read_bytes()
    actual = hashlib.sha256(data).hexdigest()
    if actual != expected_sha:
        raise RuntimeError(f"SHA-256 mismatch for {path.name}: {actual} != {expected_sha}")
    return data


def unpack_mat_numeric(dt_code: int, raw: bytes) -> list[float]:
    fmt_char = {1: "b", 2: "B", 3: "h", 4: "H", 5: "i", 6: "I", 7: "f", 9: "d"}[dt_code]
    sz = struct.calcsize("<" + fmt_char)
    cnt = len(raw) // sz
    return list(struct.unpack(f"<{cnt}{fmt_char}", raw))


def parse_mat_v5(root: Path, tag: str) -> dict:
    _, fname, digest = MAT_SPEC[tag]
    buf = verify_and_read(root / "S06" / fname, digest)
    if buf[126:128] != b"IM":
        raise RuntimeError(f"{fname}: not little-endian MAT v5")
    pos = 128
    fields: dict[str, tuple[int, int, list[float]]] = {}
    while pos < len(buf):
        dtag, nbytes = struct.unpack_from("<II", buf, pos)
        payload = buf[pos + 8:pos + 8 + nbytes]
        pos += 8 + nbytes
        if dtag == 15:
            payload = zlib.decompress(payload)
            dtag, nbytes = struct.unpack_from("<II", payload, 0)
            payload = payload[8:8 + nbytes]
        if dtag != 14:
            continue
        # Sub-element 1: array flags
        sub = 0
        _, fl_n = struct.unpack_from("<II", payload, sub)
        sub += 8 + ((fl_n + 7) & ~7)
        # Sub-element 2: dimensions
        _, dm_n = struct.unpack_from("<II", payload, sub)
        nrows, ncols = struct.unpack_from("<II", payload, sub + 8)
        sub += 8 + ((dm_n + 7) & ~7)
        # Sub-element 3: array name (regular or small data element)
        small_len = struct.unpack_from("<H", payload, sub + 2)[0]
        if small_len:
            name = payload[sub + 4:sub + 4 + small_len].decode("ascii", errors="ignore")
            sub += 8
        else:
            nm_len = struct.unpack_from("<I", payload, sub + 4)[0]
            name = payload[sub + 8:sub + 8 + nm_len].decode("ascii", errors="ignore")
            sub += 8 + ((nm_len + 7) & ~7)
        if name not in {"fs", "p", "pitch", "head", "A"}:
            continue
        # Sub-element 4: real part data
        s_hi = struct.unpack_from("<H", payload, sub + 2)[0]
        if s_hi:
            dt_code = struct.unpack_from("<H", payload, sub)[0]
            raw_vals = payload[sub + 4:sub + 4 + s_hi]
        else:
            dt_code, v_len = struct.unpack_from("<II", payload, sub)
            raw_vals = payload[sub + 8:sub + 8 + v_len]
        vals = unpack_mat_numeric(dt_code, raw_vals)
        if len(vals) != nrows * ncols:
            raise RuntimeError(f"{fname}:{name} count mismatch {len(vals)} != {nrows * ncols}")
        fields[name] = (nrows, ncols, vals)

    fs_val = fields["fs"][2][0]
    assert fs_val in (10.0, 12.5), f"Unexpected fs={fs_val}"
    fs = Decimal("10") if fs_val == 10.0 else Decimal("12.5")
    n1 = int(fs)
    p = fields["p"][2]
    pitch = fields["pitch"][2]
    head = fields["head"][2]
    n = len(p)
    assert n == len(pitch) == len(head) and n > 200

    # Verify accelerometer matrix A (N x 3, column-major) gravity norm.
    ar, ac, avals = fields["A"]
    assert ar == n and ac == 3, f"{fname}: A shape {ar}x{ac}"
    stride = max(1, n // 5000)
    anorms = [
        math.sqrt(avals[i] ** 2 + avals[n + i] ** 2 + avals[2 * n + i] ** 2)
        for i in range(0, n, stride)
        if math.isfinite(avals[i]) and math.isfinite(avals[n + i]) and math.isfinite(avals[2 * n + i])
    ]
    med_a = statistics.median(anorms)
    assert 0.85 <= med_a <= 1.15, f"{fname}: median(||A||)={med_a}"

    # Verify radians.
    assert max(abs(pitch[i]) for i in range(0, n, stride) if math.isfinite(pitch[i])) <= math.pi / 2 + 0.15
    assert max(abs(head[i]) for i in range(0, n, stride) if math.isfinite(head[i])) <= math.pi + 0.15

    p[0] = p[1]
    if tag in RELEASE_CUTOFF:
        cutoff_idx = int((fs * (Decimal(RELEASE_CUTOFF[tag]) - Decimal("30"))).to_integral_value(rounding=ROUND_FLOOR))
        end_idx = min(n, cutoff_idx)
    else:
        end_idx = max(0, n - int(math.ceil(float(fs) * 30.0)))
    return {"fs": fs, "n1": n1, "end_idx": end_idx, "p": p, "pitch": pitch, "head": head}


def parse_s19a(root: Path) -> list[dict]:
    path = None
    for rel in (
        Path("retagged/dswp-2014-2016-retagged-maor-2025.csv"),
        Path("S14/dswp-2014-2016-retagged-maor-2025.csv"),
        Path("retag.csv"),
    ):
        cand = root / rel
        if cand.exists():
            path = cand
            break
    if path is None:
        raise FileNotFoundError("S19A CSV not found")
    raw = verify_and_read(path, PINNED_S19A)
    out = []
    for row_num, rec in enumerate(csv.DictReader(raw.decode("utf-8-sig").splitlines()), start=2):
        tag = rec["Tag"].strip()
        date = PREFIX_DATE[tag[2:5]]
        f_str = rec["Focal"].strip()
        focal = 1 if f_str in ("1", "1.0") else (0 if f_str in ("0", "0.0") else None)
        valid = True
        tsto = Decimal("0")
        nclicks = 0
        try:
            tsto = Decimal(rec["TsTo"].strip())
            nclicks = int(Decimal(rec["nClicks"].strip()))
            if not tsto.is_finite() or nclicks < 3:
                valid = False
        except Exception:
            valid = False
        icis: list[Decimal] = []
        if valid:
            for k in range(1, min(nclicks - 1, 40) + 1):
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
        clicks: list[Decimal] = []
        if valid:
            t_cur = tsto
            clicks.append(t_cur)
            for g in icis:
                t_cur += g
                clicks.append(t_cur)
        out.append({
            "row_id": row_num, "tag": tag, "date": date, "rec": rec["REC"].strip(),
            "focal": focal, "tsto": tsto, "nclicks": nclicks,
            "icis": tuple(icis), "clicks": tuple(clicks), "valid": valid,
        })
    return out


def find_disputed(rows: list[dict]) -> set[int]:
    by_dt: dict[str, dict[str, list[dict]]] = defaultdict(lambda: defaultdict(list))
    for r in rows:
        if r["valid"]:
            by_dt[r["date"]][r["tag"]].append(r)
    flagged: set[int] = set()
    for date, tmap in by_dt.items():
        tlist = sorted(tmap)
        for i in range(len(tlist)):
            for j in range(i + 1, len(tlist)):
                l1, l2 = tmap[tlist[i]], tmap[tlist[j]]
                idx2: dict[tuple[int, int], list[dict]] = defaultdict(list)
                for r2 in l2:
                    idx2[(r2["nclicks"], len(r2["icis"]))].append(r2)
                matches = []
                for r1 in l1:
                    for r2 in idx2.get((r1["nclicks"], len(r1["icis"])), ()):
                        if all(abs(a - b) <= D002 for a, b in zip(r1["icis"], r2["icis"])):
                            matches.append((r1, r2, r2["tsto"] - r1["tsto"]))
                if not matches:
                    continue
                hist = Counter(round(float(d)) for _, _, d in matches)
                mode_bin, mode_cnt = hist.most_common(1)[0]
                if mode_cnt >= 5:
                    kept = [(a, b) for a, b, d in matches if abs(d - Decimal(mode_bin)) <= D1_5]
                else:
                    kept = [(a, b) for a, b, _ in matches]
                for a, b in kept:
                    if a["focal"] == 1 and b["focal"] == 1:
                        flagged.add(a["row_id"])
                        flagged.add(b["row_id"])
    return flagged


def floor_idx(fs: Decimal, t: Decimal) -> int:
    return int((fs * t).to_integral_value(rounding=ROUND_FLOOR))


def mean_axis(sen: dict, t: Decimal):
    i = floor_idx(sen["fs"], t)
    s = i - sen["n1"] + 1
    if s < 0 or i >= sen["end_idx"]:
        return None
    ux = uy = uz = 0.0
    pitch, head = sen["pitch"], sen["head"]
    for k in range(s, i + 1):
        pk, hk = pitch[k], head[k]
        if not (math.isfinite(pk) and math.isfinite(hk)):
            return None
        cp = math.cos(pk)
        ux += cp * math.cos(hk)
        uy += cp * math.sin(hk)
        uz -= math.sin(pk)
    mag = math.hypot(ux, uy, uz)
    if mag < 1e-6:
        return None
    return (ux / mag, uy / mag, uz / mag)


def depth_and_pitch(sen: dict, t: Decimal):
    i = floor_idx(sen["fs"], t)
    s = i - sen["n1"] + 1
    if s < 0 or i >= sen["end_idx"]:
        return None
    ps = sen["p"][s:i + 1]
    pts = sen["pitch"][s:i + 1]
    if not all(math.isfinite(x) for x in ps) or not all(math.isfinite(x) for x in pts):
        return None
    return statistics.median(ps), abs(math.fsum(pts) / sen["n1"])


def ang_deg(u, v) -> float:
    dot = max(-1.0, min(1.0, u[0] * v[0] + u[1] * v[1] + u[2] * v[2]))
    return math.degrees(math.acos(dot))


def build_cases(
    tag: str,
    rows: list[dict],
    sen: dict,
    disputed: set[int],
    horizon_s: Decimal,
    cov_back_s: Decimal,
    spaced: bool = True,
) -> list[dict]:
    by_rec: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        if r["tag"] == tag:
            by_rec[r["rec"]].append(r)
    for lst in by_rec.values():
        lst.sort(key=lambda r: (r["tsto"], r["row_id"]))

    elig = []
    for rec, rlist in sorted(by_rec.items()):
        for r in rlist:
            if r["focal"] != 1 or not r["valid"] or r["row_id"] in disputed:
                continue
            tb1 = r["tsto"]
            tpred = tb1 + D1
            if tb1 - cov_back_s < 0:
                continue
            u_pre_h = mean_axis(sen, tb1 - horizon_s)
            u_pre5 = mean_axis(sen, tb1 - D5)
            u_b1 = mean_axis(sen, tb1)
            u_pred = mean_axis(sen, tpred)
            u_post_h = mean_axis(sen, tpred + horizon_s)
            dp0 = depth_and_pitch(sen, tpred)
            dp5 = depth_and_pitch(sen, tpred - D5)
            if None in (u_pre_h, u_pre5, u_b1, u_pred, u_post_h, dp0, dp5):
                continue
            pmax = 0.0
            ok = True
            for m in range(1, 11):
                um = mean_axis(sen, tb1 - D05 * Decimal(m))
                if um is None:
                    ok = False
                    break
                pmax = max(pmax, ang_deg(um, u_b1))
            if not ok:
                continue

            other_15 = wearer_15 = 0
            prior_a = 0.0
            ambig = False
            clean = []
            echo = False
            b_obs = [c for c in r["clicks"] if c <= tpred]
            for o in rlist:
                if o["row_id"] == r["row_id"] or not o["valid"]:
                    continue
                dt = o["tsto"] - tb1
                if dt < -D15:
                    if o["focal"] == 0 and o["clicks"] and o["clicks"][-1] >= tb1:
                        if any(tb1 <= c <= tpred for c in o["clicks"]):
                            prior_a = 1.0
                    continue
                if dt > D1:
                    break
                if -D15 <= dt <= -D010:
                    if o["focal"] == 0:
                        other_15 += 1
                        if any(tb1 <= c <= tpred for c in o["clicks"]):
                            prior_a = 1.0
                    elif o["focal"] == 1:
                        wearer_15 += 1
                elif -D010 < dt < D010:
                    if o["focal"] == 0 or o["focal"] is None:
                        ambig = True
                elif D010 <= dt <= D1:
                    if o["focal"] is None:
                        ambig = True
                    elif o["focal"] == 0:
                        a_obs = [c for c in o["clicks"] if c <= tpred]
                        sh = sum(1 for ca in a_obs if any(abs(ca - cb) <= D002 for cb in b_obs))
                        sg = False
                        if len(a_obs) >= 3 and len(a_obs) == len(b_obs):
                            ag = [a_obs[k + 1] - a_obs[k] for k in range(len(a_obs) - 1)]
                            bg = [b_obs[k + 1] - b_obs[k] for k in range(len(b_obs) - 1)]
                            sg = all(abs(x - y) <= D002 for x, y in zip(ag, bg))
                        if sh >= 2 or sg:
                            echo = True
                        else:
                            clean.append(o)
            if other_15 == 0 or ambig or (not clean and echo):
                continue

            th_pre_h = ang_deg(u_pre_h, u_b1)
            th_pre5 = ang_deg(u_pre5, u_b1)
            th_dur = ang_deg(u_b1, u_pred)
            th_post_h = ang_deg(u_pred, u_post_h)
            feats = (
                math.log1p(th_pre_h),
                math.log1p(th_pre5),
                math.log1p(pmax),
                math.log1p(th_dur),
                dp0[0],
                (dp0[0] - dp5[0]) / 5.0,
                dp0[1],
                float(len(b_obs)),
                float(other_15),
                float(wearer_15),
                prior_a,
            )
            elig.append({
                "tag": tag, "date": r["date"], "row_id": r["row_id"], "tb1": tb1,
                "cue": 1 if clean else 0,
                "y": math.log1p(th_post_h), "y_pre": math.log1p(th_pre_h),
                "feats": feats,
            })

    elig.sort(key=lambda c: (c["tb1"], c["row_id"]))
    if not spaced:
        return elig
    kept = []
    last_t = None
    for c in elig:
        if last_t is None or c["tb1"] >= last_t + horizon_s:
            kept.append(c)
            last_t = c["tb1"]
    return kept


def cholesky_solve(mat: list[list[float]], rhs: list[float]) -> list[float]:
    """Solve SPD system mat * x = rhs via Cholesky factorization L L^T = mat."""
    n = len(rhs)
    L = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = math.fsum(L[i][k] * L[j][k] for k in range(j))
            if i == j:
                val = mat[i][i] - s
                if val <= 0.0:
                    raise RuntimeError(f"Non-SPD pivot at {i}: {val}")
                L[i][j] = math.sqrt(val)
            else:
                L[i][j] = (mat[i][j] - s) / L[j][j]
    # Forward substitution L y = rhs
    y = [0.0] * n
    for i in range(n):
        y[i] = (rhs[i] - math.fsum(L[i][k] * y[k] for k in range(i))) / L[i][i]
    # Back substitution L^T x = y
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (y[i] - math.fsum(L[k][i] * x[k] for k in range(i + 1, n))) / L[i][i]
    # Residual guard
    max_res = max(abs(math.fsum(mat[i][j] * x[j] for j in range(n)) - rhs[i]) for i in range(n))
    assert max_res < 1e-10, f"Cholesky residual too large: {max_res}"
    return x


def fit_cholesky_ridge(xs: list[list[float]], ys: list[float], dates: list[str], lam: float):
    n = len(ys)
    p = len(xs[0])
    dc = Counter(dates)
    nd = len(dc)
    ws = [(n / nd) / dc[d] for d in dates]
    wsum = math.fsum(ws)
    means = [math.fsum(ws[i] * xs[i][j] for i in range(n)) / wsum for j in range(p)]
    sds = []
    for j in range(p):
        v = math.fsum(ws[i] * (xs[i][j] - means[j]) ** 2 for i in range(n)) / wsum
        sd = math.sqrt(v)
        sds.append(sd if sd > 1e-12 else 0.0)
    dim = p + 1
    A = [[0.0] * dim for _ in range(dim)]
    b = [0.0] * dim
    for i in range(n):
        w = ws[i]
        z = [1.0] + [((xs[i][j] - means[j]) / sds[j]) if sds[j] > 0.0 else 0.0 for j in range(p)]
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
    sol = cholesky_solve(A, b)
    return sol[0], sol[1:], means, sds


def pred_ridge(xs: list[list[float]], model) -> list[float]:
    b0, bs, ms, sds = model
    return [
        b0 + math.fsum(bj * (xj - mj) / sj for xj, bj, mj, sj in zip(row, bs, ms, sds) if sj > 0.0)
        for row in xs
    ]


def run_lodo(cases: list[dict], fidx: list[int], target: str, lam: float):
    by_d: dict[str, list[dict]] = defaultdict(list)
    for c in cases:
        by_d[c["date"]].append(c)
    dates = sorted(by_d)
    per = {}
    for d in dates:
        tr = [c for c in cases if c["date"] != d]
        te = by_d[d]
        xb_tr = [[c["feats"][k] for k in fidx] for c in tr]
        xb_te = [[c["feats"][k] for k in fidx] for c in te]
        xc_tr = [r + [float(c["cue"])] for r, c in zip(xb_tr, tr)]
        xc_te = [r + [float(c["cue"])] for r, c in zip(xb_te, te)]
        y_tr = [c[target] for c in tr]
        y_te = [c[target] for c in te]
        d_tr = [c["date"] for c in tr]
        mb = fit_cholesky_ridge(xb_tr, y_tr, d_tr, lam)
        mc = fit_cholesky_ridge(xc_tr, y_tr, d_tr, lam)
        pb = pred_ridge(xb_te, mb)
        pc = pred_ridge(xc_te, mc)
        mse_b = sum((y - p) ** 2 for y, p in zip(y_te, pb)) / len(y_te)
        mse_c = sum((y - p) ** 2 for y, p in zip(y_te, pc)) / len(y_te)
        beta_raw = (mc[1][-1] / mc[3][-1]) if mc[3][-1] > 0.0 else 0.0
        per[d] = (len(te), sum(c["cue"] for c in te), mse_b, mse_c, mse_b - mse_c, beta_raw)
    eb = sum(v[2] for v in per.values()) / len(per)
    ec = sum(v[3] for v in per.values()) / len(per)
    xb_a = [[c["feats"][k] for k in fidx] for c in cases]
    xc_a = [r + [float(c["cue"])] for r, c in zip(xb_a, cases)]
    y_a = [c[target] for c in cases]
    d_a = [c["date"] for c in cases]
    mfb = fit_cholesky_ridge(xb_a, y_a, d_a, lam)
    mfc = fit_cholesky_ridge(xc_a, y_a, d_a, lam)
    fb = (mfc[1][-1] / mfc[3][-1]) if mfc[3][-1] > 0.0 else 0.0
    return per, eb, ec, eb - ec, fb, (mfb, mfc)


def eval_frozen(models, cases: list[dict], fidx: list[int]):
    by_d: dict[str, list[dict]] = defaultdict(list)
    for c in cases:
        by_d[c["date"]].append(c)
    bs, cs = [], []
    for d in sorted(by_d):
        items = by_d[d]
        xb = [[c["feats"][k] for k in fidx] for c in items]
        xc = [r + [float(c["cue"])] for r, c in zip(xb, items)]
        ys = [c["y"] for c in items]
        pb = pred_ridge(xb, models[0])
        pc = pred_ridge(xc, models[1])
        bs.append(sum((y - p) ** 2 for y, p in zip(ys, pb)) / len(ys))
        cs.append(sum((y - p) ** 2 for y, p in zip(ys, pc)) / len(ys))
    eb = sum(bs) / len(bs)
    ec = sum(cs) / len(cs)
    return eb, ec, eb - ec


# Reference parity targets from score.py (checked to < 1e-6).
EXPECTED = {
    "2": {
        "dev_n": 683, "dev_c1": 216, "dev_c0": 467,
        "base": 0.276364, "cue": 0.275090, "gain": 0.001274, "beta": -0.199572,
        "jk_min": -0.003211, "jk_max": 0.008864,
        "plac_base": 0.442330, "plac_cue": 0.437671, "plac_gain": 0.004659, "plac_beta": -0.201407,
        "lat_n": 146, "lat_c1": 49, "lat_base": 0.285195, "lat_cue": 0.287594, "lat_gain": -0.002399,
        "alt_dev_n": 581, "alt_dev_c1": 191, "alt_dev_gain": -0.015020,
        "alt_lat_n": 135, "alt_lat_c1": 42, "alt_lat_gain": -0.015289,
        "set_n": 583, "set_c1": 196, "set_gain": 0.003174,
        "unsp_n": 686, "unsp_c1": 217, "unsp_gain": 0.000953,
        "lam1_gain": 0.001214, "lam50_gain": 0.001696,
    },
    "15": {
        "dev_n": 227, "dev_c1": 63, "dev_c0": 164,
        "base": 0.690539, "cue": 0.646162, "gain": 0.044376, "beta": -0.464146,
        "jk_min": 0.024209, "jk_max": 0.071639,
        "plac_base": 0.677054, "plac_cue": 0.679586, "plac_gain": -0.002532, "plac_beta": -0.181338,
        "lat_n": 51, "lat_c1": 16, "lat_base": 1.112685, "lat_cue": 1.061890, "lat_gain": 0.050795,
        "alt_dev_n": 188, "alt_dev_c1": 55, "alt_dev_gain": -0.004985,
        "alt_lat_n": 45, "alt_lat_c1": 10, "alt_lat_gain": 0.026485,
        "set_n": 193, "set_c1": 58, "set_gain": 0.065517,
        "unsp_n": 686, "unsp_c1": 217, "unsp_gain": 0.027082,
        "lam1_gain": 0.048623, "lam50_gain": 0.018819,
    },
}


def main() -> None:
    ap = argparse.ArgumentParser(description="Independent Decimal+Cholesky parity checker for iter02.")
    ap.add_argument("input_dir", type=Path, help="External input directory ($D)")
    args = ap.parse_args()

    rows = parse_s19a(args.input_dir)
    disputed = find_disputed(rows)
    print(f"Independent S19A: rows={len(rows)}, disputed={len(disputed)}")
    assert len(rows) == 3933 and len(disputed) == 102

    all_tags = sorted(set(DEV_P + DEV_A + LAT_P + LAT_A))
    sensors = {t: parse_mat_v5(args.input_dir, t) for t in all_tags}
    print(f"Independent S06: loaded & verified {len(sensors)} MAT v5 files (SHA-256 + radians + gravity norm)")

    idx11 = list(range(11))
    idx_plac = [4, 5, 6, 7, 8, 9, 10]
    max_abs_diff = 0.0

    def chk(label: str, got: float, exp: float) -> None:
        nonlocal max_abs_diff
        diff = abs(got - exp)
        if diff > max_abs_diff:
            max_abs_diff = diff
        assert diff < 1e-6, f"PARITY FAIL on {label}: got={got:.8f}, exp={exp:.8f}, diff={diff:.2e}"

    for h_str, cov_str in (("2", "6"), ("15", "16")):
        h_dec = Decimal(h_str)
        cov_dec = Decimal(cov_str)
        exp = EXPECTED[h_str]
        print(f"\n=== INDEPENDENT CHECK: H={h_str}s ===")

        dev = sum((build_cases(t, rows, sensors[t], disputed, h_dec, cov_dec, True) for t in DEV_P), [])
        c1 = sum(c["cue"] for c in dev)
        c0 = len(dev) - c1
        assert len(dev) == exp["dev_n"] and c1 == exp["dev_c1"] and c0 == exp["dev_c0"]
        per, eb, ec, eg, fb, models = run_lodo(dev, idx11, "y", 10.0)
        print(f"  Dev primary: N={len(dev)} (c1={c1}, c0={c0}) | base={eb:.6f} cue={ec:.6f} gain={eg:+.6f} beta={fb:+.6f}")
        chk(f"H={h_str} base", eb, exp["base"])
        chk(f"H={h_str} cue", ec, exp["cue"])
        chk(f"H={h_str} gain", eg, exp["gain"])
        chk(f"H={h_str} beta", fb, exp["beta"])

        jks = [run_lodo([c for c in dev if c["date"] != dd], idx11, "y", 10.0)[3] for dd in sorted({c["date"] for c in dev})]
        print(f"  Jackknife:   [{min(jks):+.6f}, {max(jks):+.6f}]")
        chk(f"H={h_str} jk_min", min(jks), exp["jk_min"])
        chk(f"H={h_str} jk_max", max(jks), exp["jk_max"])

        _, pb, pc, pg, pfb, _ = run_lodo(dev, idx_plac, "y_pre", 10.0)
        print(f"  Placebo:     base={pb:.6f} cue={pc:.6f} gain={pg:+.6f} beta={pfb:+.6f}")
        chk(f"H={h_str} plac_base", pb, exp["plac_base"])
        chk(f"H={h_str} plac_cue", pc, exp["plac_cue"])
        chk(f"H={h_str} plac_gain", pg, exp["plac_gain"])
        chk(f"H={h_str} plac_beta", pfb, exp["plac_beta"])

        lat = sum((build_cases(t, rows, sensors[t], disputed, h_dec, cov_dec, True) for t in LAT_P), [])
        lc1 = sum(c["cue"] for c in lat)
        assert len(lat) == exp["lat_n"] and lc1 == exp["lat_c1"]
        lb, lc, lg = eval_frozen(models, lat, idx11)
        print(f"  Later prim:  N={len(lat)} (c1={lc1}) | base={lb:.6f} cue={lc:.6f} gain={lg:+.6f}")
        chk(f"H={h_str} lat_base", lb, exp["lat_base"])
        chk(f"H={h_str} lat_cue", lc, exp["lat_cue"])
        chk(f"H={h_str} lat_gain", lg, exp["lat_gain"])

        alt_d = sum((build_cases(t, rows, sensors[t], disputed, h_dec, cov_dec, True) for t in DEV_A), [])
        assert len(alt_d) == exp["alt_dev_n"] and sum(c["cue"] for c in alt_d) == exp["alt_dev_c1"]
        _, _, _, adg, adfb, _ = run_lodo(alt_d, idx11, "y", 10.0)
        chk(f"H={h_str} alt_dev_gain", adg, exp["alt_dev_gain"])

        alt_l = sum((build_cases(t, rows, sensors[t], disputed, h_dec, cov_dec, True) for t in LAT_A), [])
        assert len(alt_l) == exp["alt_lat_n"] and sum(c["cue"] for c in alt_l) == exp["alt_lat_c1"]
        _, _, alg = eval_frozen(models, alt_l, idx11)
        chk(f"H={h_str} alt_lat_gain", alg, exp["alt_lat_gain"])

        settled = [c for c in dev if c["feats"][2] <= math.log1p(15.0)]
        assert len(settled) == exp["set_n"] and sum(c["cue"] for c in settled) == exp["set_c1"]
        _, _, _, sg, _, _ = run_lodo(settled, idx11, "y", 10.0)
        chk(f"H={h_str} set_gain", sg, exp["set_gain"])

        unsp = sum((build_cases(t, rows, sensors[t], disputed, h_dec, cov_dec, False) for t in DEV_P), [])
        assert len(unsp) == exp["unsp_n"] and sum(c["cue"] for c in unsp) == exp["unsp_c1"]
        _, _, _, ug, _, _ = run_lodo(unsp, idx11, "y", 10.0)
        chk(f"H={h_str} unsp_gain", ug, exp["unsp_gain"])

        _, _, _, g1, _, _ = run_lodo(dev, idx11, "y", 1.0)
        _, _, _, g50, _, _ = run_lodo(dev, idx11, "y", 50.0)
        chk(f"H={h_str} lam1_gain", g1, exp["lam1_gain"])
        chk(f"H={h_str} lam50_gain", g50, exp["lam50_gain"])
        print(f"  Sensitivities: alt_dev={adg:+.6f} (beta={adfb:+.5f}), alt_lat={alg:+.6f}, "
              f"settled={sg:+.6f}, unspaced={ug:+.6f}, lam1={g1:+.6f}, lam50={g50:+.6f}")

    print(f"\nALL INDEPENDENT DECIMAL + CHOLESKY CHECKS PASSED (max_abs_diff = {max_abs_diff:.2e} < 1e-6)")


if __name__ == "__main__":
    main()
