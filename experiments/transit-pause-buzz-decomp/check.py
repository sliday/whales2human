#!/usr/bin/env python3
"""Independent pure-Python stdlib checker for experiments/transit-pause-buzz-decomp.

Zero imports from score.py, numpy, or scipy.
Verifies primary and G1 pre-first-SON counts and additive 4-way means.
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
CATS = ("buzz", "sc_coda", "rc_omit", "pure_silent")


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


def hit_pad(m, a, b, tol):
    for s, e in m:
        if e + tol >= a and s - tol <= b:
            return True
        if s - tol > b:
            break
    return False


def cov_frac(m, a, b):
    tot = 0.0
    for s, e in m:
        if e <= a:
            continue
        if s >= b:
            break
        tot += min(e, b) - max(s, a)
    return tot / (b - a)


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
            assert fl & 255 == 9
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

    raw = {tg: {"buzz": [], "sc_coda": [], "rc": [], "son": math.inf} for tg in tags}
    for i, tv, dv, lb in zip(ids, ts, ds, lbs):
        if not math.isfinite(tv):
            continue
        tg = tags[i - 1]
        ev = tv + (dv if math.isfinite(dv) and dv > 0.0 else 0.0)
        if lb in ("BUZZ", "BUZZ?"):
            raw[tg]["buzz"].append((tv, ev))
        elif lb in ("SC", "CODA"):
            raw[tg]["sc_coda"].append((tv, ev))
        elif lb == "RC" and math.isfinite(dv) and dv > 0.0:
            raw[tg]["rc"].append((tv, ev))
        elif lb == "SON" and tv < raw[tg]["son"]:
            raw[tg]["son"] = tv

    return {
        tg: {
            "buzz": merge(v["buzz"]),
            "sc_coda": merge(v["sc_coda"]),
            "rc": merge(v["rc"]),
            "son": v["son"],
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
            if len(ps) < 4:
                continue
            tg = ps[2].strip('"')
            if tg not in keep or ps[1] == "NA" or ps[3] == "NA":
                continue
            try:
                tv, zv = float(ps[1]), float(ps[3])
            except ValueError:
                continue
            if math.isfinite(tv) and math.isfinite(zv):
                rows[tg].append((tv, zv))
    for tg in rows:
        rows[tg].sort(key=lambda x: x[0])
    return rows


def run(clall, anns, pre_son=False):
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

        dt_l = []
        dc_l = {c: [] for c in CATS}
        for dv in dives:
            if pre_son and dv[-1][0] >= ann["son"]:
                continue
            mz = max(z for _, z in dv)
            if mz < 200.0:
                continue
            im = max(range(len(dv)), key=lambda idx: (dv[idx][1], -idx))
            hi = 0.75 * mz
            legs = [dv[: im + 1], dv[im:]]
            if any(sum(1 for _, z in lg if z <= hi) < 20 for lg in legs):
                continue
            res = []
            for lg in legs:
                span = 0.0
                sums = {c: 0.0 for c in CATS}
                for (t0, z0), (t1, z1) in zip(lg, lg[1:]):
                    if z0 <= hi and z1 <= hi:
                        dt = t1 - t0
                        span += dt
                        if dt > 2.50:
                            if hit_pad(ann["buzz"], t0, t1, 1.0):
                                sums["buzz"] += dt
                            elif hit_pad(ann["sc_coda"], t0, t1, 1.0):
                                sums["sc_coda"] += dt
                            elif cov_frac(ann["rc"], t0, t1) >= 0.50:
                                sums["rc_omit"] += dt
                            else:
                                sums["pure_silent"] += dt
                res.append((span, {c: sums[c] / span for c in CATS} if span > 0 else None))
            if res[0][0] < 60.0 or res[1][0] < 60.0:
                continue
            t0 = sum(res[0][1].values())
            t1 = sum(res[1][1].values())
            dt_l.append(t1 - t0)
            for c in CATS:
                dc_l[c].append(res[1][1][c] - res[0][1][c])
            nd += 1
        if dt_l:
            by_tag[tg] = (
                sum(dt_l) / len(dt_l),
                {c: sum(dc_l[c]) / len(dc_l[c]) for c in CATS},
            )
    nt = len(by_tag)
    mt = sum(v[0] for v in by_tag.values()) / nt
    mc = {c: sum(v[1][c] for v in by_tag.values()) / nt for c in CATS}
    return nt, nd, mt, mc


def main():
    anns = read_s2648r(Path(sys.argv[2]))
    clall = read_clall(Path(sys.argv[1]), set(anns))
    for label, ps in [("PRIMARY", False), ("G1_PRE_SON", True)]:
        nt, nd, mt, mc = run(clall, anns, pre_son=ps)
        print(
            f"{label}: tags={nt} dives={nd} d_total={mt:.12f} "
            + " ".join(f"{c}={mc[c]:.12f}" for c in CATS)
        )


if __name__ == "__main__":
    main()
