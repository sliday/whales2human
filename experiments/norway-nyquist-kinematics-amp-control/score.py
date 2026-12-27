"""Test whether Azores calm-gliding Nyquist (f = 0.5) coupling replicates across 28 Norwegian whales
(S101B btab.csv x S243C clicks) and whether click-amplitude alternation (m_amp) mediates it.
"""
import argparse
import csv
import hashlib
import io
import json
import os
import re
from collections import defaultdict
from pathlib import Path
from zipfile import ZipFile

for _v in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[_v] = "1"

import numpy as np
from scipy.io import loadmat

S101B_DIGEST = "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"
S243C_DIGESTS = (
    "8570ec455897b00bd1295b0309d14320a253b2d0811f3d9b9708a76877c5a476",
    "dd62b9ca0150e62d8506d0577e5868fa3eeacadb4135265ca11557a28b17b9c4",
)
S243C_FIELDS = ("sfromtot", "ppeak", "sel90", "clipped")
ECHO_4 = frozenset(("sw09_142a", "sw09_153a", "sw09_160a", "sw16_136a"))
BUZZTYPES = ("shallow-sparse", "deep", "mid-active", "deep-descent")
SEED = 20261224
N_BOOT = 2_000
RIDGE_LAMBDA = 1e-6
QUANTILES = np.array([1, 2, 3, 4, 5], dtype=float) / 6.0

X16 = np.linspace(-1.0, 1.0, 16)
D_LIN = np.column_stack((np.ones(16), X16))
D_QUAD = np.column_stack((np.ones(16), X16, X16 * X16))
Q16_LIN = np.eye(16) - D_LIN @ np.linalg.pinv(D_LIN)
Q16_QUAD = np.eye(16) - D_QUAD @ np.linalg.pinv(D_QUAD)


def sha256_file(path: Path) -> str:
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def fast(gaps: np.ndarray) -> bool:
    return bool(np.all((gaps >= 0.012) & (gaps <= 0.100)))


def parity_level(level: np.ndarray) -> float:
    return float(abs(level[::2].mean() - level[1::2].mean()))


def quad_nyquist_and_s2(gaps_mat: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    logs = np.log(gaps_mat)
    q1 = logs[:, :16] @ Q16_QUAD.T
    q2 = logs[:, 17:] @ Q16_QUAD.T

    def spec(r):
        x = np.fft.rfft(r, axis=1)[:, 1:]
        p = x.real * x.real + x.imag * x.imag
        den = 2.0 * p[:, :7].sum(axis=1) + p[:, 7]
        out = np.zeros_like(p)
        ok = den > 1e-20
        out[ok] = 15.0 * p[ok] / den[ok, None]
        return out

    sp = 0.5 * (spec(q1) + spec(q2))
    return sp[:, 7] - sp[:, 6], sp[:, 1]


def load_btab(sheet1_zip: Path) -> tuple[dict, dict]:
    """Read ONLY IsojunnoMiller_2018_btab.csv from Data_Sheet_1.ZIP (never load .Rd)."""
    if sha256_file(sheet1_zip) != S101B_DIGEST:
        raise ValueError(f"Checksum mismatch: {sheet1_zip.name}")
    by_tag = defaultdict(list)
    with ZipFile(sheet1_zip) as zf:
        with io.TextIOWrapper(zf.open("IsojunnoMiller_2018_btab.csv"), encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                if r["sfromtot"] in ("NA", "NaN", "") or r["duration"] in ("NA", "NaN", "") or r["pitch_var"] in ("NA", "NaN", ""):
                    continue
                t0 = float(r["sfromtot"])
                dur = float(r["duration"])
                by_tag[r["ind"]].append((
                    t0,
                    t0 + dur,
                    float(r["pitch_var"]),
                    float(r["head_var"]),
                    float(r["odba_rms"]),
                    float(r["vspeed_mean"]),
                    float(r["depth_mean"]),
                    r["buzztype"],
                ))
    starts = {}
    for tag, rows in by_tag.items():
        rows.sort(key=lambda x: x[0])
        starts[tag] = np.array([x[0] for x in rows], dtype=float)
    return dict(by_tag), starts


def match_interval(tm: float, rows: list, st_arr: np.ndarray):
    if not rows:
        return None
    j = int(np.searchsorted(st_arr, tm, side="right")) - 1
    if j >= 0 and rows[j][0] <= tm <= rows[j][1]:
        return rows[j]
    return None


def fit_predict_6x6_cv(
    gaps_mat: np.ndarray,
    p_lead: np.ndarray,
    s_lead: np.ndarray,
    p_trail: np.ndarray,
    s_trail: np.ndarray,
    run_keys: list[tuple[str, int]],
    ridge_lambda: float = RIDGE_LAMBDA,
) -> tuple[np.ndarray, dict]:
    h_gaps = np.stack((gaps_mat[:, :16], gaps_mat[:, 17:]), axis=1)
    h_pl = np.stack((p_lead[:, :16], p_lead[:, 17:]), axis=1)
    h_sl = np.stack((s_lead[:, :16], s_lead[:, 17:]), axis=1)
    h_pt = np.stack((p_trail[:, :16], p_trail[:, 17:]), axis=1)
    h_st = np.stack((s_trail[:, :16], s_trail[:, 17:]), axis=1)

    pl_c = h_pl - h_pl.mean(axis=2, keepdims=True)
    sl_c = h_sl - h_sl.mean(axis=2, keepdims=True)
    pt_c = h_pt - h_pt.mean(axis=2, keepdims=True)
    st_c = h_st - h_st.mean(axis=2, keepdims=True)
    y_ms = 1000.0 * np.einsum("ij,wnj->wni", Q16_LIN, h_gaps)

    u_runs = sorted(set(run_keys))
    rk_to_fold = {k: i % 5 for i, k in enumerate(u_runs)}
    win_folds = np.array([rk_to_fold[k] for k in run_keys], dtype=np.int32)

    pred_ms = np.zeros_like(y_ms)
    for fold in range(5):
        te = win_folds == fold
        tr = ~te
        e_pl = np.quantile(pl_c[tr].ravel(), QUANTILES)
        e_sl = np.quantile(sl_c[tr].ravel(), QUANTILES)
        e_pt = np.quantile(pt_c[tr].ravel(), QUANTILES)
        e_st = np.quantile(st_c[tr].ravel(), QUANTILES)

        def bin_ids(plc, slc, ptc, stc):
            bpl = np.clip(np.searchsorted(e_pl, plc, side="right"), 0, 5)
            bsl = np.clip(np.searchsorted(e_sl, slc, side="right"), 0, 5)
            bpt = np.clip(np.searchsorted(e_pt, ptc, side="right"), 0, 5)
            bst = np.clip(np.searchsorted(e_st, stc, side="right"), 0, 5)
            return 6 * bpl + bsl, 36 + 6 * bpt + bst

        l_tr, t_tr = bin_ids(pl_c[tr].ravel(), sl_c[tr].ravel(), pt_c[tr].ravel(), st_c[tr].ravel())
        y_tr = y_ms[tr].ravel()
        xtx = np.zeros((72, 72), dtype=float)
        xtx[np.arange(36), np.arange(36)] = np.bincount(l_tr, minlength=36)
        xtx[36 + np.arange(36), 36 + np.arange(36)] = np.bincount(t_tr - 36, minlength=36)
        cross = np.bincount(l_tr * 36 + (t_tr - 36), minlength=36 * 36).reshape(36, 36)
        xtx[:36, 36:] = cross
        xtx[36:, :36] = cross.T
        xty = np.zeros(72, dtype=float)
        xty[:36] = np.bincount(l_tr, weights=y_tr, minlength=36)
        xty[36:] = np.bincount(t_tr - 36, weights=y_tr, minlength=36)
        beta = np.linalg.solve(xtx + ridge_lambda * np.eye(72), xty)
        l_te, t_te = bin_ids(pl_c[te].ravel(), sl_c[te].ravel(), pt_c[te].ravel(), st_c[te].ravel())
        pred_ms[te] = (beta[l_te] + beta[t_te]).reshape(pred_ms[te].shape)

    gaps_adj = gaps_mat.copy()
    gaps_adj[:, :16] = np.maximum(h_gaps[:, 0, :] - 0.001 * pred_ms[:, 0, :], 1e-4)
    gaps_adj[:, 17:] = np.maximum(h_gaps[:, 1, :] - 0.001 * pred_ms[:, 1, :], 1e-4)
    return gaps_adj, {"n_folds": 5, "pred_ms_sd": float(np.std(pred_ms))}


def read_matched_s243c(sheet1: Path, sheet2: Path, sheet3: Path):
    btab, st_arrs = load_btab(sheet1)
    for p, expected in zip((sheet2, sheet3), S243C_DIGESTS, strict=True):
        if sha256_file(p) != expected:
            raise ValueError(f"Checksum mismatch: {p.name}")

    gaps_l, pl_l, sl_l, pt_l, st_l = [], [], [], [], []
    tags_l, days_l, rstarts_l, m_amp_l = [], [], [], []
    pvar_l, hvar_l, odba_l, vs_l, dep_l, btype_l = [], [], [], [], [], []
    n_total, n_unmatched = 0, 0

    for zp in (sheet2, sheet3):
        with ZipFile(zp) as zf:
            for name in sorted(zf.namelist()):
                tag = re.fullmatch(r"C_table_(sw\d{2}_\d{3}[a-z]+)\.mat", name)[1]
                mat = loadmat(io.BytesIO(zf.read(name)), squeeze_me=True, variable_names=S243C_FIELDS)
                times, peak, energy, clipped = (np.asarray(mat[f]) for f in S243C_FIELDS)
                gaps = np.diff(times)
                cuts = np.r_[0, np.flatnonzero((gaps <= 0) | (gaps > 0.200)) + 1, len(times)]
                good = (clipped == 0) & np.isfinite(peak) & np.isfinite(energy)
                rows_t = btab.get(tag, [])
                st_t = st_arrs.get(tag, np.array([]))
                for start, stop in zip(cuts[:-1], cuts[1:]):
                    if stop - start < 73 or times[stop - 1] - times[start] < 3.0:
                        continue
                    first, end = np.searchsorted(times[start:stop], [times[start] + 0.500, times[stop - 1] - 0.500]) + start
                    for idx in range(int(first), int(end) - 33, 34):
                        w = slice(idx, idx + 34)
                        lg = gaps[idx:idx + 33]
                        if not good[w].all() or not fast(lg):
                            continue
                        n_total += 1
                        tm = float(0.5 * (times[idx] + times[idx + 33]))
                        hit = match_interval(tm, rows_t, st_t)
                        if hit is None:
                            n_unmatched += 1
                            continue
                        pw = peak[w].astype(float)
                        sw = energy[w].astype(float)
                        gaps_l.append(lg.astype(float))
                        pl_l.append(pw[:-1])
                        sl_l.append(sw[:-1])
                        pt_l.append(pw[1:])
                        st_l.append(sw[1:])
                        tags_l.append(tag)
                        days_l.append(tag[:8])
                        rstarts_l.append(int(start))
                        m_amp_l.append(max(parity_level(pw), parity_level(sw)))
                        pvar_l.append(np.log(hit[2] + 1e-4))
                        hvar_l.append(np.log(hit[3] + 1e-4))
                        odba_l.append(np.log(hit[4]))
                        vs_l.append(abs(hit[5]))
                        dep_l.append(hit[6] / 1000.0)
                        btype_l.append(hit[7])

    return {
        "n_total": n_total,
        "n_unmatched": n_unmatched,
        "gaps": np.asarray(gaps_l, dtype=float),
        "p_lead": np.asarray(pl_l, dtype=float),
        "s_lead": np.asarray(sl_l, dtype=float),
        "p_trail": np.asarray(pt_l, dtype=float),
        "s_trail": np.asarray(st_l, dtype=float),
        "tags": np.asarray(tags_l),
        "days": np.asarray(days_l),
        "run_starts": np.asarray(rstarts_l, dtype=np.int64),
        "m_amp": np.asarray(m_amp_l, dtype=float),
        "covs": {
            "log_pitch_var": np.asarray(pvar_l, dtype=float),
            "log_head_var": np.asarray(hvar_l, dtype=float),
            "log_odba": np.asarray(odba_l, dtype=float),
            "abs_vspeed": np.asarray(vs_l, dtype=float),
            "depth_km": np.asarray(dep_l, dtype=float),
        },
        "buzztype": np.asarray(btype_l),
    }


def make_weights(days: np.ndarray, tags: np.ndarray, rstarts: np.ndarray, mask: np.ndarray) -> tuple[np.ndarray, list[str]]:
    idx = np.flatnonzero(mask)
    by_day = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for i in idx:
        by_day[str(days[i])][str(tags[i])][int(rstarts[i])].append(i)
    valid_days = sorted(
        d for d in by_day
        if sum(len(t) for t in by_day[d].values()) >= 10
        and sum(len(ii) for t in by_day[d].values() for ii in t.values()) >= 20
    )
    w = np.zeros(len(days), dtype=float)
    n_d = len(valid_days)
    for d in valid_days:
        tmap = by_day[d]
        n_t = len(tmap)
        for t, rmap in tmap.items():
            n_r = len(rmap)
            for rs, idxs in rmap.items():
                ww = 1.0 / (n_d * n_t * n_r * len(idxs))
                for i in idxs:
                    w[i] = ww
    return w, valid_days


def within_day_slope(y: np.ndarray, x: np.ndarray, days: np.ndarray, w_base: np.ndarray, seed: int = SEED) -> dict:
    ok = np.isfinite(y) & np.isfinite(x) & (w_base > 0)
    idx = np.flatnonzero(ok)
    w = w_base[idx]
    w = w / w.sum()
    yy = y[idx]
    xx = x[idx]
    dd = days[idx]
    u_days = sorted(set(dd.tolist()))
    xc = np.empty_like(xx)
    yc = np.empty_like(yy)
    d_sxx, d_sxy = [], []
    for d in u_days:
        m = dd == d
        wd = w[m] / w[m].sum()
        xm = float(np.dot(wd, xx[m]))
        ym = float(np.dot(wd, yy[m]))
        xc[m] = xx[m] - xm
        yc[m] = yy[m] - ym
        d_sxx.append(float(np.dot(w[m], xc[m] * xc[m])))
        d_sxy.append(float(np.dot(w[m], xc[m] * yc[m])))
    d_sxx = np.asarray(d_sxx, dtype=float)
    d_sxy = np.asarray(d_sxy, dtype=float)
    beta = float(d_sxy.sum() / d_sxx.sum())

    # 2,000 day-cluster bootstraps
    ch = np.random.default_rng(seed).integers(len(u_days), size=(N_BOOT, len(u_days)))
    bs = d_sxy[ch].sum(axis=1) / np.maximum(d_sxx[ch].sum(axis=1), 1e-20)
    lo, hi = np.percentile(bs, [2.5, 97.5])
    p_2s = min(1.0, float(2.0 * min(np.mean(bs >= 0), np.mean(bs <= 0))))

    # LOYO & LODO
    lodo = (d_sxy.sum() - d_sxy) / np.maximum(d_sxx.sum() - d_sxx, 1e-20)
    years = sorted({d[:4] for d in u_days})
    y_sxx = np.array([d_sxx[[d.startswith(yr) for d in u_days]].sum() for yr in years])
    y_sxy = np.array([d_sxy[[d.startswith(yr) for d in u_days]].sum() for yr in years])
    loyo = (y_sxy.sum() - y_sxy) / np.maximum(y_sxx.sum() - y_sxx, 1e-20)
    return {
        "n_windows": int(len(idx)),
        "n_days": int(len(u_days)),
        "n_years": int(len(years)),
        "beta": beta,
        "day_ci95": [float(lo), float(hi)],
        "p_boot_2s": p_2s,
        "loyo_range": [float(loyo.min()), float(loyo.max())],
        "lodo_range": [float(lodo.min()), float(lodo.max())],
    }


def analyze_group(ds: dict, gmask: np.ndarray) -> dict:
    idx = np.flatnonzero(gmask)
    gaps = ds["gaps"][idx]
    tags = ds["tags"][idx]
    days = ds["days"][idx]
    rstarts = ds["run_starts"][idx]
    m_amp = ds["m_amp"][idx]
    btype = ds["buzztype"][idx]
    covs = {k: v[idx] for k, v in ds["covs"].items()}

    nyq_raw, s2_raw = quad_nyquist_and_s2(gaps)
    rkeys = [(str(tags[i]), int(rstarts[i])) for i in range(len(idx))]
    adj_gaps, cv_diag = fit_predict_6x6_cv(
        gaps, ds["p_lead"][idx], ds["s_lead"][idx], ds["p_trail"][idx], ds["s_trail"][idx], rkeys
    )
    nyq_cv, _ = quad_nyquist_and_s2(adj_gaps)

    w_all, d_all = make_weights(days, tags, rstarts, np.ones(len(idx), dtype=bool))
    w_flat, d_flat = make_weights(days, tags, rstarts, m_amp <= 0.15)

    outcomes = {
        "nyquist_spike_raw": (nyq_raw, w_all),
        "nyquist_spike_cv6x6": (nyq_cv, w_all),
        "nyquist_spike_flat015": (nyq_raw, w_flat),
        "m_amp": (m_amp, w_all),
        "s2_raw": (s2_raw, w_all),
    }
    slopes = {}
    for oname, (y, w) in outcomes.items():
        slopes[oname] = {cname: within_day_slope(y, x, days, w) for cname, x in covs.items()}

    bt_means = {}
    for bt in BUZZTYPES:
        wb, db = make_weights(days, tags, rstarts, btype == bt)
        if not db:
            bt_means[bt] = {"n_windows": int(np.count_nonzero(btype == bt)), "n_days": 0}
            continue
        bt_means[bt] = {
            "n_windows": int(np.count_nonzero(wb > 0)),
            "n_days": int(len(db)),
            "nyquist_spike_raw": float(np.dot(wb, nyq_raw)),
            "nyquist_spike_cv6x6": float(np.dot(wb, nyq_cv)),
            "m_amp": float(np.dot(wb, m_amp)),
            "s2_raw": float(np.dot(wb, s2_raw)),
        }

    return {
        "n_windows": int(np.count_nonzero(w_all > 0)),
        "n_days": int(len(d_all)),
        "n_windows_flat015": int(np.count_nonzero(w_flat > 0)),
        "n_days_flat015": int(len(d_flat)),
        "means": {
            "nyquist_spike_raw": float(np.dot(w_all, nyq_raw)),
            "nyquist_spike_cv6x6": float(np.dot(w_all, nyq_cv)),
            "nyquist_spike_flat015": float(np.dot(w_flat, nyq_raw)),
            "m_amp": float(np.dot(w_all, m_amp)),
            "s2_raw": float(np.dot(w_all, s2_raw)),
        },
        "cv_diag": cv_diag,
        "slopes": slopes,
        "buzztype_means": bt_means,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sheet1", type=Path, required=True)
    parser.add_argument("--sheet2", type=Path, required=True)
    parser.add_argument("--sheet3", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    ds = read_matched_s243c(args.sheet1, args.sheet2, args.sheet3)
    all28 = analyze_group(ds, np.ones(len(ds["tags"]), dtype=bool))
    other24 = analyze_group(ds, ~np.isin(ds["tags"], list(ECHO_4)))

    # Frozen verdicts on ALL_28 log_pitch_var
    p_raw = all28["slopes"]["nyquist_spike_raw"]["log_pitch_var"]
    p_cv = all28["slopes"]["nyquist_spike_cv6x6"]["log_pitch_var"]
    p_fl = all28["slopes"]["nyquist_spike_flat015"]["log_pitch_var"]
    p_ma = all28["slopes"]["m_amp"]["log_pitch_var"]

    if p_raw["beta"] <= -0.05 and p_raw["day_ci95"][1] < 0 and p_raw["loyo_range"][1] < 0:
        verdict_a = "REPLICATES_CALM_GLIDE_NYQUIST"
    elif p_raw["beta"] >= 0.05 and p_raw["day_ci95"][0] > 0 and p_raw["loyo_range"][0] > 0:
        verdict_a = "OPPOSED_IN_NORWAY"
    else:
        verdict_a = "NOT_REPLICATED_IN_NORWAY"

    if verdict_a == "REPLICATES_CALM_GLIDE_NYQUIST":
        atten = 1.0 - (p_cv["beta"] / p_raw["beta"]) if p_raw["beta"] != 0 else 0.0
        fl_spans0 = p_fl["day_ci95"][0] <= 0 <= p_fl["day_ci95"][1]
        if p_ma["day_ci95"][1] < 0 and (atten >= 0.50 or fl_spans0):
            verdict_b = "AMPLITUDE_MEDIATED"
        elif p_cv["beta"] <= -0.05 and p_cv["day_ci95"][1] < 0 and p_fl["beta"] <= -0.03 and p_fl["day_ci95"][1] < 0:
            verdict_b = "AMPLITUDE_INDEPENDENT"
        else:
            verdict_b = "NOT_APPLICABLE_OR_MIXED"
    else:
        verdict_b = "NOT_APPLICABLE_OR_MIXED"

    out = {
        "verdict_axis_a": verdict_a,
        "verdict_axis_b": verdict_b,
        "n_total_windows": int(ds["n_total"]),
        "n_unmatched_windows": int(ds["n_unmatched"]),
        "checksums": {
            "Data_Sheet_1.ZIP": S101B_DIGEST,
            "data_sheet_2.zip": S243C_DIGESTS[0],
            "data_sheet_3.zip": S243C_DIGESTS[1],
        },
        "all28": all28,
        "other24": other24,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")

    print(f"VERDICT_A: {verdict_a} | VERDICT_B: {verdict_b} (matched {ds['n_total'] - ds['n_unmatched']}/{ds['n_total']})")
    for gname, g in (("ALL_28", all28), ("OTHER_24", other24)):
        print(f"=== {gname} n={g['n_windows']}/{g['n_days']}d flat={g['n_windows_flat015']}/{g['n_days_flat015']}d mean_nyq_raw={g['means']['nyquist_spike_raw']:+.5f} cv={g['means']['nyquist_spike_cv6x6']:+.5f} flat={g['means']['nyquist_spike_flat015']:+.5f} m_amp={g['means']['m_amp']:.4f} ===")
        for cn in ("log_pitch_var", "log_head_var", "log_odba", "abs_vspeed", "depth_km"):
            r0 = g["slopes"]["nyquist_spike_raw"][cn]
            rc = g["slopes"]["nyquist_spike_cv6x6"][cn]
            rf = g["slopes"]["nyquist_spike_flat015"][cn]
            rm = g["slopes"]["m_amp"][cn]
            rs = g["slopes"]["s2_raw"][cn]
            print(f"  {cn:14s} raw={r0['beta']:+.4f} [{r0['day_ci95'][0]:+.4f},{r0['day_ci95'][1]:+.4f}] cv={rc['beta']:+.4f} [{rc['day_ci95'][0]:+.4f},{rc['day_ci95'][1]:+.4f}] flat={rf['beta']:+.4f} [{rf['day_ci95'][0]:+.4f},{rf['day_ci95'][1]:+.4f}] mamp={rm['beta']:+.4f} [{rm['day_ci95'][0]:+.4f},{rm['day_ci95'][1]:+.4f}] s2={rs['beta']:+.4f}")


if __name__ == "__main__":
    main()
