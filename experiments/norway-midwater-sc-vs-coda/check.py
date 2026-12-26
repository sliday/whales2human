#!/usr/bin/env python3
"""Independent pure-Python stdlib checker for experiments/norway-midwater-sc-vs-coda.

Zero imports from score.py, numpy, or scipy.
Verifies MID and SHALLOW n_tags, n_dives, d_sc_gap, d_coda_gap, d_rate_sc, d_rate_coda.
"""
from __future__ import annotations

import gzip
import hashlib
import math
import struct
import sys
from collections import defaultdict
from pathlib import Path

SHA_CLALL = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
SHA_S2648R = "22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9"
EXCL = {"sw19_243a", "sw05_199a"}


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        while b := f.read(1 << 20):
            h.update(b)
    return h.hexdigest()


def merge(iv):
    if not iv:
        return []
    iv = sorted(iv)
    out = [iv[0]]
    for s, e in iv[1:]:
        if s <= out[-1][1]:
            if e > out[-1][1]:
                out[-1] = (out[-1][0], e)
        else:
            out.append((s, e))
    return out


def hit(m, a, b, tol=1.0):
    for s, e in m:
        if e + tol >= a and s - tol <= b:
            return True
        if s - tol > b:
            break
    return False


def read_s2648r(p: Path):
    assert sha(p) == SHA_S2648R
    base = 527381899
    with gzip.open(p) as st:
        st.seek(base)
        buf = st.read(534988661 - base + 1024)
    n = 53567

    def strs(pos, cnt):
        res = []
        for _ in range(cnt):
            fl, sz = struct.unpack_from(">Ii", buf, pos)
            pos += 8
            res.append((buf[pos : pos + sz] if sz >= 0 else b"").decode("utf-8", "replace"))
            pos += max(sz, 0)
        return res

    lv = buf.index(struct.pack(">II", 16, 44), 16 + 4 * n, 527596981 - base)
    tags = strs(lv + 8, 44)
    ids = struct.unpack_from(f">{n}i", buf, 527381907 - base + 8)
    ts = struct.unpack_from(f">{n}d", buf, 527596981 - base + 8)
    ds = struct.unpack_from(f">{n}d", buf, 528454145 - base + 8)
    lbs = strs(528882689 - base + 8, n)
    raw = {tg: {"buzz": [], "sc": [], "coda": [], "sc_on": [], "co_on": []} for tg in tags}
    for i, tv, dv, lb in zip(ids, ts, ds, lbs):
        if not math.isfinite(tv):
            continue
        tg = tags[i - 1]
        ev = tv + (dv if math.isfinite(dv) and dv > 0.0 else 0.0)
        if lb in ("BUZZ", "BUZZ?"):
            raw[tg]["buzz"].append((tv, ev))
        elif lb == "SC":
            raw[tg]["sc"].append((tv, ev))
            raw[tg]["sc_on"].append(tv)
        elif lb == "CODA":
            raw[tg]["coda"].append((tv, ev))
            raw[tg]["co_on"].append(tv)
    return {
        tg: {
            "buzz": merge(v["buzz"]),
            "sc": merge(v["sc"]),
            "coda": merge(v["coda"]),
            "sc_on": sorted(v["sc_on"]),
            "co_on": sorted(v["co_on"]),
        }
        for tg, v in raw.items()
    }


def read_clall(p: Path, keep):
    assert sha(p) == SHA_CLALL
    rows = defaultdict(list)
    with p.open("r", encoding="utf-8-sig") as f:
        f.readline()
        for line in f:
            ps = line.split()
            if len(ps) < 4 or ps[1] == "NA" or ps[3] == "NA":
                continue
            tg = ps[2].strip('"')
            if tg in keep:
                tv, zv = float(ps[1]), float(ps[3])
                if math.isfinite(tv) and math.isfinite(zv):
                    rows[tg].append((tv, zv))
    for tg in rows:
        rows[tg].sort(key=lambda x: x[0])
    return rows


def run(clall, anns, band):
    by_tag = {}
    nd = 0
    for tg in sorted(clall):
        if tg in EXCL or tg not in anns:
            continue
        pts = clall[tg]
        ann = anns[tg]
        dives = []
        s = 0
        for i in range(1, len(pts)):
            if pts[i][0] - pts[i - 1][0] > 600.0:
                dives.append(pts[s:i])
                s = i
        dives.append(pts[s:])
        acc = []
        for dv in dives:
            mz = max(z for _, z in dv)
            im = max(range(len(dv)), key=lambda idx: (dv[idx][1], -idx))
            hi = 0.75 * mz
            if band == "MID":
                if mz < 350.0:
                    continue
                pred = lambda z: 200.0 <= z <= hi
                mc, ms = 15, 40.0
            else:
                if mz < 200.0:
                    continue
                pred = lambda z: z < 200.0
                mc, ms = 10, 20.0
            legs = [dv[: im + 1], dv[im:]]
            if any(sum(1 for _, z in lg if pred(z)) < mc for lg in legs):
                continue
            res = []
            for lg in legs:
                span = scg = cog = 0.0
                sco = coo = 0
                for (t0, z0), (t1, z1) in zip(lg, lg[1:]):
                    if pred(z0) and pred(z1):
                        dt = t1 - t0
                        span += dt
                        sco += sum(1 for x in ann["sc_on"] if t0 <= x <= t1)
                        coo += sum(1 for x in ann["co_on"] if t0 <= x <= t1)
                        if dt > 2.50 and not hit(ann["buzz"], t0, t1, 1.0):
                            if hit(ann["sc"], t0, t1, 1.0):
                                scg += dt
                            if hit(ann["coda"], t0, t1, 1.0):
                                cog += dt
                hrs = span / 3600.0 if span > 0 else 0.0
                res.append((span, scg / span if span else 0.0, cog / span if span else 0.0, sco / hrs if hrs else 0.0, coo / hrs if hrs else 0.0))
            if res[0][0] < ms or res[1][0] < ms:
                continue
            acc.append(tuple(res[1][j] - res[0][j] for j in range(1, 5)))
            nd += 1
        if acc:
            by_tag[tg] = tuple(sum(r[j] for r in acc) / len(acc) for j in range(4))
    nt = len(by_tag)
    ms_ = tuple(sum(v[j] for v in by_tag.values()) / nt for j in range(4))
    print(f"{band:7s}: tags={nt} dives={nd} sc_gap={ms_[0]:.12f} coda_gap={ms_[1]:.12f} sc_rate={ms_[2]:.12f} coda_rate={ms_[3]:.12f}")


def main():
    anns = read_s2648r(Path(sys.argv[2]))
    clall = read_clall(Path(sys.argv[1]), set(anns))
    run(clall, anns, "MID")
    run(clall, anns, "SHALLOW")


if __name__ == "__main__":
    main()
