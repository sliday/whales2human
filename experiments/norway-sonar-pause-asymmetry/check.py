#!/usr/bin/env python3
"""Independent checker for experiments/norway-sonar-pause-asymmetry/score.py.

Zero imports from score.py. Independently recomputes non-straddling paired
post-SON minus pre-SON d_total, pf_asc, pf_desc, and d_pure_silent against
results.json.
"""
from __future__ import annotations

import argparse
import gzip
import json
import math
import struct
from collections import defaultdict
from pathlib import Path

import numpy as np

EXCLUDED = {"sw19_243a", "sw05_199a"}


def merge_iv(ivs: list[tuple[float, float]]) -> list[tuple[float, float]]:
    if not ivs:
        return []
    s_iv = sorted(ivs)
    out = [s_iv[0]]
    for a, b in s_iv[1:]:
        if a <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], b))
        else:
            out.append((a, b))
    return out


def hit_pad(ivs: list[tuple[float, float]], a: float, b: float, tol: float = 1.0) -> bool:
    return any(e >= a - tol and s <= b + tol for s, e in ivs)


def ov_frac(ivs: list[tuple[float, float]], a: float, b: float) -> float:
    return sum(max(0.0, min(b, e) - max(a, s)) for s, e in ivs if e > a and s < b) / (b - a)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--clall", type=Path, required=True)
    ap.add_argument("--s2648r", type=Path, required=True)
    ap.add_argument("--results", type=Path, required=True)
    args = ap.parse_args()

    ref = json.loads(args.results.read_text(encoding="utf-8"))
    base = 527381899
    with gzip.open(args.s2648r) as st:
        st.seek(base); buf = st.read(534988661 - base + 1024)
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
    ann = {tg: {"b": [], "sc": [], "rc": [], "son": []} for tg in tags if tg not in EXCLUDED}
    for i, tv, dv, lb in zip(ids, ts, ds, lbs):
        tg = tags[int(i) - 1]
        if tg in EXCLUDED or not math.isfinite(float(tv)): continue
        ef = float(tv) + (float(dv) if math.isfinite(float(dv)) and float(dv) > 0.0 else 0.0)
        if lb in ("BUZZ", "BUZZ?"): ann[tg]["b"].append((float(tv), ef))
        elif lb in ("SC", "CODA"): ann[tg]["sc"].append((float(tv), ef))
        elif lb == "RC" and math.isfinite(float(dv)) and float(dv) > 0.0: ann[tg]["rc"].append((float(tv), ef))
        elif lb == "SON": ann[tg]["son"].append(float(tv))
    for tg in ann:
        for k in ("b", "sc", "rc"): ann[tg][k] = merge_iv(ann[tg][k])
        ann[tg]["fson"] = min(ann[tg]["son"]) if ann[tg]["son"] else math.inf

    cl = defaultdict(list)
    with args.clall.open("r", encoding="utf-8-sig") as f:
        next(f)
        for ln in f:
            ps = ln.split()
            if len(ps) >= 4 and ps[1] != "NA" and ps[3] != "NA":
                tg = ps[2].strip('"')
                if tg in ann: cl[tg].append((float(ps[1]), float(ps[3])))

    pre_map, post_map = defaultdict(list), defaultdict(list)
    for tg in sorted(cl):
        pts = sorted(cl[tg], key=lambda q: q[0])
        t = np.array([q[0] for q in pts], dtype=np.float64)
        z = np.array([q[1] for q in pts], dtype=np.float64)
        st = 0; dives = []
        for i in range(1, len(t)):
            if t[i] - t[i - 1] > 600.0: dives.append((t[st:i], z[st:i])); st = i
        dives.append((t[st:], z[st:]))
        fs = ann[tg]["fson"]
        if not math.isfinite(fs): continue
        for td, zd in dives:
            if len(td) < 20 or float(np.max(zd)) < 200.0: continue
            im = int(np.argmax(zd)); hi = 0.75 * float(np.max(zd))
            ok = True; ls = []
            for tl, zl in [(td[: im + 1], zd[: im + 1]), (td[im:], zd[im:])]:
                mk = zl <= hi; dt = np.diff(tl); val = mk[:-1] & mk[1:]
                sp = float(np.sum(dt[val]))
                if int(np.sum(mk)) < 20 or sp < 60.0: ok = False; break
                tot_g = pure_g = 0.0
                for k in range(len(dt)):
                    if val[k] and dt[k] > 2.50:
                        tk, tk1 = float(tl[k]), float(tl[k + 1])
                        tot_g += tk1 - tk
                        is_b = hit_pad(ann[tg]["b"], tk, tk1)
                        is_sc = (not is_b) and hit_pad(ann[tg]["sc"], tk, tk1)
                        is_rc = (not is_b) and (not is_sc) and (ov_frac(ann[tg]["rc"], tk, tk1) >= 0.50)
                        if not (is_b or is_sc or is_rc): pure_g += tk1 - tk
                ls.append((tot_g / sp, pure_g / sp))
            if not ok: continue
            (pfd, pd_), (pfa, pa_) = ls
            rec = (pfa - pfd, pfa, pfd, pa_ - pd_)
            if float(td[-1]) < fs: pre_map[tg].append(rec)
            elif float(td[0]) >= fs: post_map[tg].append(rec)

    pt = sorted(set(pre_map) & set(post_map))
    assert len(pt) == ref["primary_paired"]["n_tags"]
    md = 0.0
    for ci, nm in enumerate(("d_total", "pf_asc", "pf_desc", "d_pure_silent")):
        pre_m = float(np.mean([np.mean([x[ci] for x in pre_map[t]]) for t in pt]))
        post_m = float(np.mean([np.mean([x[ci] for x in post_map[t]]) for t in pt]))
        dl_m = post_m - pre_m
        for kind, got in [("pre", pre_m), ("post", post_m), ("delta", dl_m)]:
            exp = ref["primary_paired"][f"{kind}_{nm}"]["mean"]
            err = abs(got - exp); md = max(md, err)
            print(f"CHECK {kind:5s}_{nm:13s}: {got:+.12f} vs {exp:+.12f} (diff={err:.3e})")
    print(f"MAX ABS DIFF: {md:.3e}")
    assert md < 1e-9, f"Diff exceeded 1e-9: {md}"


if __name__ == "__main__":
    main()
