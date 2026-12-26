#!/usr/bin/env python3
"""Independent checker for experiments/global-pause-duration-regimes/score.py.

Zero imports from score.py. Independently recomputes non-S06 d_depth, d_v_pre,
d_v_in, and S2648R acoustic content (d_buzz, d_pure_silent) against results.json.
"""
from __future__ import annotations

import argparse
import gzip
import json
import math
import struct
from pathlib import Path

import numpy as np

S06_EXCL = {
    "sw14_106a", "sw14_106b", "sw14_114a", "sw14_114b", "sw14_119a", "sw14_119b",
    "sw15_061a", "sw15_061b", "sw15_061c", "sw15_078a", "sw15_078b", "sw15_078c",
    "sw15_085a", "sw15_090a", "sw15_090b", "sw15_090c", "sw15_091a", "sw15_091b",
    "sw15_097a", "sw15_100a", "sw15_100b", "sw16_103a", "sw16_115a", "sw16_115b",
    "sw16_133a", "sw16_133b", "sw16_134a", "sw16_134ad",
}
DUP_EXCL = {"sw19_243a", "sw05_199a"}


def merge_iv(ivs: list[tuple[float, float]]) -> list[tuple[float, float]]:
    if not ivs:
        return []
    out = [sorted(ivs)[0]]
    for a, b in sorted(ivs)[1:]:
        if a <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], b))
        else:
            out.append((a, b))
    return out


def hit_pad(ivs: list[tuple[float, float]], a: float, b: float, tol: float = 1.0) -> bool:
    return any(e >= a - tol and s <= b + tol for s, e in ivs)


def ov_frac(ivs: list[tuple[float, float]], a: float, b: float) -> float:
    tot = sum(max(0.0, min(b, e) - max(a, s)) for s, e in ivs if e > a and s < b)
    return tot / (b - a)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--clall", type=Path, required=True)
    ap.add_argument("--s2648r", type=Path, required=True)
    ap.add_argument("--results", type=Path, required=True)
    args = ap.parse_args()

    ref = json.loads(args.results.read_text(encoding="utf-8"))
    raw: dict[str, list[tuple[float, float]]] = {}
    with args.clall.open("r", encoding="utf-8-sig") as f:
        next(f)
        for ln in f:
            tok = ln.split()
            if len(tok) < 4 or tok[1] == "NA" or tok[3] == "NA":
                continue
            tg = tok[2].strip('"')
            if tg in S06_EXCL or tg in DUP_EXCL:
                continue
            tv, zv = float(tok[1]), float(tok[3])
            if math.isfinite(tv) and math.isfinite(zv):
                raw.setdefault(tg, []).append((tv, zv))

    # Load S2648R independently
    base = 527381899
    with gzip.open(args.s2648r) as st:
        st.seek(base)
        buf = st.read(534988661 - base + 1024)
    n = 53567

    def rd_str(p: int, cnt: int) -> list[str]:
        res = []
        for _ in range(cnt):
            _, sz = struct.unpack_from(">Ii", buf, p); p += 8
            res.append((buf[p : p + sz] if sz >= 0 else b"").decode("utf-8", "replace")); p += max(sz, 0)
        return res

    lv = buf.index(struct.pack(">II", 16, 44), 16 + 4 * n, 527596981 - base)
    tags = rd_str(lv + 8, 44)
    ids = np.frombuffer(buf, ">i4", count=n, offset=527381907 - base + 8)
    ts = np.frombuffer(buf, ">f8", count=n, offset=527596981 - base + 8)
    ds = np.frombuffer(buf, ">f8", count=n, offset=528454145 - base + 8)
    lbs = rd_str(528882689 - base + 8, n)
    ann = {tg: {"b": [], "sc": [], "rc": []} for tg in tags}
    for i, tv, dv, lb in zip(ids, ts, ds, lbs):
        if not math.isfinite(float(tv)):
            continue
        ef = float(tv) + (float(dv) if math.isfinite(float(dv)) and float(dv) > 0.0 else 0.0)
        tg = tags[int(i) - 1]
        if lb in ("BUZZ", "BUZZ?"): ann[tg]["b"].append((float(tv), ef))
        elif lb in ("SC", "CODA"): ann[tg]["sc"].append((float(tv), ef))
        elif lb == "RC" and math.isfinite(float(dv)) and float(dv) > 0.0: ann[tg]["rc"].append((float(tv), ef))
    for tg in tags:
        for k in ("b", "sc", "rc"):
            ann[tg][k] = merge_iv(ann[tg][k])

    dd_l, dvp_l, dvi_l = [], [], []
    db_l, dp_l = [], []
    ns = nl = 0
    for tg in sorted(raw):
        pts = sorted(raw[tg], key=lambda q: q[0])
        t = np.array([q[0] for q in pts], dtype=np.float64)
        z = np.array([q[1] for q in pts], dtype=np.float64)
        st = 0
        dives = []
        for i in range(1, len(t)):
            if t[i] - t[i - 1] > 600.0:
                dives.append((t[st:i], z[st:i])); st = i
        dives.append((t[st:], z[st:]))
        es, el = [], []
        bs = bl = ps = pl = cs = cl = 0
        for td, zd in dives:
            if len(td) < 20 or float(np.max(zd)) < 200.0:
                continue
            im = int(np.argmax(zd)); hi = 0.75 * float(np.max(zd))
            for tl, zl in [(td[: im + 1], zd[: im + 1]), (td[im:], zd[im:])]:
                ok_z = zl <= hi
                if int(np.sum(ok_z)) < 20: continue
                dt = np.diff(tl); val = ok_z[:-1] & ok_z[1:]
                if float(np.sum(dt[val])) < 60.0: continue
                for k in range(len(dt)):
                    if not (val[k] and dt[k] > 5.0): continue
                    tk, tk1 = float(tl[k]), float(tl[k + 1])
                    if tk - 15.0 < float(tl[0]): continue
                    good = True
                    for j in range(k - 1, -1, -1):
                        if float(tl[j + 1]) <= tk - 15.0: break
                        if dt[j] > 2.50 or not (ok_z[j] and ok_z[j + 1]): good = False; break
                    if not good: continue
                    if tg in ann:
                        is_b = hit_pad(ann[tg]["b"], tk, tk1)
                        is_sc = (not is_b) and hit_pad(ann[tg]["sc"], tk, tk1)
                        is_rc = (not is_b) and (not is_sc) and (ov_frac(ann[tg]["rc"], tk, tk1) >= 0.50)
                        is_p = not (is_b or is_sc or is_rc)
                        if tk1 - tk <= 8.0:
                            cs += 1; bs += int(is_b); ps += int(is_p)
                        else:
                            cl += 1; bl += int(is_b); pl += int(is_p)
                    idx = [i for i in range(len(tl)) if tk - 15.0 <= tl[i] <= tk - 6.0]
                    if not idx: continue
                    zp = float(np.mean(zl[idx]))
                    vs = [abs(float(zl[idx[j + 1]] - zl[idx[j]])) / float(tl[idx[j + 1]] - tl[idx[j]]) for j in range(len(idx) - 1) if tl[idx[j + 1]] - tl[idx[j]] > 0.05]
                    if len(vs) < 2: continue
                    vp = float(np.mean(vs))
                    vi = abs(float(zl[k + 1] - zl[k])) / (tk1 - tk)
                    if tk1 - tk <= 8.0: es.append((zp, vp, vi))
                    else: el.append((zp, vp, vi))
        if es and el:
            ns += len(es); nl += len(el)
            ms, ml = np.mean(es, axis=0), np.mean(el, axis=0)
            dd_l.append(float(ml[0] - ms[0])); dvp_l.append(float(ml[1] - ms[1])); dvi_l.append(float(ml[2] - ms[2]))
        if tg in ann and cs > 0 and cl > 0:
            db_l.append((bl / cl) - (bs / cs))
            dp_l.append((pl / cl) - (ps / cs))

    assert ns == ref["primary"]["n_short"] and nl == ref["primary"]["n_long"]
    pairs = [
        ("d_depth", float(np.mean(dd_l)), ref["primary"]["d_depth"]["mean"]),
        ("d_v_pre", float(np.mean(dvp_l)), ref["primary"]["d_v_pre"]["mean"]),
        ("d_v_in", float(np.mean(dvi_l)), ref["primary"]["d_v_in"]["mean"]),
        ("d_buzz", float(np.mean(db_l)), ref["nor_content"]["d_buzz"]["mean"]),
        ("d_pure_silent", float(np.mean(dp_l)), ref["nor_content"]["d_pure_silent"]["mean"]),
    ]
    md = 0.0
    for nm, got, exp in pairs:
        df = abs(got - exp); md = max(md, df)
        print(f"CHECK {nm:13s}: {got:+.12f} vs {exp:+.12f} (diff={df:.3e})")
    print(f"MAX ABS DIFF: {md:.3e}")
    assert md < 1e-9, f"Diff exceeded 1e-9: {md}"


if __name__ == "__main__":
    main()
