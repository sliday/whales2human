"""What happens after T-1767's announced vs abrupt bottom-of-dive pauses?

Usage:
  python3 -IB experiments/after-two-pauses/score.py /path/to/clall.txt [--azores /path/to/sw17_196a_dir]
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
VSPEED_EPS = 1e-3
MATCH_LOG_TOL = math.log(1.20)
MIN_PER_CLASS = 5
N_BOOT = 10_000
SEED = 1767


def verify_sha(path: pathlib.Path, want: str) -> None:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(1 << 20):
            h.update(chunk)
    got = h.hexdigest()
    if got != want:
        raise ValueError(f"SHA-256 mismatch for {path.name}: {got} != {want}")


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


def classify_log_ratio(last_log: float) -> tuple[bool, bool, bool]:
    return (
        math.log(1.05) < last_log < math.log(1.40),
        abs(last_log) < math.log(1.02),
        math.log(0.95) < last_log < math.log(1.02),
    )


def quantile_sorted(vals: list[float], p: float) -> float:
    pos = p * (len(vals) - 1)
    lo = int(math.floor(pos))
    hi = min(lo + 1, len(vals) - 1)
    return vals[lo] + (pos - lo) * (vals[hi] - vals[lo])


def match_by_duration(ann_rows: list[tuple[float, float]], abr_rows: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """Greedy 1-to-1 match of abrupt pauses to unused announced pauses within +/-20% duration."""
    used = [False] * len(ann_rows)
    pairs: list[tuple[float, float]] = []
    for g_abr, v_abr in sorted(abr_rows, key=lambda x: x[0]):
        best_j = -1
        best_d = MATCH_LOG_TOL + 1.0
        lg_abr = math.log(g_abr)
        for j, (g_ann, _) in enumerate(ann_rows):
            if used[j]:
                continue
            d = abs(math.log(g_ann) - lg_abr)
            if d <= MATCH_LOG_TOL and d < best_d:
                best_d = d
                best_j = j
        if best_j >= 0:
            used[best_j] = True
            pairs.append((ann_rows[best_j][1], v_abr))
    return pairs


def extract_tag_events(tag: str, sss: list[float], z: list[float], counts: Counter) -> list[dict]:
    pairs = []
    for s, zv in zip(sss, z):
        if math.isfinite(s):
            pairs.append((s, zv))
        else:
            counts["nonfinite_sss"] += 1
    pairs.sort(key=lambda x: x[0])
    t_list, z_list = [], []
    for s, zv in pairs:
        if not t_list or s != t_list[-1]:
            t_list.append(s)
            z_list.append(zv)
        else:
            counts["duplicate_sss"] += 1
    counts["unique_clicks"] += len(t_list)
    if len(t_list) < 2:
        return []

    t = np.asarray(t_list, dtype=float)
    z_arr = np.asarray(z_list, dtype=float)
    g = np.diff(t)
    runs = consecutive_runs(g)

    # Dive segmentation matching experiments/late-click/bottom.py
    new_dive = (g > DIVE_GAP) | (z_arr[1:] < SHALLOW_Z)
    dive_id = np.concatenate(([0], np.cumsum(new_dive)))
    dive_max: dict[int, float] = {}
    for did, zv in zip(dive_id, z_arr):
        if math.isfinite(zv):
            prev = dive_max.get(int(did))
            if prev is None or zv > prev:
                dive_max[int(did)] = float(zv)

    out: list[dict] = []
    for e in range(len(g)):
        if g[e] < PAUSE_MIN:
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
        if e + 1 >= len(t):
            counts["excl_no_next_click"] += 1
            continue
        top = dive_max.get(int(dive_id[e]), math.nan)
        ze = float(z_arr[e])
        znext = float(z_arr[e + 1])
        if not (math.isfinite(ze) and math.isfinite(znext) and math.isfinite(top)):
            counts["excl_nonfinite_depth"] += 1
            continue
        if top < BOTTOM_MIN:
            counts["excl_shallow_dive"] += 1
            continue
        if ze < BOTTOM_FRAC * top:
            counts["excl_above_80pct"] += 1
            continue
        back = int(np.searchsorted(t, t[e] - 20.0))
        zback = float(z_arr[back])
        if not math.isfinite(zback):
            counts["excl_nonfinite_depth"] += 1
            continue
        vspeed_pre = abs(ze - zback) / max(float(t[e] - t[back]), 1.0)
        if vspeed_pre >= MAX_VSPEED:
            counts["excl_vspeed_ge_05"] += 1
            continue
        counts["bottom_pauses"] += 1

        prior5 = g[e - 6 : e - 1]
        med_pre = float(np.median(prior5))
        last_log = math.log(float(g[e - 1]) / med_pre)
        ann, even, wide = classify_log_ratio(last_log)

        # 10-clicks-earlier placebo
        pl_ann = pl_even = False
        if e >= 16 and bool(np.all((g[e - 16 : e - 10] >= USUAL_MIN) & (g[e - 16 : e - 10] <= USUAL_MAX))):
            med_pl = float(np.median(g[e - 16 : e - 11]))
            pl_log = math.log(float(g[e - 11]) / med_pl)
            pl_ann, pl_even, _ = classify_log_ratio(pl_log)

        if not (ann or even or wide or pl_ann or pl_even):
            counts["abstain_both"] += 1
            continue
        if not (ann or even or wide):
            counts["abstain_primary"] += 1

        # Post-pause outcomes
        pace_jump = signed_shift = None
        if e + 5 < len(g) and bool(np.all((g[e + 1 : e + 6] >= USUAL_MIN) & (g[e + 1 : e + 6] <= USUAL_MAX))):
            med_post = float(np.median(g[e + 1 : e + 6]))
            signed_shift = math.log(med_post / med_pre)
            pace_jump = abs(signed_shift)

        pause_vspeed = math.log(abs(znext - ze) / float(g[e]) + VSPEED_EPS)
        next_run = forward_usual_run(g, e + 1)
        resume_21 = (1.0 if next_run >= MIN_RUN else 0.0) if (e + MIN_RUN < len(g)) else None
        next_length = math.log(next_run) if next_run >= 1 else None

        out.append({
            "tag": tag,
            "block": tag[:4],
            "t": float(t[e]),
            "g_pause": float(g[e]),
            "dz": znext - ze,
            "ratio": math.exp(last_log),
            "ann": ann,
            "even": even,
            "wide": wide,
            "pl_ann": pl_ann,
            "pl_even": pl_even,
            "pace_jump": pace_jump,
            "signed_shift": signed_shift,
            "pause_vspeed": pause_vspeed,
            "resume_21": resume_21,
            "next_length": next_length,
            "next_run": next_run,
        })
    return out


def aggregate_tags(events: list[dict], field: str, a_key: str, b_key: str, matched: bool = False) -> dict:
    by_tag: dict[str, tuple[str, list[tuple[float, float]], list[tuple[float, float]]]] = {}
    for ev in events:
        val = ev[field]
        if val is None:
            continue
        tg = ev["tag"]
        if tg not in by_tag:
            by_tag[tg] = (ev["block"], [], [])
        if ev[a_key]:
            by_tag[tg][1].append((ev["g_pause"], float(val)))
        if ev[b_key]:
            by_tag[tg][2].append((ev["g_pause"], float(val)))

    tag_diffs: list[tuple[str, str, float]] = []
    n_a_tot = n_b_tot = 0
    for tg, (blk, a_rows, b_rows) in sorted(by_tag.items()):
        if matched:
            pairs = match_by_duration(a_rows, b_rows)
            if len(pairs) < MIN_PER_CLASS:
                continue
            diff = sum(a - b for a, b in pairs) / len(pairs)
            n_a_tot += len(pairs)
            n_b_tot += len(pairs)
            tag_diffs.append((tg, blk, diff))
        else:
            if len(a_rows) < MIN_PER_CLASS or len(b_rows) < MIN_PER_CLASS:
                continue
            diff = sum(v for _, v in a_rows) / len(a_rows) - sum(v for _, v in b_rows) / len(b_rows)
            n_a_tot += len(a_rows)
            n_b_tot += len(b_rows)
            tag_diffs.append((tg, blk, diff))

    if not tag_diffs:
        return {"tags": 0, "blocks": 0, "n_a": 0, "n_b": 0, "defined": 0}

    blocks_map: dict[str, list[float]] = defaultdict(list)
    for _, blk, diff in tag_diffs:
        blocks_map[blk].append(diff)
    block_keys = sorted(blocks_map)
    est = sum(d for _, _, d in tag_diffs) / len(tag_diffs)

    rng = random.Random(SEED)
    b_sums = [sum(blocks_map[k]) for k in block_keys]
    b_cnts = [len(blocks_map[k]) for k in block_keys]
    m = len(block_keys)
    draws: list[float] = []
    for _ in range(N_BOOT):
        s = c = 0.0
        for _ in range(m):
            j = rng.randrange(m)
            s += b_sums[j]
            c += b_cnts[j]
        if c > 0:
            draws.append(s / c)
    draws.sort()
    lodo = []
    for drop_k in block_keys:
        rem = [d for _, blk, d in tag_diffs if blk != drop_k]
        if rem:
            lodo.append(sum(rem) / len(rem))

    return {
        "tags": len(tag_diffs),
        "blocks": len(block_keys),
        "n_a": n_a_tot,
        "n_b": n_b_tot,
        "est": est,
        "lo": quantile_sorted(draws, 0.0125),
        "hi": quantile_sorted(draws, 0.9875),
        "lodo_lo": min(lodo),
        "lodo_hi": max(lodo),
        "neg_tags": sum(1 for _, _, d in tag_diffs if d < 0),
        "pos_tags": sum(1 for _, _, d in tag_diffs if d > 0),
        "defined": len(draws),
        "by_block": {k: (len(blocks_map[k]), sum(blocks_map[k]) / len(blocks_map[k])) for k in block_keys},
    }


def pct(x: float) -> float:
    return 100.0 * (math.exp(x) - 1.0)


def fmt_raw(label: str, r: dict) -> str:
    if r["defined"] == 0:
        return f"{label}: EMPTY"
    return (
        f"{label}: {r['est']:+.4f} (97.5% CI {r['lo']:+.4f} to {r['hi']:+.4f}, "
        f"LODO {r['lodo_lo']:+.4f} to {r['lodo_hi']:+.4f}, "
        f"{r['neg_tags']}-/{r['pos_tags']}+ of {r['tags']} tags across {r['blocks']} blocks, "
        f"n={r['n_a']}/{r['n_b']}, draws={r['defined']})"
    )


def fmt_pct(label: str, r: dict) -> str:
    if r["defined"] == 0:
        return f"{label}: EMPTY"
    return (
        f"{label}: {pct(r['est']):+.2f}% (97.5% CI {pct(r['lo']):+.2f}% to {pct(r['hi']):+.2f}%, "
        f"LODO {pct(r['lodo_lo']):+.2f}% to {pct(r['lodo_hi']):+.2f}%, "
        f"{r['neg_tags']}-/{r['pos_tags']}+ of {r['tags']} tags across {r['blocks']} blocks, "
        f"n={r['n_a']}/{r['n_b']}, draws={r['defined']})"
    )


def load_clall(path: pathlib.Path) -> dict[str, tuple[list[float], list[float]]]:
    data: dict[str, tuple[list[float], list[float]]] = {}
    with path.open("r", encoding="utf-8") as f:
        header = f.readline()
        if '"sss"' not in header or '"tag"' not in header or '"z"' not in header:
            raise ValueError(f"Unexpected clall header: {header.strip()}")
        for line in f:
            parts = line.split()
            if len(parts) < 4:
                continue
            s_tok = parts[1].strip('"')
            tag = parts[2].strip('"')
            z_tok = parts[3].strip('"')
            sv = math.nan if s_tok == "NA" else float(s_tok)
            zv = math.nan if z_tok == "NA" else float(z_tok)
            if tag not in data:
                data[tag] = ([], [])
            data[tag][0].append(sv)
            data[tag][1].append(zv)
    return data


def score_azores(az_dir: pathlib.Path) -> None:
    import scipy.io as sio

    for fn, want in AZORES_SHA.items():
        verify_sha(az_dir / fn, want)
    whale = sio.loadmat(az_dir / "sw17_196a_data.mat", simplify_cells=True)["whale"]
    diving = sio.loadmat(az_dir / "sw17_196a_dive.mat", simplify_cells=True)["diving"]

    def interp_z(arr: np.ndarray, t0: float, fs: float, s: float) -> float:
        pos = (s - t0) * fs
        if pos < 0.0 or pos > len(arr) - 1:
            return math.nan
        lo = int(math.floor(pos))
        hi = min(lo + 1, len(arr) - 1)
        fr = pos - lo
        a, b = float(arr[lo]), float(arr[hi])
        return a + fr * (b - a) if (math.isfinite(a) and math.isfinite(b)) else math.nan

    events = []
    for idx, w in enumerate(whale):
        dno = int(w["dive_no"])
        d = diving[idx]
        fs = float(d["depth_fs"])
        t0 = float(d["dive_start"])
        max_z = float(d["max_depth"])
        z_arr = np.asarray(d["depth_data"], dtype=float)
        cl = np.atleast_1d(np.asarray(w["CLclean"], dtype=float))
        cl = np.sort(cl[np.isfinite(cl)])
        if len(cl) > 1:
            keep = np.ones(len(cl), dtype=bool)
            keep[1:] = cl[1:] != cl[:-1]
            cl = cl[keep]
        if len(cl) < 2 or max_z < BOTTOM_MIN:
            continue
        g = np.diff(cl)
        runs = consecutive_runs(g)
        for e in range(len(g)):
            if g[e] < PAUSE_MIN or e <= 6 or runs[e - 1] < MIN_RUN or e + 1 >= len(cl):
                continue
            ze = interp_z(z_arr, t0, fs, float(cl[e]))
            zn = interp_z(z_arr, t0, fs, float(cl[e + 1]))
            if not (math.isfinite(ze) and math.isfinite(zn)) or ze < BOTTOM_FRAC * max_z:
                continue
            back = int(np.searchsorted(cl, cl[e] - 20.0))
            zb = interp_z(z_arr, t0, fs, float(cl[back]))
            if not math.isfinite(zb) or abs(ze - zb) / max(float(cl[e] - cl[back]), 1.0) >= MAX_VSPEED:
                continue
            med_pre = float(np.median(g[e - 6 : e - 1]))
            last_log = math.log(float(g[e - 1]) / med_pre)
            ann, even, _ = classify_log_ratio(last_log)
            if not (ann or even):
                continue
            pj = None
            if e + 5 < len(g) and bool(np.all((g[e + 1 : e + 6] >= USUAL_MIN) & (g[e + 1 : e + 6] <= USUAL_MAX))):
                pj = abs(math.log(float(np.median(g[e + 1 : e + 6])) / med_pre))
            pv = math.log(abs(zn - ze) / float(g[e]) + VSPEED_EPS)
            nr = forward_usual_run(g, e + 1)
            events.append({"dive": dno, "ann": ann, "even": even, "pj": pj, "pv": pv, "nr": nr, "r21": 1.0 if nr >= MIN_RUN else 0.0})

    print("\nAZORES sw17_196a (out-of-archive single whale, dive-cluster 97.5% CI):")
    for field, label, is_pct in [("pj", "pace_jump", False), ("pv", "pause_vspeed", True), ("r21", "resume_21", False)]:
        by_d: dict[int, tuple[list[float], list[float]]] = defaultdict(lambda: ([], []))
        for ev in events:
            if ev[field] is None:
                continue
            if ev["ann"]:
                by_d[ev["dive"]][0].append(float(ev[field]))
            if ev["even"]:
                by_d[ev["dive"]][1].append(float(ev[field]))
        aa = [v for a, _ in by_d.values() for v in a]
        bb = [v for _, b in by_d.values() for v in b]
        keys = sorted(d for d, (a, b) in by_d.items() if a or b)
        est = sum(aa) / len(aa) - sum(bb) / len(bb)
        rng = random.Random(SEED)
        draws = []
        for _ in range(N_BOOT):
            sa = ca = sb = cb = 0.0
            for _ in range(len(keys)):
                k = keys[rng.randrange(len(keys))]
                sa += sum(by_d[k][0])
                ca += len(by_d[k][0])
                sb += sum(by_d[k][1])
                cb += len(by_d[k][1])
            if ca and cb:
                draws.append(sa / ca - sb / cb)
        draws.sort()
        lo, hi = quantile_sorted(draws, 0.0125), quantile_sorted(draws, 0.9875)
        if is_pct:
            print(f"  {label}: {pct(est):+.2f}% ({pct(lo):+.2f}% to {pct(hi):+.2f}%, n={len(aa)}/{len(bb)}, dives={len(keys)}, draws={len(draws)})")
        else:
            print(f"  {label}: {est:+.4f} ({lo:+.4f} to {hi:+.4f}, n={len(aa)}/{len(bb)}, dives={len(keys)}, draws={len(draws)})")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clall", type=pathlib.Path)
    parser.add_argument("--azores", type=pathlib.Path, default=None)
    args = parser.parse_args()

    verify_sha(args.clall, CLALL_SHA)
    raw = load_clall(args.clall)
    counts = Counter()
    events: list[dict] = []
    for tag in sorted(raw):
        sss, z = raw[tag]
        events.extend(extract_tag_events(tag, sss, z, counts))

    print("S429C EXCLUSIONS:", dict(sorted(counts.items())))
    p_ann = [e for e in events if e["ann"]]
    p_even = [e for e in events if e["even"]]
    p_wide = [e for e in events if e["wide"]]
    print(f"BOTTOM CLASSIFIED: announced={len(p_ann)}, abrupt_even={len(p_even)}, abrupt_wide={len(p_wide)}")

    pj = aggregate_tags(events, "pace_jump", "ann", "even")
    pv = aggregate_tags(events, "pause_vspeed", "ann", "even")
    pj_m = aggregate_tags(events, "pace_jump", "ann", "even", matched=True)
    pv_m = aggregate_tags(events, "pause_vspeed", "ann", "even", matched=True)
    pj_pl = aggregate_tags(events, "pace_jump", "pl_ann", "pl_even")
    pv_pl = aggregate_tags(events, "pause_vspeed", "pl_ann", "pl_even")
    pj_w = aggregate_tags(events, "pace_jump", "ann", "wide")
    pv_w = aggregate_tags(events, "pause_vspeed", "ann", "wide")
    r21 = aggregate_tags(events, "resume_21", "ann", "even")
    nl = aggregate_tags(events, "next_length", "ann", "even")
    ss = aggregate_tags(events, "signed_shift", "ann", "even")

    print("\nPRIMARY (S429C tag-level announced - abrupt within 2%):")
    print(" ", fmt_raw("pace_jump", pj))
    print(" ", fmt_pct("pause_vspeed", pv))

    print("\nCONTROLS:")
    print(" ", fmt_raw("pace_jump (dur-matched)", pj_m))
    print(" ", fmt_pct("pause_vspeed (dur-matched)", pv_m))
    print(" ", fmt_raw("pace_jump (10-back placebo)", pj_pl))
    print(" ", fmt_pct("pause_vspeed (10-back placebo)", pv_pl))
    print(" ", fmt_raw("pace_jump (wide abrupt)", pj_w))
    print(" ", fmt_pct("pause_vspeed (wide abrupt)", pv_w))

    print("\nSECONDARY (no vote):")
    print(" ", fmt_raw("resume_21", r21))
    print(" ", fmt_pct("next_length", nl))
    print(" ", fmt_raw("signed_pace_shift", ss))

    # Verdicts per frozen plan
    sup_pj = pj["tags"] >= 20 and pj["blocks"] >= 6 and pj["defined"] >= 9500
    sup_pv = pv["tags"] >= 20 and pv["blocks"] >= 6 and pv["defined"] >= 9500
    if not sup_pj:
        v_pj = "undecided (sparse)"
    elif pj["hi"] < 0 and pj["est"] <= -0.01 and pj["est"] < pj_pl["est"] and pj_m["est"] < 0:
        v_pj = "holds"
    elif pj["lo"] > -0.005:
        v_pj = "fails"
    else:
        v_pj = "undecided"

    if not sup_pv:
        v_pv = "undecided (sparse)"
    elif pct(pv["hi"]) < 0 and pct(pv["est"]) <= -5.0 and pv["est"] < pv_pl["est"] and pv_m["est"] < 0:
        v_pv = "holds"
    elif pct(pv["lo"]) > -5.0:
        v_pv = "fails"
    else:
        v_pv = "undecided"
    print(f"\nVERDICTS: pace_jump={v_pj}, pause_vspeed={v_pv}")

    print("\nBLOCK BREAKDOWN (pace_jump / pause_vspeed):")
    for blk in sorted(set(pj["by_block"]) | set(pv["by_block"])):
        nt1, m1 = pj["by_block"].get(blk, (0, math.nan))
        nt2, m2 = pv["by_block"].get(blk, (0, math.nan))
        print(f"  {blk}: pace_jump={m1:+.4f} ({nt1} tags) | pause_vspeed={pct(m2) if math.isfinite(m2) else math.nan:+.2f}% ({nt2} tags)")

    print("\nCOUNTEREXAMPLES:")
    ann_pj = [e for e in p_ann if e["pace_jump"] is not None]
    abr_pj = [e for e in p_even if e["pace_jump"] is not None]
    if ann_pj:
        x = max(ann_pj, key=lambda e: e["pace_jump"])
        print(f"  largest announced pace_jump: {x['tag']} t={x['t']:.2f}s pj={x['pace_jump']:.4f} ratio={x['ratio']:.3f} g_pause={x['g_pause']:.2f}s")
    if abr_pj:
        x = min(abr_pj, key=lambda e: e["pace_jump"])
        print(f"  smallest abrupt pace_jump: {x['tag']} t={x['t']:.2f}s pj={x['pace_jump']:.4f} ratio={x['ratio']:.3f} g_pause={x['g_pause']:.2f}s")
    if p_ann:
        x = max(p_ann, key=lambda e: e["pause_vspeed"])
        print(f"  fastest announced pause_vspeed: {x['tag']} t={x['t']:.2f}s vspeed={abs(x['dz'])/x['g_pause']:.3f}m/s dz={x['dz']:+.1f}m g_pause={x['g_pause']:.2f}s")
    if p_even:
        x = min(p_even, key=lambda e: e["pause_vspeed"])
        print(f"  slowest abrupt pause_vspeed: {x['tag']} t={x['t']:.2f}s vspeed={abs(x['dz'])/x['g_pause']:.3f}m/s dz={x['dz']:+.1f}m g_pause={x['g_pause']:.2f}s")

    if args.azores is not None:
        score_azores(args.azores)


if __name__ == "__main__":
    main()
