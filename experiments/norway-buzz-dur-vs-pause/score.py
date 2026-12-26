#!/usr/bin/env python3
"""Out-of-ocean Norwegian test (S2648R x S429C) of the opposing buzz-duration
(>5.0 s: faster) vs. post-buzz-pause (>3.0 s: slower) vertical-speed effects
discovered on Dominica DSWP (5c73f5760) and confirmed on Project CETI 2024
(a48f439f3).

Uses strictly pre-buzz vertical speed v_pre ([a - 15.0, a]) as primary outcome
to avoid across-buzz chord-speed attenuation.
Implements experiments/norway-buzz-dur-vs-pause/plan.md verbatim.
Never executes R code; reads only primitive XDR vectors from S2648R.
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
EXCLUDED = {"sw19_243a", "sw05_199a"}
SEED = 20261226


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_s2648r_buzzes(path: Path) -> tuple[dict[str, list[tuple[float, float, str]]], dict[str, float]]:
    if sha256_file(path) != SHA_S2648R:
        raise ValueError(f"SHA-256 mismatch for {path.name}")
    base = 527381899
    with gzip.open(path) as stream:
        stream.seek(base)
        data = stream.read(534988661 - base + 1024)
    assert struct.unpack_from(">II", data) == (0x313, 17)
    n = 53567

    def strings(pos: int, count: int) -> list[str]:
        out = []
        for _ in range(count):
            flag, size = struct.unpack_from(">Ii", data, pos)
            assert flag & 255 == 9 and -1 <= size < 65536
            pos += 8
            out.append((data[pos : pos + size] if size >= 0 else b"").decode("utf-8", "replace"))
            pos += max(size, 0)
        return out

    def vector(start: int, dtype: str) -> np.ndarray:
        pos = start - base
        assert struct.unpack_from(">I", data, pos + 4)[0] == n
        return np.frombuffer(data, dtype, count=n, offset=pos + 8)

    levels = data.index(struct.pack(">II", 16, 44), 16 + 4 * n, 527596981 - base)
    tags = strings(levels + 8, 44)
    ids = vector(527381907, ">i4")
    t = vector(527596981, ">f8")
    dur = vector(528454145, ">f8")
    labels = strings(528882689 - base + 8, n)

    buzzes: dict[str, list[tuple[float, float, str]]] = defaultdict(list)
    son: dict[str, list[float]] = defaultdict(list)
    for idx, tv, dv, lb in zip(ids, t, dur, labels):
        tg = tags[int(idx) - 1]
        if tg in EXCLUDED:
            continue
        tv_f = float(tv)
        if not math.isfinite(tv_f):
            continue
        if lb == "SON":
            son[tg].append(tv_f)
        elif lb in ("BUZZ", "BUZZ?"):
            dv_f = float(dv)
            if math.isfinite(dv_f) and dv_f > 0.0:
                buzzes[tg].append((tv_f, tv_f + dv_f, lb))
    first_son = {tg: min(son[tg]) if son[tg] else math.inf for tg in tags if tg not in EXCLUDED}
    return dict(buzzes), first_son


def load_clall_subset(path: Path, tag_set: set[str]) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    if sha256_file(path) != SHA_CLALL:
        raise ValueError(f"SHA-256 mismatch for {path.name}")
    raw_t: dict[str, list[float]] = defaultdict(list)
    raw_z: dict[str, list[float]] = defaultdict(list)
    with path.open("r", encoding="utf-8-sig") as f:
        next(f)
        for line in f:
            ps = line.split()
            if len(ps) < 4 or ps[1] == "NA" or ps[3] == "NA":
                continue
            tg = ps[2].strip('"')
            if tg not in tag_set:
                continue
            try:
                tv, zv = float(ps[1]), float(ps[3])
            except ValueError:
                continue
            if math.isfinite(tv) and math.isfinite(zv):
                raw_t[tg].append(tv)
                raw_z[tg].append(zv)
    out = {}
    for tg in sorted(raw_t):
        t = np.asarray(raw_t[tg], dtype=np.float64)
        z = np.asarray(raw_z[tg], dtype=np.float64)
        idx = np.argsort(t, kind="mergesort")
        out[tg] = (t[idx], z[idx])
    return out


def window_v_abs(t: np.ndarray, z: np.ndarray, a: float, b: float) -> tuple[float | None, float | None]:
    """Return (mean |dz/dt| over >=2 intervals with dt>0.05 s, mean z) inside [a, b]."""
    i0 = int(np.searchsorted(t, a, side="left"))
    i1 = int(np.searchsorted(t, b, side="right")) - 1
    if i1 < i0:
        return None, None
    zm = float(np.mean(z[i0 : i1 + 1]))
    vs = []
    for j in range(i0, i1):
        dt = float(t[j + 1] - t[j])
        if dt > 0.05:
            vs.append(abs(float(z[j + 1] - z[j])) / dt)
    if len(vs) < 2:
        return None, zm
    return float(np.mean(vs)), zm


def extract_events(
    clall: dict[str, tuple[np.ndarray, np.ndarray]],
    buzzes: dict[str, list[tuple[float, float, str]]],
    first_son: dict[str, float],
    strict_buzz: bool = False,
    pre_son_only: bool = False,
) -> list[dict]:
    events = []
    for tg in sorted(set(clall) & set(buzzes)):
        t, z = clall[tg]
        fs_t = first_son.get(tg, math.inf)
        for a, b, lb in buzzes[tg]:
            if strict_buzz and lb != "BUZZ":
                continue
            if pre_son_only and a >= fs_t:
                continue
            i_pre = int(np.searchsorted(t, a, side="right")) - 1
            i_post = int(np.searchsorted(t, b, side="right"))
            if i_pre < 0 or i_post >= len(t):
                continue
            if not (0.0 <= a - float(t[i_pre]) <= 15.0 and 0.0 <= float(t[i_post]) - b <= 60.0):
                continue
            v_pre, z_pre = window_v_abs(t, z, a - 15.0, a)
            if v_pre is None or z_pre is None or not math.isfinite(v_pre):
                continue
            v_post, _ = window_v_abs(t, z, float(t[i_post]), float(t[i_post]) + 15.0)
            span_dt = float(t[i_post] - t[i_pre])
            v_span = abs(float(z[i_post] - z[i_pre])) / span_dt if span_dt > 0.05 else None
            events.append(
                {
                    "tag": tg,
                    "label": lb,
                    "buzz_dur": b - a,
                    "post_pause": float(t[i_post]) - b,
                    "v_pre": v_pre,
                    "v_post": v_post,
                    "braking": (v_post - v_pre) if v_post is not None else None,
                    "z_pre": z_pre,
                    "v_span": v_span,
                }
            )
    return events


def depth_matched_diff(lo: list[dict], hi: list[dict], metric: str) -> float | None:
    bs: dict[int, list[float]] = defaultdict(list)
    bl: dict[int, list[float]] = defaultdict(list)
    for e in lo:
        if e[metric] is not None:
            bs[int(math.floor(e["z_pre"] / 100.0))].append(e[metric])
    for e in hi:
        if e[metric] is not None:
            bl[int(math.floor(e["z_pre"] / 100.0))].append(e[metric])
    wt = st = 0.0
    for k in sorted(set(bs) & set(bl)):
        if len(bs[k]) >= 2 and len(bl[k]) >= 2:
            w = float(min(len(bs[k]), len(bl[k])))
            wt += w
            st += w * (float(np.mean(bl[k])) - float(np.mean(bs[k])))
    return (st / wt) if wt > 0.0 else None


def sign_flip_p(vals: np.ndarray, rng: np.random.Generator, n_mc: int = 10000) -> float:
    n = len(vals)
    if n == 0:
        return 1.0
    obs = abs(float(np.mean(vals)))
    if n <= 16:
        cnt = 0
        total = 1 << n
        for mask in range(total):
            s = 0.0
            for i in range(n):
                s += vals[i] if ((mask >> i) & 1) else -vals[i]
            if abs(s / n) >= obs - 1e-15:
                cnt += 1
        return cnt / total
    signs = rng.choice([-1.0, 1.0], size=(n_mc, n))
    means = np.abs(np.mean(signs * vals[None, :], axis=1))
    return float((1 + np.sum(means >= obs - 1e-15)) / (n_mc + 1))


def boot_ci(vals: np.ndarray, rng: np.random.Generator, n_boot: int = 2000) -> list[float]:
    if len(vals) == 0:
        return [math.nan, math.nan]
    idx = rng.integers(0, len(vals), size=(n_boot, len(vals)))
    means = np.mean(vals[idx], axis=1)
    lo, hi = np.quantile(means, [0.025, 0.975])
    return [float(lo), float(hi)]


def summarize(vals: list[float], rng: np.random.Generator) -> dict:
    a = np.asarray([x for x in vals if math.isfinite(x)], dtype=np.float64)
    return {
        "n": int(len(a)),
        "mean": float(np.mean(a)) if len(a) else math.nan,
        "neg": int(np.sum(a < 0.0)),
        "pos": int(np.sum(a > 0.0)),
        "p": sign_flip_p(a, rng),
        "ci95": boot_ci(a, rng),
    }


def eval_split(events: list[dict], field: str, cutoff: float | None = None, seed: int = SEED) -> dict:
    """Evaluate paired high - low contrast (fixed cutoff or within-tag median when cutoff is None)."""
    rng = np.random.default_rng(seed)
    by_tg: dict[str, list[dict]] = defaultdict(list)
    for e in events:
        by_tg[e["tag"]].append(e)

    per_tag: dict[str, dict] = {}
    n_lo = n_hi = 0
    for tg in sorted(by_tg):
        evs = by_tg[tg]
        cut = float(np.median([e[field] for e in evs])) if cutoff is None else cutoff
        lo = [e for e in evs if e[field] <= cut]
        hi = [e for e in evs if e[field] > cut]
        if not lo or not hi:
            continue
        n_lo += len(lo); n_hi += len(hi)
        rec: dict = {"n_lo": len(lo), "n_hi": len(hi)}
        for m in ("v_pre", "v_post", "braking", "z_pre", "v_span"):
            xs = [e[m] for e in lo if e[m] is not None]
            ys = [e[m] for e in hi if e[m] is not None]
            if xs and ys:
                ml, mh = float(np.mean(xs)), float(np.mean(ys))
                rec[f"lo_{m}"] = ml; rec[f"hi_{m}"] = mh; rec[f"d_{m}"] = mh - ml
        for m in ("v_pre", "v_post"):
            dm = depth_matched_diff(lo, hi, m)
            if dm is not None:
                rec[f"dm_{m}"] = dm
        per_tag[tg] = rec

    tags = sorted(per_tag)
    by_date: dict[str, list[dict]] = defaultdict(list)
    for tg in tags:
        by_date[tg[:8]].append(per_tag[tg])
    dates = sorted(by_date)
    out: dict = {"field": field, "cutoff": cutoff, "n_tags": len(tags), "n_dates": len(dates), "n_lo": n_lo, "n_hi": n_hi}
    for m in ("v_pre", "v_post", "braking", "z_pre", "v_span"):
        out[f"lo_{m}"] = summarize([per_tag[t][f"lo_{m}"] for t in tags if f"lo_{m}" in per_tag[t]], rng)
        out[f"hi_{m}"] = summarize([per_tag[t][f"hi_{m}"] for t in tags if f"hi_{m}" in per_tag[t]], rng)
        out[f"d_{m}"] = summarize([per_tag[t][f"d_{m}"] for t in tags if f"d_{m}" in per_tag[t]], rng)
        dvals = [float(np.mean([x[f"d_{m}"] for x in by_date[d] if f"d_{m}" in x])) for d in dates if any(f"d_{m}" in x for x in by_date[d])]
        out[f"date_d_{m}"] = summarize(dvals, rng)
    for m in ("v_pre", "v_post"):
        out[f"dm_{m}"] = summarize([per_tag[t][f"dm_{m}"] for t in tags if f"dm_{m}" in per_tag[t]], rng)
    out["per_tag"] = per_tag
    return out


def continuous_ols(events: list[dict], seed: int = SEED) -> dict:
    """Tag-FE OLS: v_pre = alpha_tag + beta_b * ln(buzz_dur) + beta_p * ln(1 + post_pause)."""
    tags = sorted({e["tag"] for e in events})
    tmap = {t: i for i, t in enumerate(tags)}
    n = len(events)
    kt = len(tags)
    xm = np.zeros((n, kt + 2), dtype=np.float64)
    y = np.zeros(n, dtype=np.float64)
    for i, e in enumerate(events):
        xm[i, tmap[e["tag"]]] = 1.0
        xm[i, kt] = math.log(e["buzz_dur"])
        xm[i, kt + 1] = math.log1p(e["post_pause"])
        y[i] = e["v_pre"]
    beta, *_ = np.linalg.lstsq(xm, y, rcond=None)

    bb_list, bp_list = [], []
    by_tg: dict[str, list[dict]] = defaultdict(list)
    for e in events:
        by_tg[e["tag"]].append(e)
    for tg in tags:
        evs = by_tg[tg]
        if len(evs) < 5:
            continue
        xu = np.column_stack([
            np.ones(len(evs)),
            [math.log(e["buzz_dur"]) for e in evs],
            [math.log1p(e["post_pause"]) for e in evs],
        ])
        if np.linalg.matrix_rank(xu) < 3:
            continue
        yu = np.array([e["v_pre"] for e in evs], dtype=np.float64)
        bu, *_ = np.linalg.lstsq(xu, yu, rcond=None)
        if math.isfinite(bu[1]) and math.isfinite(bu[2]):
            bb_list.append(float(bu[1]))
            bp_list.append(float(bu[2]))

    rng = np.random.default_rng(seed)
    return {
        "n_events": n,
        "n_tags": kt,
        "beta_log_buzz_dur": float(beta[kt]),
        "beta_log1p_post_pause": float(beta[kt + 1]),
        "median_buzz_dur_s": float(np.median([e["buzz_dur"] for e in events])),
        "median_post_pause_s": float(np.median([e["post_pause"] for e in events])),
        "per_tag_beta_b": summarize(bb_list, rng),
        "per_tag_beta_p": summarize(bp_list, rng),
    }


def classify(s_bd: dict, s_pp: dict, ols: dict) -> str:
    b = s_bd["d_v_pre"]
    p = s_pp["d_v_pre"]
    bb = ols["per_tag_beta_b"]
    bp = ols["per_tag_beta_p"]
    if (
        b["mean"] > 0.0
        and b["p"] <= 0.05
        and p["mean"] < 0.0
        and p["p"] <= 0.05
        and bb["mean"] > 0.0
        and bb["p"] <= 0.05
        and bp["mean"] < 0.0
        and bp["p"] <= 0.05
    ):
        return "NORWAY_OPPOSING_CONFIRMED"
    cond_a = b["mean"] > 0.0 and p["mean"] < 0.0 and (b["p"] <= 0.05 or p["p"] <= 0.05)
    cond_b = bb["mean"] > 0.0 and bp["mean"] < 0.0 and bb["p"] <= 0.05 and bp["p"] <= 0.05 and (bb["p"] <= 0.01 or bp["p"] <= 0.01)
    if cond_a or cond_b:
        return "PARTIAL_OR_CONTINUOUS_ONLY"
    return "NOT_CONFIRMED"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--clall", type=Path, required=True)
    ap.add_argument("--s2648r", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()

    buzzes, first_son = load_s2648r_buzzes(args.s2648r)
    clall = load_clall_subset(args.clall, set(buzzes))

    evs_all = extract_events(clall, buzzes, first_son)
    evs_preson = extract_events(clall, buzzes, first_son, pre_son_only=True)
    evs_strict = extract_events(clall, buzzes, first_son, strict_buzz=True)

    p_bd = eval_split(evs_all, "buzz_dur", 5.0)
    p_pp = eval_split(evs_all, "post_pause", 3.0)
    g1_ols = continuous_ols(evs_all)
    g1_med_bd = eval_split(evs_all, "buzz_dur", None)
    g1_med_pp = eval_split(evs_all, "post_pause", None)
    g2_preson_bd = eval_split(evs_preson, "buzz_dur", 5.0)
    g2_preson_pp = eval_split(evs_preson, "post_pause", 3.0)
    g2_preson_ols = continuous_ols(evs_preson)
    g5_strict_bd = eval_split(evs_strict, "buzz_dur", 5.0)
    g5_strict_pp = eval_split(evs_strict, "post_pause", 3.0)
    g5_strict_ols = continuous_ols(evs_strict)

    verdict = classify(p_bd, p_pp, g1_ols)
    # Strip per_tag to keep JSON compact
    for blk in (p_bd, p_pp, g1_med_bd, g1_med_pp, g2_preson_bd, g2_preson_pp, g5_strict_bd, g5_strict_pp):
        blk.pop("per_tag", None)

    payload = {
        "verdict": verdict,
        "primary_buzz_dur": p_bd,
        "primary_post_pause": p_pp,
        "g1_continuous_ols": g1_ols,
        "g1_median_buzz_dur": g1_med_bd,
        "g1_median_post_pause": g1_med_pp,
        "g2_preson_buzz_dur": g2_preson_bd,
        "g2_preson_post_pause": g2_preson_pp,
        "g2_preson_ols": g2_preson_ols,
        "g5_strict_buzz_dur": g5_strict_bd,
        "g5_strict_post_pause": g5_strict_pp,
        "g5_strict_ols": g5_strict_ols,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    print(f"VERDICT: {verdict}")
    for nm, b in [("PRIMARY BUZZ_DUR >5  ", p_bd), ("PRIMARY POST_PAUSE >3", p_pp), ("G1 MED BUZZ_DUR      ", g1_med_bd), ("G1 MED POST_PAUSE    ", g1_med_pp), ("G2 PRE-SON BUZZ_DUR  ", g2_preson_bd), ("G2 PRE-SON POST_PAUSE", g2_preson_pp), ("G5 STRICT BUZZ_DUR   ", g5_strict_bd), ("G5 STRICT POST_PAUSE ", g5_strict_pp)]:
        print(
            f"{nm} ({b['n_tags']:2d}t/{b['n_dates']:2d}d, lo={b['n_lo']:4d}, hi={b['n_hi']:4d}): "
            f"v_pre={b['d_v_pre']['mean']:+.4f} (p={b['d_v_pre']['p']:.4f}, date={b['date_d_v_pre']['p']:.4f}, pos={b['d_v_pre']['pos']}/{b['d_v_pre']['n']}) "
            f"dm={b['dm_v_pre']['mean']:+.4f}(p={b['dm_v_pre']['p']:.4f}) | "
            f"v_post={b['d_v_post']['mean']:+.4f}(p={b['d_v_post']['p']:.4f}) "
            f"brake={b['d_braking']['mean']:+.4f}(p={b['d_braking']['p']:.4f}) "
            f"z={b['d_z_pre']['mean']:+.1f}m | v_span={b['d_v_span']['mean']:+.4f}"
        )
    for nm, o in [("G1 OLS ALL   ", g1_ols), ("G2 OLS PRE-SN", g2_preson_ols), ("G5 OLS STRICT", g5_strict_ols)]:
        print(
            f"{nm} (n={o['n_events']}, {o['n_tags']}t, med_bd={o['median_buzz_dur_s']:.2f}s, med_pp={o['median_post_pause_s']:.2f}s): "
            f"FE b_dur={o['beta_log_buzz_dur']:+.4f} b_pause={o['beta_log1p_post_pause']:+.4f} | "
            f"per_tag b_dur={o['per_tag_beta_b']['mean']:+.4f}(p={o['per_tag_beta_b']['p']:.4f}, pos={o['per_tag_beta_b']['pos']}/{o['per_tag_beta_b']['n']}) "
            f"b_pause={o['per_tag_beta_p']['mean']:+.4f}(p={o['per_tag_beta_p']['p']:.4f}, pos={o['per_tag_beta_p']['pos']}/{o['per_tag_beta_p']['n']})"
        )


if __name__ == "__main__":
    main()
