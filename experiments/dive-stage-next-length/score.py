"""Test whether shorter next series and slower post-pause pace survive
matching on prior series length, depth, and bottom-phase dive stage.

Usage:
  python3 -IB experiments/dive-stage-next-length/score.py /path/to/clall.txt --azores /path/to/sw17_196a_dir
"""
import argparse
import hashlib
import math
import pathlib
import random
from collections import Counter, defaultdict

import numpy as np

CLALL_SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
AZORES_SHA = {
    "sw17_196a_data.mat": "8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004",
    "sw17_196a_dive.mat": "64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6",
}

USUAL_MIN, USUAL_MAX = 0.2, 2.5
PAUSE_MIN = 3.0
MIN_RUN = 21
DIVE_GAP = 300.0
SHALLOW_Z = 50.0
BOTTOM_MIN = 300.0
BOTTOM_FRAC = 0.8
MAX_VSPEED = 0.5
MIN_PER = 5
N_BOOT = 10_000
SEED = 1767

# Matching tolerances (primary 3D, tighter 3D, causal 3D, 4D)
RUN_TOL = math.log(1.25)
Z_TOL = 75.0
FRAC_TOL = 0.15
ELAPSED_TOL = 300.0
DUR_TOL = math.log(1.25)

RUN_TOL_TIGHT = math.log(1.20)
Z_TOL_TIGHT = 50.0
FRAC_TOL_TIGHT = 0.10


def verify_sha(path: pathlib.Path, want: str) -> None:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(1 << 20):
            h.update(chunk)
    if h.hexdigest() != want:
        raise ValueError(f"SHA-256 mismatch for {path.name}")


def consecutive_runs(gaps: np.ndarray) -> np.ndarray:
    ok = (gaps >= USUAL_MIN) & (gaps <= USUAL_MAX)
    idx = np.arange(len(gaps))
    last_bad = np.maximum.accumulate(np.where(ok, -1, idx))
    return idx - last_bad


def forward_usual_run(gaps: np.ndarray, start_idx: int) -> int:
    n = len(gaps)
    k = start_idx
    while k < n and USUAL_MIN <= gaps[k] <= USUAL_MAX:
        k += 1
    return k - start_idx


def quantile_sorted(vals: list[float], p: float) -> float:
    pos = p * (len(vals) - 1)
    lo = int(math.floor(pos))
    hi = min(lo + 1, len(vals) - 1)
    return vals[lo] + (pos - lo) * (vals[hi] - vals[lo])


def match_nd(
    ann: list[dict],
    abr: list[dict],
    dims: list[tuple[str, float, bool]],
) -> list[tuple[dict, dict]]:
    """Greedy 1-to-1 matcher over normalized dimensions.

    Each dim is (key, tol, use_log). Iterates abrupt sorted by raw keys.
    """
    if not ann or not abr:
        return []
    sort_keys = tuple(k for k, _, _ in dims)
    abr_sorted = sorted(abr, key=lambda ev: tuple(float(ev[k]) for k in sort_keys))
    ann_feats = [
        [math.log(float(ev[k])) if ul else float(ev[k]) for k, _, ul in dims]
        for ev in ann
    ]
    used = [False] * len(ann)
    pairs: list[tuple[dict, dict]] = []
    for ev_b in abr_sorted:
        feat_b = [math.log(float(ev_b[k])) if ul else float(ev_b[k]) for k, _, ul in dims]
        best_j = -1
        best_d = float(len(dims)) + 1.0
        for j, feat_a in enumerate(ann_feats):
            if used[j]:
                continue
            d_sum = 0.0
            ok = True
            for fa, fb, (_, tol, _) in zip(feat_a, feat_b, dims):
                diff = abs(fa - fb)
                if diff > tol:
                    ok = False
                    break
                d_sum += diff / tol
            if ok and d_sum < best_d:
                best_j = j
                best_d = d_sum
        if best_j >= 0:
            used[best_j] = True
            pairs.append((ann[best_j], ev_b))
    return pairs


def load_clall(path: pathlib.Path) -> tuple[dict[str, tuple[list[float], list[float]]], int]:
    data: dict[str, tuple[list[float], list[float]]] = {}
    raw_rows = 0
    with path.open("r", encoding="utf-8") as f:
        hdr = f.readline()
        if '"sss"' not in hdr or '"tag"' not in hdr or '"z"' not in hdr:
            raise ValueError(f"Unexpected header: {hdr.strip()}")
        for line in f:
            parts = line.split()
            if len(parts) < 4:
                continue
            raw_rows += 1
            sv = math.nan if parts[1].strip('"') == "NA" else float(parts[1].strip('"'))
            tg = parts[2].strip('"')
            zv = math.nan if parts[3].strip('"') == "NA" else float(parts[3].strip('"'))
            if tg not in data:
                data[tg] = ([], [])
            data[tg][0].append(sv)
            data[tg][1].append(zv)
    return data, raw_rows


def extract_tag(tag: str, sss: list[float], z: list[float], counts: Counter) -> list[dict]:
    pts = sorted((s, zv) for s, zv in zip(sss, z) if math.isfinite(s))
    tl, zl = [], []
    for s, zv in pts:
        if not tl or s != tl[-1]:
            tl.append(s)
            zl.append(zv)
        else:
            counts["duplicate_sss"] += 1
    if len(tl) < 2:
        return []
    t = np.asarray(tl, dtype=float)
    z_arr = np.asarray(zl, dtype=float)
    g = np.diff(t)
    runs = consecutive_runs(g)

    new_dive = (g > DIVE_GAP) | (z_arr[1:] < SHALLOW_Z)
    did = np.concatenate(([0], np.cumsum(new_dive)))
    dmax: dict[int, float] = {}
    dive_bot_bounds: dict[int, tuple[int, int, float, float]] = {}

    for i, (d_raw, zv) in enumerate(zip(did, z_arr)):
        d = int(d_raw)
        if math.isfinite(zv):
            prev = dmax.get(d)
            if prev is None or zv > prev:
                dmax[d] = float(zv)

    # Compute bottom-zone click bounds [first, last] per dive where dmax >= BOTTOM_MIN
    for i, (d_raw, zv) in enumerate(zip(did, z_arr)):
        d = int(d_raw)
        top = dmax.get(d)
        if top is None or top < BOTTOM_MIN or not math.isfinite(zv):
            continue
        if zv >= BOTTOM_FRAC * top:
            ti = float(t[i])
            prev = dive_bot_bounds.get(d)
            if prev is None:
                dive_bot_bounds[d] = (i, i, ti, ti)
            else:
                dive_bot_bounds[d] = (prev[0], i, prev[2], ti)

    out: list[dict] = []
    for e in range(len(g)):
        if g[e] < PAUSE_MIN:
            continue
        if e <= 6 or runs[e - 1] < MIN_RUN or e + 1 >= len(t):
            continue
        d = int(did[e])
        top = dmax.get(d, math.nan)
        ze, zn = float(z_arr[e]), float(z_arr[e + 1])
        if not (math.isfinite(ze) and math.isfinite(zn) and math.isfinite(top)):
            continue
        if top < BOTTOM_MIN or ze < BOTTOM_FRAC * top:
            continue
        back = int(np.searchsorted(t, t[e] - 20.0))
        zb = float(z_arr[back])
        if not math.isfinite(zb) or abs(ze - zb) / max(float(t[e] - t[back]), 1.0) >= MAX_VSPEED:
            continue
        med_pre = float(np.median(g[e - 6 : e - 1]))
        last_log = math.log(float(g[e - 1]) / med_pre)
        ann = math.log(1.05) < last_log < math.log(1.40)
        abr = abs(last_log) < math.log(1.02)
        if not (ann or abr):
            continue

        _, bot_last_idx, t_bot_start, t_bot_end = dive_bot_bounds[d]
        elapsed_bot = float(t[e] - t_bot_start)
        rem_bot = float(t_bot_end - t[e])
        bot_span = max(t_bot_end - t_bot_start, 1.0)
        bot_frac = elapsed_bot / bot_span

        nr = forward_usual_run(g, e + 1)
        next_len = math.log(nr) if nr >= 1 else None
        end_click = e + 1 + nr
        next_in_bottom = (end_click < bot_last_idx) if nr >= 1 else None
        next_trunc_dive = (
            ((end_click >= len(g)) or (int(did[end_click + 1]) != d))
            if nr >= 1
            else None
        )

        clean_shift = denom_bias = None
        if (
            e >= 16
            and e + 5 < len(g)
            and bool(np.all((g[e - 16 : e - 11] >= USUAL_MIN) & (g[e - 16 : e - 11] <= USUAL_MAX)))
            and bool(np.all((g[e + 1 : e + 6] >= USUAL_MIN) & (g[e + 1 : e + 6] <= USUAL_MAX)))
        ):
            med_early = float(np.median(g[e - 16 : e - 11]))
            med_post = float(np.median(g[e + 1 : e + 6]))
            clean_shift = math.log(med_post / med_early)
            denom_bias = math.log(med_pre / med_early)

        out.append({
            "tag": tag,
            "block": tag[:4],
            "dive_key": (tag, d),
            "ann": ann,
            "abr": abr,
            "run_pre": float(runs[e - 1]),
            "g_pause": float(g[e]),
            "z_e": ze,
            "z_norm": ze / top,
            "elapsed_bot": elapsed_bot,
            "rem_bot": rem_bot,
            "bot_frac": bot_frac,
            "next_len": next_len,
            "next_in_bottom": next_in_bottom,
            "next_trunc_dive": next_trunc_dive,
            "clean_shift": clean_shift,
            "denom_bias": denom_bias,
        })
    return out


def boot_block(
    tag_diffs: list[tuple[str, str, float]],
    n_a: int,
    n_b: int,
    ci_lo: float = 0.0125,
    ci_hi: float = 0.9875,
) -> dict:
    if not tag_diffs:
        return {"tags": 0, "blocks": 0, "n_a": 0, "n_b": 0, "defined": 0}
    bmap: dict[str, list[float]] = defaultdict(list)
    for _, blk, d in tag_diffs:
        bmap[blk].append(d)
    keys = sorted(bmap)
    est = sum(d for _, _, d in tag_diffs) / len(tag_diffs)
    rng = random.Random(SEED)
    b_sums = [sum(bmap[k]) for k in keys]
    b_cnts = [len(bmap[k]) for k in keys]
    m = len(keys)
    draws = []
    for _ in range(N_BOOT):
        s = c = 0.0
        for _ in range(m):
            j = rng.randrange(m)
            s += b_sums[j]
            c += b_cnts[j]
        if c > 0:
            draws.append(s / c)
    draws.sort()
    lodo = [
        sum(d for _, blk, d in tag_diffs if blk != dk)
        / sum(1 for _, blk, _ in tag_diffs if blk != dk)
        for dk in keys
        if any(blk != dk for _, blk, _ in tag_diffs)
    ]
    return {
        "tags": len(tag_diffs),
        "blocks": len(keys),
        "n_a": n_a,
        "n_b": n_b,
        "est": est,
        "lo": quantile_sorted(draws, ci_lo),
        "hi": quantile_sorted(draws, ci_hi),
        "lodo_lo": min(lodo) if lodo else est,
        "lodo_hi": max(lodo) if lodo else est,
        "neg": sum(1 for _, _, d in tag_diffs if d < 0),
        "pos": sum(1 for _, _, d in tag_diffs if d > 0),
        "defined": len(draws),
        "by_block": {k: (len(bmap[k]), sum(bmap[k]) / len(bmap[k])) for k in keys},
    }


def agg_unmatched(events: list[dict], field: str, filter_fn=None) -> dict:
    grp: dict[str, tuple[str, list[float], list[float]]] = {}
    for ev in events:
        if filter_fn is not None and not filter_fn(ev):
            continue
        v = ev[field]
        if v is None:
            continue
        val = 1.0 if isinstance(v, bool) and v else (0.0 if isinstance(v, bool) else float(v))
        tg = ev["tag"]
        if tg not in grp:
            grp[tg] = (ev["block"], [], [])
        if ev["ann"]:
            grp[tg][1].append(val)
        if ev["abr"]:
            grp[tg][2].append(val)
    td, na, nb = [], 0, 0
    for tg, (blk, a, b) in sorted(grp.items()):
        if len(a) >= MIN_PER and len(b) >= MIN_PER:
            td.append((tg, blk, sum(a) / len(a) - sum(b) / len(b)))
            na += len(a)
            nb += len(b)
    return boot_block(td, na, nb)


def agg_matched(
    events: list[dict],
    outcome_field: str,
    dims: list[tuple[str, float, bool]],
    filter_fn=None,
) -> tuple[dict, dict[str, float]]:
    grp: dict[str, tuple[str, list[dict], list[dict]]] = {}
    for ev in events:
        if filter_fn is not None and not filter_fn(ev):
            continue
        if ev[outcome_field] is None:
            continue
        tg = ev["tag"]
        if tg not in grp:
            grp[tg] = (ev["block"], [], [])
        if ev["ann"]:
            grp[tg][1].append(ev)
        if ev["abr"]:
            grp[tg][2].append(ev)
    td, npairs = [], 0
    bal_fields = ("z_e", "bot_frac", "rem_bot", "elapsed_bot", "run_pre", "g_pause")
    bal_tag: dict[str, list[float]] = {k: [] for k in bal_fields}
    for tg, (blk, a, b) in sorted(grp.items()):
        pairs = match_nd(a, b, dims)
        if len(pairs) >= MIN_PER:
            td.append((tg, blk, sum(float(x[outcome_field]) - float(y[outcome_field]) for x, y in pairs) / len(pairs)))
            npairs += len(pairs)
            for k in bal_fields:
                if k in ("run_pre", "g_pause"):
                    bal_tag[k].append(sum(math.log(float(x[k]) / float(y[k])) for x, y in pairs) / len(pairs))
                else:
                    bal_tag[k].append(sum(float(x[k]) - float(y[k]) for x, y in pairs) / len(pairs))
    res = boot_block(td, npairs, npairs)
    bal = {k: (sum(v) / len(v) if v else math.nan) for k, v in bal_tag.items()}
    return res, bal


def agg_within_dive(events: list[dict], outcome_field: str, min_dives_per_tag: int) -> dict:
    by_dive: dict[tuple[str, int], tuple[str, list[float], list[float]]] = {}
    for ev in events:
        v = ev[outcome_field]
        if v is None:
            continue
        dk = ev["dive_key"]
        if dk not in by_dive:
            by_dive[dk] = (ev["block"], [], [])
        if ev["ann"]:
            by_dive[dk][1].append(float(v))
        if ev["abr"]:
            by_dive[dk][2].append(float(v))
    by_tag: dict[str, tuple[str, list[float], int, int]] = {}
    for (tg, _), (blk, a, b) in by_dive.items():
        if a and b:
            d_val = sum(a) / len(a) - sum(b) / len(b)
            if tg not in by_tag:
                by_tag[tg] = (blk, [], 0, 0)
            old_blk, dl, na, nb = by_tag[tg]
            dl.append(d_val)
            by_tag[tg] = (old_blk, dl, na + len(a), nb + len(b))
    td, na_tot, nb_tot, ndives = [], 0, 0, 0
    for tg, (blk, dl, na, nb) in sorted(by_tag.items()):
        if len(dl) >= min_dives_per_tag:
            td.append((tg, blk, sum(dl) / len(dl)))
            na_tot += na
            nb_tot += nb
            ndives += len(dl)
    res = boot_block(td, na_tot, nb_tot)
    res["dives"] = ndives
    return res


def pct(x: float) -> float:
    return 100.0 * (math.exp(x) - 1.0)


def fmt_pct(label: str, r: dict) -> str:
    if r["tags"] == 0:
        return f"{label}: no qualifying tags"
    return (
        f"{label}: {pct(r['est']):+.2f}% (97.5% CI {pct(r['lo']):+.2f}% to {pct(r['hi']):+.2f}%, "
        f"LODO {pct(r['lodo_lo']):+.2f}% to {pct(r['lodo_hi']):+.2f}%, "
        f"{r['neg']}-/{r['pos']}+ of {r['tags']} tags, {r['blocks']} blocks, "
        f"n={r['n_a']}/{r['n_b']}, draws={r['defined']})"
    )


def fmt_raw(label: str, r: dict, digits: int = 4) -> str:
    if r["tags"] == 0:
        return f"{label}: no qualifying tags"
    return (
        f"{label}: {r['est']:+.{digits}f} (97.5% CI {r['lo']:+.{digits}f} to {r['hi']:+.{digits}f}, "
        f"LODO {r['lodo_lo']:+.{digits}f} to {r['lodo_hi']:+.{digits}f}, "
        f"{r['neg']}-/{r['pos']}+ of {r['tags']} tags, {r['blocks']} blocks, "
        f"n={r['n_a']}/{r['n_b']}, draws={r['defined']})"
    )


def interp_depth(depth_arr: np.ndarray, dive_start: float, fs: float, t_val: float) -> float:
    pos = (t_val - dive_start) * fs
    if pos < 0.0 or pos > len(depth_arr) - 1:
        return math.nan
    lo = int(math.floor(pos))
    hi = min(lo + 1, len(depth_arr) - 1)
    frac = pos - lo
    d0, d1 = float(depth_arr[lo]), float(depth_arr[hi])
    if not (math.isfinite(d0) and math.isfinite(d1)):
        return math.nan
    return d0 + frac * (d1 - d0)


def extract_azores(root: pathlib.Path) -> tuple[list[dict], Counter]:
    import scipy.io as sio

    for name, want in AZORES_SHA.items():
        verify_sha(root / name, want)
    whale = sio.loadmat(root / "sw17_196a_data.mat", simplify_cells=True)["whale"]
    diving = sio.loadmat(root / "sw17_196a_dive.mat", simplify_cells=True)["diving"]
    assert len(whale) == len(diving) == 27

    counts = Counter()
    events: list[dict] = []
    for idx, wrow in enumerate(whale):
        dno = int(wrow["dive_no"])
        drow = diving[idx]
        fs = float(drow["depth_fs"])
        dive_start = float(drow["dive_start"])
        max_depth = float(drow["max_depth"])
        depth_arr = np.asarray(drow["depth_data"], dtype=float)
        cl_raw = np.atleast_1d(np.asarray(wrow["CLclean"], dtype=float))
        cl_fin = cl_raw[np.isfinite(cl_raw)]
        cl_sorted = np.sort(cl_fin)
        if cl_sorted.size == 0:
            continue
        uniq = np.ones(cl_sorted.size, dtype=bool)
        if cl_sorted.size > 1:
            uniq[1:] = cl_sorted[1:] != cl_sorted[:-1]
        t = cl_sorted[uniq]
        counts["unique_clicks"] += len(t)
        if len(t) < 2 or max_depth < BOTTOM_MIN:
            continue
        z_clicks = np.asarray([interp_depth(depth_arr, dive_start, fs, float(tv)) for tv in t], dtype=float)
        bot_idx = np.where(np.isfinite(z_clicks) & (z_clicks >= BOTTOM_FRAC * max_depth))[0]
        if bot_idx.size == 0:
            continue
        bot_last_idx = int(bot_idx[-1])
        t_bot_start = float(t[bot_idx[0]])
        t_bot_end = float(t[bot_last_idx])
        bot_span = max(t_bot_end - t_bot_start, 1.0)

        g = np.diff(t)
        runs = consecutive_runs(g)
        for e in range(len(g)):
            if g[e] < PAUSE_MIN or e <= 6 or runs[e - 1] < MIN_RUN or e + 1 >= len(t):
                continue
            ze, zn = float(z_clicks[e]), float(z_clicks[e + 1])
            if not (math.isfinite(ze) and math.isfinite(zn)) or ze < BOTTOM_FRAC * max_depth:
                continue
            zb = interp_depth(depth_arr, dive_start, fs, float(t[e]) - 20.0)
            if not math.isfinite(zb) or abs(ze - zb) / 20.0 >= MAX_VSPEED:
                continue
            med_pre = float(np.median(g[e - 6 : e - 1]))
            last_log = math.log(float(g[e - 1]) / med_pre)
            ann = math.log(1.05) < last_log < math.log(1.40)
            abr = abs(last_log) < math.log(1.02)
            if not (ann or abr):
                continue
            nr = forward_usual_run(g, e + 1)
            next_len = math.log(nr) if nr >= 1 else None
            clean_shift = denom_bias = None
            if (
                e >= 16
                and e + 5 < len(g)
                and bool(np.all((g[e - 16 : e - 11] >= USUAL_MIN) & (g[e - 16 : e - 11] <= USUAL_MAX)))
                and bool(np.all((g[e + 1 : e + 6] >= USUAL_MIN) & (g[e + 1 : e + 6] <= USUAL_MAX)))
            ):
                med_early = float(np.median(g[e - 16 : e - 11]))
                med_post = float(np.median(g[e + 1 : e + 6]))
                clean_shift = math.log(med_post / med_early)
                denom_bias = math.log(med_pre / med_early)
            events.append({
                "dive": dno,
                "ann": ann,
                "abr": abr,
                "run_pre": float(runs[e - 1]),
                "z_e": ze,
                "bot_frac": float(t[e] - t_bot_start) / bot_span,
                "next_len": next_len,
                "next_in_bottom": ((e + 1 + nr) < bot_last_idx) if nr >= 1 else None,
                "clean_shift": clean_shift,
                "denom_bias": denom_bias,
            })
    return events, counts


def azores_dive_boot(events: list[dict], field: str, is_pct: bool = False) -> str:
    ann_ev = [e for e in events if e["ann"] and e[field] is not None]
    abr_ev = [e for e in events if e["abr"] and e[field] is not None]
    if not ann_ev or not abr_ev:
        return f"{field}: sparse (ann={len(ann_ev)}, abr={len(abr_ev)})"
    est = (sum(float(e[field]) for e in ann_ev) / len(ann_ev)) - (sum(float(e[field]) for e in abr_ev) / len(abr_ev))
    dives = sorted({e["dive"] for e in ann_ev} | {e["dive"] for e in abr_ev})
    by_d_a: dict[int, list[float]] = {d: [] for d in dives}
    by_d_b: dict[int, list[float]] = {d: [] for d in dives}
    for e in ann_ev:
        by_d_a[e["dive"]].append(float(e[field]))
    for e in abr_ev:
        by_d_b[e["dive"]].append(float(e[field]))
    da_sum = [sum(by_d_a[d]) for d in dives]
    da_n = [len(by_d_a[d]) for d in dives]
    db_sum = [sum(by_d_b[d]) for d in dives]
    db_n = [len(by_d_b[d]) for d in dives]
    rng = random.Random(SEED)
    m = len(dives)
    draws = []
    for _ in range(N_BOOT):
        sa = na = sb = nb = 0.0
        for _ in range(m):
            j = rng.randrange(m)
            sa += da_sum[j]
            na += da_n[j]
            sb += db_sum[j]
            nb += db_n[j]
        if na > 0 and nb > 0:
            draws.append(sa / na - sb / nb)
    draws.sort()
    lo, hi = quantile_sorted(draws, 0.025), quantile_sorted(draws, 0.975)
    if is_pct:
        return f"{field}: {pct(est):+.2f}% (95% dive CI {pct(lo):+.2f}% to {pct(hi):+.2f}%, n={len(ann_ev)}/{len(abr_ev)}, dives={m})"
    return f"{field}: {est:+.4f} (95% dive CI {lo:+.4f} to {hi:+.4f}, n={len(ann_ev)}/{len(abr_ev)}, dives={m})"


def run_azores(root: pathlib.Path) -> None:
    events, counts = extract_azores(root)
    ann_n = sum(e["ann"] for e in events)
    abr_n = sum(e["abr"] for e in events)
    dives = sorted({e["dive"] for e in events})
    print(f"\nAZORES sw17_196a (OUT-OF-ARCHIVE, 1 whale, NO VOTE): clicks={counts['unique_clicks']}, announced={ann_n}, abrupt={abr_n}, dives={len(dives)}")
    print(" ", azores_dive_boot(events, "next_len", is_pct=True))
    print(" ", azores_dive_boot(events, "clean_shift"))
    print(" ", azores_dive_boot(events, "denom_bias"))
    print(" ", azores_dive_boot(events, "z_e"))
    print(" ", azores_dive_boot(events, "bot_frac"))
    nl_a = [e for e in events if e["ann"] and e["next_len"] is not None]
    nl_b = [e for e in events if e["abr"] and e["next_len"] is not None]
    pairs = match_nd(nl_a, nl_b, [("run_pre", RUN_TOL, True)])
    if pairs:
        diff = sum(float(x["next_len"]) - float(y["next_len"]) for x, y in pairs) / len(pairs)
        rng = random.Random(SEED)
        diffs = [float(x["next_len"]) - float(y["next_len"]) for x, y in pairs]
        draws = sorted(sum(diffs[rng.randrange(len(diffs))] for _ in diffs) / len(diffs) for _ in range(N_BOOT))
        lo, hi = quantile_sorted(draws, 0.025), quantile_sorted(draws, 0.975)
        print(f"  next_len_run_matched (+/-25%): {pct(diff):+.2f}% (95% pair CI {pct(lo):+.2f}% to {pct(hi):+.2f}%, pairs={len(pairs)})")
    else:
        print("  next_len_run_matched (+/-25%): 0 pairs")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("clall", type=pathlib.Path)
    ap.add_argument("--azores", type=pathlib.Path, default=None)
    args = ap.parse_args()

    verify_sha(args.clall, CLALL_SHA)
    raw, raw_rows = load_clall(args.clall)
    counts = Counter()
    events: list[dict] = []
    for tg in sorted(raw):
        sss, z = raw[tg]
        events.extend(extract_tag(tg, sss, z, counts))
    ann_n = sum(e["ann"] for e in events)
    abr_n = sum(e["abr"] for e in events)
    print(f"S429C: raw_rows={raw_rows}, tags={len(raw)}, dup_sss={counts['duplicate_sss']}, announced={ann_n}, abrupt={abr_n}")

    print("\nCOVARIATE BALANCE (announced - abrupt, tag-averaged):")
    for field, dig in (
        ("z_e", 2),
        ("z_norm", 4),
        ("elapsed_bot", 1),
        ("rem_bot", 1),
        ("bot_frac", 4),
        ("next_in_bottom", 4),
        ("next_trunc_dive", 4),
        ("g_pause", 2),
    ):
        print(" ", fmt_raw(field, agg_unmatched(events, field), digits=dig))

    dims_3d = [("run_pre", RUN_TOL, True), ("z_e", Z_TOL, False), ("bot_frac", FRAC_TOL, False)]
    dims_causal = [("run_pre", RUN_TOL, True), ("z_e", Z_TOL, False), ("elapsed_bot", ELAPSED_TOL, False)]
    dims_4d = dims_3d + [("g_pause", DUR_TOL, True)]
    dims_tight = [("run_pre", RUN_TOL_TIGHT, True), ("z_e", Z_TOL_TIGHT, False), ("bot_frac", FRAC_TOL_TIGHT, False)]
    interior_fn = lambda ev: ev["next_in_bottom"] is True

    nl_p1, nl_p1_bal = agg_matched(events, "next_len", dims_3d)
    nl_int_raw = agg_unmatched(events, "next_len", interior_fn)
    nl_int_3d, _ = agg_matched(events, "next_len", dims_3d, interior_fn)
    nl_causal, _ = agg_matched(events, "next_len", dims_causal)
    nl_4d, _ = agg_matched(events, "next_len", dims_4d)
    nl_tight, _ = agg_matched(events, "next_len", dims_tight)
    nl_wd1 = agg_within_dive(events, "next_len", 1)
    nl_wd3 = agg_within_dive(events, "next_len", 3)

    print("\nNEXT SERIES LENGTH (announced - abrupt):")
    print(" ", fmt_pct("PRIMARY 1: 3D matched (run +/-25%, z +/-75m, bot_frac +/-0.15)", nl_p1))
    print(f"    post-match balance: z_e={nl_p1_bal['z_e']:+.2f}m, bot_frac={nl_p1_bal['bot_frac']:+.4f}, rem_bot={nl_p1_bal['rem_bot']:+.1f}s, elapsed_bot={nl_p1_bal['elapsed_bot']:+.1f}s, log_run={nl_p1_bal['run_pre']:+.4f}, log_gp={nl_p1_bal['g_pause']:+.4f}")
    print(" ", fmt_pct("interior-bottom unmatched", nl_int_raw))
    print(" ", fmt_pct("interior-bottom 3D matched", nl_int_3d))
    print(" ", fmt_pct("causal-only 3D matched (run, z, elapsed_bot +/-300s)", nl_causal))
    print(" ", fmt_pct("4D matched (run, z, bot_frac, g_pause +/-25%)", nl_4d))
    print(" ", fmt_pct("tight 3D matched (run +/-20%, z +/-50m, bot_frac +/-0.10)", nl_tight))
    print(" ", fmt_pct(f"within-dive (>=1 dive/tag, dives={nl_wd1['dives']})", nl_wd1))
    print(" ", fmt_pct(f"within-dive (>=3 dives/tag, dives={nl_wd3['dives']})", nl_wd3))

    cs_p2, cs_p2_bal = agg_matched(events, "clean_shift", dims_3d)
    cs_causal, _ = agg_matched(events, "clean_shift", dims_causal)
    cs_4d, _ = agg_matched(events, "clean_shift", dims_4d)
    cs_tight, _ = agg_matched(events, "clean_shift", dims_tight)
    cs_wd1 = agg_within_dive(events, "clean_shift", 1)
    cs_wd3 = agg_within_dive(events, "clean_shift", 3)

    print("\nCLEAN PACE SHIFT log(post/early) (announced - abrupt):")
    print(" ", fmt_raw("PRIMARY 2: 3D matched (run +/-25%, z +/-75m, bot_frac +/-0.15)", cs_p2))
    print(f"    post-match balance: z_e={cs_p2_bal['z_e']:+.2f}m, bot_frac={cs_p2_bal['bot_frac']:+.4f}, rem_bot={cs_p2_bal['rem_bot']:+.1f}s, elapsed_bot={cs_p2_bal['elapsed_bot']:+.1f}s, log_run={cs_p2_bal['run_pre']:+.4f}, log_gp={cs_p2_bal['g_pause']:+.4f}")
    print(" ", fmt_raw("causal-only 3D matched (run, z, elapsed_bot +/-300s)", cs_causal))
    print(" ", fmt_raw("4D matched (run, z, bot_frac, g_pause +/-25%)", cs_4d))
    print(" ", fmt_raw("tight 3D matched (run +/-20%, z +/-50m, bot_frac +/-0.10)", cs_tight))
    print(" ", fmt_raw(f"within-dive (>=1 dive/tag, dives={cs_wd1['dives']})", cs_wd1))
    print(" ", fmt_raw(f"within-dive (>=3 dives/tag, dives={cs_wd3['dives']})", cs_wd3))

    sup1 = nl_p1["tags"] >= 20 and nl_p1["blocks"] >= 6 and nl_p1["defined"] >= 9500
    sup2 = cs_p2["tags"] >= 20 and cs_p2["blocks"] >= 6 and cs_p2["defined"] >= 9500
    v1 = (
        "undecided (sparse)" if not sup1
        else "survives dive-stage matching"
        if (pct(nl_p1["hi"]) < 0.0 and pct(nl_p1["est"]) <= -5.0 and nl_int_3d["tags"] > 0 and pct(nl_int_3d["est"]) < 0.0)
        else "explained by dive stage" if pct(nl_p1["lo"]) > -5.0
        else "undecided"
    )
    v2 = (
        "undecided (sparse)" if not sup2
        else "survives dive-stage matching" if (cs_p2["lo"] > 0.0 and cs_p2["est"] >= 0.02)
        else "explained by dive stage" if cs_p2["hi"] < 0.02
        else "undecided"
    )
    print(f"\nVERDICTS: primary1_next_len={v1}, primary2_clean_pace_shift={v2}")

    print("\nBLOCK BREAKDOWN (Primary 1 3D next_len / Primary 2 3D clean_pace_shift):")
    for blk in sorted(set(nl_p1["by_block"]) | set(cs_p2["by_block"])):
        nt1, m1 = nl_p1["by_block"].get(blk, (0, math.nan))
        nt2, m2 = cs_p2["by_block"].get(blk, (0, math.nan))
        s1 = f"{pct(m1):+.2f}%" if math.isfinite(m1) else "nan"
        s2 = f"{m2:+.4f}" if math.isfinite(m2) else "nan"
        print(f"  {blk}: next_len_3d={s1} ({nt1} tags) | clean_pace_3d={s2} ({nt2} tags)")

    if args.azores is not None:
        run_azores(args.azores)


if __name__ == "__main__":
    main()