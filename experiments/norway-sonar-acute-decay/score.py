#!/usr/bin/env python3
"""Test whether Norway's ascent click-gap asymmetry shows a transient acute
spike on the first qualifying post-SON dive (and straddling dives) that decays
over subsequent hours, using #3146-screened S2648R archive dtab dive boundaries.

Implements experiments/norway-sonar-acute-decay/plan.md verbatim.
Never executes R code; reads only primitive XDR vectors from S2648R.
Unmarked detection gaps are labeled 'unmarked' (not 'pure silence').
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import math
import struct
from collections import defaultdict
from pathlib import Path

import numpy as np

SHA_CLALL = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
SHA_S2648R = "22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9"
CATS = ("buzz", "sc_coda", "rc_omit", "unmarked")
PSEUDO_FRAC = 0.394
SEED = 20261226
N_FLIPS = 10000
N_BOOT = 2000


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def merge_intervals(intervals: list[tuple[float, float]]) -> list[tuple[float, float]]:
    if not intervals:
        return []
    pts = sorted(intervals)
    out = [pts[0]]
    for s, e in pts[1:]:
        ps, pe = out[-1]
        if s <= pe:
            if e > pe:
                out[-1] = (ps, e)
        else:
            out.append((s, e))
    return out


def overlap_fraction(merged: list[tuple[float, float]], a: float, b: float) -> float:
    dur = b - a
    if dur <= 0.0 or not merged:
        return 0.0
    total = 0.0
    for s, e in merged:
        if e <= a:
            continue
        if s >= b:
            break
        ov_s = a if a > s else s
        ov_e = b if b < e else e
        if ov_e > ov_s:
            total += ov_e - ov_s
    return total / dur


def overlaps_padded(merged: list[tuple[float, float]], a: float, b: float, tol: float) -> bool:
    if not merged:
        return False
    lo_t = a - tol
    hi_t = b + tol
    lo, hi = 0, len(merged)
    while lo < hi:
        mid = (lo + hi) // 2
        if merged[mid][1] < lo_t:
            lo = mid + 1
        else:
            hi = mid
    return lo < len(merged) and merged[lo][0] <= hi_t


def classify_gap(
    a: float,
    b: float,
    buzz_m: list[tuple[float, float]],
    sc_coda_m: list[tuple[float, float]],
    rc_m: list[tuple[float, float]],
    tol: float = 1.0,
) -> str:
    if overlaps_padded(buzz_m, a, b, tol):
        return "buzz"
    if overlaps_padded(sc_coda_m, a, b, tol):
        return "sc_coda"
    if overlap_fraction(rc_m, a, b) >= 0.50:
        return "rc_omit"
    return "unmarked"


def load_s2648r(path: Path) -> dict:
    if sha256_file(path) != SHA_S2648R:
        raise ValueError(f"SHA-256 mismatch for {path.name}")
    with gzip.open(path) as stream:

        def read_vec(pos: int, count: int, string: bool = False) -> np.ndarray:
            stream.seek(pos)
            kind, n = struct.unpack(">II", stream.read(8))
            if n != count or (kind & 255) != (16 if string else 14):
                raise ValueError(f"Unexpected XDR vector at {pos}")
            if string:
                rows = np.frombuffer(stream.read(17 * n), dtype=[("header", ">u8"), ("tag", "S9")])
                if not np.all(rows["header"] == 0x4000900000009):
                    raise ValueError("Unexpected deployment name header")
                return rows["tag"].astype(str)
            return np.frombuffer(stream.read(8 * n), dtype=">f8").astype(float)

        utc = read_vec(177151536, 37301)
        mt = read_vec(177450028, 37301, True)
        tm = read_vec(178084153, 37301)
        depth = read_vec(179277817, 37301)
        dt = read_vec(684560665, 1099, True)
        dives = np.column_stack(
            [read_vec(p, 1099) for p in (684588156, 684596956, 684690612, 684699488)]
        )

        base = 527381899
        stream.seek(base)
        data = stream.read(534988661 - base + 1024)

    assert struct.unpack_from(">II", data) == (0x313, 17)
    n_ev = 53567

    def strings(pos: int, count: int) -> list[str]:
        out = []
        for _ in range(count):
            flag, size = struct.unpack_from(">Ii", data, pos)
            assert (flag & 255) == 9 and -1 <= size < 65536
            pos += 8
            out.append((data[pos : pos + size] if size >= 0 else b"").decode("utf-8", "replace"))
            pos += max(size, 0)
        return out

    def ev_vec(start: int, dtype: str) -> np.ndarray:
        pos = start - base
        assert struct.unpack_from(">I", data, pos + 4)[0] == n_ev
        return np.frombuffer(data, dtype, count=n_ev, offset=pos + 8)

    levels = data.index(struct.pack(">II", 16, 44), 16 + 4 * n_ev, 527596981 - base)
    atags = strings(levels + 8, 44)
    ids = ev_vec(527381907, ">i4")
    t = ev_vec(527596981, ">f8")
    dur = ev_vec(528454145, ">f8")
    labels = strings(528882689 - base + 8, n_ev)

    raw = {tg: {"buzz": [], "sc_coda": [], "rc": [], "son_ev": []} for tg in atags}
    for idx, tv, dv, lb in zip(ids, t, dur, labels):
        tg = atags[int(idx) - 1]
        tv_f = float(tv)
        if not math.isfinite(tv_f):
            continue
        dv_f = float(dv)
        pos_dur = dv_f if math.isfinite(dv_f) and dv_f > 0.0 else 0.0
        end_f = tv_f + pos_dur
        if lb in ("BUZZ", "BUZZ?"):
            raw[tg]["buzz"].append((tv_f, end_f))
        elif lb in ("SC", "CODA"):
            raw[tg]["sc_coda"].append((tv_f, end_f))
        elif lb == "RC" and pos_dur > 0.0:
            raw[tg]["rc"].append((tv_f, end_f))
        elif lb == "SON":
            raw[tg]["son_ev"].append((tv_f, pos_dur))

    events = {}
    for tg, d in raw.items():
        sev = sorted(d["son_ev"], key=lambda x: x[0])
        events[tg] = {
            "buzz": merge_intervals(d["buzz"]),
            "sc_coda": merge_intervals(d["sc_coda"]),
            "rc": merge_intervals(d["rc"]),
            "son_starts": [x[0] for x in sev],
            "son_durs": [x[1] for x in sev],
            "first_son": sev[0][0] if sev else math.inf,
        }
    tables = {
        str(k): (dives[dt == k], np.column_stack((tm, depth, utc))[mt == k])
        for k in np.unique(dt)
    }
    return {"events": events, "tables": tables, "dt_tags": set(tables.keys())}


def load_clall(path: Path) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    if sha256_file(path) != SHA_CLALL:
        raise ValueError(f"SHA-256 mismatch for {path.name}")
    raw: dict[str, list[tuple[float, float]]] = defaultdict(list)
    with path.open("r", encoding="utf-8") as f:
        next(f)
        for line in f:
            parts = line.split()
            if len(parts) < 4 or "NA" in (parts[1], parts[3]):
                continue
            tv, zv = float(parts[1]), float(parts[3])
            if math.isfinite(tv) and math.isfinite(zv):
                raw[parts[2].strip('"')].append((tv, zv))
    out = {}
    for tg, pts in raw.items():
        arr = np.asarray(pts, dtype=float)
        order = np.argsort(arr[:, 0], kind="stable")
        out[tg] = (arr[order, 0], arr[order, 1])
    return out


def clock_check(t: np.ndarray, z: np.ndarray, minutes: np.ndarray) -> tuple[int, float, float]:
    u, dz = minutes[:, :2].T
    j = np.searchsorted(t, u)
    left = np.maximum(0, j - 1)
    right = np.minimum(len(t) - 1, j)
    nearest = np.where(np.abs(t[left] - u) <= np.abs(t[right] - u), left, right)
    ok = np.isfinite(dz) & (np.abs(t[nearest] - u) <= 1.0)
    err = np.abs(z[nearest[ok]] - dz[ok])
    if len(err) == 0:
        return 0, math.inf, math.inf
    med, p90 = np.percentile(err, [50, 90])
    return int(len(err)), float(med), float(p90)


def screen_tag(
    tag: str,
    records: tuple[np.ndarray, np.ndarray] | None,
    dives: np.ndarray,
    minutes: np.ndarray,
) -> str | None:
    if len(minutes) == 0:
        return "missing minutes"
    if records is None or len(records[0]) == 0:
        return "missing clicks"
    if tag == "sw19_243a":
        return "duplicate"
    start, end, a, b = dives.T
    if not np.isfinite(dives).all() or np.any(start >= end) or np.any(end[:-1] > start[1:]):
        return "invalid dives"
    offset = float(np.median(minutes[:, 2] - minutes[:, 0]))
    if not np.all(np.abs(np.r_[a - start, b - end] - offset) <= 0.1):
        return "UTC"
    n, med, p90 = clock_check(records[0], records[1], minutes)
    if n < 100 or med > 1.0 or p90 > 3.0:
        return "depth agreement"
    return None


def score_dive(td: np.ndarray, zd: np.ndarray, ev: dict | None = None) -> dict | None:
    if len(td) == 0:
        return None
    mz = float(np.max(zd))
    if mz < 200.0:
        return None
    im = int(np.argmax(zd))
    hi = 0.75 * mz
    legs = []
    for st, sz in ((td[: im + 1], zd[: im + 1]), (td[im:], zd[im:])):
        m = sz <= hi
        v = m[:-1] & m[1:]
        dt = np.diff(st)
        denom = float(np.sum(dt[v]))
        if int(np.sum(m)) < 20 or denom < 60.0:
            return None
        gap_idx = np.flatnonzero(v & (dt > 2.50))
        pf = float(np.sum(dt[gap_idx])) / denom
        cats = {c: 0.0 for c in CATS}
        if ev is not None:
            for k in gap_idx:
                c = classify_gap(float(st[k]), float(st[k + 1]), ev["buzz"], ev["sc_coda"], ev["rc"])
                cats[c] += float(dt[k]) / denom
        legs.append((pf, cats))

    res = {
        "t0": float(td[0]),
        "t1": float(td[-1]),
        "t_mid": 0.5 * (float(td[0]) + float(td[-1])),
        "max_z": mz,
        "pf_desc": legs[0][0],
        "pf_asc": legs[1][0],
        "d_total": legs[1][0] - legs[0][0],
    }
    if ev is not None:
        for c in CATS:
            res[f"d_{c}"] = legs[1][1][c] - legs[0][1][c]
    return res


def cumulative_son_before(son_starts: list[float], son_durs: list[float], t_cut: float) -> tuple[int, float]:
    n = 0
    dur = 0.0
    for st, dv in zip(son_starts, son_durs):
        if st < t_cut:
            n += 1
            dur += dv
        else:
            break
    return n, dur


def partition_dives(dives: list[dict], cutoff: float) -> tuple[list[dict], list[dict], list[dict]]:
    ordered = sorted(dives, key=lambda d: (d["t0"], d["t1"]))
    pre = [d for d in ordered if d["t1"] < cutoff]
    post = [d for d in ordered if d["t0"] >= cutoff]
    strad = [d for d in ordered if d["t0"] < cutoff <= d["t1"]]
    return pre, post, strad


def pseudo_cutoff(dives: list[dict], frac: float = PSEUDO_FRAC) -> float:
    ordered = sorted(dives, key=lambda d: (d["t0"], d["t1"]))
    return ordered[0]["t_mid"] + frac * (ordered[-1]["t_mid"] - ordered[0]["t_mid"])


def sign_flip_p(vals: np.ndarray, rng: np.random.Generator) -> float:
    n = len(vals)
    if n == 0:
        return math.nan
    obs = abs(float(np.mean(vals)))
    if n <= 16:
        idx = np.arange(1 << n, dtype=np.uint32)[:, None]
        signs = np.where((idx >> np.arange(n, dtype=np.uint32)) & 1, 1.0, -1.0)
        means = np.abs(signs @ vals) / n
        return float(np.mean(means >= obs - 1e-15))
    signs = rng.choice((-1.0, 1.0), size=(N_FLIPS, n))
    means = np.abs(signs @ vals) / n
    return float((np.sum(means >= obs - 1e-15) + 1) / (N_FLIPS + 1))


def summarize(vals_by_key: dict[str, float], rng: np.random.Generator) -> dict:
    keys = sorted(vals_by_key.keys())
    vals = np.array([vals_by_key[k] for k in keys], dtype=float)
    n = len(vals)
    if n == 0:
        return {"n": 0}
    boot = rng.choice(vals, size=(N_BOOT, n), replace=True).mean(axis=1)
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return {
        "n": n,
        "mean": float(np.mean(vals)),
        "median": float(np.median(vals)),
        "pos": int(np.sum(vals > 0.0)),
        "neg": int(np.sum(vals < 0.0)),
        "ci95": [float(lo), float(hi)],
        "p_flip": sign_flip_p(vals, rng),
    }


def cluster_by_date(vals_by_tag: dict[str, float]) -> dict[str, float]:
    groups: dict[str, list[float]] = defaultdict(list)
    for k, v in vals_by_tag.items():
        groups[k[:8]].append(v)
    return {d: float(np.mean(vs)) for d, vs in sorted(groups.items())}


def tag_fe_ols(tag_dives: dict[str, list[dict]], cols: list[str], y_col: str = "d_total") -> np.ndarray | None:
    ys, xs = [], []
    for tg in sorted(tag_dives.keys()):
        ds = tag_dives[tg]
        if len(ds) < 2:
            continue
        yv = np.array([d[y_col] for d in ds], dtype=float)
        xv = np.column_stack([np.array([d[c] for d in ds], dtype=float) for c in cols])
        ys.append(yv - yv.mean())
        xs.append(xv - xv.mean(axis=0))
    if not ys:
        return None
    Y = np.concatenate(ys)
    X = np.vstack(xs)
    if X.shape[0] <= X.shape[1] or np.linalg.matrix_rank(X) < X.shape[1]:
        return None
    beta, *_ = np.linalg.lstsq(X, Y, rcond=None)
    return beta


def tag_fe_with_boot(
    tag_dives: dict[str, list[dict]],
    cols: list[str],
    rng: np.random.Generator,
    y_col: str = "d_total",
) -> dict:
    keys = sorted(k for k, ds in tag_dives.items() if len(ds) >= 2)
    beta = tag_fe_ols({k: tag_dives[k] for k in keys}, cols, y_col=y_col)
    if beta is None:
        return {"ok": False, "n_tags": len(keys)}
    centered = {}
    for k in keys:
        ds = tag_dives[k]
        yv = np.array([d[y_col] for d in ds], dtype=float)
        xv = np.column_stack([np.array([d[c] for d in ds], dtype=float) for c in cols])
        centered[k] = (yv - yv.mean(), xv - xv.mean(axis=0))
    boots = []
    for _ in range(N_BOOT):
        pick = rng.integers(0, len(keys), size=len(keys))
        X = np.vstack([centered[keys[i]][1] for i in pick])
        Y = np.concatenate([centered[keys[i]][0] for i in pick])
        if np.linalg.matrix_rank(X) < len(cols):
            continue
        b, *_ = np.linalg.lstsq(X, Y, rcond=None)
        boots.append(b)
    arr = np.asarray(boots, dtype=float)
    out = {
        "ok": True,
        "n_tags": len(keys),
        "n_dives": int(sum(len(tag_dives[k]) for k in keys)),
        "coefs": {},
    }
    for j, c in enumerate(cols):
        lo, hi = np.percentile(arr[:, j], [2.5, 97.5])
        out["coefs"][c] = {
            "est": float(beta[j]),
            "ci95": [float(lo), float(hi)],
            "boot_p_two_sided": float(
                2.0 * min(np.mean(arr[:, j] <= 0.0), np.mean(arr[:, j] >= 0.0))
            ),
        }
    return out


def analyze_cohort(
    tag_list: list[str],
    tables: dict,
    events: dict,
    clicks: dict,
    rng: np.random.Generator,
) -> dict:
    d_first = {}
    d_first_asc = {}
    d_first_desc = {}
    d_first_cats = {c: {} for c in CATS}
    d_first_minus_later = {}
    d_strad = {}
    d_bins = {"[0,2)h": {}, "[2,6)h": {}, ">=6h": {}}
    bin_dive_counts = {"[0,2)h": 0, "[2,6)h": 0, ">=6h": 0}
    post_only_dose = {}
    fe_indicator = {}
    per_tag = {}

    for tg in sorted(tag_list):
        if tg not in events or tg not in clicks or tg == "sw19_243a":
            continue
        ev = events[tg]
        fs = ev["first_son"]
        if math.isinf(fs):
            continue
        t, z = clicks[tg]
        ds = []
        for s0, e0 in sorted(tables[tg][0][:, :2].tolist()):
            if not (math.isfinite(s0) and math.isfinite(e0)):
                continue
            i0, i1 = np.searchsorted(t, [s0, e0])
            d = score_dive(t[i0:i1], z[i0:i1], ev=ev)
            if d is not None:
                ds.append(d)
        if not ds:
            continue
        pre, post, strad = partition_dives(ds, fs)
        if not (pre and post):
            continue

        pre_mean = float(np.mean([d["d_total"] for d in pre]))
        pre_asc = float(np.mean([d["pf_asc"] for d in pre]))
        pre_desc = float(np.mean([d["pf_desc"] for d in pre]))
        p0 = post[0]
        d_first[tg] = p0["d_total"] - pre_mean
        d_first_asc[tg] = p0["pf_asc"] - pre_asc
        d_first_desc[tg] = p0["pf_desc"] - pre_desc
        for c in CATS:
            pre_c = float(np.mean([d[f"d_{c}"] for d in pre]))
            d_first_cats[c][tg] = p0[f"d_{c}"] - pre_c

        if len(post) >= 2:
            later_mean = float(np.mean([d["d_total"] for d in post[1:]]))
            d_first_minus_later[tg] = p0["d_total"] - later_mean
            rows_p = []
            for d in post:
                n_s, dur_s = cumulative_son_before(ev["son_starts"], ev["son_durs"], d["t0"])
                rows_p.append(
                    {
                        "d_total": d["d_total"],
                        "post_hr": (d["t_mid"] - fs) / 3600.0,
                        "log_n_son": math.log1p(n_s),
                        "log_dur_son": math.log1p(dur_s),
                    }
                )
            post_only_dose[tg] = rows_p

        if strad:
            d_strad[tg] = float(np.mean([d["d_total"] for d in strad])) - pre_mean

        b_vals = {"[0,2)h": [], "[2,6)h": [], ">=6h": []}
        for d in post:
            ph = (d["t_mid"] - fs) / 3600.0
            if ph < 2.0:
                b_vals["[0,2)h"].append(d["d_total"])
            elif ph < 6.0:
                b_vals["[2,6)h"].append(d["d_total"])
            else:
                b_vals[">=6h"].append(d["d_total"])
        for bk, vs in b_vals.items():
            if vs:
                d_bins[bk][tg] = float(np.mean(vs)) - pre_mean
                bin_dive_counts[bk] += len(vs)

        t_ref = ds[0]["t_mid"]
        fe_rows = []
        for d in pre:
            fe_rows.append(
                {"d_total": d["d_total"], "is_first": 0.0, "is_later": 0.0, "t_hours": (d["t_mid"] - t_ref) / 3600.0}
            )
        for j, d in enumerate(post):
            fe_rows.append(
                {
                    "d_total": d["d_total"],
                    "is_first": 1.0 if j == 0 else 0.0,
                    "is_later": 1.0 if j >= 1 else 0.0,
                    "t_hours": (d["t_mid"] - t_ref) / 3600.0,
                }
            )
        fe_indicator[tg] = fe_rows
        per_tag[tg] = {
            "n_pre": len(pre),
            "n_post": len(post),
            "n_strad": len(strad),
            "first_post_hr": float((p0["t_mid"] - fs) / 3600.0),
            "pre_mean": pre_mean,
            "first_post_d": p0["d_total"],
            "delta_first_post": d_first[tg],
            "delta_first_minus_later": d_first_minus_later.get(tg),
            "delta_strad": d_strad.get(tg),
        }

    # Leave-one-date-out
    dates = sorted({k[:8] for k in d_first})
    lodo_first = [float(np.mean([v for k, v in d_first.items() if k[:8] != dd])) for dd in dates]
    lodo_fml = [
        float(np.mean([v for k, v in d_first_minus_later.items() if k[:8] != dd]))
        for dd in sorted({k[:8] for k in d_first_minus_later})
    ]

    return {
        "n_tags": len(d_first),
        "n_dates_tg8": len(dates),
        "delta_first_post_tag": summarize(d_first, rng),
        "delta_first_post_date_tg8": summarize(cluster_by_date(d_first), rng),
        "delta_first_asc_tag": summarize(d_first_asc, rng),
        "delta_first_desc_tag": summarize(d_first_desc, rng),
        "delta_first_cats_tag": {c: summarize(d_first_cats[c], rng) for c in CATS},
        "delta_first_minus_later_tag": summarize(d_first_minus_later, rng),
        "delta_first_minus_later_date_tg8": summarize(cluster_by_date(d_first_minus_later), rng),
        "g1_delta_strad_tag": summarize(d_strad, rng),
        "g2_bins_vs_pre": {
            bk: {"n_dives": bin_dive_counts[bk], **summarize(d_bins[bk], rng)} for bk in ("[0,2)h", "[2,6)h", ">=6h")
        },
        "g4_dose_post_only_n_son": tag_fe_with_boot(post_only_dose, ["log_n_son", "post_hr"], rng),
        "g4_dose_post_only_dur_son": tag_fe_with_boot(post_only_dose, ["log_dur_son", "post_hr"], rng),
        "g5_fe_indicator": tag_fe_with_boot(fe_indicator, ["is_first", "is_later", "t_hours"], rng),
        "g5_lodo_first_range": [min(lodo_first), max(lodo_first)],
        "g5_lodo_fml_range": [min(lodo_fml), max(lodo_fml)],
        "per_tag": per_tag,
    }


def pseudo_exposure_placebo(dives_by_tag: dict[str, list[dict]], rng: np.random.Generator) -> dict:
    d_first = {}
    d_fml = {}
    for tg, ds in sorted(dives_by_tag.items()):
        if len(ds) < 2:
            continue
        cut = pseudo_cutoff(ds, PSEUDO_FRAC)
        pre, post, _ = partition_dives(ds, cut)
        if pre and post:
            pre_m = float(np.mean([d["d_total"] for d in pre]))
            d_first[tg] = post[0]["d_total"] - pre_m
            if len(post) >= 2:
                d_fml[tg] = post[0]["d_total"] - float(np.mean([d["d_total"] for d in post[1:]]))
    return {
        "pseudo_frac": PSEUDO_FRAC,
        "delta_pseudo_first_tag": summarize(d_first, rng),
        "delta_pseudo_first_date_tg8": summarize(cluster_by_date(d_first), rng),
        "delta_pseudo_first_minus_later_tag": summarize(d_fml, rng),
    }


def compute_verdict(primary: dict, b_pseudo: dict) -> str:
    df = primary["delta_first_post_tag"]
    dfd = primary["delta_first_post_date_tg8"]
    fml = primary["delta_first_minus_later_tag"]
    bp = b_pseudo["delta_pseudo_first_tag"]
    bp_pos = bp["n"] > 0 and bp["mean"] >= 0.05 and bp["p_flip"] <= 0.05
    if (
        df["mean"] >= 0.05
        and df["p_flip"] <= 0.01
        and dfd["p_flip"] <= 0.05
        and fml["mean"] >= 0.05
        and fml["p_flip"] <= 0.05
        and not bp_pos
    ):
        return "ACUTE_SONAR_SPIKE_DECAYS"
    if df["mean"] < 0.05 or df["p_flip"] > 0.05:
        return "NO_ACUTE_SONAR_SPIKE"
    return "MIXED_OR_INCONCLUSIVE"


def run_all(clall_path: Path, s2648r_path: Path) -> dict:
    rng = np.random.default_rng(SEED)
    s2648 = load_s2648r(s2648r_path)
    clicks = load_clall(clall_path)
    tables = s2648["tables"]
    events = s2648["events"]
    dt_tags = s2648["dt_tags"]

    passed = []
    rejected = {}
    for tg in sorted(dt_tags):
        dv, mn = tables[tg]
        reason = screen_tag(tg, clicks.get(tg), dv, mn)
        if reason is not None:
            rejected[tg] = reason
        else:
            passed.append(tg)

    primary = analyze_cohort(passed, tables, events, clicks, rng)
    unscreened = analyze_cohort(sorted(dt_tags - {"sw19_243a"}), tables, events, clicks, rng)

    # Arm B pseudo-SON (screened no-SON Norwegian tags)
    b_dives = {}
    for tg in passed:
        if tg not in events or tg not in clicks or not math.isinf(events[tg]["first_son"]):
            continue
        t, z = clicks[tg]
        ds = []
        for s0, e0 in sorted(tables[tg][0][:, :2].tolist()):
            i0, i1 = np.searchsorted(t, [s0, e0])
            d = score_dive(t[i0:i1], z[i0:i1], ev=events[tg])
            if d is not None:
                ds.append(d)
        if len(ds) >= 2:
            b_dives[tg] = ds
    b_pseudo = pseudo_exposure_placebo(b_dives, rng)

    # Arm A global pseudo-SON (non-S2648R S429C 600s segments)
    a_dives = {}
    for tg in sorted(clicks):
        if tg in dt_tags or tg in ("sw19_243a", "sw05_199a"):
            continue
        t, z = clicks[tg]
        splits = np.where(np.diff(t) > 600.0)[0] + 1
        ds = []
        for ix in np.split(np.arange(len(t)), splits):
            d = score_dive(t[ix], z[ix])
            if d is not None:
                ds.append(d)
        if len(ds) >= 2:
            a_dives[tg] = ds
    a_pseudo = pseudo_exposure_placebo(a_dives, rng)

    verdict = compute_verdict(primary, b_pseudo)
    return {
        "verdict": verdict,
        "checksums": {"clall.txt": SHA_CLALL, "experiment_clean.RData": SHA_S2648R},
        "screen_3146": {"passed": len(passed), "rejected": rejected},
        "primary_screened": primary,
        "g3_pseudo_norway_noson": b_pseudo,
        "g3_pseudo_global_s429c": a_pseudo,
        "g6_unscreened_archive": unscreened,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--clall", required=True, type=Path)
    ap.add_argument("--s2648r", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()
    res = run_all(args.clall, args.s2648r)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    p = res["primary_screened"]
    bp = res["g3_pseudo_norway_noson"]["delta_pseudo_first_tag"]
    ap_ = res["g3_pseudo_global_s429c"]["delta_pseudo_first_tag"]
    print(f"VERDICT: {res['verdict']}")
    print(
        f"first_post - pre ({p['n_tags']}t/{p['n_dates_tg8']}dates): "
        f"{p['delta_first_post_tag']['mean']*100:+.2f} pp "
        f"[{p['delta_first_post_tag']['ci95'][0]*100:+.2f}, {p['delta_first_post_tag']['ci95'][1]*100:+.2f}] "
        f"(pos={p['delta_first_post_tag']['pos']}, p_tag={p['delta_first_post_tag']['p_flip']:.4f}, "
        f"p_date={p['delta_first_post_date_tg8']['p_flip']:.4f})"
    )
    print(
        f"first_post - later ({p['delta_first_minus_later_tag']['n']}t): "
        f"{p['delta_first_minus_later_tag']['mean']*100:+.2f} pp "
        f"(p_tag={p['delta_first_minus_later_tag']['p_flip']:.4f})"
    )
    print(
        f"strad - pre ({p['g1_delta_strad_tag']['n']}t): "
        f"{p['g1_delta_strad_tag']['mean']*100:+.2f} pp "
        f"(p_tag={p['g1_delta_strad_tag']['p_flip']:.4f})"
    )
    print(
        f"pseudo no-SON ({bp['n']}t): {bp['mean']*100:+.2f} pp (p={bp['p_flip']:.4f}) | "
        f"pseudo global ({ap_['n']}t): {ap_['mean']*100:+.2f} pp (p={ap_['p_flip']:.4f})"
    )


if __name__ == "__main__":
    main()
