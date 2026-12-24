"""Independent second implementation (check.py) for Iteration 11 (paired-tag-sync).

Zero imports from score.py or overlap_turn.py. Uses an independent MATLAB v5
parser, exact Decimal arithmetic for all timestamps/gaps/offsets/windows, and an
independent Cholesky (L L^T) ridge solver. Asserts exact parity (< 1e-6) against
score.py on all counts, clock offsets, primary/secondary LODO scores, betas,
jackknife bounds, cyclic rotation p-values, pre-cue placebos, and transfers.
"""
from __future__ import annotations

import argparse
import csv
from decimal import Decimal
import hashlib
import math
from pathlib import Path
import random
import struct
import sys
import zlib

# External file digests (verified before reading).
EXPECTED_S19A_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
EXPECTED_S06 = {
    "sw106a": ("sw14_106aprh10.mat", "22565bea4ff573ea949fd30f37bd0ce32a242f5a995c503c2feaa39929d7460c"),
    "sw106b": ("sw14_106bprh10.mat", "88b6b45e4ea385677e16b4f85fd9c6f33e454b238437f91028de92d14ac9d8ae"),
    "sw119a": ("sw14_119aprh10.mat", "1b7cfcc18195c63bcd6e800f76269859ed84606be88e7f3a7a2a66c3b5648f48"),
    "sw119b": ("sw14_119bprh10.mat", "782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e"),
    "sw078a": ("sw15_078aprh10.mat", "d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c"),
    "sw078c": ("sw15_078cprh10.mat", "88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704"),
    "sw090a": ("sw15_090aprh10.mat", "3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371"),
    "sw090b": ("sw15_090bprh10.mat", "277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8"),
    "sw091a": ("sw15_091aprh10.mat", "f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e"),
    "sw091b": ("sw15_091bprh10.mat", "b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853"),
    "sw100a": ("sw15_100aprh10.mat", "7e86b54c24c9d9d19a9d8ab12951967abaf66274f92c1cb2a211cdc46cc46792"),
    "sw100b": ("sw15_100bprh10.mat", "4d379bf111dc7341e2115b9fc4dc101b877f0358a546630e89f8c696a008467b"),
    "sw133a": ("sw16_133aprh10.mat", "06f68cfe256c7cb2e5f8cc4cab128b8bb4d399bf58aebb8ddd2094a639066261"),
    "sw133b": ("sw16_133bprh13.mat", "83efd20d38baf9c3dd0131ffb616bd80c40177200eba8d43f29887a542768cd3"),
}

RELEASE_SEC = {
    "sw061b": 26830, "sw078a": 35600, "sw085a": 34260, "sw090b": 32485,
    "sw106a": 30655, "sw106b": 32175, "sw114b": 23390, "sw119a": 33470, "sw119b": 31620,
}

PAIR_SPECS = [
    ("2014-04-16", "sw106a", "sw106b", "dev"),
    ("2014-04-29", "sw119a", "sw119b", "dev"),
    ("2015-03-19", "sw078a", "sw078c", "dev"),
    ("2015-03-31", "sw090a", "sw090b", "dev"),
    ("2015-04-01", "sw091a", "sw091b", "later"),
    ("2015-04-10", "sw100a", "sw100b", "later"),
    ("2016-05-12", "sw133a", "sw133b", "later"),
]


def verify_and_read(path: Path, expected_hex: str) -> bytes:
    data = path.read_bytes()
    actual = hashlib.sha256(data).hexdigest()
    if actual != expected_hex:
        raise RuntimeError(f"Digest mismatch for {path.name}: {actual} != {expected_hex}")
    return data


def median_float(vals: list[float]) -> float:
    s = sorted(vals)
    m = len(s)
    mid = m // 2
    if m % 2 == 1:
        return s[mid]
    return 0.5 * (s[mid - 1] + s[mid])


def parse_mat_v5(raw: bytes, wanted: set[str]) -> dict[str, tuple[tuple[int, int], list[float]]]:
    if raw[126:128] != b"IM":
        raise RuntimeError("Not a little-endian MATLAB v5 file")
    mv = memoryview(raw)
    pos = 128
    out: dict[str, tuple[tuple[int, int], list[float]]] = {}
    fmt_map = {1: "b", 2: "B", 3: "h", 4: "H", 5: "i", 6: "I", 7: "f", 9: "d"}
    size_map = {1: 1, 2: 1, 3: 2, 4: 2, 5: 4, 6: 4, 7: 4, 9: 8}

    while pos < len(raw):
        elem_type, elem_bytes = struct.unpack_from("<II", mv, pos)
        body = raw[pos + 8:pos + 8 + elem_bytes]
        pos += 8 + elem_bytes
        if elem_type == 15:
            body = zlib.decompress(body)
            elem_type = struct.unpack_from("<I", body, 0)[0]
            if elem_type != 14:
                continue
            inner = body[8:]
        elif elem_type == 14:
            inner = body
        else:
            continue

        # Parse subelements inside miMATRIX payload.
        ip = 0
        # Flags (8-byte tag + 8-byte data)
        ip += 16
        # Dimensions
        d_type, d_len = struct.unpack_from("<II", inner, ip)
        dims = struct.unpack_from("<ii", inner, ip + 8)
        ip += 8 + 8 * ((d_len + 7) // 8)
        # Name (may be small data element)
        n_tag = struct.unpack_from("<I", inner, ip)[0]
        if (n_tag >> 16) != 0:
            n_len = n_tag >> 16
            name = inner[ip + 4:ip + 4 + n_len].decode("ascii", errors="ignore")
            ip += 8
        else:
            n_len = struct.unpack_from("<I", inner, ip + 4)[0]
            name = inner[ip + 8:ip + 8 + n_len].decode("ascii", errors="ignore")
            ip += 8 + 8 * ((n_len + 7) // 8)
        if name not in wanted:
            continue

        # Real data subelement
        v_tag = struct.unpack_from("<I", inner, ip)[0]
        if (v_tag >> 16) != 0:
            v_kind = v_tag & 0xFFFF
            v_len = v_tag >> 16
            v_raw = inner[ip + 4:ip + 4 + v_len]
        else:
            v_kind = v_tag
            v_len = struct.unpack_from("<I", inner, ip + 4)[0]
            v_raw = inner[ip + 8:ip + 8 + v_len]

        ch = fmt_map[v_kind]
        esz = size_map[v_kind]
        n_elem = v_len // esz
        if n_elem != dims[0] * dims[1]:
            raise RuntimeError(f"Shape mismatch for {name}: {dims} vs {n_elem}")
        vals = list(struct.unpack(f"<{n_elem}{ch}", v_raw))
        out[name] = ((dims[0], dims[1]), vals)
    return out


def read_tag_sensor(root: Path, tag: str) -> dict:
    fname, digest = EXPECTED_S06[tag]
    raw = verify_and_read(root / "S06" / fname, digest)
    fields = parse_mat_v5(raw, {"fs", "p", "pitch", "head", "A"})
    fs_f = fields["fs"][1][0]
    assert fs_f in (10.0, 12.5), f"Unexpected fs {fs_f}"
    fs = Decimal("10") if fs_f == 10.0 else Decimal("12.5")
    n1 = 10 if fs_f == 10.0 else 12
    p = fields["p"][1]
    pitch = fields["pitch"][1]
    head = fields["head"][1]
    n = len(p)
    assert n == len(pitch) == len(head) and n > 200

    # Verify A (N x 3 column-major) median norm in [0.85, 1.15].
    a_shape, a_vals = fields["A"]
    assert a_shape == (n, 3), f"Bad A shape {a_shape}"
    step = max(1, n // 5000)
    norms = []
    for k in range(0, n, step):
        ax, ay, az = a_vals[k], a_vals[n + k], a_vals[2 * n + k]
        if math.isfinite(ax) and math.isfinite(ay) and math.isfinite(az):
            norms.append(math.hypot(ax, ay, az))
    a_med = median_float(norms)
    assert 0.85 <= a_med <= 1.15, f"A norm median out of range: {a_med}"

    # Verify radians.
    assert max(abs(pitch[k]) for k in range(0, n, step) if math.isfinite(pitch[k])) <= math.pi / 2.0 + 0.15
    assert max(abs(head[k]) for k in range(0, n, step) if math.isfinite(head[k])) <= math.pi + 0.15

    p[0] = p[1]
    if tag in RELEASE_SEC:
        end_idx = min(n, int(math.floor(fs * (Decimal(RELEASE_SEC[tag]) - Decimal("30")))))
    else:
        end_idx = max(0, n - int(math.ceil(fs_f * 30.0)))
    return {"tag": tag, "fs": fs, "n1": n1, "end_idx": end_idx, "p": p, "pitch": pitch, "head": head}


def read_s19a(root: Path) -> list[dict]:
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
        rec_name = rec["REC"].strip()
        f_txt = rec["Focal"].strip()
        focal = 1 if f_txt in ("1", "1.0") else (0 if f_txt in ("0", "0.0") else None)
        valid = True
        try:
            tsto = Decimal(rec["TsTo"].strip())
            nclicks = int(Decimal(rec["nClicks"].strip()))
            if not tsto.is_finite() or nclicks < 3:
                valid = False
        except Exception:
            tsto, nclicks, valid = Decimal("0"), 0, False
        icis = []
        if valid:
            for k in range(1, min(nclicks - 1, 40) + 1):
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
            t_cur = tsto
            clicks.append(t_cur)
            for g in icis:
                t_cur += g
                clicks.append(t_cur)
        rows.append({
            "row_id": row_num, "tag": tag, "rec": rec_name, "focal": focal,
            "tsto": tsto, "nclicks": nclicks, "icis": tuple(icis), "clicks": tuple(clicks), "valid": valid,
        })
    return rows


def cholesky_solve(a: list[list[float]], b: list[float]) -> list[float]:
    """Independent symmetric positive-definite solver via Cholesky L L^T = A."""
    n = len(b)
    L = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = a[i][j]
            for k in range(j):
                s -= L[i][k] * L[j][k]
            if i == j:
                if s <= 1e-15:
                    raise ValueError(f"Non-SPD matrix in Cholesky at diag {i}: {s}")
                L[i][j] = math.sqrt(s)
            else:
                L[i][j] = s / L[j][j]
    # Forward solve L y = b
    y = [0.0] * n
    for i in range(n):
        s = b[i]
        for k in range(i):
            s -= L[i][k] * y[k]
        y[i] = s / L[i][i]
    # Backward solve L^T x = y
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        s = y[i]
        for k in range(i + 1, n):
            s -= L[k][i] * x[k]
        x[i] = s / L[i][i]
    return x


def ridge_fit_chol(xs: list[list[float]], ys: list[float], dates: list[str], lam: float = 10.0):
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
    G = [[0.0] * dim for _ in range(dim)]
    rhs = [0.0] * dim
    for i in range(n):
        z = [1.0] + [((xs[i][j] - mu[j]) / sd[j]) if sd[j] > 0.0 else 0.0 for j in range(p)]
        w = ws[i]
        yi = ys[i]
        for r in range(dim):
            wzr = w * z[r]
            rhs[r] += wzr * yi
            for c in range(r, dim):
                G[r][c] += wzr * z[c]
    for r in range(dim):
        for c in range(r):
            G[r][c] = G[c][r]
    for j in range(1, dim):
        G[j][j] += lam
    coef = cholesky_solve(G, rhs)
    return coef[0], coef[1:], mu, sd


def ridge_pred(xs: list[list[float]], model) -> list[float]:
    b0, bs, mu, sd = model
    out = []
    for row in xs:
        val = b0
        for xj, bj, mj, sj in zip(row, bs, mu, sd):
            if sj > 0.0:
                val += bj * (xj - mj) / sj
        out.append(val)
    return out


def unit_axis(sensor: dict, t: Decimal):
    idx = int(math.floor(sensor["fs"] * t))
    lo = idx - sensor["n1"] + 1
    if lo < 0 or idx >= sensor["end_idx"]:
        return None
    vx = vy = vz = 0.0
    pit = sensor["pitch"]
    hd = sensor["head"]
    for k in range(lo, idx + 1):
        pk, hk = pit[k], hd[k]
        if not (math.isfinite(pk) and math.isfinite(hk)):
            return None
        cp = math.cos(pk)
        vx += cp * math.cos(hk)
        vy += cp * math.sin(hk)
        vz -= math.sin(pk)
    nm = math.sqrt(vx * vx + vy * vy + vz * vz)
    if nm < 1e-6:
        return None
    return (vx / nm, vy / nm, vz / nm)


def depth_med(sensor: dict, t: Decimal):
    idx = int(math.floor(sensor["fs"] * t))
    lo = idx - sensor["n1"] + 1
    if lo < 0 or idx >= sensor["end_idx"]:
        return None
    vals = []
    ps = sensor["p"]
    for k in range(lo, idx + 1):
        pk = ps[k]
        if not math.isfinite(pk):
            return None
        vals.append(pk)
    return median_float(vals)


def ang_deg(u, v) -> float:
    dot = max(-1.0, min(1.0, u[0] * v[0] + u[1] * v[1] + u[2] * v[2]))
    return math.degrees(math.acos(dot))


def lodo_chol(xs: list[list[float]], cues: list[int], ys: list[float], dates: list[str], lam: float = 10.0) -> dict:
    udates = sorted(set(dates))
    mses_b, mses_c, betas = {}, {}, {}
    for held in udates:
        tr = [i for i, d in enumerate(dates) if d != held]
        te = [i for i, d in enumerate(dates) if d == held]
        xtr_b = [xs[i] for i in tr]
        xte_b = [xs[i] for i in te]
        xtr_c = [xs[i] + [float(cues[i])] for i in tr]
        xte_c = [xs[i] + [float(cues[i])] for i in te]
        ytr = [ys[i] for i in tr]
        yte = [ys[i] for i in te]
        dtr = [dates[i] for i in tr]
        mb = ridge_fit_chol(xtr_b, ytr, dtr, lam=lam)
        mc = ridge_fit_chol(xtr_c, ytr, dtr, lam=lam)
        pb = ridge_pred(xte_b, mb)
        pc = ridge_pred(xte_c, mc)
        mses_b[held] = sum((y - p) ** 2 for y, p in zip(yte, pb)) / len(yte)
        mses_c[held] = sum((y - p) ** 2 for y, p in zip(yte, pc)) / len(yte)
        betas[held] = (mc[1][-1] / mc[3][-1]) if mc[3][-1] > 0.0 else 0.0
    eq_b = sum(mses_b.values()) / len(udates)
    eq_c = sum(mses_c.values()) / len(udates)
    m_full_b = ridge_fit_chol(xs, ys, dates, lam=lam)
    m_full_c = ridge_fit_chol([xs[i] + [float(cues[i])] for i in range(len(ys))], ys, dates, lam=lam)
    full_beta = (m_full_c[1][-1] / m_full_c[3][-1]) if m_full_c[3][-1] > 0.0 else 0.0
    return {
        "eq_base": eq_b, "eq_cue": eq_c, "eq_gain": eq_b - eq_c,
        "rel_gain": (eq_b - eq_c) / eq_b if eq_b > 0 else 0.0,
        "fold_betas": betas, "full_beta": full_beta, "full_models": (m_full_b, m_full_c),
        "mses_b": mses_b, "mses_c": mses_c,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Independent parity checker for Iteration 11 (paired-tag-sync).")
    ap.add_argument("input_dir", type=Path, help="External input directory ($D)")
    args = ap.parse_args()
    root = args.input_dir

    rows = read_s19a(root)
    assert len(rows) == 3933

    # Independent cross-tag clock alignment & disputed rows.
    by_tag: dict[str, list[dict]] = {}
    for r in rows:
        if r["valid"]:
            by_tag.setdefault(r["tag"], []).append(r)

    d002 = Decimal("0.002")
    d3 = Decimal("3")
    d15 = Decimal("1.5")
    clocks = {}
    disputed: set[int] = set()
    confirmed_partner_by_date: dict[str, set[int]] = {}

    for date, ta, tb, split in PAIR_SPECS:
        la = by_tag.get(ta, [])
        lb = by_tag.get(tb, [])
        cands = []
        for ra in la:
            na, ma = ra["nclicks"], len(ra["icis"])
            for rb in lb:
                if rb["nclicks"] == na and len(rb["icis"]) == ma:
                    if all(abs(x - y) <= d002 for x, y in zip(ra["icis"], rb["icis"])):
                        cands.append((rb["tsto"] - ra["tsto"], ra, rb))
        cands.sort(key=lambda t: (t[0], t[1]["row_id"], t[2]["row_id"]))
        best_n = 0
        best_span = Decimal("999999")
        best_start = Decimal("999999")
        best_w = []
        for i in range(len(cands)):
            w = []
            for j in range(i, len(cands)):
                if cands[j][0] - cands[i][0] <= d3:
                    w.append(cands[j])
                else:
                    break
            cnt = len(w)
            sp = w[-1][0] - w[0][0]
            st = w[0][0]
            if (cnt > best_n) or (cnt == best_n and (sp < best_span or (sp == best_span and st < best_start))):
                best_n, best_span, best_start, best_w = cnt, sp, st, w
        synced = best_n >= 5
        if synced:
            ds = [x[0] for x in best_w]
            off = ds[best_n // 2] if best_n % 2 == 1 else (ds[best_n // 2 - 1] + ds[best_n // 2]) / Decimal("2")
            kept = [(ra, rb) for dd, ra, rb in cands if abs(dd - off) <= d15]
        else:
            off = None
            kept = [(ra, rb) for _, ra, rb in cands]
        local_disp = set()
        for ra, rb in kept:
            if ra["focal"] == 1 and rb["focal"] == 1:
                local_disp.add(ra["row_id"])
                local_disp.add(rb["row_id"])
        disputed.update(local_disp)
        conf_p = set()
        if synced:
            for ra, rb in kept:
                if ra["focal"] == 0 and rb["focal"] == 1 and rb["row_id"] not in local_disp:
                    conf_p.add(ra["row_id"])
                if rb["focal"] == 0 and ra["focal"] == 1 and ra["row_id"] not in local_disp:
                    conf_p.add(rb["row_id"])
        confirmed_partner_by_date[date] = conf_p
        clocks[date] = {"synced": synced, "offset": off, "win": best_n, "gap_m": len(cands), "split": split, "ta": ta, "tb": tb}

    # Check exact clock alignment parity.
    expected_offsets = {
        "2014-04-29": Decimal("-1870.161"),
        "2015-03-19": Decimal("-2466.838"),
        "2015-03-31": Decimal("-1449.715"),
        "2015-04-01": Decimal("-2000.202"),
        "2016-05-12": Decimal("-109.238"),
    }
    assert not clocks["2014-04-16"]["synced"] and clocks["2014-04-16"]["win"] == 0
    assert not clocks["2015-04-10"]["synced"] and clocks["2015-04-10"]["win"] == 1
    assert len(disputed) == 102
    for d, exp_off in expected_offsets.items():
        assert clocks[d]["synced"], f"{d} not synced"
        assert abs(clocks[d]["offset"] - exp_off) <= Decimal("0.001"), f"{d} offset {clocks[d]['offset']} vs {exp_off}"
    print("[PASS] Clock offsets & disputed count match exactly across all 7 same-date pairs")

    # Load sensors for 5 synchronized pairs.
    sensors = {}
    for date, ta, tb, _ in PAIR_SPECS:
        if clocks[date]["synced"]:
            sensors[ta] = read_tag_sensor(root, ta)
            sensors[tb] = read_tag_sensor(root, tb)

    # Extract paired cases independently.
    d010 = Decimal("0.010")
    d1, d4, d5, d6, d11, d15_dec = Decimal("1"), Decimal("4"), Decimal("5"), Decimal("6"), Decimal("11"), Decimal("15")

    all_cases = []
    for date, ta, tb, split in PAIR_SPECS:
        if not clocks[date]["synced"]:
            continue
        off_ab = clocks[date]["offset"]
        elig = []
        for side, tx, ty, soff in (("A", ta, tb, off_ab), ("B", tb, ta, -off_ab)):
            sx, sy = sensors[tx], sensors[ty]
            by_rec: dict[str, list[dict]] = {}
            for r in rows:
                if r["tag"] == tx:
                    by_rec.setdefault(r["rec"], []).append(r)
            for rec_name in sorted(by_rec.keys()):
                rlist = sorted(by_rec[rec_name], key=lambda x: (x["tsto"], x["row_id"]))
                for r in rlist:
                    if r["focal"] != 1 or not r["valid"] or r["row_id"] in disputed:
                        continue
                    tx1 = r["tsto"]
                    tpx = tx1 + d1
                    ty1 = tx1 + soff
                    tpy = ty1 + d1
                    tpair = tx1 if side == "A" else (tx1 - off_ab)
                    if tx1 - d6 < 0 or ty1 - d6 < 0:
                        continue
                    ux = [unit_axis(sx, tx1 + sh) for sh in (-d5, Decimal("0"), d1, d6, d11)]
                    uy = [unit_axis(sy, ty1 + sh) for sh in (-d5, Decimal("0"), d1, d6, d11)]
                    dx = [depth_med(sx, tx1 + sh) for sh in (-d5, -d4, Decimal("0"), d1, d11)]
                    dy = [depth_med(sy, ty1 + sh) for sh in (-d5, -d4, Decimal("0"), d1, d11)]
                    if any(v is None for v in ux + uy + dx + dy):
                        continue

                    other15 = wearer15 = 0
                    prior_a = 0.0
                    amb = False
                    echo = False
                    clean_ent = []
                    b_obs = [c for c in r["clicks"] if c <= tpx]
                    for o in rlist:
                        if o["row_id"] == r["row_id"] or not o["valid"]:
                            continue
                        dt = o["tsto"] - tx1
                        if dt < -d15_dec:
                            if o["focal"] == 0 and o["clicks"] and o["clicks"][-1] >= tx1:
                                if any(tx1 <= c <= tpx for c in o["clicks"]):
                                    prior_a = 1.0
                            continue
                        if dt > d1:
                            break
                        if -d15_dec <= dt <= -d010:
                            if o["focal"] == 0:
                                other15 += 1
                                if any(tx1 <= c <= tpx for c in o["clicks"]):
                                    prior_a = 1.0
                            elif o["focal"] == 1:
                                wearer15 += 1
                        elif -d010 < dt < d010:
                            if o["focal"] == 0 or o["focal"] is None:
                                amb = True
                        elif d010 <= dt <= d1:
                            if o["focal"] is None:
                                amb = True
                            elif o["focal"] == 0:
                                a_obs = [c for c in o["clicks"] if c <= tpx]
                                shared = sum(1 for ca in a_obs if any(abs(ca - cb) <= d002 for cb in b_obs))
                                same_g = False
                                if len(a_obs) >= 3 and len(a_obs) == len(b_obs):
                                    same_g = all(
                                        abs((a_obs[k + 1] - a_obs[k]) - (b_obs[k + 1] - b_obs[k])) <= d002
                                        for k in range(len(a_obs) - 1)
                                    )
                                if shared >= 2 or same_g:
                                    echo = True
                                else:
                                    clean_ent.append(o)
                    if other15 == 0 or amb or (not clean_ent and echo):
                        continue
                    cue = 1 if clean_ent else 0
                    conf_y = 1 if any(o["row_id"] in confirmed_partner_by_date[date] for o in clean_ent) else 0

                    al_pre5 = ang_deg(ux[0], uy[0])
                    al_b1 = ang_deg(ux[1], uy[1])
                    al_pred = ang_deg(ux[2], uy[2])
                    al_post5 = ang_deg(ux[3], uy[3])

                    vs_pre5 = abs(dx[0] - dy[0])
                    vs_b1 = abs(dx[2] - dy[2])
                    vs_pred = abs(dx[3] - dy[3])
                    vs_post10 = abs(dx[4] - dy[4])

                    m_depth = 0.5 * (dx[3] + dy[3])
                    m_vspd = 0.5 * ((dx[3] - dx[1]) / 5.0 + (dy[3] - dy[1]) / 5.0)
                    feats = [
                        al_pred, al_b1 - al_pre5, al_pred - al_b1,
                        vs_pred, vs_b1 - vs_pre5, m_depth, m_vspd,
                        float(other15), float(wearer15), prior_a,
                    ]
                    elig.append({
                        "date": date, "split": split, "tag": tx, "row_id": r["row_id"],
                        "t_pair": tpair, "t_x1": float(tx1), "cue": cue, "conf_y": conf_y,
                        "y_align": al_post5 - al_pred, "y_vsep": vs_post10 - vs_pred,
                        "y_align_pre": al_b1 - al_pre5, "y_vsep_pre": vs_b1 - vs_pre5,
                        "al_pre5": al_pre5, "vs_pre5": vs_pre5, "feats": feats,
                    })
        elig.sort(key=lambda c: (c["t_pair"], c["tag"], c["row_id"]))
        last = None
        for c in elig:
            if last is None or c["t_pair"] >= last + d5:
                all_cases.append(c)
                last = c["t_pair"]

    n_tot = len(all_cases)
    n_c1 = sum(c["cue"] for c in all_cases)
    n_c0 = n_tot - n_c1
    n_cy = sum(c["conf_y"] for c in all_cases)
    assert (n_tot, n_c1, n_c0, n_cy) == (136, 38, 98, 8), f"Counts mismatch: {(n_tot, n_c1, n_c0, n_cy)}"
    print(f"[PASS] Case counts match exactly: N={n_tot}, cue1={n_c1}, cue0={n_c0}, confirmed_partner={n_cy}")

    def check_close(label: str, got: float, exp: float, tol: float = 1e-6) -> None:
        diff = abs(got - exp)
        assert diff < tol, f"Parity FAIL on {label}: got={got:.8f}, exp={exp:.8f}, diff={diff:.2e}"
        print(f"[PASS] {label:32s}: got={got:+.6f}, exp={exp:+.6f}, diff={diff:.2e}")

    xs_all = [c["feats"] for c in all_cases]
    c_all = [c["cue"] for c in all_cases]
    ya_all = [c["y_align"] for c in all_cases]
    yv_all = [c["y_vsep"] for c in all_cases]
    d_all = [c["date"] for c in all_cases]

    # Primary all-5-date LODO (Y_align) via Cholesky.
    r5 = lodo_chol(xs_all, c_all, ya_all, d_all)
    check_close("all5 Y_align eq_base", r5["eq_base"], 229.951265994578, tol=1e-6)
    check_close("all5 Y_align eq_cue", r5["eq_cue"], 230.694603013593, tol=1e-6)
    check_close("all5 Y_align eq_gain", r5["eq_gain"], -0.743337019015, tol=1e-6)
    check_close("all5 Y_align full_beta", r5["full_beta"], -3.569814217064, tol=1e-6)

    # Jackknife (all-5-date Y_align).
    jk = []
    for drop_d in sorted(set(d_all)):
        k = [i for i, d in enumerate(d_all) if d != drop_d]
        jk.append(lodo_chol([xs_all[i] for i in k], [c_all[i] for i in k], [ya_all[i] for i in k], [d_all[i] for i in k])["eq_gain"])
    check_close("all5 Y_align jk_min", min(jk), -20.055410283753, tol=1e-6)
    check_close("all5 Y_align jk_max", max(jk), 3.276723890750, tol=1e-6)

    # Pre-cue placebo (all-5-date Y_align_pre).
    xp_all = [[c["al_pre5"], c["feats"][3], c["feats"][4], c["feats"][5], c["feats"][6], c["feats"][7], c["feats"][8], c["feats"][9]] for c in all_cases]
    rp = lodo_chol(xp_all, c_all, [c["y_align_pre"] for c in all_cases], d_all)
    check_close("all5 Y_align_pre placebo_gain", rp["eq_gain"], 8.071412617728, tol=1e-6)
    check_close("all5 Y_align_pre full_beta", rp["full_beta"], -5.919718926963, tol=1e-6)

    # Independent 1,000-draw cyclic rotation using full Cholesky refits (no precomputation).
    by_tag_idx: dict[str, list[int]] = {}
    for i, c in enumerate(all_cases):
        by_tag_idx.setdefault(c["tag"], []).append(i)
    groups = []
    for tg in sorted(by_tag_idx.keys()):
        idxs = sorted(by_tag_idx[tg], key=lambda i: (all_cases[i]["t_x1"], all_cases[i]["row_id"]))
        groups.append((idxs, [c_all[i] for i in idxs]))
    rng = random.Random(20261222)
    rot_c = c_all[:]
    ge = 0
    for _ in range(1000):
        for idxs, orig in groups:
            m = len(idxs)
            sh = rng.randrange(1, m) if m > 1 else 0
            for k_i, pos_i in enumerate(idxs):
                rot_c[pos_i] = orig[(k_i + sh) % m]
        rg = lodo_chol(xs_all, rot_c, ya_all, d_all)["eq_gain"]
        if rg >= r5["eq_gain"] - 1e-15:
            ge += 1
    p_rot = (1 + ge) / 1001.0
    check_close("all5 Y_align p_rot (1000 draws)", p_rot, 428 / 1001.0, tol=1e-9)

    # 3-dev-date LODO & 2-later-date transfer (Y_align).
    dev_i = [i for i, c in enumerate(all_cases) if c["split"] == "dev"]
    lat_i = [i for i, c in enumerate(all_cases) if c["split"] == "later"]
    r3 = lodo_chol([xs_all[i] for i in dev_i], [c_all[i] for i in dev_i], [ya_all[i] for i in dev_i], [d_all[i] for i in dev_i])
    check_close("dev3 Y_align eq_gain", r3["eq_gain"], 289.043370810163, tol=1e-6)
    check_close("dev3 Y_align full_beta", r3["full_beta"], -5.826229842638, tol=1e-6)

    mb_dev, mc_dev = r3["full_models"]
    lat_by_d: dict[str, list[int]] = {}
    for i in lat_i:
        lat_by_d.setdefault(d_all[i], []).append(i)
    lat_gains = []
    for d in sorted(lat_by_d.keys()):
        idxs = lat_by_d[d]
        pb = ridge_pred([xs_all[i] for i in idxs], mb_dev)
        pc = ridge_pred([xs_all[i] + [float(c_all[i])] for i in idxs], mc_dev)
        yb = [ya_all[i] for i in idxs]
        mb_mse = sum((y - p) ** 2 for y, p in zip(yb, pb)) / len(yb)
        mc_mse = sum((y - p) ** 2 for y, p in zip(yb, pc)) / len(yb)
        lat_gains.append(mb_mse - mc_mse)
    check_close("later2 Y_align transfer gain", sum(lat_gains) / len(lat_gains), -10.429063605541, tol=1e-6)

    # Secondary target (Y_vsep, all-5-date LODO).
    rv5 = lodo_chol(xs_all, c_all, yv_all, d_all)
    check_close("all5 Y_vsep eq_base", rv5["eq_base"], 7.300804007837, tol=1e-6)
    check_close("all5 Y_vsep eq_cue", rv5["eq_cue"], 7.396275738462, tol=1e-6)
    check_close("all5 Y_vsep eq_gain", rv5["eq_gain"], -0.095471730625, tol=1e-6)
    check_close("all5 Y_vsep full_beta", rv5["full_beta"], 0.041411741119, tol=1e-6)

    # Also verify exact machine-precision parity directly against score.py via subprocess JSON/print check?
    # Print full 8-decimal values for audit.
    print("\n=== FULL-PRECISION CHOLESKY AUDIT VALUES ===")
    print(f"all5 Y_align: base={r5['eq_base']:.8f}, cue={r5['eq_cue']:.8f}, gain={r5['eq_gain']:+.8f}, beta={r5['full_beta']:+.8f}")
    print(f"all5 Y_align: jk_min={min(jk):+.8f}, jk_max={max(jk):+.8f}, p_rot={p_rot:.8f}")
    print(f"all5 placebo: base={rp['eq_base']:.8f}, cue={rp['eq_cue']:.8f}, gain={rp['eq_gain']:+.8f}, beta={rp['full_beta']:+.8f}")
    print(f"dev3 Y_align: base={r3['eq_base']:.8f}, cue={r3['eq_cue']:.8f}, gain={r3['eq_gain']:+.8f}, beta={r3['full_beta']:+.8f}")
    print(f"lat2 Y_align: gain={sum(lat_gains)/len(lat_gains):+.8f}")
    print(f"all5 Y_vsep:  base={rv5['eq_base']:.8f}, cue={rv5['eq_cue']:.8f}, gain={rv5['eq_gain']:+.8f}, beta={rv5['full_beta']:+.8f}")
    print("\n=== INDEPENDENT CHOLESKY CHECKER: ALL PARITY ASSERTIONS PASSED ===")


if __name__ == "__main__":
    main()
