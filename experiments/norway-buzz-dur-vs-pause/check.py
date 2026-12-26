#!/usr/bin/env python3
"""Independent checker for experiments/norway-buzz-dur-vs-pause/score.py.

Zero imports from score.py. Independently recomputes Norwegian S2648R x S429C
d_v_pre, d_v_post, d_braking for both cutoffs and pooled tag-FE continuous OLS.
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


def v_in_win(t: np.ndarray, z: np.ndarray, a: float, b: float) -> float | None:
    idx = [i for i in range(int(np.searchsorted(t, a, side="left")), int(np.searchsorted(t, b, side="right")))]
    vs = [abs(float(z[j + 1] - z[j])) / float(t[j + 1] - t[j]) for j in idx[:-1] if t[j + 1] - t[j] > 0.05]
    return float(np.mean(vs)) if len(vs) >= 2 else None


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
        out = []
        for _ in range(cnt):
            _, sz = struct.unpack_from(">Ii", buf, p); p += 8
            out.append((buf[p : p + sz] if sz >= 0 else b"").decode("utf-8", "replace")); p += max(sz, 0)
        return out
    lv = buf.index(struct.pack(">II", 16, 44), 16 + 4 * n, 527596981 - base)
    tags = rd_str(lv + 8, 44)
    ids = np.frombuffer(buf, ">i4", count=n, offset=527381907 - base + 8)
    ts = np.frombuffer(buf, ">f8", count=n, offset=527596981 - base + 8)
    ds = np.frombuffer(buf, ">f8", count=n, offset=528454145 - base + 8)
    lbs = rd_str(528882689 - base + 8, n)
    bz = defaultdict(list)
    for i, tv, dv, lb in zip(ids, ts, ds, lbs):
        tg = tags[int(i) - 1]
        if tg in EXCLUDED or lb not in ("BUZZ", "BUZZ?"): continue
        if math.isfinite(float(tv)) and math.isfinite(float(dv)) and float(dv) > 0.0:
            bz[tg].append((float(tv), float(tv) + float(dv)))

    cl = defaultdict(list)
    with args.clall.open("r", encoding="utf-8-sig") as f:
        next(f)
        for ln in f:
            ps = ln.split()
            if len(ps) >= 4 and ps[1] != "NA" and ps[3] != "NA":
                tg = ps[2].strip('"')
                if tg in bz:
                    cl[tg].append((float(ps[1]), float(ps[3])))

    evs = []
    for tg in sorted(cl):
        pts = sorted(cl[tg], key=lambda q: q[0])
        t = np.array([q[0] for q in pts], dtype=np.float64)
        z = np.array([q[1] for q in pts], dtype=np.float64)
        for a, b in bz[tg]:
            ip = int(np.searchsorted(t, a, side="right")) - 1
            iq = int(np.searchsorted(t, b, side="right"))
            if ip < 0 or iq >= len(t): continue
            if not (0.0 <= a - float(t[ip]) <= 15.0 and 0.0 <= float(t[iq]) - b <= 60.0): continue
            vp = v_in_win(t, z, a - 15.0, a)
            if vp is None: continue
            vq = v_in_win(t, z, float(t[iq]), float(t[iq]) + 15.0)
            evs.append((tg, b - a, float(t[iq]) - b, vp, vq, (vq - vp) if vq is not None else None))

    md = 0.0
    for key, fi, cut in [("primary_buzz_dur", 1, 5.0), ("primary_post_pause", 2, 3.0)]:
        lo, hi = defaultdict(list), defaultdict(list)
        for e in evs:
            (lo if e[fi] <= cut else hi)[e[0]].append(e)
        pt = sorted(set(lo) & set(hi))
        assert sum(len(lo[t]) for t in pt) == ref[key]["n_lo"]
        assert sum(len(hi[t]) for t in pt) == ref[key]["n_hi"]
        for nm, mi in [("v_pre", 3), ("v_post", 4), ("braking", 5)]:
            vals = [float(np.mean([x[mi] for x in hi[t] if x[mi] is not None]) - np.mean([x[mi] for x in lo[t] if x[mi] is not None])) for t in pt if any(x[mi] is not None for x in lo[t]) and any(x[mi] is not None for x in hi[t])]
            got = float(np.mean(vals)); exp = ref[key][f"d_{nm}"]["mean"]
            err = abs(got - exp); md = max(md, err)
            print(f"CHECK {key:18s} d_{nm:7s}: {got:+.12f} vs {exp:+.12f} (diff={err:.3e})")

    utags = sorted({e[0] for e in evs}); um = {t: i for i, t in enumerate(utags)}
    xm = np.zeros((len(evs), len(utags) + 2), dtype=np.float64)
    yv = np.zeros(len(evs), dtype=np.float64)
    for i, e in enumerate(evs):
        xm[i, um[e[0]]] = 1.0; xm[i, len(utags)] = math.log(e[1]); xm[i, len(utags) + 1] = math.log1p(e[2]); yv[i] = e[3]
    bt, *_ = np.linalg.lstsq(xm, yv, rcond=None)
    for nm, got, exp in [("beta_log_buzz_dur", float(bt[len(utags)]), ref["g1_continuous_ols"]["beta_log_buzz_dur"]), ("beta_log1p_post_pause", float(bt[len(utags) + 1]), ref["g1_continuous_ols"]["beta_log1p_post_pause"])]:
        err = abs(got - exp); md = max(md, err)
        print(f"CHECK OLS {nm:21s}: {got:+.12f} vs {exp:+.12f} (diff={err:.3e})")

    print(f"MAX ABS DIFF: {md:.3e}")
    assert md < 1e-9, f"Diff exceeded 1e-9: {md}"


if __name__ == "__main__":
    main()
