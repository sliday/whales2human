#!/usr/bin/env python3
"""Test whether deployment-time drift explains Norway's post-sonar ascent
click-gap asymmetry shift (S429C + S2648R, archive dtab boundaries per #3146).

Implements experiments/norway-sonar-time-placebo/plan.md verbatim.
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
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

SHA_CLALL = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
SHA_S2648R = "22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9"
CATS = ("buzz", "sc_coda", "rc_omit", "unmarked")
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

    raw = {tg: {"buzz": [], "sc_coda": [], "rc": [], "son_starts": []} for tg in atags}
    for idx, tv, dv, lb in zip(ids, t, dur, labels):
        tg = atags[int(idx) - 1]
        tv_f = float(tv)
        if not math.isfinite(tv_f):
            continue
        dv_f = float(dv)
        end_f = tv_f + (dv_f if math.isfinite(dv_f) and dv_f > 0.0 else 0.0)
        if lb in ("BUZZ", "BUZZ?"):
            raw[tg]["buzz"].append((tv_f, end_f))
        elif lb in ("SC", "CODA"):
            raw[tg]["sc_coda"].append((tv_f, end_f))
        elif lb == "RC" and math.isfinite(dv_f) and dv_f > 0.0:
            raw[tg]["rc"].append((tv_f, end_f))
        elif lb == "SON":
            raw[tg]["son_starts"].append(tv_f)

    events = {
        tg: {
            "buzz": merge_intervals(d["buzz"]),
            "sc_coda": merge_intervals(d["sc_coda"]),
            "rc": merge_intervals(d["rc"]),
            "first_son": min(d["son_starts"]) if d["son_starts"] else math.inf,
        }
        for tg, d in raw.items()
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
            if len(parts) < 4:
                continue
            if "NA" in (parts[1], parts[3]):
                continue
            tv = float(parts[1])
            zv = float(parts[3])
            if math.isfinite(tv) and math.isfinite(zv):
                raw[parts[2].strip('"')].append((tv, zv))
    out: dict[str, tuple[np.ndarray, np.ndarray]] = {}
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
) -> tuple[str | None, float | None]:
    if len(minutes) == 0:
        return "missing minutes", None
    if records is None or len(records[0]) == 0:
        return "missing clicks", None
    if tag == "sw19_243a":
        return "duplicate", None
    start, end, a, b = dives.T
    if not np.isfinite(dives).all() or np.any(start >= end) or np.any(end[:-1] > start[1:]):
        return "invalid dives", None
    offset = float(np.median(minutes[:, 2] - minutes[:, 0]))
    if not np.all(np.abs(np.r_[a - start, b - end] - offset) <= 0.1):
        return "UTC", None
    n, med, p90 = clock_check(records[0], records[1], minutes)
    if n < 100 or med > 1.0 or p90 > 3.0:
        return "depth agreement", None
    return None, offset


def score_dive(
    td: np.ndarray,
    zd: np.ndarray,
    ev: dict | None = None,
    utc_offset: float | None = None,
) -> dict | None:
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

    t_mid = 0.5 * (float(td[0]) + float(td[-1]))
    res = {
        "t0": float(td[0]),
        "t1": float(td[-1]),
        "t_mid": t_mid,
        "max_z": mz,
        "pf_desc": legs[0][0],
        "pf_asc": legs[1][0],
        "d_total": legs[1][0] - legs[0][0],
    }
    if ev is not None:
        for c in CATS:
            res[f"d_{c}"] = legs[1][1][c] - legs[0][1][c]
    if utc_offset is not None and math.isfinite(utc_offset):
        utc_mid = t_mid + utc_offset
        dt_u = datetime.fromtimestamp(utc_mid, tz=timezone.utc)
        res["hour_utc"] = dt_u.hour + dt_u.minute / 60.0 + dt_u.second / 3600.0
        res["utc_day"] = dt_u.strftime("%Y-%m-%d")
    return res


def balanced_halves(dives: list[dict]) -> tuple[list[dict], list[dict]]:
    ordered = sorted(dives, key=lambda d: (d["t0"], d["t1"]))
    n = len(ordered)
    half = n // 2
    return ordered[:half], ordered[n - half :]


def attach_t_hours(dives: list[dict]) -> list[dict]:
    if not dives:
        return []
    ordered = sorted(dives, key=lambda d: (d["t0"], d["t1"]))
    t_ref = ordered[0]["t_mid"]
    out = []
    for d in ordered:
        nd = dict(d)
        nd["t_hours"] = (d["t_mid"] - t_ref) / 3600.0
        out.append(nd)
    return out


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


def summarize_paired(vals_by_key: dict[str, float], rng: np.random.Generator) -> dict:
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


def cluster_by_date(vals_by_tag: dict[str, float], date_fn=lambda k: k[:8]) -> dict[str, float]:
    groups: dict[str, list[float]] = defaultdict(list)
    for k, v in vals_by_tag.items():
        groups[date_fn(k)].append(v)
    return {d: float(np.mean(vs)) for d, vs in sorted(groups.items())}


def tag_fe_ols(tag_dives: dict[str, list[dict]], cols: list[str], y_col: str = "d_total") -> np.ndarray | None:
    ys = []
    xs = []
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
        return {"n_tags": len(keys), "n_dives": sum(len(tag_dives[k]) for k in keys), "ok": False}
    # Pre-center each tag for fast tag-cluster bootstrap
    centered = {}
    for k in keys:
        ds = tag_dives[k]
        yv = np.array([d[y_col] for d in ds], dtype=float)
        xv = np.column_stack([np.array([d[c] for d in ds], dtype=float) for c in cols])
        centered[k] = (yv - yv.mean(), xv - xv.mean(axis=0))
    boots = []
    p = len(cols)
    for _ in range(N_BOOT):
        pick = rng.integers(0, len(keys), size=len(keys))
        X = np.vstack([centered[keys[i]][1] for i in pick])
        Y = np.concatenate([centered[keys[i]][0] for i in pick])
        if np.linalg.matrix_rank(X) < p:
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


def per_tag_slopes(tag_dives: dict[str, list[dict]], min_span_hr: float = 0.5) -> dict[str, float]:
    out = {}
    for tg, ds in sorted(tag_dives.items()):
        if len(ds) < 2:
            continue
        x = np.array([d["t_hours"] for d in ds], dtype=float)
        y = np.array([d["d_total"] for d in ds], dtype=float)
        if x.max() - x.min() < min_span_hr:
            continue
        xc = x - x.mean()
        denom = float(np.dot(xc, xc))
        if denom > 0.0:
            out[tg] = float(np.dot(xc, y - y.mean()) / denom)
    return out


def arm_a_region(tag: str) -> str:
    if tag.startswith("pm"):
        return "pm"
    yr = tag[:4]
    if yr in ("sw01", "sw02", "sw03"):
        return "sw01-sw03"
    if yr in ("sw14", "sw15", "sw16", "sw17"):
        return "sw14-sw17"
    if yr in ("sw18", "sw19", "sw20", "sw21"):
        return "sw18-sw21"
    return "other"


def segment_600s(t: np.ndarray, z: np.ndarray, ev: dict | None = None) -> list[dict]:
    splits = np.where(np.diff(t) > 600.0)[0] + 1
    out = []
    for idx in np.split(np.arange(len(t)), splits):
        d = score_dive(t[idx], z[idx], ev=ev)
        if d is not None:
            out.append(d)
    return attach_t_hours(out)


def archive_dives(
    t: np.ndarray,
    z: np.ndarray,
    dives_tbl: np.ndarray,
    ev: dict,
    utc_offset: float | None = None,
) -> list[dict]:
    out = []
    for s0, e0 in sorted(dives_tbl[:, :2].tolist()):
        if not (math.isfinite(s0) and math.isfinite(e0)):
            continue
        i0, i1 = np.searchsorted(t, [s0, e0])
        d = score_dive(t[i0:i1], z[i0:i1], ev=ev, utc_offset=utc_offset)
        if d is not None:
            out.append(d)
    return attach_t_hours(out)


def build_arm_c_result(
    paired_dives: dict[str, dict],
    rng: np.random.Generator,
    include_diel: bool = True,
    with_cats: bool = True,
) -> dict:
    delta_total = {}
    delta_asc = {}
    delta_desc = {}
    pre_mean = {}
    post_mean = {}
    delta_cats = {c: {} for c in CATS}
    fe_dives = {}
    pre_only = {}
    post_only = {}
    strad_total = 0
    for tg in sorted(paired_dives.keys()):
        rec = paired_dives[tg]
        pre = rec["pre"]
        post = rec["post"]
        strad_total += rec["n_strad"]
        pre_mean[tg] = float(np.mean([d["d_total"] for d in pre]))
        post_mean[tg] = float(np.mean([d["d_total"] for d in post]))
        delta_total[tg] = post_mean[tg] - pre_mean[tg]
        delta_asc[tg] = float(np.mean([d["pf_asc"] for d in post]) - np.mean([d["pf_asc"] for d in pre]))
        delta_desc[tg] = float(np.mean([d["pf_desc"] for d in post]) - np.mean([d["pf_desc"] for d in pre]))
        if with_cats:
            for c in CATS:
                delta_cats[c][tg] = float(
                    np.mean([d[f"d_{c}"] for d in post]) - np.mean([d[f"d_{c}"] for d in pre])
                )
        rows = []
        for d in pre:
            nd = dict(d)
            nd["is_post"] = 0.0
            if include_diel and "hour_utc" in d:
                ang = 2.0 * math.pi * d["hour_utc"] / 24.0
                nd["cos_h"] = math.cos(ang)
                nd["sin_h"] = math.sin(ang)
            rows.append(nd)
        for d in post:
            nd = dict(d)
            nd["is_post"] = 1.0
            if include_diel and "hour_utc" in d:
                ang = 2.0 * math.pi * d["hour_utc"] / 24.0
                nd["cos_h"] = math.cos(ang)
                nd["sin_h"] = math.sin(ang)
            rows.append(nd)
        fe_dives[tg] = rows
        if len(pre) >= 2:
            pre_only[tg] = [d for d in rows if d["is_post"] == 0.0]
        if len(post) >= 2:
            post_only[tg] = [d for d in rows if d["is_post"] == 1.0]

    res = {
        "n_tags": len(paired_dives),
        "n_dates_tg8": len({k[:8] for k in paired_dives}),
        "n_pre_dives": int(sum(len(v["pre"]) for v in paired_dives.values())),
        "n_post_dives": int(sum(len(v["post"]) for v in paired_dives.values())),
        "n_strad_excluded": int(strad_total),
        "pre_d_total": summarize_paired(pre_mean, rng),
        "post_d_total": summarize_paired(post_mean, rng),
        "delta_d_total_tag": summarize_paired(delta_total, rng),
        "delta_d_total_date_tg8": summarize_paired(cluster_by_date(delta_total), rng),
        "delta_pf_asc_tag": summarize_paired(delta_asc, rng),
        "delta_pf_desc_tag": summarize_paired(delta_desc, rng),
        "fe_step_time": tag_fe_with_boot(fe_dives, ["is_post", "t_hours"], rng),
        "g2_fe_pre_only": tag_fe_with_boot(pre_only, ["t_hours"], rng),
        "g2_fe_post_only": tag_fe_with_boot(post_only, ["t_hours"], rng),
        "per_tag": {
            tg: {
                "n_pre": len(paired_dives[tg]["pre"]),
                "n_post": len(paired_dives[tg]["post"]),
                "n_strad": paired_dives[tg]["n_strad"],
                "pre_d_total": pre_mean[tg],
                "post_d_total": post_mean[tg],
                "delta_d_total": delta_total[tg],
                "t_span_hr": float(
                    max(d["t_hours"] for d in fe_dives[tg]) - min(d["t_hours"] for d in fe_dives[tg])
                ),
            }
            for tg in sorted(paired_dives.keys())
        },
    }
    if with_cats:
        res["delta_cats_tag"] = {c: summarize_paired(delta_cats[c], rng) for c in CATS}
        res["delta_cats_date_tg8"] = {
            c: summarize_paired(cluster_by_date(delta_cats[c]), rng) for c in CATS
        }
    if include_diel and all("cos_h" in d for ds in fe_dives.values() for d in ds):
        res["g1_fe_step_time_diel"] = tag_fe_with_boot(
            fe_dives, ["is_post", "t_hours", "cos_h", "sin_h"], rng
        )
        # UTC start-day clustering (using first dive utc_day)
        utc_days = {tg: sorted(d["utc_day"] for d in ds)[0] for tg, ds in fe_dives.items()}
        res["delta_d_total_utc_day"] = summarize_paired(
            cluster_by_date(delta_total, date_fn=lambda k: utc_days[k]), rng
        )
    # Leave-one-date-out (tg[:8])
    dates = sorted({k[:8] for k in paired_dives})
    lodo_deltas = []
    lodo_steps = []
    for drop_d in dates:
        sub_k = [k for k in sorted(paired_dives) if k[:8] != drop_d]
        lodo_deltas.append((drop_d, float(np.mean([delta_total[k] for k in sub_k]))))
        b = tag_fe_ols({k: fe_dives[k] for k in sub_k}, ["is_post", "t_hours"])
        lodo_steps.append((drop_d, float(b[0]) if b is not None else math.nan))
    res["g5_lodo_delta_range"] = [
        min(v for _, v in lodo_deltas),
        max(v for _, v in lodo_deltas),
    ]
    res["g5_lodo_beta_step_range"] = [
        min(v for _, v in lodo_steps),
        max(v for _, v in lodo_steps),
    ]
    return res


def compute_verdict(arm_a: dict, arm_b: dict, arm_c: dict) -> str:
    a_d = arm_a["delta_late_minus_early_tag"]
    b_d = arm_b["delta_late_minus_early_tag"]
    c_d = arm_c["delta_d_total_tag"]
    c_date = arm_c["delta_d_total_date_tg8"]
    fe = arm_c["fe_step_time"]
    b_step = fe["coefs"]["is_post"]
    b_time = fe["coefs"]["t_hours"]

    placebo_pos = (a_d["mean"] >= 0.05 and a_d["p_flip"] <= 0.05) or (
        b_d["mean"] >= 0.05 and b_d["p_flip"] <= 0.05
    )
    if placebo_pos and (
        b_step["est"] < 0.05
        or (b_step["ci95"][0] <= 0.0 <= b_step["ci95"][1] and b_time["ci95"][0] > 0.0)
    ):
        return "TIME_DRIFT_EXPLAINS"
    if (
        c_d["mean"] >= 0.05
        and c_d["p_flip"] <= 0.01
        and c_date["p_flip"] <= 0.05
        and b_step["est"] >= 0.05
        and b_step["ci95"][0] > 0.0
        and not placebo_pos
    ):
        return "SONAR_SHIFT_BEYOND_TIME"
    if c_d["mean"] < 0.05 or c_d["p_flip"] > 0.05:
        return "NO_ARCHIVE_SONAR_EFFECT"
    return "MIXED_OR_INCONCLUSIVE"


def run_all(clall_path: Path, s2648r_path: Path) -> dict:
    rng = np.random.default_rng(SEED)
    s2648 = load_s2648r(s2648r_path)
    clicks = load_clall(clall_path)
    dt_tags = s2648["dt_tags"]
    events = s2648["events"]
    tables = s2648["tables"]

    # Arm A: non-S2648R S429C tags (600s segments, >= 2 qualifying dives)
    arm_a_dives: dict[str, list[dict]] = {}
    arm_a_delta: dict[str, float] = {}
    arm_a_early: dict[str, float] = {}
    arm_a_late: dict[str, float] = {}
    for tg in sorted(clicks.keys()):
        if tg in dt_tags or tg in ("sw19_243a", "sw05_199a"):
            continue
        ds = segment_600s(clicks[tg][0], clicks[tg][1])
        if len(ds) >= 2:
            arm_a_dives[tg] = ds
            e, l = balanced_halves(ds)
            arm_a_early[tg] = float(np.mean([d["d_total"] for d in e]))
            arm_a_late[tg] = float(np.mean([d["d_total"] for d in l]))
            arm_a_delta[tg] = arm_a_late[tg] - arm_a_early[tg]

    arm_a_slopes = per_tag_slopes(arm_a_dives)
    arm_a = {
        "n_tags": len(arm_a_dives),
        "n_dives": int(sum(len(ds) for ds in arm_a_dives.values())),
        "n_dates_tg8": len({k[:8] for k in arm_a_dives}),
        "median_span_hr": float(np.median([max(d["t_hours"] for d in ds) for ds in arm_a_dives.values()])),
        "early_d_total": summarize_paired(arm_a_early, rng),
        "late_d_total": summarize_paired(arm_a_late, rng),
        "delta_late_minus_early_tag": summarize_paired(arm_a_delta, rng),
        "delta_late_minus_early_date_tg8": summarize_paired(cluster_by_date(arm_a_delta), rng),
        "per_tag_slope_pp_hr": summarize_paired(arm_a_slopes, rng),
        "fe_time": tag_fe_with_boot(arm_a_dives, ["t_hours"], rng),
        "g6_by_region": {},
    }
    for reg in ("pm", "sw01-sw03", "sw14-sw17", "sw18-sw21", "other"):
        sub = {k: v for k, v in arm_a_delta.items() if arm_a_region(k) == reg}
        if sub:
            arm_a["g6_by_region"][reg] = summarize_paired(sub, rng)

    # #3146 screen on S2648R
    passed_tags = []
    rejected = {}
    offsets = {}
    for tg in sorted(dt_tags):
        dv, mn = tables[tg]
        reason, off = screen_tag(tg, clicks.get(tg), dv, mn)
        if reason is not None:
            rejected[tg] = reason
        else:
            passed_tags.append(tg)
            offsets[tg] = off

    # Helper to build Arm B and Arm C for a tag subset
    def build_norway(tag_list: list[str], use_diel: bool) -> tuple[dict, dict]:
        b_dives: dict[str, list[dict]] = {}
        b_early: dict[str, float] = {}
        b_late: dict[str, float] = {}
        b_delta: dict[str, float] = {}
        c_paired: dict[str, dict] = {}
        for tg in tag_list:
            if tg not in events or tg not in clicks or tg == "sw19_243a":
                continue
            off = offsets.get(tg) if use_diel else None
            ds = archive_dives(clicks[tg][0], clicks[tg][1], tables[tg][0], events[tg], utc_offset=off)
            fs = events[tg]["first_son"]
            if math.isinf(fs):
                if len(ds) >= 2:
                    if use_diel:
                        for d in ds:
                            ang = 2.0 * math.pi * d["hour_utc"] / 24.0
                            d["cos_h"] = math.cos(ang)
                            d["sin_h"] = math.sin(ang)
                    b_dives[tg] = ds
                    e, l = balanced_halves(ds)
                    b_early[tg] = float(np.mean([d["d_total"] for d in e]))
                    b_late[tg] = float(np.mean([d["d_total"] for d in l]))
                    b_delta[tg] = b_late[tg] - b_early[tg]
            else:
                pre = [d for d in ds if d["t1"] < fs]
                post = [d for d in ds if d["t0"] >= fs]
                strad = len(ds) - len(pre) - len(post)
                if pre and post:
                    c_paired[tg] = {"pre": pre, "post": post, "n_strad": strad}
        b_slopes = per_tag_slopes(b_dives)
        b_res = {
            "n_tags": len(b_dives),
            "n_dives": int(sum(len(ds) for ds in b_dives.values())),
            "n_dates_tg8": len({k[:8] for k in b_dives}),
            "early_d_total": summarize_paired(b_early, rng),
            "late_d_total": summarize_paired(b_late, rng),
            "delta_late_minus_early_tag": summarize_paired(b_delta, rng),
            "delta_late_minus_early_date_tg8": summarize_paired(cluster_by_date(b_delta), rng),
            "per_tag_slope_pp_hr": summarize_paired(b_slopes, rng),
            "fe_time": tag_fe_with_boot(b_dives, ["t_hours"], rng),
            "per_tag": {
                tg: {
                    "n_dives": len(b_dives[tg]),
                    "early_d_total": b_early[tg],
                    "late_d_total": b_late[tg],
                    "delta": b_delta[tg],
                    "t_span_hr": float(max(d["t_hours"] for d in b_dives[tg])),
                }
                for tg in sorted(b_dives.keys())
            },
        }
        if use_diel and b_dives:
            b_res["g1_fe_time_diel"] = tag_fe_with_boot(b_dives, ["t_hours", "cos_h", "sin_h"], rng)
        c_res = build_arm_c_result(c_paired, rng, include_diel=use_diel, with_cats=True)
        return b_res, c_res

    arm_b, arm_c = build_norway(passed_tags, use_diel=True)

    # G3: 600s segment continuity on S2648R (excl. sw19_243a, sw05_199a)
    g3_paired = {}
    for tg in sorted(events.keys()):
        if tg in ("sw19_243a", "sw05_199a") or tg not in clicks:
            continue
        fs = events[tg]["first_son"]
        if math.isinf(fs):
            continue
        ds = segment_600s(clicks[tg][0], clicks[tg][1], ev=events[tg])
        pre = [d for d in ds if d["t1"] < fs]
        post = [d for d in ds if d["t0"] >= fs]
        if pre and post:
            g3_paired[tg] = {"pre": pre, "post": post, "n_strad": len(ds) - len(pre) - len(post)}
    g3 = build_arm_c_result(g3_paired, rng, include_diel=False, with_cats=True)

    # G4: unscreened S2648R archive (excl. only duplicate sw19_243a)
    g4_b, g4_c = build_norway(sorted(dt_tags - {"sw19_243a"}), use_diel=False)

    verdict = compute_verdict(arm_a, arm_b, arm_c)
    return {
        "verdict": verdict,
        "checksums": {"clall.txt": SHA_CLALL, "experiment_clean.RData": SHA_S2648R},
        "screen_3146": {"passed": len(passed_tags), "rejected": rejected},
        "arm_a_global_placebo": arm_a,
        "arm_b_norway_noson": arm_b,
        "arm_c_norway_sonar_archive": arm_c,
        "g3_600s_continuity": g3,
        "g4_unscreened_archive": {"arm_b_noson": g4_b, "arm_c_sonar": g4_c},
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
    a = res["arm_a_global_placebo"]
    b = res["arm_b_norway_noson"]
    c = res["arm_c_norway_sonar_archive"]
    print(f"VERDICT: {res['verdict']}")
    print(
        f"Arm A (global non-S2648R, {a['n_tags']}t/{a['n_dives']}d/{a['n_dates_tg8']}dates): "
        f"late-early = {a['delta_late_minus_early_tag']['mean']*100:+.2f} pp "
        f"(p_tag={a['delta_late_minus_early_tag']['p_flip']:.4f}, "
        f"p_date={a['delta_late_minus_early_date_tg8']['p_flip']:.4f}), "
        f"FE t_hr = {a['fe_time']['coefs']['t_hours']['est']*100:+.3f} pp/hr "
        f"[{a['fe_time']['coefs']['t_hours']['ci95'][0]*100:+.3f}, {a['fe_time']['coefs']['t_hours']['ci95'][1]*100:+.3f}]"
    )
    print(
        f"Arm B (Norway no-SON archive, {b['n_tags']}t/{b['n_dives']}d/{b['n_dates_tg8']}dates): "
        f"late-early = {b['delta_late_minus_early_tag']['mean']*100:+.2f} pp "
        f"(p_tag={b['delta_late_minus_early_tag']['p_flip']:.4f}), "
        f"FE t_hr = {b['fe_time']['coefs']['t_hours']['est']*100:+.3f} pp/hr "
        f"[{b['fe_time']['coefs']['t_hours']['ci95'][0]*100:+.3f}, {b['fe_time']['coefs']['t_hours']['ci95'][1]*100:+.3f}]"
    )
    print(
        f"Arm C (Norway paired archive, {c['n_tags']}t/{c['n_pre_dives']}pre/{c['n_post_dives']}post, "
        f"{c['n_strad_excluded']} strad): "
        f"delta = {c['delta_d_total_tag']['mean']*100:+.2f} pp "
        f"(p_tag={c['delta_d_total_tag']['p_flip']:.4f}, "
        f"p_date={c['delta_d_total_date_tg8']['p_flip']:.4f}), "
        f"FE step = {c['fe_step_time']['coefs']['is_post']['est']*100:+.2f} pp "
        f"[{c['fe_step_time']['coefs']['is_post']['ci95'][0]*100:+.2f}, {c['fe_step_time']['coefs']['is_post']['ci95'][1]*100:+.2f}], "
        f"FE t_hr = {c['fe_step_time']['coefs']['t_hours']['est']*100:+.3f} pp/hr "
        f"[{c['fe_step_time']['coefs']['t_hours']['ci95'][0]*100:+.3f}, {c['fe_step_time']['coefs']['t_hours']['ci95'][1]*100:+.3f}]"
    )


if __name__ == "__main__":
    main()
