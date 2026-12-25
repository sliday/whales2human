"""False-alarm calibration and required new paired-tag dates for T-1229's
same-minute own-dive test under feasible 480 s-gap schedules.

Generates synthetic shuffled null worlds and planted response worlds from the
seven S429C MEASURED paired-tag templates. Does NOT rescore or print real dates.

Usage:
  python3 -IB experiments/t1229-feasible-power/score.py /path/to/clall.txt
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
W_NULL = 2000
W_PLANT = 1000
R_INNER = 499
T_TRIALS = 2000
NULL_NS = (7, 10, 15, 20, 30, 40)
PLANT_NS = (7, 10, 14, 20, 25, 30, 35, 45, 60, 80, 100)
AGE0 = int(cs.AGE[0])
AGE_LEN = len(cs.AGE)
SILENCE = float(cs.SILENCE)


def wilson_ci(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    if n <= 0:
        return (math.nan, math.nan)
    p = k / n
    denom = 1.0 + z * z / n
    center = (p + z * z / (2.0 * n)) / denom
    half = z * math.sqrt(p * (1.0 - p) / n + z * z / (4.0 * n * n)) / denom
    return (max(0.0, center - half), min(1.0, center + half))


def fitted_one(start: np.ndarray, length: np.ndarray, free: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """One uniform feasible permutation over free slots with >= 480 s gap before next start."""
    order = np.arange(len(start), dtype=np.int64)
    if len(free) == 0:
        return order
    room = np.diff(start)[free] - SILENCE + 1e-6
    vacant = np.ones(len(free), dtype=bool)
    for dive in free[np.argsort(-length[free], kind="stable")]:
        allowed = vacant & (room >= length[dive])
        if not np.any(allowed):
            raise ValueError("no admissible slot for a hunt")
        scores = np.where(allowed, rng.random(len(free)), -1.0)
        place = int(np.argmax(scores))
        order[free[place]] = dive
        vacant[place] = False
    # Feasibility assertion on every free slot
    for slot in free:
        if slot + 1 < len(start):
            if start[slot] + length[order[slot]] > start[slot + 1] - SILENCE + 1e-6:
                raise AssertionError(f"480 s feasibility violated at slot {slot}")
    return order


@dataclass
class TagTemplate:
    tag: str
    start: np.ndarray
    orig_length: np.ndarray
    orig_end: np.ndarray
    at_depth: np.ndarray
    stops: np.ndarray
    seen_start: np.ndarray
    whole: np.ndarray
    deep: np.ndarray
    free: np.ndarray
    sure: np.ndarray
    # Per group index (0 or 1 for sw15_078c) metadata
    blocked_by_g: dict[int, np.ndarray]
    low_by_g: dict[int, float]
    high_by_g: dict[int, float]
    quiet_by_g: dict[int, float]


@dataclass
class DateTemplate:
    date: str
    groups: list[tuple[list[str], np.ndarray]]  # (tag_names, offsets)
    tags: dict[str, TagTemplate]


def build_templates(clicks: dict) -> tuple[np.ndarray, np.ndarray, list[DateTemplate]]:
    with contextlib.redirect_stdout(io.StringIO()):
        pool, bias = cs.reference(clicks)
    date_templates: list[DateTemplate] = []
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
                    length = w.end - w.start
                    tags[tag] = TagTemplate(
                        tag=tag,
                        start=w.start.copy(),
                        orig_length=length.copy(),
                        orig_end=w.end.copy(),
                        at_depth=w.at_depth.copy(),
                        stops=w.stops.copy(),
                        seen_start=w.seen_start.copy(),
                        whole=w.whole.copy(),
                        deep=(w.last_depth >= 100.0).copy(),
                        free=np.flatnonzero(w.whole & (w.end >= quiet)),
                        sure=sure_here.copy(),
                        blocked_by_g={},
                        low_by_g={},
                        high_by_g={},
                        quiet_by_g={},
                    )
                else:
                    tags[tag].sure &= sure_here
                tags[tag].blocked_by_g[gidx] = blocked_time
                tags[tag].low_by_g[gidx] = float(low)
                tags[tag].high_by_g[gidx] = float(high)
                tags[tag].quiet_by_g[gidx] = float(quiet)
        date_templates.append(DateTemplate(date=date, groups=groups_meta, tags=tags))
    return pool, bias, date_templates


def apply_plant(
    tag_t: TagTemplate,
    order: np.ndarray,
    cuts: dict[int, float],
) -> tuple[np.ndarray, np.ndarray]:
    """Return (length_at_slot, end_at_slot) after applying dive-end cuts.

    Every cut satisfies stop_time + 15 <= new_end <= old_end (preserves 480 s gap).
    """
    length = tag_t.orig_length[order].copy()
    end = tag_t.start + length
    for slot, new_end in cuts.items():
        if new_end < end[slot]:
            end[slot] = new_end
            length[slot] = new_end - tag_t.start[slot]
    # Re-verify 480 s feasibility across free slots
    for slot in tag_t.free:
        if slot + 1 < len(tag_t.start):
            if end[slot] > tag_t.start[slot + 1] - SILENCE + 1e-6:
                raise AssertionError(f"Planted cut violated 480 s gap at slot {slot}")
    return length, end


def eval_same_minute_date(
    dt: DateTemplate,
    orders: dict[str, np.ndarray],
    pool: np.ndarray,
    bias: np.ndarray,
    rng_null: np.random.Generator,
    plant_spec: tuple[str, str, float, float] | None = None,
    rng_plant: np.random.Generator | None = None,
) -> dict[tuple[str, str], tuple[float, np.ndarray, int] | None]:
    """Evaluate same-minute own-dive test on one synthetic feasible world.

    plant_spec = (mode, target_band, share, delta_min)
      mode = 'A': prompt stop (stop_time + Uniform(15, 120) s)
      mode = 'B': early-ascent shift (max(stop_time + 15, end - delta_min * 60))
    Returns {(band_name, metric_name): (real_mean, drawn_array[R_INNER], cases) | None}.
    """
    # Compute base lengths/ends per tag
    lengths: dict[str, np.ndarray] = {}
    ends: dict[str, np.ndarray] = {}
    for tg, tt in dt.tags.items():
        ord_ = orders[tg]
        lengths[tg] = tt.orig_length[ord_].copy()
        ends[tg] = tt.start + lengths[tg]

    def find_stops_for_band(
        cur_lengths: dict[str, np.ndarray],
        cur_ends: dict[str, np.ndarray],
        near: float,
        far: float,
        invert: bool,
    ) -> list[tuple[str, int, int, int, float]]:
        """Return qualifying (listener_tag, gidx, listener_slot, col, stop_time) list."""
        hits = []
        for gidx, (tag_names, offsets) in enumerate(dt.groups):
            for i, j in permutations(range(len(tag_names)), 2):
                lt, pt = tag_names[i], tag_names[j]
                ltt, ptt = dt.tags[lt], dt.tags[pt]
                lo_ord, po_ord = orders[lt], orders[pt]
                move = float(offsets[j] - offsets[i])

                # Partner eligible stops
                p_low, p_high, p_quiet = ptt.low_by_g[gidx], ptt.high_by_g[gidx], ptt.quiet_by_g[gidx]
                p_ok = (
                    ptt.stops[po_ord]
                    & ptt.deep[po_ord]
                    & ptt.sure[po_ord]
                    & (ptt.start >= p_low)
                    & (cur_ends[pt] <= p_high)
                    & (cur_ends[pt] >= p_quiet)
                    & (ptt.seen_start[po_ord] | (near == 0.0 and math.isinf(far) and not invert))
                )
                p_idx = np.flatnonzero(p_ok)
                if p_idx.size == 0:
                    continue
                when = cur_ends[pt][p_idx] + move
                dive = np.searchsorted(ltt.start, when, "right") - 1
                age = np.floor(when - ltt.start[np.maximum(dive, 0)]).astype(np.int64)
                col = age - AGE0
                in_bounds = (dive >= 0) & (col >= 0) & (col < AGE_LEN)
                if not np.any(in_bounds):
                    continue
                l_low, l_high = ltt.low_by_g[gidx], ltt.high_by_g[gidx]
                l_blk = ltt.blocked_by_g[gidx]
                for pi, d_s, c, wt in zip(p_idx[in_bounds], dive[in_bounds], col[in_bounds], when[in_bounds]):
                    gap = abs(float(ltt.start[d_s] - ptt.start[pi] - move))
                    if invert:
                        if not (gap < near or gap >= far):
                            continue
                    else:
                        if not (gap >= near and gap < far):
                            continue
                    b_l = int(lo_ord[d_s])
                    if not (
                        ltt.whole[b_l]
                        and ltt.sure[b_l]
                        and ltt.at_depth[b_l, c]
                        and cur_lengths[lt][d_s] > cs.AGE[c] + 10.0
                        and not l_blk[d_s, c]
                        and ltt.start[d_s] >= l_low
                        and cur_ends[lt][d_s] <= l_high
                    ):
                        continue
                    hits.append((lt, gidx, int(d_s), int(c), float(wt)))
        return hits

    # Optional planting on qualifying stops in the unmodified feasible world
    if plant_spec is not None:
        assert rng_plant is not None
        mode, tband, share, delta_min = plant_spec
        _, near_p, far_p, inv_p = next(b for b in BANDS if b[0] == tband)
        base_hits = find_stops_for_band(lengths, ends, near_p, far_p, inv_p)
        cuts_by_tag: dict[str, dict[int, float]] = {}
        for lt, _, d_s, _, wt in base_hits:
            if rng_plant.random() < share:
                old_end = float(ends[lt][d_s])
                if mode == "A":
                    new_end = min(old_end, wt + float(rng_plant.uniform(15.0, 120.0)))
                elif mode == "B":
                    new_end = min(old_end, max(wt + 15.0, old_end - delta_min * 60.0))
                else:
                    raise ValueError(f"Unknown mode: {mode}")
                prev = cuts_by_tag.setdefault(lt, {}).get(d_s, old_end)
                cuts_by_tag[lt][d_s] = min(prev, new_end)
        for lt, cuts in cuts_by_tag.items():
            lengths[lt], ends[lt] = apply_plant(dt.tags[lt], orders[lt], cuts)

    # Precompute needed tag-column forecast/raw vectors on demand
    cache_tag_col: dict[tuple[str, int], tuple[np.ndarray, np.ndarray]] = {}

    def get_tag_col(tag: str, col: int) -> tuple[np.ndarray, np.ndarray]:
        key = (tag, col)
        got = cache_tag_col.get(key)
        if got is not None:
            return got
        tt = dt.tags[tag]
        ord_ = orders[tag]
        lng = lengths[tag]
        en = ends[tag]
        age_val = float(cs.AGE[col])
        alive_base = tt.at_depth[ord_, col] & tt.whole[ord_] & (lng > age_val + 10.0)
        # Forecast uses earlier dives of this tag in the synthetic world
        alive_f = alive_base.astype(np.float64)
        tot_prev = np.cumsum(alive_f * lng) - alive_f * lng
        cnt_prev = np.cumsum(alive_f) - alive_f
        fmean = (pool[col] + tot_prev) / (1.0 + cnt_prev)
        fval_all = (lng - fmean - bias[col]) / 60.0
        rval_all = lng / 60.0
        # Eligible in ANY group of this tag (matches checks.joined())
        elig = np.zeros(len(ord_), dtype=bool)
        for gidx in tt.blocked_by_g:
            elig |= (
                alive_base
                & tt.sure[ord_]
                & ~tt.blocked_by_g[gidx][:, col]
                & (tt.start >= tt.low_by_g[gidx])
                & (en <= tt.high_by_g[gidx])
            )
        res = (np.where(elig, fval_all, np.nan), np.where(elig, rval_all, np.nan))
        cache_tag_col[key] = res
        return res

    out: dict[tuple[str, str], tuple[float, np.ndarray, int] | None] = {}
    for bname, near, far, inv in BANDS:
        hits = find_stops_for_band(lengths, ends, near, far, inv)
        if not hits:
            out[(bname, "forecast_adj")] = None
            out[(bname, "raw_len")] = None
            continue
        by_dive: dict[tuple[str, int], list[int]] = {}
        for lt, _, d_s, c, _ in hits:
            by_dive.setdefault((lt, d_s), []).append(c)
        for m_idx, mname in enumerate(("forecast_adj", "raw_len")):
            real_sum = 0.0
            drawn_sum = np.zeros(R_INNER, dtype=np.float64)
            cases = 0
            for (lt, d_s), cols in by_dive.items():
                keep_cols = []
                for c in cols:
                    vals_c = get_tag_col(lt, c)[m_idx]
                    if int(np.sum(np.isfinite(vals_c))) > 1:
                        keep_cols.append(c)
                if not keep_cols:
                    continue
                n_d = len(lengths[lt])
                vals = np.zeros(n_d, dtype=np.float64)
                for c in keep_cols:
                    vals += get_tag_col(lt, c)[m_idx]
                fin = np.isfinite(vals)
                alive_cnt = int(np.sum(fin))
                if alive_cnt <= 1:
                    continue
                gap = (alive_cnt * vals - float(np.sum(vals[fin]))) / (alive_cnt - 1)
                if not np.isfinite(gap[d_s]):
                    continue
                real_sum += float(gap[d_s])
                drawn_sum += rng_null.choice(gap[fin], size=R_INNER, replace=True)
                cases += len(keep_cols)
            out[(bname, mname)] = (real_sum / cases, drawn_sum / cases, cases) if cases > 0 else None
    return out


def aggregate_trials(
    per_date: list[list[tuple[float, np.ndarray, int] | None]],
    n_dates: int,
    matched7: bool,
    rng: np.random.Generator,
    cutoff: float = 0.05,
    t_trials: int = T_TRIALS,
) -> tuple[float, float, float, float, float, tuple[float, float]]:
    """Return (rate_at_cutoff, mean_eff, p05, rate_nom05, n_valid, wilson95_at_cutoff)."""
    m = len(per_date)
    w_len = len(per_date[0])
    ps = np.empty(t_trials, dtype=np.float64)
    effs = np.empty(t_trials, dtype=np.float64)
    valid_n = 0
    for ti in range(t_trials):
        if matched7:
            d_idxs = np.arange(m)
        else:
            d_idxs = rng.integers(0, m, size=n_dates)
        w_idxs = rng.integers(0, w_len, size=len(d_idxs))
        reals = []
        nulls = []
        for di, wi in zip(d_idxs, w_idxs):
            item = per_date[di][wi]
            if item is not None:
                reals.append(item[0])
                nulls.append(item[1])
        if not reals:
            continue
        s = float(np.mean(reals))
        s0 = np.mean(nulls, axis=0)
        effs[valid_n] = s
        ps[valid_n] = (1.0 + float(np.sum(s0 <= s))) / (1.0 + R_INNER)
        valid_n += 1
    ps = ps[:valid_n]
    effs = effs[:valid_n]
    k_nom = int(np.sum(ps <= 0.05))
    k_cut = int(np.sum(ps <= cutoff))
    p05 = float(np.quantile(ps, 0.05)) if valid_n > 0 else math.nan
    return k_cut / valid_n, float(np.mean(effs)), p05, k_nom / valid_n, valid_n, wilson_ci(k_cut, valid_n)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("clall", type=pathlib.Path)
    args = ap.parse_args()

    clicks = cs.read(args.clall)
    pool, bias, dts = build_templates(clicks)
    print(f"\nTEMPLATES: {len(dts)} measured dates: {[d.date for d in dts]}")

    # --- QUESTION 1: NULL FALSE-ALARM CALIBRATION ---
    rng = np.random.default_rng(1229)
    null_store: dict[tuple[str, str], list[list]] = {
        (b[0], m): [[] for _ in dts]
        for b in BANDS for m in ("forecast_adj", "raw_len")
    }
    yield_stats: dict[str, list[int]] = {b[0]: [] for b in BANDS}
    for di, dt in enumerate(dts):
        for _ in range(W_NULL):
            orders = {tg: fitted_one(tt.start, tt.orig_length, tt.free, rng) for tg, tt in dt.tags.items()}
            res = eval_same_minute_date(dt, orders, pool, bias, rng)
            for key, val in res.items():
                null_store[key][di].append(val)
                if key[1] == "forecast_adj":
                    yield_stats[key[0]].append(0 if val is None else val[2])

    print("\nDATE-LEVEL YIELD IN FEASIBLE NULL WORLDS (forecast_adj, per date):")
    for bname, *_ in BANDS:
        arr = np.asarray(yield_stats[bname], dtype=float)
        print(f"  {bname:8s}: mean_cases={arr.mean():.2f}, median={np.median(arr):.1f}, P(>=1 case)={np.mean(arr >= 1):.3f}, P(>=3 cases)={np.mean(arr >= 3):.3f}")

    print("\nQUESTION 1 — NULL FALSE-ALARM CALIBRATION (nominal alpha=0.05, T=2000 trials):")
    p05_map: dict[tuple[str, str, int], float] = {}
    rng_t = np.random.default_rng(2229)
    for bname, *_ in BANDS:
        for mname in ("forecast_adj", "raw_len"):
            key = (bname, mname)
            r_cut, m_eff, p05, r_nom, nv, (lo, hi) = aggregate_trials(null_store[key], 7, True, rng_t, 0.05)
            verdict = "well-calibrated" if (lo >= 0.03 and hi <= 0.07) else ("anti-conservative" if lo > 0.07 else ("conservative" if hi < 0.03 else "borderline"))
            print(f"  matched-7 {bname:7s} {mname:12s}: FA={r_nom:.3f} (95% CI {lo:.3f}-{hi:.3f}), mean_eff={m_eff:+.3f} min, p05={p05:.3f} [{verdict}]")
            for nd in NULL_NS:
                _, m_eff2, p05_2, r_nom2, _, (lo2, hi2) = aggregate_trials(null_store[key], nd, False, rng_t, 0.05)
                p05_map[(bname, mname, nd)] = p05_2
                if mname == "forecast_adj" and bname in ("all", "3_15m") and nd in (7, 15, 20, 40):
                    print(f"    N={nd:2d}      {bname:7s} {mname:12s}: FA={r_nom2:.3f} (95% CI {lo2:.3f}-{hi2:.3f}), mean_eff={m_eff2:+.3f} min, p05={p05_2:.3f}")

    # --- QUESTION 2: REQUIRED DATES FOR 80% POWER ---
    scenarios = [
        ("A_10pct", "A", "all", 0.10, 0.0),
        ("A_20pct", "A", "all", 0.20, 0.0),
        ("A_30pct", "A", "all", 0.30, 0.0),
        ("A_20pct", "A", "3_15m", 0.20, 0.0),
        ("A_30pct", "A", "3_15m", 0.30, 0.0),
        ("B_1.5m_100%", "B", "all", 1.00, 1.5),
        ("B_3.0m_100%", "B", "all", 1.00, 3.0),
        ("B_1.5m_50%", "B", "all", 0.50, 1.5),
        ("B_1.5m_100%", "B", "3_15m", 1.00, 1.5),
        ("B_3.0m_100%", "B", "3_15m", 1.00, 3.0),
        ("B_3.0m_50%", "B", "3_15m", 0.50, 3.0),
    ]
    print("\nQUESTION 2 — POWER & REQUIRED NEW PAIRED-TAG DATES FOR >=80% POWER (forecast_adj, W_plant=1000):")
    for idx_s, (sname, mode, tband, share, delta_min) in enumerate(scenarios):
        rng_s = np.random.default_rng(12290 + idx_s)
        store_f: list[list] = [[] for _ in dts]
        store_r: list[list] = [[] for _ in dts]
        for di, dt in enumerate(dts):
            for _ in range(W_PLANT):
                orders = {tg: fitted_one(tt.start, tt.orig_length, tt.free, rng_s) for tg, tt in dt.tags.items()}
                res = eval_same_minute_date(dt, orders, pool, bias, rng_s, (mode, tband, share, delta_min), rng_s)
                store_f[di].append(res[(tband, "forecast_adj")])
                store_r[di].append(res[(tband, "raw_len")])
        for mname, st in (("forecast_adj", store_f), ("raw_len", store_r)):
            if mname == "raw_len" and sname not in ("A_20pct", "B_3.0m_100%"):
                continue
            p05_ref = p05_map.get((tband, mname, 20), 0.05)
            # Use nominal 0.05 AND conservative min(0.05, p05_ref)
            cal_cut = min(0.05, p05_ref)
            first_nom = None
            first_cal = None
            line_parts = []
            for nd in PLANT_NS:
                r_cal, meff, _, r_nom, _, (lo, hi) = aggregate_trials(st, nd, False, rng_t, cal_cut)
                if first_nom is None and r_nom >= 0.80:
                    first_nom = (nd, r_nom, lo, hi, meff)
                if first_cal is None and r_cal >= 0.80:
                    first_cal = (nd, r_cal)
                if nd in (7, 14, 20, 30, 45, 60, 100):
                    line_parts.append(f"N{nd}:{r_nom:.0%}")
            fn = f">100" if first_nom is None else f"{first_nom[0]} ({first_nom[1]:.1%}, eff {first_nom[4]:+.2f}m)"
            fc = f">100" if first_cal is None else f"{first_cal[0]} ({first_cal[1]:.1%})"
            print(f"  {sname:12s} {tband:5s} {mname:12s} | 80% nom={fn:26s} | cal({cal_cut:.3f})={fc:14s} | {' '.join(line_parts)}")


if __name__ == "__main__":
    main()