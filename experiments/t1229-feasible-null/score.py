"""Schedule-calibrated feasible-null replacement for T-1229's same_minute() test,
plus slot-room diagnosis of the -0.41/-0.83 min null bias under 480 s schedules.

Zero real-date rescoring. Uses the 7 S429C MEASURED templates strictly for
synthetic feasible null and planted worlds.

Usage:
  python3 -IB experiments/t1229-feasible-null/score.py /path/to/clall.txt
"""
import argparse
import contextlib
import io
import math
import pathlib
import sys
from dataclasses import dataclass
from itertools import permutations

import numpy as np

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "experiments" / "companion-stop"))
import companion_stop as cs  # noqa: E402

MEASURED = [d for d in (cs.DEPTH | cs.SHARED_CLICKS) if d != "sw15_090"]
BANDS = (
    ("all", 0.0, np.inf, False),
    ("3_15m", 180.0, 900.0, False),
    ("outside", 180.0, 900.0, True),
)
W_POOL = 2000
W_UNCON = 500
W_PLANT = 1000
R_NULL = 499
T_TRIALS = 2000
CAL_NS = (7, 15, 20, 40)
PLANT_NS = (7, 10, 14, 20, 25, 30, 35, 45, 60, 80, 100)
AGE0 = int(cs.AGE[0])
AGE_LEN = len(cs.AGE)
SILENCE = float(cs.SILENCE)


def gap_in_band(gap: float, near: float, far: float, invert: bool) -> bool:
    in_band = (gap >= near) and (gap < far)
    return (not in_band) if invert else in_band


def unconstrained_one(n_dives: int, free: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    order = np.arange(n_dives, dtype=np.int64)
    if len(free) > 0:
        order[free] = rng.permutation(free)
    return order


def wilson_ci(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    if n <= 0:
        return (math.nan, math.nan)
    p = k / n
    denom = 1.0 + z * z / n
    center = (p + z * z / (2.0 * n)) / denom
    half = z * math.sqrt(p * (1.0 - p) / n + z * z / (4.0 * n * n)) / denom
    return (max(0.0, center - half), min(1.0, center + half))


def fitted_one(start: np.ndarray, length: np.ndarray, free: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    order = np.arange(len(start), dtype=np.int64)
    if len(free) == 0:
        return order
    room = np.diff(start)[free] - SILENCE + 1e-6
    vacant = np.ones(len(free), dtype=bool)
    for dive in free[np.argsort(-length[free], kind="stable")]:
        allowed = vacant & (room >= length[dive])
        if not np.any(allowed):
            raise ValueError("no admissible slot for a hunt")
        place = int(np.argmax(np.where(allowed, rng.random(len(free)), -1.0)))
        order[free[place]] = dive
        vacant[place] = False
    for slot in free:
        if slot + 1 < len(start):
            if start[slot] + length[order[slot]] > start[slot + 1] - SILENCE + 1e-6:
                raise AssertionError(f"480 s feasibility violated at slot {slot}")
    return order


@dataclass
class TagTemplate:
    tag: str
    start: np.ndarray
    slot_room_min: np.ndarray  # (next_start - start - 480) / 60, NaN for last slot
    capped_room_min: np.ndarray  # min(slot_room, max_free_len_min), NaN for last slot
    orig_length: np.ndarray
    at_depth: np.ndarray
    stops: np.ndarray
    seen_start: np.ndarray
    whole: np.ndarray
    deep: np.ndarray
    free: np.ndarray
    sure: np.ndarray
    blocked_by_g: dict[int, np.ndarray]
    low_by_g: dict[int, float]
    high_by_g: dict[int, float]
    quiet_by_g: dict[int, float]


@dataclass
class DateTemplate:
    date: str
    groups: list[tuple[list[str], np.ndarray]]
    tags: dict[str, TagTemplate]


def build_templates(clicks: dict) -> tuple[np.ndarray, np.ndarray, list[DateTemplate]]:
    with contextlib.redirect_stdout(io.StringIO()):
        pool, bias = cs.reference(clicks)
    dts: list[DateTemplate] = []
    for date in MEASURED:
        gs_raw = (cs.DEPTH | cs.SHARED_CLICKS)[date]
        groups_meta = []
        tags: dict[str, TagTemplate] = {}
        for gidx, off_dict in enumerate(gs_raw):
            g = cs.Group(date, gidx, off_dict, clicks)
            groups_meta.append((list(g.tags), g.offset.copy()))
            for w, o, tag in zip(g.whale, g.offset, g.tags):
                twice = np.concatenate([
                    cs.shared(w.t + o, v.t + q) - o
                    for v, q in zip(g.whale, g.offset)
                    if v is not w and date in cs.SHARED_CLICKS
                ] or [[]])
                quiet = cs.QUIET[date] - o if date in cs.QUIET else -np.inf
                low, high = cs.SPAN.get((date, gidx, tag), (0.0, np.inf))
                when = w.start[:, None] + cs.AGE
                blocked_time = cs.beside(when, twice) | (when < quiet)
                sure_here = ~cs.beside(w.end, twice)
                if tag not in tags:
                    room = np.full(len(w.start), np.nan, dtype=np.float64)
                    if len(w.start) > 1:
                        room[:-1] = (np.diff(w.start) - SILENCE) / 60.0
                    free_idx = np.flatnonzero(w.whole & (w.end >= quiet))
                    capped = np.full(len(w.start), np.nan, dtype=np.float64)
                    if len(free_idx) > 0:
                        cap = float(np.max(w.end[free_idx] - w.start[free_idx])) / 60.0
                        capped = np.minimum(room, cap)
                    tags[tag] = TagTemplate(
                        tag=tag, start=w.start.copy(), slot_room_min=room, capped_room_min=capped,
                        orig_length=(w.end - w.start).copy(), at_depth=w.at_depth.copy(),
                        stops=w.stops.copy(), seen_start=w.seen_start.copy(),
                        whole=w.whole.copy(), deep=(w.last_depth >= 100.0).copy(),
                        free=free_idx,
                        sure=sure_here.copy(), blocked_by_g={}, low_by_g={}, high_by_g={}, quiet_by_g={},
                    )
                else:
                    tags[tag].sure &= sure_here
                tags[tag].blocked_by_g[gidx] = blocked_time
                tags[tag].low_by_g[gidx] = float(low)
                tags[tag].high_by_g[gidx] = float(high)
                tags[tag].quiet_by_g[gidx] = float(quiet)
        dts.append(DateTemplate(date=date, groups=groups_meta, tags=tags))
    return pool, bias, dts


def apply_plant(tt: TagTemplate, order: np.ndarray, cuts: dict[int, float]) -> tuple[np.ndarray, np.ndarray]:
    length = tt.orig_length[order].copy()
    end = tt.start + length
    for slot, new_end in cuts.items():
        if new_end < end[slot]:
            end[slot] = new_end
            length[slot] = new_end - tt.start[slot]
    for slot in tt.free:
        if slot + 1 < len(tt.start):
            if end[slot] > tt.start[slot + 1] - SILENCE + 1e-6:
                raise AssertionError(f"Planted cut violated 480 s gap at slot {slot}")
    return length, end


def eval_world(
    dt: DateTemplate,
    orders: dict[str, np.ndarray],
    pool: np.ndarray,
    bias: np.ndarray,
    compute_room: bool = False,
    plant_spec: tuple[str, str, float, float] | None = None,
    rng_plant: np.random.Generator | None = None,
    only_band: str | None = None,
) -> dict[str, tuple[float, float, float, float]]:
    """Return {band: (forecast_adj_mean, raw_len_mean, room_gap_mean, capped_room_gap_mean)}."""
    lengths = {tg: tt.orig_length[orders[tg]].copy() for tg, tt in dt.tags.items()}
    ends = {tg: tt.start + lengths[tg] for tg, tt in dt.tags.items()}

    def find_stops(near: float, far: float, invert: bool) -> list[tuple[str, int, int, float]]:
        hits = []
        for gidx, (tag_names, offsets) in enumerate(dt.groups):
            for i, j in permutations(range(len(tag_names)), 2):
                lt, pt = tag_names[i], tag_names[j]
                ltt, ptt = dt.tags[lt], dt.tags[pt]
                lo_ord, po_ord = orders[lt], orders[pt]
                move = float(offsets[j] - offsets[i])
                p_ok = (
                    ptt.stops[po_ord] & ptt.deep[po_ord] & ptt.sure[po_ord]
                    & (ptt.start >= ptt.low_by_g[gidx])
                    & (ends[pt] <= ptt.high_by_g[gidx])
                    & (ends[pt] >= ptt.quiet_by_g[gidx])
                    & (ptt.seen_start[po_ord] | (near == 0.0 and math.isinf(far) and not invert))
                )
                p_idx = np.flatnonzero(p_ok)
                if p_idx.size == 0:
                    continue
                when = ends[pt][p_idx] + move
                dive = np.searchsorted(ltt.start, when, "right") - 1
                col = np.floor(when - ltt.start[np.maximum(dive, 0)]).astype(np.int64) - AGE0
                ok = (dive >= 0) & (col >= 0) & (col < AGE_LEN)
                if not np.any(ok):
                    continue
                l_low, l_high, l_blk = ltt.low_by_g[gidx], ltt.high_by_g[gidx], ltt.blocked_by_g[gidx]
                for pi, d_s, c, wt in zip(p_idx[ok], dive[ok], col[ok], when[ok]):
                    gap = abs(float(ltt.start[d_s] - ptt.start[pi] - move))
                    if not gap_in_band(gap, near, far, invert):
                        continue
                    b_l = int(lo_ord[d_s])
                    if (
                        ltt.whole[b_l] and ltt.sure[b_l] and ltt.at_depth[b_l, c]
                        and lengths[lt][d_s] > cs.AGE[c] + 10.0 and not l_blk[d_s, c]
                        and ltt.start[d_s] >= l_low and ends[lt][d_s] <= l_high
                    ):
                        hits.append((lt, int(d_s), int(c), float(wt)))
        return hits

    if plant_spec is not None:
        assert rng_plant is not None
        mode, tband, share, delta_min = plant_spec
        _, near_p, far_p, inv_p = next(b for b in BANDS if b[0] == tband)
        cuts_by_tag: dict[str, dict[int, float]] = {}
        for lt, d_s, _, wt in find_stops(near_p, far_p, inv_p):
            if rng_plant.random() < share:
                old_end = float(ends[lt][d_s])
                new_end = (
                    min(old_end, wt + float(rng_plant.uniform(15.0, 120.0)))
                    if mode == "A"
                    else min(old_end, max(wt + 15.0, old_end - delta_min * 60.0))
                )
                cuts_by_tag.setdefault(lt, {})[d_s] = min(cuts_by_tag.get(lt, {}).get(d_s, old_end), new_end)
        for lt, cuts in cuts_by_tag.items():
            lengths[lt], ends[lt] = apply_plant(dt.tags[lt], orders[lt], cuts)

    cache: dict[tuple[str, int], tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]] = {}

    def get_col(tg: str, col: int) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        got = cache.get((tg, col))
        if got is not None:
            return got
        tt, ord_, lng, en = dt.tags[tg], orders[tg], lengths[tg], ends[tg]
        al = tt.at_depth[ord_, col] & tt.whole[ord_] & (lng > float(cs.AGE[col]) + 10.0)
        af = al.astype(np.float64)
        fmean = (pool[col] + np.cumsum(af * lng) - af * lng) / (1.0 + np.cumsum(af) - af)
        fval = (lng - fmean - bias[col]) / 60.0
        rval = lng / 60.0
        elig = np.zeros(len(ord_), dtype=bool)
        for gi in tt.blocked_by_g:
            elig |= al & tt.sure[ord_] & ~tt.blocked_by_g[gi][:, col] & (tt.start >= tt.low_by_g[gi]) & (en <= tt.high_by_g[gi])
        room = np.where(elig, tt.slot_room_min, np.nan) if compute_room else np.empty(0)
        croom = np.where(elig, tt.capped_room_min, np.nan) if compute_room else np.empty(0)
        res = (np.where(elig, fval, np.nan), np.where(elig, rval, np.nan), room, croom)
        cache[(tg, col)] = res
        return res

    out: dict[str, tuple[float, float, float, float]] = {}
    bands_use = [b for b in BANDS if only_band is None or b[0] == only_band]
    for bname, near, far, inv in bands_use:
        hits = find_stops(near, far, inv)
        if not hits:
            out[bname] = (math.nan, math.nan, math.nan, math.nan)
            continue
        by_d: dict[tuple[str, int], list[int]] = {}
        for lt, d_s, c, _ in hits:
            by_d.setdefault((lt, d_s), []).append(c)

        res_m = []
        for m_idx in (0, 1, 2, 3):
            if m_idx >= 2 and not compute_room:
                res_m.append(math.nan)
                continue
            r_sum = 0.0
            cases = 0
            for (lt, d_s), cols in by_d.items():
                keep = [c for c in cols if int(np.sum(np.isfinite(get_col(lt, c)[m_idx]))) > 1]
                if not keep:
                    continue
                vals = np.zeros(len(lengths[lt]), dtype=np.float64)
                for c in keep:
                    vals += get_col(lt, c)[m_idx]
                fin = np.isfinite(vals)
                cnt = int(np.sum(fin))
                if cnt <= 1 or not np.isfinite(vals[d_s]):
                    continue
                r_sum += float((cnt * vals[d_s] - np.sum(vals[fin])) / (cnt - 1))
                cases += len(keep)
            res_m.append(r_sum / cases if cases > 0 else math.nan)
        out[bname] = (res_m[0], res_m[1], res_m[2], res_m[3])
    return out


def eval_feasible_null_trials(
    obs_mat: np.ndarray,
    ref_mat: np.ndarray,
    n_dates: int,
    matched7: bool,
    rng: np.random.Generator,
    t_trials: int = T_TRIALS,
    r_null: int = R_NULL,
    leave_one_out: bool = False,
) -> tuple[float, tuple[float, float], float, float]:
    """Vectorized disjoint-pool feasible-null evaluation.

    obs_mat, ref_mat: shape (M_dates, W_worlds), NaN where 0 cases.
    If leave_one_out=True, ref draws exclude o_w[i] from the shared pool so
    every observed world stays strictly outside its reference distribution
    while eliminating fixed between-pool mean offset (E[eff_feas] = 0).
    Returns (fa_or_power, wilson95, mean_eff_centered, mean_eff_raw).
    """
    m, w_obs = obs_mat.shape
    w_ref = ref_mat.shape[1]
    if leave_one_out and w_obs != w_ref:
        raise ValueError("leave_one_out requires obs_mat and ref_mat to have the same W")
    hits = 0
    valid = 0
    eff_c_sum = 0.0
    eff_r_sum = 0.0
    for _ in range(t_trials):
        d_idx = np.arange(m) if matched7 else rng.integers(0, m, size=n_dates)
        o_w = rng.integers(0, w_obs, size=len(d_idx))
        o_vals = obs_mat[d_idx, o_w]
        o_fin = np.isfinite(o_vals)
        if not np.any(o_fin):
            continue
        s_obs = float(np.mean(o_vals[o_fin]))

        if leave_one_out:
            u = rng.integers(0, w_ref - 1, size=(r_null, len(d_idx)))
            r_w = u + (u >= o_w[None, :])
        else:
            r_w = rng.integers(0, w_ref, size=(r_null, len(d_idx)))
        r_vals = ref_mat[d_idx[None, :], r_w]
        r_cnt = np.sum(np.isfinite(r_vals), axis=1)
        r_ok = r_cnt > 0
        if not np.any(r_ok):
            continue
        r_means = np.nansum(r_vals[r_ok], axis=1) / r_cnt[r_ok]
        p = (1.0 + float(np.sum(r_means <= s_obs))) / (1.0 + float(len(r_means)))
        if p <= 0.05:
            hits += 1
        eff_r_sum += s_obs
        eff_c_sum += s_obs - float(np.mean(r_means))
        valid += 1
    return hits / valid, wilson_ci(hits, valid), eff_c_sum / valid, eff_r_sum / valid


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("clall", type=pathlib.Path)
    args = ap.parse_args()

    clicks = cs.read(args.clall)
    pool, bias, dts = build_templates(clicks)
    m = len(dts)
    print(f"\nTEMPLATES: {m} measured dates: {[d.date for d in dts]}")

    # Slot-room vs length correlation inside free slots (structural diagnosis)
    corrs = []
    for dt in dts:
        for tt in dt.tags.values():
            f = tt.free
            rm = tt.slot_room_min[f]
            ln = tt.orig_length[f] / 60.0
            ok = np.isfinite(rm)
            if int(np.sum(ok)) >= 3 and np.std(rm[ok]) > 0 and np.std(ln[ok]) > 0:
                corrs.append(float(np.corrcoef(rm[ok], ln[ok])[0, 1]))
    print(f"DIAGNOSTIC corr(slot_room, dive_length) across {len(corrs)} tag schedules: mean={np.mean(corrs):+.3f}, median={np.median(corrs):+.3f}, pos={sum(c>0 for c in corrs)}/{len(corrs)}")

    # Single combined feasible null pool (leave-one-out disjoint per trial)
    rng_null = np.random.default_rng(3101)
    pool_store = {
        (b[0], k): np.full((m, W_POOL), np.nan)
        for b in BANDS
        for k in ("forecast_adj", "raw_len", "slot_room", "capped_room")
    }
    for di, dt in enumerate(dts):
        for wi in range(W_POOL):
            ords = {tg: fitted_one(tt.start, tt.orig_length, tt.free, rng_null) for tg, tt in dt.tags.items()}
            res = eval_world(dt, ords, pool, bias, compute_room=True)
            for bname, *_ in BANDS:
                pool_store[(bname, "forecast_adj")][di, wi] = res[bname][0]
                pool_store[(bname, "raw_len")][di, wi] = res[bname][1]
                pool_store[(bname, "slot_room")][di, wi] = res[bname][2]
                pool_store[(bname, "capped_room")][di, wi] = res[bname][3]

    # Unconstrained uniform shuffle ablation (ignoring 480 s gap)
    rng_uncon = np.random.default_rng(3199)
    uncon_store = {(b[0], k): np.full((m, W_UNCON), np.nan) for b in BANDS for k in ("forecast_adj", "raw_len")}
    for di, dt in enumerate(dts):
        for wi in range(W_UNCON):
            ords = {tg: unconstrained_one(len(tt.start), tt.free, rng_uncon) for tg, tt in dt.tags.items()}
            res = eval_world(dt, ords, pool, bias, compute_room=False)
            for bname, *_ in BANDS:
                uncon_store[(bname, "forecast_adj")][di, wi] = res[bname][0]
                uncon_store[(bname, "raw_len")][di, wi] = res[bname][1]

    print(f"\nDIAGNOSIS — MEAN FEASIBLE NULL GAP (stopped dive minus other alive dives, W_pool={W_POOL}/date):")
    for bname, *_ in BANDS:
        f_m = float(np.nanmean(pool_store[(bname, "forecast_adj")]))
        r_m = float(np.nanmean(pool_store[(bname, "raw_len")]))
        rm_m = float(np.nanmean(pool_store[(bname, "slot_room")]))
        crm_m = float(np.nanmean(pool_store[(bname, "capped_room")]))
        print(f"  {bname:8s}: forecast_adj={f_m:+.3f} min | raw_len={r_m:+.3f} min | slot_room_gap={rm_m:+.3f} min | capped_room_gap={crm_m:+.3f} min")

    print(f"\nDIAGNOSIS — PER-DATE FEASIBLE NULL MEANS (W_pool={W_POOL}/date):")
    for bname in ("all", "3_15m"):
        print(f"  [{bname}]")
        for di, dt in enumerate(dts):
            fm_d = float(np.nanmean(pool_store[(bname, "forecast_adj")][di]))
            rm_d = float(np.nanmean(pool_store[(bname, "raw_len")][di]))
            sr_d = float(np.nanmean(pool_store[(bname, "slot_room")][di]))
            cr_d = float(np.nanmean(pool_store[(bname, "capped_room")][di]))
            cov_d = int(np.sum(np.isfinite(pool_store[(bname, "forecast_adj")][di])))
            print(f"    {dt.date} (n={cov_d:4d}): forecast_adj={fm_d:+.3f} | raw_len={rm_d:+.3f} | slot_room={sr_d:+.3f} | capped_room={cr_d:+.3f}")

    print(f"\nDIAGNOSIS — UNCONSTRAINED UNIFORM SHUFFLE (no 480 s gap, W_uncon={W_UNCON}/date):")
    for bname, *_ in BANDS:
        uf_m = float(np.nanmean(uncon_store[(bname, "forecast_adj")]))
        ur_m = float(np.nanmean(uncon_store[(bname, "raw_len")]))
        print(f"  {bname:8s}: forecast_adj={uf_m:+.3f} min | raw_len={ur_m:+.3f} min")

    print(f"\nTEST 1 — CALIBRATION OF FEASIBLE-NULL same_minute() (alpha=0.05, LOO W_pool={W_POOL}, R_null={R_NULL}, T={T_TRIALS}):")
    rng_t = np.random.default_rng(4400)
    for bname in ("all", "3_15m", "outside"):
        for mname in ("forecast_adj", "raw_len"):
            if bname == "outside" and mname == "raw_len":
                continue
            pm = pool_store[(bname, mname)]
            fa, (lo, hi), ec, er = eval_feasible_null_trials(pm, pm, 7, True, rng_t, leave_one_out=True)
            v = "well-calibrated" if (lo >= 0.025 and hi <= 0.075) else ("anti-conservative" if lo > 0.075 else ("conservative" if hi < 0.025 else "borderline"))
            print(f"  matched-7 {bname:7s} {mname:12s}: FA={fa:.3f} (95% CI {lo:.3f}-{hi:.3f}), eff_feas={ec:+.3f} min (raw {er:+.3f}) [{v}]")
            if bname in ("all", "3_15m") and mname == "forecast_adj":
                for nd in CAL_NS:
                    fa2, (lo2, hi2), ec2, er2 = eval_feasible_null_trials(pm, pm, nd, False, rng_t, leave_one_out=True)
                    v2 = "well-calibrated" if (lo2 >= 0.025 and hi2 <= 0.075) else ("anti-conservative" if lo2 > 0.075 else ("conservative" if hi2 < 0.025 else "borderline"))
                    print(f"    N={nd:2d}    {bname:7s} {mname:12s}: FA={fa2:.3f} (95% CI {lo2:.3f}-{hi2:.3f}), eff_feas={ec2:+.3f} min (raw {er2:+.3f}) [{v2}]")

    # --- TEST 3: EXACT CALIBRATED POWER AT p_feas <= 0.05 ---
    scenarios = [
        ("A_10pct", "A", "all", 0.10, 0.0),
        ("A_20pct", "A", "all", 0.20, 0.0),
        ("A_30pct", "A", "all", 0.30, 0.0),
        ("A_20pct", "A", "3_15m", 0.20, 0.0),
        ("A_30pct", "A", "3_15m", 0.30, 0.0),
        ("B_1.5m_100%", "B", "all", 1.00, 1.5),
        ("B_3.0m_100%", "B", "all", 1.00, 3.0),
        ("B_1.5m_100%", "B", "3_15m", 1.00, 1.5),
        ("B_3.0m_100%", "B", "3_15m", 1.00, 3.0),
    ]
    print(f"\nTEST 3 — EXACT CALIBRATED POWER AT NOMINAL p_feas <= 0.05 (W_plant={W_PLANT}, W_pool={W_POOL}, R_null={R_NULL}, T={T_TRIALS}):")
    for idx_s, (sname, mode, tband, share, delta_min) in enumerate(scenarios):
        rng_s = np.random.default_rng(33000 + idx_s)
        pm_f = np.full((m, W_PLANT), np.nan)
        pm_r = np.full((m, W_PLANT), np.nan)
        for di, dt in enumerate(dts):
            for wi in range(W_PLANT):
                ords = {tg: fitted_one(tt.start, tt.orig_length, tt.free, rng_s) for tg, tt in dt.tags.items()}
                res = eval_world(dt, ords, pool, bias, False, (mode, tband, share, delta_min), rng_s, only_band=tband)
                pm_f[di, wi] = res[tband][0]
                pm_r[di, wi] = res[tband][1]
        for mname, pm in (("forecast_adj", pm_f), ("raw_len", pm_r)):
            rm = pool_store[(tband, mname)]
            first = None
            curve = []
            for nd in PLANT_NS:
                pw, (lo, hi), ec, _ = eval_feasible_null_trials(pm, rm, nd, False, rng_t, leave_one_out=False)
                if first is None and pw >= 0.80:
                    first = (nd, pw, lo, hi, ec)
                if nd in (7, 14, 20, 30, 45, 60, 100):
                    curve.append(f"N{nd}:{pw:.0%}")
            ft = ">100" if first is None else f"N={first[0]} ({first[1]:.1%}, 95% CI {first[2]:.1%}-{first[3]:.1%}, eff {first[4]:+.2f}m)"
            print(f"  {sname:12s} {tband:5s} {mname:12s} | 80%={ft:48s} | {' '.join(curve)}")


if __name__ == "__main__":
    main()