"""Azores sw17_196a follow-up to T-1767 fourth plan (two kinds of pause + prey-echo rival).

Usage:
  python3 -IB experiments/azores-two-pauses/score.py /path/to/sw17_196a_dir
"""
import argparse
import hashlib
import math
import pathlib
import random
from collections import Counter

import numpy as np
import scipy.io as sio

EXPECTED_SHA = {
    "sw17_196a_data.mat": "8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004",
    "sw17_196a_dive.mat": "64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6",
    "sw17_196a_echo.mat": "e1791fb944c9d9a43f5f69e8ca1170c90b968d3aaaafaff5a23a40b6cbe2ebcf",
    "sw17_196a_buzz.mat": "d62e28bd05bfb7c9d1ede1f973c5716268e57d3ee0993db7f5824ea7428954a2",
}

USUAL_MIN, USUAL_MAX = 0.2, 2.5
PAUSE_MIN = 3.0
MIN_RUN = 21
BOTTOM_DEPTH_MIN = 300.0
BOTTOM_FRAC = 0.8
MAX_VSPEED = 0.5
BEFORE_WIN = (-2.0, 0.0)
REST_WIN = (-12.0, -6.0)
LOG_EPS = 1e-4
ECHO_WIN = (-5.0, 0.0)
SHIFT_WINS = ((-15.0, -10.0), (-65.0, -60.0))
BUZZ_OVERLAP_WIN = (-5.0, 5.0)
N_BOOT = 10_000
SEED = 1767


def verify_sha(root: pathlib.Path) -> None:
    for name, want in EXPECTED_SHA.items():
        path = root / name
        got = hashlib.sha256(path.read_bytes()).hexdigest()
        if got != want:
            raise ValueError(f"SHA-256 mismatch for {name}: got {got}, expected {want}")


def consecutive_runs(gaps: np.ndarray) -> np.ndarray:
    """Count consecutive usual gaps ending at each gap index."""
    ok = (gaps >= USUAL_MIN) & (gaps <= USUAL_MAX)
    idx = np.arange(len(gaps))
    last_bad = np.maximum.accumulate(np.where(ok, -1, idx))
    return idx - last_bad


def classify_ratio(last_log: float) -> tuple[bool, bool, bool]:
    """Return (announced, abrupt_even, abrupt_wide)."""
    announced = math.log(1.05) < last_log < math.log(1.40)
    even = abs(last_log) < math.log(1.02)
    wide = math.log(0.95) < last_log < math.log(1.02)
    return announced, even, wide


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


def pitch_move_diff(pitch_arr: np.ndarray, dive_start: float, fs: float, t_val: float) -> float | None:
    """Log mean |d(pitch)/dt| in [-2, 0] minus [-12, -6] s, matching move.py."""
    w_start = int(round((t_val + REST_WIN[0] - dive_start) * fs))
    w_end = int(round((t_val + BEFORE_WIN[1] - dive_start) * fs))
    if w_start < 0 or w_end > len(pitch_arr) or w_end <= w_start:
        return None
    if not np.isfinite(pitch_arr[w_start:w_end]).all():
        return None
    pitch_rate = np.concatenate(([0.0], np.abs(np.diff(pitch_arr)))) * fs
    a0 = int(round((t_val + BEFORE_WIN[0] - dive_start) * fs))
    b0 = int(round((t_val + BEFORE_WIN[1] - dive_start) * fs))
    a1 = int(round((t_val + REST_WIN[0] - dive_start) * fs))
    b1 = int(round((t_val + REST_WIN[1] - dive_start) * fs))
    if b0 <= a0 or b1 <= a1:
        return None
    before = float(np.mean(pitch_rate[a0:b0]))
    rest = float(np.mean(pitch_rate[a1:b1]))
    return math.log(before + LOG_EPS) - math.log(rest + LOG_EPS)


def window_count(times: np.ndarray, t0: float, t1: float) -> int:
    if times.size == 0:
        return 0
    return int(np.sum((times >= t0) & (times <= t1)))


def overlaps_any(intervals: list[tuple[float, float]], t0: float, t1: float) -> bool:
    return any(end >= t0 and start <= t1 for start, end in intervals)


def starts_in_any(intervals: list[tuple[float, float]], t0: float, t1: float) -> bool:
    return any(t0 <= start <= t1 for start, _ in intervals)


def extract_events(root: pathlib.Path) -> tuple[list[dict], Counter, dict[int, int]]:
    verify_sha(root)
    whale = sio.loadmat(root / "sw17_196a_data.mat", simplify_cells=True)["whale"]
    diving = sio.loadmat(root / "sw17_196a_dive.mat", simplify_cells=True)["diving"]
    echo = sio.loadmat(root / "sw17_196a_echo.mat", simplify_cells=True)["echo"]
    buzz = sio.loadmat(root / "sw17_196a_buzz.mat", simplify_cells=True)["buzz"]

    assert len(whale) == len(diving) == len(echo) == 27
    echo_by_dive = {int(row["dive_no"]): row for row in echo}
    buzz_by_dive: dict[int, list[tuple[float, float]]] = {}
    for row in buzz:
        dno = int(row["dive_no"])
        buzz_by_dive.setdefault(dno, []).append((float(row["start"]), float(row["end"])))

    counts = Counter()
    events: list[dict] = []
    dive_total_clicks: dict[int, int] = {}

    for idx, wrow in enumerate(whale):
        dno = int(wrow["dive_no"])
        if dno != idx + 1:
            raise ValueError(f"Expected dive_no {idx + 1}, got {dno}")
        drow = diving[idx]
        erow = echo_by_dive[dno]
        fs = float(drow["depth_fs"])
        dive_start = float(drow["dive_start"])
        dive_end = float(drow["dive_end"])
        max_depth = float(drow["max_depth"])
        depth_arr = np.asarray(drow["depth_data"], dtype=float)
        pitch_arr = np.asarray(drow["pitch_data"], dtype=float)
        if depth_arr.shape != pitch_arr.shape:
            raise ValueError(f"Depth/pitch shape mismatch on dive {dno}")

        cl_raw = np.atleast_1d(np.asarray(wrow["CLclean"], dtype=float))
        epc_raw = np.atleast_1d(np.asarray(wrow["echo_per_click"], dtype=float))
        echo_annotated = True
        if epc_raw.shape != cl_raw.shape:
            if epc_raw.size == 1 and not np.isfinite(epc_raw[0]):
                echo_annotated = False
                epc_raw = np.full(cl_raw.shape, np.nan, dtype=float)
            else:
                raise ValueError(f"CLclean/echo_per_click mismatch on dive {dno}: {cl_raw.shape} vs {epc_raw.shape}")

        finite_mask = np.isfinite(cl_raw)
        counts["nonfinite_clicks"] += int(np.sum(~finite_mask))
        cl_fin = cl_raw[finite_mask]
        epc_fin = epc_raw[finite_mask]
        order = np.argsort(cl_fin, kind="mergesort")
        cl_sorted = cl_fin[order]
        epc_sorted = epc_fin[order]
        uniq_mask = np.ones(len(cl_sorted), dtype=bool)
        if len(cl_sorted) > 1:
            uniq_mask[1:] = cl_sorted[1:] != cl_sorted[:-1]
        counts["duplicate_clicks"] += int(np.sum(~uniq_mask))
        t = cl_sorted[uniq_mask]
        epc = epc_sorted[uniq_mask]
        dive_total_clicks[dno] = len(t)
        counts["unique_clicks"] += len(t)

        if len(t) > 0 and (t[0] < dive_start - 1e-6 or t[-1] > dive_end + 1e-6):
            raise ValueError(f"CLclean out of [dive_start, dive_end] on dive {dno}")
        if len(t) < 2:
            continue

        prey_raw = np.atleast_1d(np.asarray(erow["prey_midtime"], dtype=float)) if erow["prey_midtime"] is not None else np.array([], dtype=float)
        if prey_raw.size == 1 and not np.isfinite(prey_raw[0]):
            echo_annotated = False
        prey_times = prey_raw[np.isfinite(prey_raw)]
        if not echo_annotated:
            counts["unannotated_echo_dives"] += 1
        buzzes = buzz_by_dive.get(dno, [])

        gaps = np.diff(t)
        runs = consecutive_runs(gaps)

        for e in range(len(gaps)):
            if gaps[e] < PAUSE_MIN:
                counts["non_pause_gaps"] += 1
                continue
            counts["all_pauses_3s"] += 1
            if e <= 6:
                counts["excl_e_le_6"] += 1
                continue
            if runs[e - 1] < MIN_RUN:
                counts["excl_run_lt_21"] += 1
                continue
            counts["regular_pauses_21"] += 1

            t_e = float(t[e])
            z_e = interp_depth(depth_arr, dive_start, fs, t_e)
            if max_depth < BOTTOM_DEPTH_MIN:
                counts["excl_shallow_dive"] += 1
                continue
            if not math.isfinite(z_e) or z_e < BOTTOM_FRAC * max_depth:
                counts["excl_above_80pct"] += 1
                continue
            back = int(np.searchsorted(t, t_e - 20.0))
            z_back = interp_depth(depth_arr, dive_start, fs, float(t[back]))
            dt = max(t_e - float(t[back]), 1.0)
            vspeed = abs(z_e - z_back) / dt
            if not math.isfinite(vspeed) or vspeed >= MAX_VSPEED:
                counts["excl_vspeed_ge_05"] += 1
                continue
            counts["bottom_pauses"] += 1

            prior5 = gaps[e - 6 : e - 1]
            med5 = float(np.median(prior5))
            last_log = math.log(float(gaps[e - 1]) / med5)
            announced, even, wide = classify_ratio(last_log)
            if not (announced or even or wide):
                counts["abstain_ratio"] += 1
                continue

            move_diff = pitch_move_diff(pitch_arr, dive_start, fs, t_e)
            if move_diff is None:
                counts["excl_sensor_window"] += 1

            if echo_annotated:
                prey_5_cnt = window_count(prey_times, t_e + ECHO_WIN[0], t_e + ECHO_WIN[1])
                s1_ok = (t_e + SHIFT_WINS[0][0]) >= dive_start
                s2_ok = (t_e + SHIFT_WINS[1][0]) >= dive_start
                prey_s1_cnt = window_count(prey_times, t_e + SHIFT_WINS[0][0], t_e + SHIFT_WINS[0][1]) if s1_ok else None
                prey_s2_cnt = window_count(prey_times, t_e + SHIFT_WINS[1][0], t_e + SHIFT_WINS[1][1]) if s2_ok else None
                epc_last = int(epc[e] > 0) if math.isfinite(float(epc[e])) else None
                epc_slice = epc[max(0, e - 4) : e + 1]
                epc_5 = int(np.sum(epc_slice[np.isfinite(epc_slice)]) > 0) if np.isfinite(epc_slice).any() else None
            else:
                prey_5_cnt = prey_s1_cnt = prey_s2_cnt = epc_last = epc_5 = None
            bz_overlap = overlaps_any(buzzes, t_e + BUZZ_OVERLAP_WIN[0], t_e + BUZZ_OVERLAP_WIN[1])
            bz_in_pause = starts_in_any(buzzes, t_e, t_e + float(gaps[e]))

            events.append({
                "dive": dno,
                "t": t_e,
                "depth": z_e,
                "max_depth": max_depth,
                "vspeed": vspeed,
                "run": int(runs[e - 1]),
                "log_length": math.log(int(runs[e - 1])),
                "gap_pause": float(gaps[e]),
                "log_pause": math.log(float(gaps[e])),
                "ratio": math.exp(last_log),
                "last_log": last_log,
                "announced": announced,
                "even": even,
                "wide": wide,
                "pitch_move": move_diff,
                "echo_annotated": echo_annotated,
                "prey_5_cnt": prey_5_cnt,
                "prey_5_any": int(prey_5_cnt > 0) if prey_5_cnt is not None else None,
                "prey_s1_cnt": prey_s1_cnt,
                "prey_s1_any": int(prey_s1_cnt > 0) if prey_s1_cnt is not None else None,
                "prey_s2_cnt": prey_s2_cnt,
                "prey_s2_any": int(prey_s2_cnt > 0) if prey_s2_cnt is not None else None,
                "epc_last": epc_last,
                "epc_5": epc_5,
                "bz_overlap": bz_overlap,
                "bz_in_pause": bz_in_pause,
            })

    return events, counts, dive_total_clicks


def quantile_sorted(vals: list[float], p: float) -> float:
    idx = p * (len(vals) - 1)
    lo = int(math.floor(idx))
    hi = min(lo + 1, len(vals) - 1)
    frac = idx - lo
    return vals[lo] + frac * (vals[hi] - vals[lo])


def dive_bootstrap(events: list[dict], field: str, other_key: str, flip: bool = False) -> dict:
    """Compute announced-minus-other (or other-minus-announced if flip=True) with dive-cluster 97.5% CI."""
    by_dive: dict[int, tuple[list[float], list[float]]] = {}
    for ev in events:
        val = ev[field]
        if val is None:
            continue
        d = ev["dive"]
        if d not in by_dive:
            by_dive[d] = ([], [])
        if ev["announced"]:
            by_dive[d][0].append(float(val))
        if ev[other_key]:
            by_dive[d][1].append(float(val))

    all_a = [v for a, _ in by_dive.values() for v in a]
    all_b = [v for _, b in by_dive.values() for v in b]
    dives_a = sum(1 for a, _ in by_dive.values() if a)
    dives_b = sum(1 for _, b in by_dive.values() if b)
    active_dives = sorted(d for d, (a, b) in by_dive.items() if a or b)
    paired_dives = sorted(d for d, (a, b) in by_dive.items() if a and b)

    if not all_a or not all_b:
        return {"n_a": len(all_a), "n_b": len(all_b), "defined": 0, "est": math.nan}

    sign = -1.0 if flip else 1.0
    est = sign * (sum(all_a) / len(all_a) - sum(all_b) / len(all_b))

    rng = random.Random(SEED)
    draws: list[float] = []
    m = len(active_dives)
    sums_a = [sum(by_dive[d][0]) for d in active_dives]
    cnts_a = [len(by_dive[d][0]) for d in active_dives]
    sums_b = [sum(by_dive[d][1]) for d in active_dives]
    cnts_b = [len(by_dive[d][1]) for d in active_dives]
    for _ in range(N_BOOT):
        sa = ca = sb = cb = 0.0
        for _ in range(m):
            j = rng.randrange(m)
            sa += sums_a[j]
            ca += cnts_a[j]
            sb += sums_b[j]
            cb += cnts_b[j]
        if ca > 0 and cb > 0:
            draws.append(sign * (sa / ca - sb / cb))
    draws.sort()
    lo = quantile_sorted(draws, 0.0125) if draws else math.nan
    hi = quantile_sorted(draws, 0.9875) if draws else math.nan

    lodo: list[float] = []
    for drop_d in active_dives:
        sa = sum(sum(by_dive[d][0]) for d in active_dives if d != drop_d)
        ca = sum(len(by_dive[d][0]) for d in active_dives if d != drop_d)
        sb = sum(sum(by_dive[d][1]) for d in active_dives if d != drop_d)
        cb = sum(len(by_dive[d][1]) for d in active_dives if d != drop_d)
        if ca > 0 and cb > 0:
            lodo.append(sign * (sa / ca - sb / cb))

    dive_diffs = [
        sign * (sum(by_dive[d][0]) / len(by_dive[d][0]) - sum(by_dive[d][1]) / len(by_dive[d][1]))
        for d in paired_dives
    ]
    return {
        "n_a": len(all_a),
        "n_b": len(all_b),
        "dives_a": dives_a,
        "dives_b": dives_b,
        "dives_total": len(active_dives),
        "paired_dives": len(paired_dives),
        "defined": len(draws),
        "est": est,
        "lo": lo,
        "hi": hi,
        "lodo_lo": min(lodo) if lodo else math.nan,
        "lodo_hi": max(lodo) if lodo else math.nan,
        "eq_dive": sum(dive_diffs) / len(dive_diffs) if dive_diffs else math.nan,
        "pos_dives": sum(1 for x in dive_diffs if x > 0),
        "neg_dives": sum(1 for x in dive_diffs if x < 0),
    }


def pct(x: float) -> float:
    return 100.0 * (math.exp(x) - 1.0)


def fmt_pct(label: str, res: dict) -> str:
    if res["defined"] == 0:
        return f"{label}: EMPTY (n_a={res['n_a']}, n_b={res['n_b']})"
    return (
        f"{label}: {pct(res['est']):+.2f}% (97.5% CI {pct(res['lo']):+.2f}% to {pct(res['hi']):+.2f}%, "
        f"LODO {pct(res['lodo_lo']):+.2f}% to {pct(res['lodo_hi']):+.2f}%, "
        f"eq-dive {pct(res['eq_dive']):+.2f}% [{res['pos_dives']}+/{res['neg_dives']}- in {res['paired_dives']} paired], "
        f"n={res['n_a']}/{res['n_b']} across {res['dives_total']} dives, defined={res['defined']})"
    )


def fmt_raw(label: str, res: dict) -> str:
    if res["defined"] == 0:
        return f"{label}: EMPTY (n_a={res['n_a']}, n_b={res['n_b']})"
    return (
        f"{label}: {res['est']:+.4f} (97.5% CI {res['lo']:+.4f} to {res['hi']:+.4f}, "
        f"LODO {res['lodo_lo']:+.4f} to {res['lodo_hi']:+.4f}, "
        f"eq-dive {res['eq_dive']:+.4f} [{res['pos_dives']}+/{res['neg_dives']}- in {res['paired_dives']} paired], "
        f"n={res['n_a']}/{res['n_b']} across {res['dives_total']} dives, defined={res['defined']})"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=pathlib.Path)
    args = parser.parse_args()

    events, counts, _ = extract_events(args.root)
    print("EXCLUSIONS:", dict(sorted(counts.items())))
    ann_ev = [e for e in events if e["announced"]]
    even_ev = [e for e in events if e["even"]]
    wide_ev = [e for e in events if e["wide"]]
    print(f"CLASSIFIED: announced={len(ann_ev)}, abrupt_even={len(even_ev)}, abrupt_wide={len(wide_ev)}")

    p_len = dive_bootstrap(events, "log_length", "even")
    p_move = dive_bootstrap(events, "pitch_move", "even")
    p_pause = dive_bootstrap(events, "log_pause", "even")
    print("\nPRIMARY (announced - abrupt within 2%):")
    print(" ", fmt_pct("length", p_len))
    print(" ", fmt_pct("pitch_move", p_move))
    print(" ", fmt_pct("pause (no vote)", p_pause))

    print("\nSENSITIVITY (announced - wide abrupt 5% early to 2% late):")
    print(" ", fmt_pct("length", dive_bootstrap(events, "log_length", "wide")))
    print(" ", fmt_pct("pitch_move", dive_bootstrap(events, "pitch_move", "wide")))
    print(" ", fmt_pct("pause", dive_bootstrap(events, "log_pause", "wide")))

    print("\nPREY-ECHO RIVAL (abrupt - announced):")
    echo_5 = dive_bootstrap(events, "prey_5_any", "even", flip=True)
    echo_5c = dive_bootstrap(events, "prey_5_cnt", "even", flip=True)
    echo_s1 = dive_bootstrap(events, "prey_s1_any", "even", flip=True)
    echo_s2 = dive_bootstrap(events, "prey_s2_any", "even", flip=True)
    epc_l = dive_bootstrap(events, "epc_last", "even", flip=True)
    epc_5 = dive_bootstrap(events, "epc_5", "even", flip=True)
    print(" ", fmt_raw("prey_5s any", echo_5))
    print(" ", fmt_raw("prey_5s count", echo_5c))
    print(" ", fmt_raw("shift -15..-10s any", echo_s1))
    print(" ", fmt_raw("shift -65..-60s any", echo_s2))
    print(" ", fmt_raw("echo_per_click[e]>0", epc_l))
    print(" ", fmt_raw("echo_per_click[-4..0]>0", epc_5))
    ann_echo = [e for e in ann_ev if e["prey_5_any"] is not None]
    even_echo = [e for e in even_ev if e["prey_5_any"] is not None]
    print(f"  prey_5s rates (annotated dives only): announced={sum(e['prey_5_any'] for e in ann_echo)}/{len(ann_echo)}, abrupt={sum(e['prey_5_any'] for e in even_echo)}/{len(even_echo)}")
    print(f"  buzz overlap [-5,+5]s: announced={sum(e['bz_overlap'] for e in ann_ev)}/{len(ann_ev)}, abrupt={sum(e['bz_overlap'] for e in even_ev)}/{len(even_ev)}")
    print(f"  buzz start in pause: announced={sum(e['bz_in_pause'] for e in ann_ev)}/{len(ann_ev)}, abrupt={sum(e['bz_in_pause'] for e in even_ev)}/{len(even_ev)}")

    no_echo = [e for e in events if e["prey_5_any"] == 0]
    no_buzz = [e for e in events if not e["bz_overlap"]]
    print("\nNO-ECHO SUBSET (prey_5s == 0):")
    print(" ", fmt_pct("length", dive_bootstrap(no_echo, "log_length", "even")))
    print(" ", fmt_pct("pitch_move", dive_bootstrap(no_echo, "pitch_move", "even")))
    print(" ", fmt_pct("pause", dive_bootstrap(no_echo, "log_pause", "even")))

    print("\nNO-BUZZ SUBSET (no buzz in [-5,+5]s):")
    print(" ", fmt_pct("length", dive_bootstrap(no_buzz, "log_length", "even")))
    print(" ", fmt_pct("pitch_move", dive_bootstrap(no_buzz, "pitch_move", "even")))
    print(" ", fmt_pct("pause", dive_bootstrap(no_buzz, "log_pause", "even")))

    # Verdicts per frozen plan
    support = (
        p_len["n_a"] >= 10 and p_len["n_b"] >= 10 and p_len["dives_total"] >= 5 and p_len["defined"] >= 9500
    )
    if not support:
        v_len = v_move = v_all = "undecided (sparse)"
    else:
        v_len = "holds" if pct(p_len["lo"]) > 0 else ("fails" if pct(p_len["hi"]) < 5 else "undecided")
        v_move = (
            "holds" if (pct(p_move["hi"]) < 0 and pct(p_move["est"]) <= -5)
            else ("fails" if pct(p_move["lo"]) > -5 else "undecided")
        )
        v_all = "holds" if (v_len == "holds" and v_move == "holds") else ("fails" if "fails" in (v_len, v_move) else "undecided")
    echo_conf = (
        echo_5["defined"] >= 9500
        and echo_5["lo"] > 0
        and echo_5["est"] > echo_s1["est"]
        and echo_5["est"] > echo_s2["est"]
    )
    print(f"\nVERDICTS: length={v_len}, pitch_move={v_move}, overall={v_all}, echo_confounded={echo_conf}")

    print("\nDIVE TABLE:")
    for d in range(1, 28):
        da = [e for e in ann_ev if e["dive"] == d]
        de = [e for e in even_ev if e["dive"] == d]
        if not da and not de:
            continue
        ml_a = sum(e["run"] for e in da) / len(da) if da else math.nan
        ml_e = sum(e["run"] for e in de) / len(de) if de else math.nan
        mp_a = sum(e["gap_pause"] for e in da) / len(da) if da else math.nan
        mp_e = sum(e["gap_pause"] for e in de) / len(de) if de else math.nan
        pe_a = sum(e["prey_5_any"] for e in da if e["prey_5_any"] is not None)
        pe_e = sum(e["prey_5_any"] for e in de if e["prey_5_any"] is not None)
        un = "" if (all(e["echo_annotated"] for e in da + de)) else " [no echo annot]"
        print(f"  dive {d:2d}: ann={len(da):2d} (run={ml_a:5.1f}, gap={mp_a:5.2f}s, prey5={pe_a:2d}) | abr={len(de):2d} (run={ml_e:5.1f}, gap={mp_e:5.2f}s, prey5={pe_e:2d}){un}")

    print("\nCOUNTEREXAMPLES:")
    if ann_ev:
        e_min = min(ann_ev, key=lambda x: x["run"])
        print(f"  shortest announced: dive {e_min['dive']} t={e_min['t']:.2f}s run={e_min['run']} gap={e_min['gap_pause']:.2f}s ratio={e_min['ratio']:.3f} prey5={e_min['prey_5_cnt']}")
        mv_ann = [e for e in ann_ev if e["pitch_move"] is not None]
        if mv_ann:
            e_act = max(mv_ann, key=lambda x: x["pitch_move"])
            print(f"  most active announced: dive {e_act['dive']} t={e_act['t']:.2f}s move={pct(e_act['pitch_move']):+.1f}% run={e_act['run']} prey5={e_act['prey_5_cnt']}")
    if even_ev:
        e_max = max(even_ev, key=lambda x: x["run"])
        print(f"  longest abrupt: dive {e_max['dive']} t={e_max['t']:.2f}s run={e_max['run']} gap={e_max['gap_pause']:.2f}s ratio={e_max['ratio']:.3f} prey5={e_max['prey_5_cnt']}")
        mv_even = [e for e in even_ev if e["pitch_move"] is not None]
        if mv_even:
            e_calm = min(mv_even, key=lambda x: x["pitch_move"])
            print(f"  calmest abrupt: dive {e_calm['dive']} t={e_calm['t']:.2f}s move={pct(e_calm['pitch_move']):+.1f}% run={e_calm['run']} prey5={e_calm['prey_5_cnt']}")
        with_echo = [e for e in even_ev if e["prey_5_any"]]
        print(f"  abrupt with prey5>0 ({len(with_echo)}): " + ", ".join(f"d{e['dive']}@{e['t']:.1f}s(n={e['prey_5_cnt']})" for e in with_echo[:8]))


if __name__ == "__main__":
    main()
