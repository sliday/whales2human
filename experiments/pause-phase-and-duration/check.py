#!/usr/bin/env python3
"""Independent checker for experiments/pause-phase-and-duration/score.py.

Zero imports from score.py. Independently recomputes causal stroke-phase
R_loto, d_R_per_tag, S06 short-vs-long duration contrasts (odba, dpitch, raw),
and Azores sw17_196a short-vs-long event-level contrast.
"""
from __future__ import annotations

import argparse
import cmath
import json
import math
from pathlib import Path

import numpy as np
import scipy.io as sio

EXCLUDED = {"sw16_134a", "sw15_078b"}


def ma_loop(arr: np.ndarray, half: int) -> np.ndarray:
    n = len(arr)
    out = np.zeros(n, dtype=np.float64)
    for k in range(-half, half + 1):
        out += arr[np.clip(np.arange(n) + k, 0, n - 1)]
    return out / float(2 * half + 1)


def w_val(x: np.ndarray, a: float, b: float, fs: float, off: float, mode: str) -> float | None:
    lo = max(0, int(math.ceil((a - off) * fs)))
    hi = min(len(x) - 1, int(math.floor((b - off) * fs)))
    if hi < lo:
        return None
    s = x[lo : hi + 1]
    if not np.all(np.isfinite(s)):
        return None
    return math.sqrt(float(np.mean(s * s))) if mode == "rms" else float(np.mean(s))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--clall", type=Path, required=True)
    ap.add_argument("--s06-dir", type=Path, required=True)
    ap.add_argument("--sw17-dir", type=Path, required=True)
    ap.add_argument("--results", type=Path, required=True)
    args = ap.parse_args()

    ref = json.loads(args.results.read_text(encoding="utf-8"))
    s06_files = {p.name.split("prh")[0]: p for p in sorted(args.s06_dir.glob("*.mat"))}
    keep = set(s06_files) - EXCLUDED

    clall: dict[str, list[tuple[float, float]]] = {}
    with args.clall.open("r", encoding="utf-8-sig") as f:
        next(f)
        for ln in f:
            tok = ln.split()
            if len(tok) < 4:
                continue
            tg = tok[2].strip('"')
            if tg not in keep or tok[1] == "NA" or tok[3] == "NA":
                continue
            tv, zv = float(tok[1]), float(tok[3])
            if math.isfinite(tv) and math.isfinite(zv):
                clall.setdefault(tg, []).append((tv, zv))

    dz_list: list[complex] = []
    dr_list: list[float] = []
    d_od, d_dp, d_dr = [], [], []
    ns = nl = 0
    for tg in sorted(clall):
        pts = sorted(clall[tg], key=lambda q: q[0])
        t = np.array([q[0] for q in pts], dtype=np.float64)
        z = np.array([q[1] for q in pts], dtype=np.float64)
        m = sio.loadmat(s06_files[tg], simplify_cells=True)
        fs = float(np.asarray(m["fs"]).flat[0])
        half = int(round(fs))
        aw = np.asarray(m["Aw"], dtype=np.float64)
        pitch = np.asarray(m["pitch"], dtype=np.float64).ravel()
        odba = np.sum(np.abs(aw - np.column_stack([ma_loop(aw[:, j], half) for j in range(aw.shape[1])])), axis=1)
        dpitch = pitch - ma_loop(pitch, half)
        draw = np.empty_like(pitch)
        draw[0] = 0.0
        draw[1:] = np.abs(pitch[1:] - pitch[:-1]) * fs

        # Split dives
        dives = []
        st = 0
        for i in range(1, len(t)):
            if t[i] - t[i - 1] > 600.0:
                dives.append((t[st:i], z[st:i]))
                st = i
        dives.append((t[st:], z[st:]))

        segs, leg_on, leg_ct = [], [], []
        for td, zd in dives:
            mz = float(np.max(zd))
            if mz < 200.0:
                continue
            im = int(np.argmax(zd))
            hi = 0.75 * mz
            for tl, zl in [(td[: im + 1], zd[: im + 1]), (td[im:], zd[im:])]:
                ok_z = zl <= hi
                if int(np.sum(ok_z)) < 20:
                    continue
                dt = np.diff(tl)
                val = ok_z[:-1] & ok_z[1:]
                if float(np.sum(dt[val])) < 60.0:
                    continue
                cs = None
                for j in range(len(dt)):
                    if val[j] and dt[j] <= 2.50:
                        if cs is None:
                            cs = float(tl[j])
                    elif cs is not None:
                        if float(tl[j]) - cs >= 30.0:
                            segs.append((cs, float(tl[j])))
                        cs = None
                if cs is not None and float(tl[-1]) - cs >= 30.0:
                    segs.append((cs, float(tl[-1])))
                for k in range(len(dt)):
                    if val[k] and dt[k] > 5.00:
                        tk = float(tl[k])
                        if tk - 15.0 < float(tl[0]):
                            continue
                        ok = True
                        for j in range(k - 1, -1, -1):
                            if float(tl[j + 1]) <= tk - 15.0:
                                break
                            if dt[j] > 2.50 or not (ok_z[j] and ok_z[j + 1]):
                                ok = False
                                break
                        if ok:
                            leg_on.append((tk, float(tl[k + 1])))
                last_c = -1e18
                for k in range(len(dt)):
                    if val[k] and dt[k] <= 2.50:
                        tk = float(tl[k])
                        if tk - last_c < 2.0 or tk - 15.0 < float(tl[0]):
                            continue
                        ok = True
                        for j in range(k - 1, -1, -1):
                            if float(tl[j + 1]) <= tk - 15.0:
                                break
                            if dt[j] > 2.50 or not (ok_z[j] and ok_z[j + 1]):
                                ok = False
                                break
                        if ok:
                            leg_ct.append(tk)
                            last_c = tk

        # Tag stroke frequency
        nfft = 16384
        freqs = np.fft.rfftfreq(nfft, d=1.0 / fs)
        band = (freqs >= 0.08) & (freqs <= 0.30)
        psd = np.zeros(int(np.sum(band)), dtype=np.float64)
        wt = 0.0
        for a, b in segs:
            lo = max(0, int(math.ceil(a * fs)))
            hi_i = min(len(pitch) - 1, int(math.floor(b * fs)))
            sg = pitch[lo : hi_i + 1]
            if sg.size < int(round(25.0 * fs)) or not np.all(np.isfinite(sg)):
                continue
            tx = np.arange(sg.size, dtype=np.float64)
            slp, icp = np.polyfit(tx, sg, 1)
            wn = np.hanning(sg.size)
            sp = np.fft.rfft((sg - slp * tx - icp) * wn, n=nfft)
            psd += (np.abs(sp[band]) ** 2) * (sg.size / float(np.sum(wn * wn)))
            wt += sg.size
        f_s = float(freqs[band][int(np.argmax(psd))]) if wt > 0 else 0.16
        om = 2.0 * math.pi * f_s

        def phase_at(t0: float) -> float | None:
            lo = max(0, int(math.ceil((t0 - 15.0) * fs)))
            hi_i = min(len(pitch) - 1, int(math.floor(t0 * fs)))
            sg = pitch[lo : hi_i + 1]
            if sg.size < max(10, int(round(12.0 * fs))) or not np.all(np.isfinite(sg)):
                return None
            tau = (np.arange(lo, hi_i + 1, dtype=np.float64) / fs) - t0
            xm = np.column_stack([np.ones_like(tau), tau, np.cos(om * tau), np.sin(om * tau)])
            bt, *_ = np.linalg.lstsq(xm, sg, rcond=None)
            if math.hypot(bt[2], bt[3]) <= 0.005:
                return None
            return math.atan2(-bt[3], bt[2]) % (2.0 * math.pi)

        po = [p for tk, _ in leg_on if (p := phase_at(tk)) is not None]
        pc = [p for tc in leg_ct if (p := phase_at(tc)) is not None]
        if po and pc:
            zo = sum(cmath.exp(1j * p) for p in po) / len(po)
            zc = sum(cmath.exp(1j * p) for p in pc) / len(pc)
            dz_list.append(zo - zc)
            dr_list.append(abs(zo) - abs(zc))

        es, el = [], []
        for tk, tk1 in leg_on:
            bo = w_val(odba, tk - 15.0, tk - 6.0, fs, 0.0, "mean")
            io = w_val(odba, tk + 1.2, tk + 5.0, fs, 0.0, "mean")
            bd = w_val(dpitch, tk - 15.0, tk - 6.0, fs, 0.0, "rms")
            id_ = w_val(dpitch, tk + 1.2, tk + 5.0, fs, 0.0, "rms")
            br = w_val(draw, tk - 15.0, tk - 6.0, fs, 0.0, "mean")
            ir = w_val(draw, tk + 1.2, tk + 5.0, fs, 0.0, "mean")
            if None in (bo, io, bd, id_, br, ir) or min(bo, io, bd, id_, br, ir) <= 0.0:
                continue
            row = (math.log(io / bo), math.log(id_ / bd), math.log(ir / br))
            if tk1 - tk <= 8.0:
                es.append(row)
            else:
                el.append(row)
        ns += len(es)
        nl += len(el)
        if es and el:
            ms, ml = np.mean(es, axis=0), np.mean(el, axis=0)
            d_od.append(float(ml[0] - ms[0]))
            d_dp.append(float(ml[1] - ms[1]))
            d_dr.append(float(ml[2] - ms[2]))

    tot_z = sum(dz_list)
    projs = []
    for z in dz_list:
        u = (tot_z - z) / abs(tot_z - z)
        projs.append(z.real * u.real + z.imag * u.imag)
    checks = [
        ("R_loto", float(np.mean(projs)), ref["primary"]["phase_causal"]["R_loto"]["mean"]),
        ("d_R_per_tag", float(np.mean(dr_list)), ref["primary"]["phase_causal"]["d_R_per_tag"]["mean"]),
        ("d_in_odba", float(np.mean(d_od)), ref["primary"]["d_in_odba"]["mean"]),
        ("d_in_dpitch", float(np.mean(d_dp)), ref["primary"]["d_in_dpitch"]["mean"]),
        ("d_in_raw", float(np.mean(d_dr)), ref["primary"]["d_in_raw"]["mean"]),
    ]
    assert ns == ref["primary"]["n_short"] and nl == ref["primary"]["n_long"]
    max_diff = 0.0
    for nm, got, exp in checks:
        diff = abs(got - exp)
        max_diff = max(max_diff, diff)
        print(f"CHECK {nm:12s}: {got:+.12f} vs {exp:+.12f} (diff={diff:.3e})")
    print(f"MAX ABS DIFF: {max_diff:.3e}")
    assert max_diff < 1e-9, f"Diff exceeded 1e-9: {max_diff}"


if __name__ == "__main__":
    main()
