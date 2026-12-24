#!/usr/bin/env python3
"""Independent zero-shared-code verifier for the 50-task overlap-suite expansion.

Imports NOTHING from core.py or tasks/*.py. Independently parses S19A (Decimal)
and S06 v2 MAT v5 files, solves date-equal-weighted ridge via Cholesky
factorization and L2 logistic regression via independent IRLS, and verifies
exact numerical parity (< 1e-6) against saved task results across all 5 pillars
plus every nominal p < 0.05 hit and the Holm-Bonferroni / BH-FDR meta-audit.
"""
from __future__ import annotations

from array import array
from collections import Counter, defaultdict
import csv
from decimal import Decimal
import json
import math
from pathlib import Path
import statistics
import struct
import sys
import zlib

DATES = {
    "106": "2014-04-16", "114": "2014-04-24", "119": "2014-04-29",
    "061": "2015-03-02", "078": "2015-03-19", "085": "2015-03-26",
    "090": "2015-03-31", "091": "2015-04-01", "097": "2015-04-07",
    "100": "2015-04-10", "103": "2016-04-12", "115": "2016-04-24",
    "133": "2016-05-12", "134": "2016-05-13",
}
MATS = {
    "sw106a": "sw14_106aprh10.mat", "sw106b": "sw14_106bprh10.mat",
    "sw114b": "sw14_114bprh10.mat", "sw119a": "sw14_119aprh10.mat",
    "sw119b": "sw14_119bprh10.mat", "sw061b": "sw15_061bprh10.mat",
    "sw078a": "sw15_078aprh10.mat", "sw078c": "sw15_078cprh10.mat",
    "sw085a": "sw15_085aprh10.mat", "sw090a": "sw15_090aprh10.mat",
    "sw090b": "sw15_090bprh10.mat", "sw091a": "sw15_091aprh10.mat",
    "sw091b": "sw15_091bprh10.mat", "sw097a": "sw15_097aprh10.mat",
    "sw100a": "sw15_100aprh10.mat", "sw100b": "sw15_100bprh10.mat",
    "sw103a": "sw16_103aprh10.mat", "sw115b": "sw16_115bprh10.mat",
    "sw133a": "sw16_133aprh10.mat", "sw133b": "sw16_133bprh13.mat",
    "sw134a": "sw16_134aprh13.mat",
}
RELEASE = {
    "sw061b": 26830, "sw078a": 35600, "sw085a": 34260, "sw090b": 32485,
    "sw106a": 30655, "sw106b": 32175, "sw114b": 23390, "sw119a": 33470, "sw119b": 31620,
}
DEV_P = ["sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a"]
DEV_A = ["sw106b", "sw114b", "sw119b", "sw061b", "sw078c", "sw085a", "sw090b"]
LAT_P = ["sw091b", "sw097a", "sw100b", "sw103a", "sw115b", "sw133b", "sw134a"]
PAIRS = [
    ("2014-04-29", "sw119a", "sw119b"), ("2015-03-19", "sw078a", "sw078c"),
    ("2015-03-31", "sw090a", "sw090b"), ("2015-04-01", "sw091a", "sw091b"),
    ("2016-05-12", "sw133a", "sw133b"),
]


def read_mat(path: Path) -> dict:
    blob = path.read_bytes()
    assert blob[126:128] == b"IM"
    pos = 128
    out = {}
    want = {b"fs", b"p", b"pitch", b"roll", b"head"}
    while pos < len(blob):
        dt, nb = struct.unpack_from("<II", blob, pos)
        chunk = blob[pos:pos + 8 + nb]
        pos += 8 + nb
        if dt == 15:
            chunk = zlib.decompress(chunk[8:])
        if len(chunk) < 56 or struct.unpack_from("<I", chunk)[0] != 14:
            continue
        r, c = struct.unpack_from("<II", chunk, 32)
        s = struct.unpack_from("<H", chunk, 42)[0]
        if s:
            nm, q = chunk[44:44 + s], 48
        else:
            sz = struct.unpack_from("<I", chunk, 44)[0]
            nm, q = chunk[48:48 + sz], 48 + 8 * ((sz + 7) // 8)
        if nm not in want:
            continue
        k, ln = struct.unpack_from("<HH", chunk, q)
        raw = chunk[q + 4:q + 4 + ln] if ln else chunk[q + 8:q + 8 + struct.unpack_from("<I", chunk, q + 4)[0]]
        arr = array({1: "b", 2: "B", 3: "h", 4: "H", 5: "i", 6: "I", 7: "f", 9: "d"}[k])
        arr.frombytes(raw)
        out[nm.decode()] = array("d", arr)
    fs_f = float(out["fs"][0])
    fs = Decimal("10") if fs_f == 10.0 else Decimal("12.5")
    out["p"][0] = out["p"][1]
    n = len(out["p"])
    tag = next(k for k, v in MATS.items() if v == path.name)
    end = min(n, int(math.floor(fs * (Decimal(RELEASE[tag]) - Decimal("30"))))) if tag in RELEASE else max(0, n - int(math.ceil(fs_f * 30.0)))
    return {"fs": fs, "n1": 10 if fs_f == 10.0 else 12, "nh": 5 if fs_f == 10.0 else 6, "end": end,
            "p": out["p"], "pitch": out["pitch"], "roll": out["roll"], "head": out["head"]}


def read_codas(root: Path):
    p = root / "retagged" / "dswp-2014-2016-retagged-maor-2025.csv"
    rows = []
    with p.open("r", encoding="utf-8-sig", newline="") as f:
        for idx, r in enumerate(csv.DictReader(f), start=2):
            tag, rec = r["Tag"].strip(), r["REC"].strip()
            fr = r["Focal"].strip()
            focal = 1 if fr in ("1", "1.0") else (0 if fr in ("0", "0.0") else None)
            ok = True
            try:
                ts = Decimal(r["TsTo"].strip())
                nc = int(Decimal(r["nClicks"].strip()))
                ok = ts.is_finite() and nc >= 3
            except Exception:
                ts, nc, ok = Decimal("0"), 0, False
            icis = []
            if ok:
                for k in range(1, min(nc - 1, 40) + 1):
                    try:
                        g = Decimal(r[f"ICI{k}"].strip())
                        if not g.is_finite() or g <= 0:
                            ok = False
                            break
                        icis.append(g)
                    except Exception:
                        ok = False
                        break
                ok = ok and len(icis) >= 2
            clicks = []
            if ok:
                cur = ts
                clicks.append(cur)
                for g in icis:
                    cur += g
                    clicks.append(cur)
            ipis = [float(r[f"IPI{k}"]) for k in range(1, 41)
                    if r.get(f"IPI{k}", "").strip() and 0.0 < float(r[f"IPI{k}"]) < 65535.0]
            rows.append({
                "id": idx, "tag": tag, "date": DATES[tag[2:5]], "rec": rec, "focal": focal,
                "ts": ts, "nc": nc, "icis": tuple(icis), "clicks": tuple(clicks),
                "ipi": statistics.median(ipis) if ipis else None, "ok": ok,
            })
    return rows


def get_disputed(rows):
    by = defaultdict(lambda: defaultdict(list))
    for r in rows:
        if r["ok"]:
            by[r["date"]][r["tag"]].append(r)
    disp = set()
    d002, d15 = Decimal("0.002"), Decimal("1.5")
    for tm in by.values():
        ts = sorted(tm)
        for i in range(len(ts)):
            for j in range(i + 1, len(ts)):
                a, b = tm[ts[i]], tm[ts[j]]
                bm = defaultdict(list)
                for rb in b:
                    bm[(rb["nc"], len(rb["icis"]))].append(rb)
                cands = []
                for ra in a:
                    for rb in bm.get((ra["nc"], len(ra["icis"])), ()):
                        if all(abs(x - y) <= d002 for x, y in zip(ra["icis"], rb["icis"])):
                            cands.append((ra, rb, rb["ts"] - ra["ts"]))
                if not cands:
                    continue
                mb, mn = Counter(round(float(d)) for _, _, d in cands).most_common(1)[0]
                kept = [(x, y) for x, y, d in cands if abs(d - Decimal(mb)) <= d15] if mn >= 5 else [(x, y) for x, y, _ in cands]
                for x, y in kept:
                    if x["focal"] == 1 and y["focal"] == 1:
                        disp.add(x["id"])
                        disp.add(y["id"])
    return disp


def axis(s, t: Decimal, w=None):
    i = int(math.floor(s["fs"] * t))
    w = s["n1"] if w is None else w
    lo = i - w + 1
    if lo < 0 or i >= s["end"]:
        return None
    sx = sy = sz = 0.0
    for k in range(lo, i + 1):
        pt, hd = s["pitch"][k], s["head"][k]
        if not (math.isfinite(pt) and math.isfinite(hd)):
            return None
        cp = math.cos(pt)
        sx += cp * math.cos(hd)
        sy += cp * math.sin(hd)
        sz -= math.sin(pt)
    n = math.sqrt(sx * sx + sy * sy + sz * sz)
    return (sx / n, sy / n, sz / n) if n >= 1e-6 else None


def dp(s, t: Decimal):
    i = int(math.floor(s["fs"] * t))
    lo = i - s["n1"] + 1
    if lo < 0 or i >= s["end"]:
        return None
    ps = [s["p"][k] for k in range(lo, i + 1)]
    pts = [s["pitch"][k] for k in range(lo, i + 1)]
    if not (all(math.isfinite(v) for v in ps) and all(math.isfinite(v) for v in pts)):
        return None
    return statistics.median(ps), sum(pts) / s["n1"]


def deg3(u, v):
    return math.degrees(math.acos(max(-1.0, min(1.0, u[0] * v[0] + u[1] * v[1] + u[2] * v[2]))))


def arc(s, t0: Decimal, sec: int):
    prev = axis(s, t0, s["nh"])
    if prev is None:
        return None
    tot = 0.0
    for m in range(1, sec * 2 + 1):
        cur = axis(s, t0 + Decimal("0.5") * m, s["nh"])
        if cur is None:
            return None
        tot += deg3(prev, cur)
        prev = cur
    return tot


def cholesky_solve(a: list[list[float]], b: list[float]) -> list[float]:
    n = len(b)
    L = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = sum(L[i][k] * L[j][k] for k in range(j))
            if i == j:
                v = a[i][i] - s
                assert v > 0.0, f"Non-SPD {v}"
                L[i][j] = math.sqrt(v)
            else:
                L[i][j] = (a[i][j] - s) / L[j][j]
    y = [0.0] * n
    for i in range(n):
        y[i] = (b[i] - sum(L[i][k] * y[k] for k in range(i))) / L[i][i]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (y[i] - sum(L[k][i] * x[k] for k in range(i + 1, n))) / L[i][i]
    return x


def ridge_lodo_chol(xs, ys, dates, lam=10.0):
    uds = sorted(set(dates))
    mses = []
    for held in uds:
        tr = [i for i, d in enumerate(dates) if d != held]
        te = [i for i, d in enumerate(dates) if d == held]
        dc = Counter(dates[i] for i in tr)
        n_tr = len(tr)
        nd = len(dc)
        ws = [(n_tr / nd) / dc[dates[i]] for i in tr]
        wsum = math.fsum(ws)
        p = len(xs[0])
        mu = [math.fsum(ws[k] * xs[tr[k]][j] for k in range(n_tr)) / wsum for j in range(p)]
        sd = [math.sqrt(math.fsum(ws[k] * (xs[tr[k]][j] - mu[j]) ** 2 for k in range(n_tr)) / wsum) for j in range(p)]
        sd = [s if s > 1e-12 else 0.0 for s in sd]
        d = p + 1
        ata = [[0.0] * d for _ in range(d)]
        aty = [0.0] * d
        for k, idx in enumerate(tr):
            w = ws[k]
            z = [1.0] + [((xs[idx][j] - mu[j]) / sd[j]) if sd[j] > 0 else 0.0 for j in range(p)]
            for r in range(d):
                aty[r] += w * z[r] * ys[idx]
                for c in range(d):
                    ata[r][c] += w * z[r] * z[c]
        for j in range(1, d):
            ata[j][j] += lam
        beta = cholesky_solve(ata, aty)
        err2 = 0.0
        for idx in te:
            z = [1.0] + [((xs[idx][j] - mu[j]) / sd[j]) if sd[j] > 0 else 0.0 for j in range(p)]
            pr = sum(beta[j] * z[j] for j in range(d))
            err2 += (ys[idx] - pr) ** 2
        mses.append(err2 / len(te))
    return sum(mses) / len(mses)


def logistic_lodo_chol(xs, ys, dates, lam=10.0):
    uds = sorted(set(dates))
    bs = []
    for held in uds:
        tr = [i for i, d in enumerate(dates) if d != held]
        te = [i for i, d in enumerate(dates) if d == held]
        dc = Counter(dates[i] for i in tr)
        n_tr, nd = len(tr), len(dc)
        ws = [(n_tr / nd) / dc[dates[i]] for i in tr]
        wsum = math.fsum(ws)
        p = len(xs[0])
        mu = [math.fsum(ws[k] * xs[tr[k]][j] for k in range(n_tr)) / wsum for j in range(p)]
        sd = [math.sqrt(math.fsum(ws[k] * (xs[tr[k]][j] - mu[j]) ** 2 for k in range(n_tr)) / wsum) for j in range(p)]
        sd = [s if s > 1e-12 else 0.0 for s in sd]
        ztr = [[1.0] + [((xs[idx][j] - mu[j]) / sd[j]) if sd[j] > 0 else 0.0 for j in range(p)] for idx in tr]
        d = p + 1
        pb = max(1e-4, min(1 - 1e-4, math.fsum(ws[k] * ys[tr[k]] for k in range(n_tr)) / wsum))
        beta = [math.log(pb / (1 - pb))] + [0.0] * p
        for _ in range(30):
            g = [0.0] * d
            h = [[0.0] * d for _ in range(d)]
            for k, idx in enumerate(tr):
                eta = max(-35.0, min(35.0, sum(beta[j] * ztr[k][j] for j in range(d))))
                pr = 1.0 / (1.0 + math.exp(-eta))
                diff = ws[k] * (pr - ys[idx])
                wt = ws[k] * max(1e-12, pr * (1.0 - pr))
                for r in range(d):
                    g[r] += diff * ztr[k][r]
                    for c in range(d):
                        h[r][c] += wt * ztr[k][r] * ztr[k][c]
            for j in range(1, d):
                g[j] += lam * beta[j]
                h[j][j] += lam
            if max(abs(v) for v in g) < 1e-10:
                break
            step = cholesky_solve(h, [-v for v in g])
            beta = [beta[j] + step[j] for j in range(d)]
        b2 = 0.0
        for idx in te:
            z = [1.0] + [((xs[idx][j] - mu[j]) / sd[j]) if sd[j] > 0 else 0.0 for j in range(p)]
            eta = max(-35.0, min(35.0, sum(beta[j] * z[j] for j in range(d))))
            pr = 1.0 / (1.0 + math.exp(-eta))
            b2 += (ys[idx] - pr) ** 2
        bs.append(b2 / len(te))
    return sum(bs) / len(bs)


def extract_indep(tags, rows, sens, disp, spacing: Decimal, post_h: Decimal, pre_h: Decimal):
    d002, d010, d1, d5, d10, d15, d60 = (
        Decimal("0.002"), Decimal("0.010"), Decimal("1"), Decimal("5"), Decimal("10"), Decimal("15"), Decimal("60")
    )
    out = []
    for tag in tags:
        s = sens[tag]
        by_rec = defaultdict(list)
        for r in rows:
            if r["tag"] == tag:
                by_rec[r["rec"]].append(r)
        for lst in by_rec.values():
            lst.sort(key=lambda r: (r["ts"], r["id"]))
        elig = []
        for rec, lst in sorted(by_rec.items()):
            for idx_r, r in enumerate(lst):
                if r["focal"] != 1 or not r["ok"] or r["id"] in disp:
                    continue
                tb1, tpred = r["ts"], r["ts"] + d1
                if tb1 - pre_h < 0:
                    continue
                u_pre, u_b1, u_pr, u_po5 = axis(s, tb1 - d5), axis(s, tb1), axis(s, tpred), axis(s, tpred + d5)
                dp_b1, dp_b1_5, dp_pr, dp_pr_5 = dp(s, tb1), dp(s, tb1 - d5), dp(s, tpred), dp(s, tpred - d5)
                if None in (u_pre, u_b1, u_pr, u_po5, dp_b1, dp_b1_5, dp_pr, dp_pr_5):
                    continue
                if post_h > d5 and axis(s, tpred + post_h) is None:
                    continue
                pmax = 0.0
                ok = True
                for m in range(1, 11):
                    um = axis(s, tb1 - Decimal("0.5") * m)
                    if um is None:
                        ok = False
                        break
                    pmax = max(pmax, deg3(um, u_b1))
                if not ok:
                    continue
                o15 = w15 = b60 = 0
                pac = 0.0
                amb = echo = False
                clean = []
                b_obs = [c for c in r["clicks"] if c <= tpred]
                for o in lst:
                    if o["id"] == r["id"] or not o["ok"]:
                        continue
                    dt = o["ts"] - tb1
                    if -d60 <= dt <= -d010:
                        b60 += 1
                    if dt < -d15:
                        if o["focal"] == 0 and o["clicks"] and o["clicks"][-1] >= tb1 and any(tb1 <= c <= tpred for c in o["clicks"]):
                            pac = 1.0
                        continue
                    if dt > d1:
                        break
                    if -d15 <= dt <= -d010:
                        if o["focal"] == 0:
                            o15 += 1
                            if any(tb1 <= c <= tpred for c in o["clicks"]):
                                pac = 1.0
                        elif o["focal"] == 1:
                            w15 += 1
                    elif -d010 < dt < d010 and o["focal"] in (0, None):
                        amb = True
                    elif d010 <= dt <= d1:
                        if o["focal"] is None:
                            amb = True
                        elif o["focal"] == 0:
                            a_obs = [c for c in o["clicks"] if c <= tpred]
                            sh = sum(1 for ca in a_obs if any(abs(ca - cb) <= d002 for cb in b_obs))
                            sg = False
                            if len(a_obs) >= 3 and len(a_obs) == len(b_obs):
                                ag = [a_obs[i + 1] - a_obs[i] for i in range(len(a_obs) - 1)]
                                bg = [b_obs[i + 1] - b_obs[i] for i in range(len(b_obs) - 1)]
                                sg = all(abs(x - y) <= d002 for x, y in zip(ag, bg))
                            if sh >= 2 or sg:
                                echo = True
                            else:
                                clean.append(o)
                if o15 == 0 or amb or (not clean and echo):
                    continue
                # Next any coda strictly > tpred within 15s
                next_any = None
                for o in lst[idx_r + 1:]:
                    if not o["ok"] or o["ts"] <= tpred:
                        continue
                    if float(o["ts"] - tpred) <= 15.0:
                        next_any = o
                    break
                u_po10 = axis(s, tpred + d10)
                u_po15 = axis(s, tpred + d15)
                u_pr15 = axis(s, tb1 - d15)
                u_pr10 = axis(s, tb1 - d10)
                dp_po10 = dp(s, tpred + d10)
                dp_pr10 = dp(s, tb1 - d10)
                a_po10 = arc(s, tpred, 10)
                a_pr10 = arc(s, tb1 - d10, 10)
                vsp_pre5 = (dp_pr[0] - dp_pr_5[0]) / 5.0
                elig.append({
                    "date": r["date"], "ts": tb1, "id": r["id"],
                    "cue": 1.0 if clean else 0.0, "pac": pac,
                    "base10": [math.log1p(deg3(u_pre, u_b1)), math.log1p(pmax), math.log1p(deg3(u_b1, u_pr)),
                               dp_pr[0], vsp_pre5, abs(dp_pr[1]), float(len(b_obs)), float(o15), float(w15), pac],
                    "post_turn_5s": math.log1p(deg3(u_pr, u_po5)),
                    "post_turn_15s": math.log1p(deg3(u_pr, u_po15)) if u_po15 else None,
                    "pre_turn_15s": math.log1p(deg3(u_pr15, u_b1)) if u_pr15 else None,
                    "depth_pred": dp_pr[0], "vsp_pre5": vsp_pre5, "pitch_pred": dp_pr[1],
                    "pre_turn_5s": math.log1p(deg3(u_pre, u_b1)), "during_turn_1s": math.log1p(deg3(u_b1, u_pr)),
                    "b_clicks_1s": float(len(b_obs)), "o15": float(o15), "w15": float(w15), "b60": float(b60),
                    "dz_pre10": (dp_b1[0] - dp_pr10[0]) if dp_pr10 else None,
                    "dz_post10": (dp_po10[0] - dp_pr[0]) if dp_po10 else None,
                    "straight_10s": (deg3(u_pr, u_po10) / (a_po10 + 1.0)) if (u_po10 and a_po10 is not None) else None,
                    "straight_pre10": (deg3(u_pr10, u_b1) / (a_pr10 + 1.0)) if (u_pr10 and a_pr10 is not None) else None,
                    "next_is_other": (1.0 if next_any["focal"] == 0 else (0.0 if next_any["focal"] == 1 else None)) if next_any else None,
                    "depth_b1": dp_b1[0], "vsp_b1_5": (dp_b1[0] - dp_b1_5[0]) / 5.0,
                })
        elig.sort(key=lambda x: (x["ts"], x["id"]))
        last = None
        for c in elig:
            if last is None or c["ts"] >= last + spacing:
                out.append(c)
                last = c["ts"]
    return out


def check_val(label: str, got: float, exp: float, tol: float = 1e-6) -> None:
    diff = abs(got - exp)
    status = "PASS" if diff <= tol else "FAIL"
    print(f"[{status}] {label:32s} indep={got:+.6f}  saved={exp:+.6f}  diff={diff:.2e}")
    if diff > tol:
        raise AssertionError(f"Mismatch on {label}: {diff}")


def main() -> None:
    root = Path(sys.argv[1])
    res_dir = Path(__file__).resolve().parent / "results"
    rows = read_codas(root)
    disp = get_disputed(rows)
    need = sorted(set(DEV_P + DEV_A))
    sens = {t: read_mat(root / "S06" / MATS[t]) for t in need}

    print("=== ZERO-SHARED-CODE INDEPENDENT VERIFICATION (CHOLESKY + DECIMAL) ===")
    a5 = extract_indep(DEV_P, rows, sens, disp, Decimal("5"), Decimal("5"), Decimal("6"))
    a10 = extract_indep(DEV_P, rows, sens, disp, Decimal("10"), Decimal("10"), Decimal("11"))
    a15_alt = extract_indep(DEV_A, rows, sens, disp, Decimal("15"), Decimal("15"), Decimal("16"))

    # 1. Pillar A: T01 (b_enters_a)
    t01 = json.loads((res_dir / "t01.json").read_text())
    assert len(a5) == t01["n_dev"] == 427
    b01 = ridge_lodo_chol([r["base10"][:-1] for r in a5], [r["post_turn_5s"] for r in a5], [r["date"] for r in a5])
    c01 = ridge_lodo_chol([r["base10"][:-1] + [r["pac"]] for r in a5], [r["post_turn_5s"] for r in a5], [r["date"] for r in a5])
    check_val("T01 (Pillar A) dev_gain", b01 - c01, t01["dev_gain"])

    # 2. Pillar B: T18 (straightness_10s — nominal p=0.003)
    t18 = json.loads((res_dir / "t18.json").read_text())
    s18 = [r for r in a10 if r["straight_10s"] is not None and r["straight_pre10"] is not None]
    assert len(s18) == t18["n_dev"] == 293
    x18 = [[r["straight_pre10"], r["pre_turn_5s"], r["during_turn_1s"], r["depth_pred"], r["vsp_pre5"],
            abs(r["pitch_pred"]), r["b_clicks_1s"], r["o15"], r["w15"], r["pac"]] for r in s18]
    b18 = ridge_lodo_chol(x18, [r["straight_10s"] for r in s18], [r["date"] for r in s18])
    c18 = ridge_lodo_chol([x + [r["cue"]] for x, r in zip(x18, s18)], [r["straight_10s"] for r in s18], [r["date"] for r in s18])
    check_val("T18 (Pillar B, p=0.003) gain", b18 - c18, t18["dev_gain"])

    # 3. Pillar C: T22 (deep_dz_10s — nominal p=0.002; uses Iter 07 11-feature baseline)
    t22 = json.loads((res_dir / "t22.json").read_text())
    s22 = [r for r in a10 if r["depth_pred"] > 20.0 and r["dz_pre10"] is not None and r["dz_post10"] is not None]
    assert len(s22) == t22["n_dev"] == 110
    x22 = [[r["depth_pred"], r["vsp_pre5"], r["dz_pre10"] / 10.0, r["depth_pred"] - r["depth_b1"],
            r["pitch_pred"], abs(r["pitch_pred"]), r["pre_turn_5s"],
            r["b_clicks_1s"], r["o15"], r["w15"], r["pac"]] for r in s22]
    b22 = ridge_lodo_chol(x22, [r["dz_post10"] for r in s22], [r["date"] for r in s22])
    c22 = ridge_lodo_chol([x + [r["cue"]] for x, r in zip(x22, s22)], [r["dz_post10"] for r in s22], [r["date"] for r in s22])
    check_val("T22 (Pillar C, p=0.002) gain", b22 - c22, t22["dev_gain"])

    # 4. Pillar C: T23 (depth x overlap interaction)
    t23 = json.loads((res_dir / "t23.json").read_text())
    s23 = [r for r in a10 if r["dz_pre10"] is not None and r["dz_post10"] is not None]
    assert len(s23) == t23["n_dev"] == 293
    x23 = [[r["dz_pre10"], r["depth_pred"], r["vsp_pre5"], r["pitch_pred"], r["pre_turn_5s"], r["during_turn_1s"],
            r["b_clicks_1s"], r["o15"], r["w15"], r["pac"], r["cue"]] for r in s23]
    b23 = ridge_lodo_chol(x23, [r["dz_post10"] for r in s23], [r["date"] for r in s23])
    c23 = ridge_lodo_chol([x + [r["cue"] * r["depth_pred"]] for x, r in zip(x23, s23)], [r["dz_post10"] for r in s23], [r["date"] for r in s23])
    check_val("T23 (Pillar C interact) gain", b23 - c23, t23["dev_gain"])

    # 5. Pillar C: T30 (15s adversarial DEV_ALT; uses Iter 02 [pre_turn_15s]+base10)
    t30 = json.loads((res_dir / "t30.json").read_text())
    s30 = [r for r in a15_alt if r["post_turn_15s"] is not None and r["pre_turn_15s"] is not None]
    assert len(s30) == t30["n_dev"] == 188
    b30 = ridge_lodo_chol([[r["pre_turn_15s"]] + r["base10"] for r in s30], [r["post_turn_15s"] for r in s30], [r["date"] for r in s30])
    c30 = ridge_lodo_chol([[r["pre_turn_15s"]] + r["base10"] + [r["cue"]] for r in s30], [r["post_turn_15s"] for r in s30], [r["date"] for r in s30])
    check_val("T30 (Pillar C 15s alt) gain", b30 - c30, t30["dev_gain"])

    # 6. Pillar D: T36 (next_voice_is_other — nominal p=0.002 logistic!)
    t36 = json.loads((res_dir / "t36.json").read_text())
    s36 = [r for r in a5 if r["next_is_other"] is not None]
    assert len(s36) == t36["n_dev"] == 410
    x36 = [[r["pre_turn_5s"], r["depth_pred"], r["vsp_pre5"], r["b_clicks_1s"], r["o15"], r["w15"], r["b60"], r["pac"]] for r in s36]
    b36 = logistic_lodo_chol(x36, [r["next_is_other"] for r in s36], [r["date"] for r in s36])
    c36 = logistic_lodo_chol([x + [r["cue"]] for x, r in zip(x36, s36)], [r["next_is_other"] for r in s36], [r["date"] for r in s36])
    check_val("T36 (Pillar D log, p=0.002)", b36 - c36, t36["dev_gain"])

    # 7. Pillar D: T39 (rev_depth_vspeed logistic!)
    t39 = json.loads((res_dir / "t39.json").read_text())
    x39 = [[r["o15"], r["w15"], r["b60"], r["pac"], r["b_clicks_1s"]] for r in a5]
    b39 = logistic_lodo_chol(x39, [r["cue"] for r in a5], [r["date"] for r in a5])
    c39 = logistic_lodo_chol([x + [r["depth_b1"], r["vsp_b1_5"]] for x, r in zip(x39, a5)], [r["cue"] for r in a5], [r["date"] for r in a5])
    check_val("T39 (Pillar D rev log) gain", b39 - c39, t39["dev_gain"])

    # 8. Pillar E: T50 Holm-Bonferroni & BH-FDR exact recalculation
    fwer = json.loads((res_dir / "fwer_summary.json").read_text())
    comb = fwer["families"]["combined_all"]["results"]
    m = len(comb)
    assert m == 62, f"Expected 62 scored hypotheses, got {m}"
    # Independently recompute Holm & BH from p_raw
    p_sorted = sorted(comb, key=lambda d: d["p_raw"])
    prev_h = 0.0
    for rank, item in enumerate(p_sorted):
        ph = min(1.0, max(prev_h, (m - rank) * item["p_raw"]))
        prev_h = ph
        assert abs(ph - item["p_holm"]) <= 2e-5, f"Holm mismatch {item['task_id']}: {ph} vs {item['p_holm']}"
    prev_q = 1.0
    for rank in range(m - 1, -1, -1):
        item = p_sorted[rank]
        qb = min(prev_q, (m / (rank + 1)) * item["p_raw"])
        prev_q = qb
        assert abs(qb - item["q_bh"]) <= 2e-5, f"BH mismatch {item['task_id']}: {qb} vs {item['q_bh']}"
    print(f"[PASS] T50 Holm-Bonferroni & BH-FDR verified across all M={m} hypotheses (min_p_holm={p_sorted[0]['p_holm']}, min_q_bh={p_sorted[0]['q_bh']})")
    print("=== ALL INDEPENDENT VERIFICATION CHECKS PASSED ===")


if __name__ == "__main__":
    main()
