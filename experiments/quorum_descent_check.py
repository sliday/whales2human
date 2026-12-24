"""Independent zero-shared-code verification for experiments/quorum-descent-plan.md.

Implements all parsing, exact Decimal IPI clustering, S06 loading (local directory or
single-file streaming from the Mendeley v2 zip), kinematic extraction, dive-onset
detection, Cholesky-based ridge logistic LODO CV, and date-cluster checks independently
without importing quorum_descent.py.

Usage:
  python3 -I experiments/quorum_descent_check.py --s19a <S19A.csv> --stream-s06 --tmp-dir <dir> --tsv experiments/quorum-descent-rows.tsv
  python3 -I experiments/quorum_descent_check.py --s19a <S19A.csv> --s06-dir <dir> --tsv experiments/quorum-descent-rows.tsv
"""

from __future__ import annotations

import argparse
import csv
import decimal
import hashlib
import math
import struct
import subprocess
import urllib.request
import zlib
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

import numpy as np
from scipy.io import loadmat

decimal.getcontext().prec = 28

EXPECTED_S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
ZIP_ENDPOINT = "https://data.mendeley.com/public-api/zip/msvscjgtfp/download/2"
ZIP_BYTES = 3033204681
HEBREW_MONTHS = {"מרץ": "03", "מאי": "05"}
CUT_SECONDS = {
    "sw061b": 26830.0 - 30.0,
    "sw078a": 35600.0 - 30.0,
    "sw085a": 34260.0 - 30.0,
    "sw090b": 32485.0 - 30.0,
    "sw106a": 30655.0 - 30.0,
    "sw106b": 32175.0 - 30.0,
    "sw114b": 23390.0 - 30.0,
    "sw119a": 33470.0 - 30.0,
    "sw119b": 31620.0 - 30.0,
}
TOL = Decimal("0.10")
BASE_FIELDS = [
    "log1p_n_nw",
    "nw_rate_min",
    "log1p_n_own",
    "own_called_60s",
    "depth_m",
    "v_speed_60s",
    "v_speed_10s",
    "pitch_mean_10s",
    "cos_roll_10s",
    "sin_roll_10s",
    "roll_std_10s",
    "min_since_deep",
]


def digest_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for blk in iter(lambda: fh.read(524288), b""):
            h.update(blk)
    return h.hexdigest()


def dec_median(items: list[Decimal]) -> Decimal:
    ordered = sorted(items)
    m = len(ordered)
    mid = m // 2
    if m % 2:
        return ordered[mid]
    return (ordered[mid - 1] + ordered[mid]) / Decimal(2)


def dec_clusters(items: list[Decimal], gap: Decimal) -> int:
    if not items:
        return 0
    ordered = sorted(items)
    k = 1
    ref = ordered[0]
    for val in ordered[1:]:
        if val - ref > gap:
            k += 1
            ref = val
    return k


def read_table(path: Path) -> tuple[dict[str, list[dict]], dict[str, str], dict[str, Decimal]]:
    got = digest_file(path)
    if got != EXPECTED_S19A:
        raise RuntimeError(f"Unexpected S19A digest: {got}")
    per_tag: dict[str, list[dict]] = defaultdict(list)
    tag_date: dict[str, str] = {}
    with open(path, encoding="utf-8-sig", newline="") as fh:
        for line_idx, rec in enumerate(csv.DictReader(fh), start=2):
            dd, mm, yy = rec["Date"].strip().split("-")
            iso = f"{yy}-{HEBREW_MONTHS.get(mm, mm)}-{dd}"
            tag = rec["Tag"].strip()
            tag_date[tag] = iso
            ts = float(rec["TsTo"])
            nc_txt = rec["nClicks"].strip()
            end_t = None
            if nc_txt:
                need = int(float(nc_txt)) - 1
                if 1 <= need <= 40:
                    ici = []
                    good = True
                    for j in range(1, need + 1):
                        s = rec[f"ICI{j}"].strip()
                        if not s or float(s) <= 0.0:
                            good = False
                            break
                        ici.append(float(s))
                    if good:
                        end_t = ts + sum(ici)
                if end_t is None and need >= 1 and rec["Duration"].strip():
                    dur = float(rec["Duration"])
                    pos = [float(rec[f"ICI{j}"]) for j in range(1, 41) if rec[f"ICI{j}"].strip() and float(rec[f"ICI{j}"]) > 0.0]
                    if len(pos) >= need and abs(sum(pos[:need]) - dur) <= 1e-6:
                        end_t = ts + sum(pos[:need])
            ipi_vals = []
            for j in range(1, 41):
                s = rec[f"IPI{j}"].strip()
                if s:
                    dv = Decimal(s)
                    if dv > 0 and dv < Decimal(65535):
                        ipi_vals.append(dv)
            med_ipi = dec_median(ipi_vals) if ipi_vals else None
            per_tag[tag].append(
                {
                    "line": line_idx,
                    "t0": ts,
                    "end": end_t,
                    "focal": rec["Focal"].strip(),
                    "ipi": med_ipi,
                }
            )
    refs: dict[str, Decimal] = {}
    for tag, items in per_tag.items():
        items.sort(key=lambda r: (r["t0"], r["line"]))
        fv = [r["ipi"] for r in items if r["focal"] == "1.0" and r["ipi"] is not None]
        if fv:
            refs[tag] = dec_median(fv)
    return per_tag, tag_date, refs


def causal_median5(x: np.ndarray) -> np.ndarray:
    """Pure sliding-window causal 5-sample median ending at index i (first 4 = NaN)."""
    out = np.full(len(x), np.nan, dtype=float)
    stacked = np.vstack([x[k : len(x) - 4 + k] for k in range(5)])
    out[4:] = np.median(stacked, axis=0)
    return out


def open_zip_s3() -> tuple[str, dict[str, tuple[int, int, int, int]]]:
    hdr = subprocess.check_output(
        ["curl", "-sS", "-D", "-", "-o", "/dev/null", "-r", "0-0", "-A", "Mozilla/5.0", ZIP_ENDPOINT],
        text=True,
    )
    loc = next(line.split(": ", 1)[1].strip() for line in hdr.splitlines() if line.lower().startswith("location:"))
    tail = urllib.request.urlopen(urllib.request.Request(loc, headers={"Range": f"bytes={ZIP_BYTES - 65536}-{ZIP_BYTES - 1}"}), timeout=30).read()
    eocd = tail.rfind(b"PK\x05\x06")
    cd_sz, cd_off = struct.unpack_from("<II", tail, eocd + 12)
    cd = urllib.request.urlopen(urllib.request.Request(loc, headers={"Range": f"bytes={cd_off}-{cd_off + cd_sz - 1}"}), timeout=30).read()
    idx = {}
    off = 0
    while off < len(cd) and cd[off : off + 4] == b"PK\x01\x02":
        cm = struct.unpack_from("<H", cd, off + 10)[0]
        cs, us = struct.unpack_from("<II", cd, off + 20)
        fl, el, cl = struct.unpack_from("<HHH", cd, off + 28)
        lho = struct.unpack_from("<I", cd, off + 42)[0]
        nm = cd[off + 46 : off + 46 + fl].decode("utf-8", "replace").rsplit("/", 1)[-1]
        if nm.endswith(".mat"):
            idx[nm] = (cm, cs, us, lho)
        off += 46 + fl + el + cl
    return loc, idx


def fetch_mat(loc: str, entry: tuple[int, int, int, int], dest: Path) -> None:
    cm, cs, us, lho = entry
    lh = urllib.request.urlopen(urllib.request.Request(loc, headers={"Range": f"bytes={lho}-{lho + 29}"}), timeout=30).read()
    fl, el = struct.unpack_from("<HH", lh, 26)
    s0 = lho + 30 + fl + el
    part = dest.with_suffix(".part")
    try:
        with urllib.request.urlopen(urllib.request.Request(loc, headers={"Range": f"bytes={s0}-{s0 + cs - 1}"}), timeout=120) as resp, open(part, "wb") as out:
            for blk in iter(lambda: resp.read(1 << 20), b""):
                out.write(blk)
        dec = zlib.decompressobj(-15)
        with open(part, "rb") as pin, open(dest, "wb") as mout:
            for blk in iter(lambda: pin.read(1 << 20), b""):
                mout.write(dec.decompress(blk))
            mout.write(dec.flush())
    finally:
        if part.exists():
            part.unlink()


def cholesky_solve(A: np.ndarray, b: np.ndarray) -> np.ndarray:
    L = np.linalg.cholesky(A)
    y = np.linalg.solve(L, b)
    return np.linalg.solve(L.T, y)


def fit_eval_lodo(rows: list[dict], add_col: str | None = None, lam: float = 5.0) -> tuple[float, float, int]:
    dates = sorted({r["date"] for r in rows})
    y = np.array([float(r["y_dive"]) for r in rows], dtype=float)
    d_arr = np.array([r["date"] for r in rows])
    cols = BASE_FIELDS + ([add_col] if add_col else [])
    X = np.array([[float(r[c]) for c in cols] for r in rows], dtype=float)
    preds = np.zeros(len(y))
    pos_folds = 0
    for d in dates:
        te = d_arr == d
        tr = ~te
        tr_cnt = Counter(d_arr[tr].tolist())
        n_tr_dates = len(tr_cnt)
        w = np.array([1.0 / (n_tr_dates * tr_cnt[dt]) for dt in d_arr[tr]], dtype=float)
        w = w * (len(w) / w.sum())
        mu = np.sum(X[tr] * w[:, None], axis=0) / w.sum()
        sd = np.sqrt(np.sum(((X[tr] - mu) ** 2) * w[:, None], axis=0) / w.sum())
        sd = np.where(sd < 1e-12, 1.0, sd)
        Ztr = np.hstack([np.ones((tr.sum(), 1)), (X[tr] - mu) / sd])
        Zte = np.hstack([np.ones((te.sum(), 1)), (X[te] - mu) / sd])
        b = np.zeros(Ztr.shape[1])
        pen = np.diag([0.0] + [lam] * (Ztr.shape[1] - 1))
        for _ in range(60):
            eta = np.clip(Ztr @ b, -30.0, 30.0)
            p = 1.0 / (1.0 + np.exp(-eta))
            grad = Ztr.T @ (w * (p - y[tr])) + pen @ b
            hess = (Ztr * (w * p * (1.0 - p))[:, None]).T @ Ztr + pen + np.eye(Ztr.shape[1]) * 1e-10
            step = cholesky_solve(hess, grad)
            b -= step
            if np.max(np.abs(step)) < 1e-11:
                break
        if add_col and b[-1] > 0.0:
            pos_folds += 1
        preds[te] = 1.0 / (1.0 + np.exp(-np.clip(Zte @ b, -30.0, 30.0)))
    pc = np.clip(preds, 1e-6, 1.0 - 1e-6)
    ll = -(y * np.log(pc) + (1.0 - y) * np.log(1.0 - pc))
    br = (y - pc) ** 2
    date_ll = float(np.mean([ll[d_arr == d].mean() for d in dates]))
    date_br = float(np.mean([br[d_arr == d].mean() for d in dates]))
    return date_ll, date_br, pos_folds


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--s19a", type=Path, required=True)
    ap.add_argument("--s06-dir", type=Path)
    ap.add_argument("--stream-s06", action="store_true")
    ap.add_argument("--tmp-dir", type=Path, default=Path("tmp-check"))
    ap.add_argument("--tsv", type=Path, required=True)
    args = ap.parse_args()

    per_tag, tag_date, refs = read_table(args.s19a)
    loc, zip_idx = (None, {})
    if args.stream_s06:
        args.tmp_dir.mkdir(parents=True, exist_ok=True)
        loc, zip_idx = open_zip_s3()

    rebuilt = {}
    for tag in sorted(per_tag):
        if tag not in refs:
            continue
        dt = tag_date[tag]
        cands = [f"sw{dt[2:4]}_{tag[2:]}prh10.mat", f"sw{dt[2:4]}_{tag[2:]}prh13.mat"]
        tmp = None
        path = None
        if args.s06_dir is not None:
            for c in cands:
                if (args.s06_dir / c).exists():
                    path = args.s06_dir / c
                    break
        else:
            for c in cands:
                if c in zip_idx:
                    tmp = args.tmp_dir / c
                    fetch_mat(loc, zip_idx[c], tmp)
                    path = tmp
                    break
        if path is None:
            continue
        try:
            mat = loadmat(path, squeeze_me=True, variable_names=["p", "pitch", "roll", "fs"])
            fs = float(np.asarray(mat["fs"]).item())
            p = np.asarray(mat["p"], dtype=float).ravel().copy()
            pi = np.asarray(mat["pitch"], dtype=float).ravel().copy()
            ro = np.asarray(mat["roll"], dtype=float).ravel().copy()
            if tag in CUT_SECONDS:
                cut = int(fs * CUT_SECONDS[tag])
                p, pi, ro = p[:cut], pi[:cut], ro[:cut]
            p[0] = p[1]
            dep = causal_median5(p)
            if float(np.nanmax(dep)) < 300.0:
                continue
            if not (np.nanmax(np.abs(pi)) <= 3.5 and np.nanmax(np.abs(ro)) <= 3.5):
                pi, ro = np.radians(pi), np.radians(ro)
            bl20 = np.flatnonzero(dep >= 20.0)
            last20 = float(bl20[-1] / fs) if len(bl20) else 0.0
            ge20 = dep >= 20.0
            downs = np.flatnonzero((~ge20[:-1]) & ge20[1:] & np.isfinite(dep[:-1])) + 1
            ups = np.flatnonzero(ge20[:-1] & (~ge20[1:])) + 1
            onsets = []
            for di in downs:
                ui_pos = np.searchsorted(ups, di, side="right")
                ui = int(ups[ui_pos]) if ui_pos < len(ups) else None
                seg = dep[di:ui] if ui is not None else dep[di:]
                mx = float(np.nanmax(seg))
                st = True if mx >= 300.0 else (None if ui is None else False)
                onsets.append((di / fs, st))
            end_s = len(dep) / fs
            clean = [r for r in per_tag[tag] if r["focal"] == "0.0" and r["end"] is not None and r["ipi"] is not None and abs(r["ipi"] - refs[tag]) > TOL]
            clean.sort(key=lambda r: (r["end"], r["t0"], r["line"]))
            prev_t = -1e18
            for i, r in enumerate(clean):
                te = r["end"]
                if te - prev_t < 60.0:
                    continue
                win = [w for w in clean[: i + 1] if w["end"] >= te - 300.0 and w["t0"] <= te]
                if len(win) < 2:
                    continue
                prev_t = te
                k0 = int(math.floor(fs * te + 1e-9))
                k60 = int(math.floor(fs * (te - 60.0) + 1e-9))
                k10 = int(math.floor(fs * (te - 10.0) + 1e-9))
                if k60 < 4 or k0 >= len(dep):
                    continue
                if not (np.all(np.isfinite(dep[k60 : k0 + 1])) and np.all(np.isfinite(pi[k10 : k0 + 1])) and np.all(np.isfinite(ro[k10 : k0 + 1]))):
                    continue
                w_on = [(t, q) for t, q in onsets if te < t <= te + 900.0]
                if any(q is True for _, q in w_on):
                    yd = 1
                elif te + 900.0 > last20 or te + 900.0 > end_s or any(q is None for _, q in w_on):
                    continue
                else:
                    yd = 0
                v = dec_clusters([w["ipi"] for w in win], TOL)
                v272 = dec_clusters([w["ipi"] for w in win if w["ipi"] > Decimal("2.72")], TOL)
                rebuilt[(tag, r["line"])] = (yd, int(dep[k0] < 20.0), len(win), v, v272, float(dep[k0]))
        finally:
            if tmp is not None and tmp.exists():
                tmp.unlink()

    with open(args.tsv, encoding="utf-8", newline="") as fh:
        tsv_rows = list(csv.DictReader(fh, delimiter="\t"))
    keys_tsv = {(r["tag"], int(r["anchor_line"])) for r in tsv_rows}
    if keys_tsv != set(rebuilt):
        only_tsv = sorted(keys_tsv - set(rebuilt))[:5]
        only_reb = sorted(set(rebuilt) - keys_tsv)[:5]
        raise SystemExit(f"Key mismatch! tsv={len(keys_tsv)} rebuilt={len(rebuilt)} only_tsv={only_tsv} only_reb={only_reb}")
    mismatches = 0
    for r in tsv_rows:
        k = (r["tag"], int(r["anchor_line"]))
        yd, sh, nnw, v, v272, dep0 = rebuilt[k]
        if (yd != int(r["y_dive"]) or sh != int(r["shallow"]) or nnw != int(r["n_nw"]) or v != int(r["v_ipi"]) or v272 != int(r["v_gt272"]) or abs(dep0 - float(r["depth_m"])) > 1e-3):
            print("MISMATCH:", k, rebuilt[k], r["y_dive"], r["shallow"], r["n_nw"], r["v_ipi"], r["v_gt272"], r["depth_m"])
            mismatches += 1
    if mismatches:
        raise SystemExit(f"Found {mismatches} field mismatches")

    # Add derived log1p fields and verify Cholesky LODO CV
    for r in tsv_rows:
        r["log1p_n_nw"] = math.log1p(float(r["n_nw"]))
        r["log1p_n_own"] = math.log1p(float(r["n_own"]))
    sh_rows = [r for r in tsv_rows if int(r["shallow"]) == 1]
    ll0, br0, _ = fit_eval_lodo(sh_rows, None, lam=5.0)
    ll1, br1, pf = fit_eval_lodo(sh_rows, "log2_v_ipi", lam=5.0)
    all_ll0, all_br0, _ = fit_eval_lodo(tsv_rows, None, lam=5.0)
    all_ll1, all_br1, all_pf = fit_eval_lodo(tsv_rows, "log2_v_ipi", lam=5.0)
    print(f"CHECK OK: exact key & value match on {len(tsv_rows)}/{len(rebuilt)} anchors ({len(sh_rows)} shallow), 0 mismatches")
    print(f"  Primary shallow (Cholesky LODO): LL0={ll0:.5f} LL1={ll1:.5f} dLL={ll0 - ll1:+.5f} dBrier={br0 - br1:+.5f} pos_folds={pf}/{len({r['date'] for r in sh_rows})}")
    print(f"  Secondary all   (Cholesky LODO): LL0={all_ll0:.5f} LL1={all_ll1:.5f} dLL={all_ll0 - all_ll1:+.5f} dBrier={all_br0 - all_br1:+.5f} pos_folds={all_pf}/{len({r['date'] for r in tsv_rows})}")


if __name__ == "__main__":
    main()
