"""Air reset vs. prey/buzz interruption after announced vs. abrupt bottom pauses.

Usage:
  python3 -IB experiments/buzz-or-pause-after/score.py /path/to/clall.txt --azores /path/to/sw17_196a_dir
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
RUN_TOL = math.log(1.25)
DUR_TOL = math.log(1.25)
MIN_PER = 5
MIN_SLOPE_N = 10
N_BOOT = 10_000
SEED = 1767
CI_LO = 0.025 / 3.0
CI_HI = 1.0 - 0.025 / 3.0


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


def ols_slope(xs: list[float], ys: list[float]) -> float | None:
    n = len(xs)
    if n < 2:
        return None
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    if sxx <= 0.0:
        return None
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    return sxy / sxx


def match_nd(ann: list[dict], abr: list[dict], dims: list[tuple[str, float]]) -> list[tuple[dict, dict]]:
    """Greedy 1-to-1 log-space matcher. dims = [(key, tol_log), ...]."""
    if not ann or not abr:
        return []
    sort_keys = tuple(k for k, _ in dims)
    abr_s = sorted(abr, key=lambda ev: tuple(float(ev[k]) for k in sort_keys))
    ann_f = [[math.log(float(ev[k])) for k, _ in dims] for ev in ann]
    used = [False] * len(ann)
    pairs = []
    for ev_b in abr_s:
        fb = [math.log(float(ev_b[k])) for k, _ in dims]
        best_j = -1
        best_d = float(len(dims)) + 1.0
        for j, fa in enumerate(ann_f):
            if used[j]:
                continue
            d_sum = 0.0
            ok = True
            for a_i, b_i, (_, tol) in zip(fa, fb, dims):
                diff = abs(a_i - b_i)
                if diff > tol:
                    ok = False
                    break
                d_sum += diff / tol
            if ok and d_sum < best_d:
                best_j, best_d = j, d_sum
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


def classify_end(gaps: np.ndarray, e: int, nr: int) -> tuple[str, int]:
    end_idx = e + 1 + nr
    if end_idx >= len(gaps):
        return "record_end", end_idx
    if float(gaps[end_idx]) < USUAL_MIN:
        return "buzz", end_idx
    if float(gaps[end_idx]) > USUAL_MAX:
        return "pause", end_idx
    raise ValueError(f"Unexpected usual gap at end_idx={end_idx}: {gaps[end_idx]}")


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
    for d_raw, zv in zip(did, z_arr):
        if math.isfinite(zv):
            d = int(d_raw)
            if d not in dmax or zv > dmax[d]:
                dmax[d] = float(zv)

    out = []
    for e in range(len(g)):
        if g[e] < PAUSE_MIN or e <= 6 or runs[e - 1] < MIN_RUN or e + 1 >= len(t):
            continue
        top = dmax.get(int(did[e]), math.nan)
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

        nr = forward_usual_run(g, e + 1)
        end_kind, end_idx = classify_end(g, e, nr)
        next_len = math.log(nr) if nr >= 1 else None
        next_is_buzz = None if end_kind == "record_end" else (1.0 if end_kind == "buzz" else 0.0)
        next_pause_dur = math.log(float(g[end_idx])) if end_kind == "pause" else None
        pause_chain_ann = None
        if end_kind == "pause" and float(g[end_idx]) >= PAUSE_MIN and nr >= MIN_RUN and end_idx > 6:
            med_next = float(np.median(g[end_idx - 6 : end_idx - 1]))
            next_ll = math.log(float(g[end_idx - 1]) / med_next)
            pause_chain_ann = 1.0 if (math.log(1.05) < next_ll < math.log(1.40)) else 0.0

        out.append({
            "tag": tag,
            "block": tag[:4],
            "ann": ann,
            "abr": abr,
            "run_pre": float(runs[e - 1]),
            "g_pause": float(g[e]),
            "log_gp": math.log(float(g[e])),
            "nr": nr,
            "next_len": next_len,
            "end_kind": end_kind,
            "next_is_buzz": next_is_buzz,
            "next_pause_dur": next_pause_dur,
            "pause_chain_ann": pause_chain_ann,
        })
    return out


def boot_block(tag_vals: list[tuple[str, str, float]], n_a: int, n_b: int) -> dict:
    if not tag_vals:
        return {"tags": 0, "blocks": 0, "n_a": 0, "n_b": 0, "defined": 0}
    bmap: dict[str, list[float]] = defaultdict(list)
    for _, blk, v in tag_vals:
        bmap[blk].append(v)
    keys = sorted(bmap)
    est = sum(v for _, _, v in tag_vals) / len(tag_vals)
    bs = [sum(bmap[k]) for k in keys]
    bc = [len(bmap[k]) for k in keys]
    m = len(keys)
    rng = random.Random(SEED)
    draws = []
    for _ in range(N_BOOT):
        s = c = 0.0
        for _ in range(m):
            j = rng.randrange(m)
            s += bs[j]
            c += bc[j]
        if c > 0:
            draws.append(s / c)
    draws.sort()
    lodo = [
        sum(v for _, blk, v in tag_vals if blk != dk)
        / sum(1 for _, blk, _ in tag_vals if blk != dk)
        for dk in keys
        if any(blk != dk for _, blk, _ in tag_vals)
    ]
    return {
        "tags": len(tag_vals),
        "blocks": len(keys),
        "n_a": n_a,
        "n_b": n_b,
        "est": est,
        "lo": quantile_sorted(draws, CI_LO),
        "hi": quantile_sorted(draws, CI_HI),
        "lodo_lo": min(lodo) if lodo else est,
        "lodo_hi": max(lodo) if lodo else est,
        "neg": sum(1 for _, _, v in tag_vals if v < 0),
        "pos": sum(1 for _, _, v in tag_vals if v > 0),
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
        g = grp.setdefault(ev["tag"], (ev["block"], [], []))
        g[1 if ev["ann"] else 2].append(float(v))
    tv, na, nb = [], 0, 0
    for tg, (blk, a, b) in sorted(grp.items()):
        if len(a) >= MIN_PER and len(b) >= MIN_PER:
            tv.append((tg, blk, sum(a) / len(a) - sum(b) / len(b)))
            na += len(a)
            nb += len(b)
    return boot_block(tv, na, nb)


def agg_matched(events: list[dict], field: str, dims: list[tuple[str, float]], filter_fn=None) -> dict:
    grp: dict[str, tuple[str, list[dict], list[dict]]] = {}
    for ev in events:
        if filter_fn is not None and not filter_fn(ev):
            continue
        if ev[field] is None:
            continue
        g = grp.setdefault(ev["tag"], (ev["block"], [], []))
        g[1 if ev["ann"] else 2].append(ev)
    tv, npairs = [], 0
    for tg, (blk, a, b) in sorted(grp.items()):
        pairs = match_nd(a, b, dims)
        if len(pairs) >= MIN_PER:
            tv.append((tg, blk, sum(float(x[field]) - float(y[field]) for x, y in pairs) / len(pairs)))
            npairs += len(pairs)
    return boot_block(tv, npairs, npairs)


def agg_slope(events: list[dict], cls_key: str, only_pause_end: bool = False) -> dict:
    grp: dict[str, tuple[str, list[float], list[float]]] = {}
    for ev in events:
        if not ev[cls_key] or ev["next_len"] is None or ev["end_kind"] == "record_end":
            continue
        if only_pause_end and ev["end_kind"] != "pause":
            continue
        g = grp.setdefault(ev["tag"], (ev["block"], [], []))
        g[1].append(float(ev["log_gp"]))
        g[2].append(float(ev["next_len"]))
    tv, ntot = [], 0
    for tg, (blk, xs, ys) in sorted(grp.items()):
        if len(xs) >= MIN_SLOPE_N:
            b = ols_slope(xs, ys)
            if b is not None:
                tv.append((tg, blk, b))
                ntot += len(xs)
    return boot_block(tv, ntot, 0)


def pct(x: float) -> float:
    return 100.0 * (math.exp(x) - 1.0)


def fmt_pct(label: str, r: dict) -> str:
    if r["tags"] == 0:
        return f"{label}: no qualifying tags"
    return (
        f"{label}: {pct(r['est']):+.2f}% (98.33% CI {pct(r['lo']):+.2f}% to {pct(r['hi']):+.2f}%, "
        f"LODO {pct(r['lodo_lo']):+.2f}% to {pct(r['lodo_hi']):+.2f}%, "
        f"{r['neg']}-/{r['pos']}+ of {r['tags']} tags, {r['blocks']} blocks, n={r['n_a']}/{r['n_b']}, draws={r['defined']})"
    )


def fmt_raw(label: str, r: dict) -> str:
    if r["tags"] == 0:
        return f"{label}: no qualifying tags"
    return (
        f"{label}: {r['est']:+.4f} (98.33% CI {r['lo']:+.4f} to {r['hi']:+.4f}, "
        f"LODO {r['lodo_lo']:+.4f} to {r['lodo_hi']:+.4f}, "
        f"{r['neg']}-/{r['pos']}+ of {r['tags']} tags, {r['blocks']} blocks, n={r['n_a']}/{r['n_b']}, draws={r['defined']})"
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


def run_azores(root: pathlib.Path) -> None:
    import scipy.io as sio

    for name, want in AZORES_SHA.items():
        verify_sha(root / name, want)
    whale = sio.loadmat(root / "sw17_196a_data.mat", simplify_cells=True)["whale"]
    diving = sio.loadmat(root / "sw17_196a_dive.mat", simplify_cells=True)["diving"]
    events = []
    for idx, wrow in enumerate(whale):
        dno = int(wrow["dive_no"])
        drow = diving[idx]
        fs = float(drow["depth_fs"])
        dive_start = float(drow["dive_start"])
        max_depth = float(drow["max_depth"])
        depth_arr = np.asarray(drow["depth_data"], dtype=float)
        cl_fin = np.sort(np.atleast_1d(np.asarray(wrow["CLclean"], dtype=float)))
        cl_fin = cl_fin[np.isfinite(cl_fin)]
        if cl_fin.size < 2 or max_depth < BOTTOM_MIN:
            continue
        uniq = np.ones(cl_fin.size, dtype=bool)
        uniq[1:] = cl_fin[1:] != cl_fin[:-1]
        t = cl_fin[uniq]
        if len(t) < 2:
            continue
        g = np.diff(t)
        runs = consecutive_runs(g)
        for e in range(len(g)):
            if g[e] < PAUSE_MIN or e <= 6 or runs[e - 1] < MIN_RUN or e + 1 >= len(t):
                continue
            ze = interp_depth(depth_arr, dive_start, fs, float(t[e]))
            zn = interp_depth(depth_arr, dive_start, fs, float(t[e + 1]))
            if not (math.isfinite(ze) and math.isfinite(zn)) or ze < BOTTOM_FRAC * max_depth:
                continue
            zb = interp_depth(depth_arr, dive_start, fs, float(t[e]) - 20.0)
            if not math.isfinite(zb) or abs(ze - zb) / 20.0 >= MAX_VSPEED:
                continue
            med_pre = float(np.median(g[e - 6 : e - 1]))
            ll = math.log(float(g[e - 1]) / med_pre)
            ann = math.log(1.05) < ll < math.log(1.40)
            abr = abs(ll) < math.log(1.02)
            if not (ann or abr):
                continue
            nr = forward_usual_run(g, e + 1)
            ek, _ = classify_end(g, e, nr)
            events.append({
                "dive": dno, "ann": ann, "abr": abr,
                "log_gp": math.log(float(g[e])),
                "next_len": math.log(nr) if nr >= 1 else None,
                "end_kind": ek,
                "next_is_buzz": None if ek == "record_end" else (1.0 if ek == "buzz" else 0.0),
            })

    def dive_boot(field: str, filter_fn=None, is_pct: bool = False) -> str:
        ea = [x for x in events if x["ann"] and x[field] is not None and (filter_fn is None or filter_fn(x))]
        eb = [x for x in events if x["abr"] and x[field] is not None and (filter_fn is None or filter_fn(x))]
        if not ea or not eb:
            return f"{field}: sparse ({len(ea)}/{len(eb)})"
        est = sum(float(x[field]) for x in ea) / len(ea) - sum(float(x[field]) for x in eb) / len(eb)
        dives = sorted({x["dive"] for x in ea} | {x["dive"] for x in eb})
        da = {d: [float(x[field]) for x in ea if x["dive"] == d] for d in dives}
        db = {d: [float(x[field]) for x in eb if x["dive"] == d] for d in dives}
        rng = random.Random(SEED)
        m = len(dives)
        sa_l, na_l = [sum(da[d]) for d in dives], [len(da[d]) for d in dives]
        sb_l, nb_l = [sum(db[d]) for d in dives], [len(db[d]) for d in dives]
        draws = []
        for _ in range(N_BOOT):
            sa = na = sb = nb = 0.0
            for _ in range(m):
                j = rng.randrange(m)
                sa += sa_l[j]; na += na_l[j]; sb += sb_l[j]; nb += nb_l[j]
            if na > 0 and nb > 0:
                draws.append(sa / na - sb / nb)
        draws.sort()
        lo, hi = quantile_sorted(draws, 0.025), quantile_sorted(draws, 0.975)
        if is_pct:
            return f"{pct(est):+.2f}% (95% dive CI {pct(lo):+.2f}% to {pct(hi):+.2f}%, n={len(ea)}/{len(eb)}, dives={m})"
        return f"{est:+.4f} (95% dive CI {lo:+.4f} to {hi:+.4f}, n={len(ea)}/{len(eb)}, dives={m})"

    ek_a = Counter(x["end_kind"] for x in events if x["ann"])
    ek_b = Counter(x["end_kind"] for x in events if x["abr"])
    print(f"\nAZORES sw17_196a (OUT-OF-ARCHIVE, 1 whale, NO VOTE): ann={dict(ek_a)}, abr={dict(ek_b)}")
    print("  delta_p_buzz:", dive_boot("next_is_buzz"))
    print("  next_len (pause-end):", dive_boot("next_len", lambda x: x["end_kind"] == "pause", is_pct=True))
    print("  next_len (buzz-end):", dive_boot("next_len", lambda x: x["end_kind"] == "buzz", is_pct=True))
    ann_s = [x for x in events if x["ann"] and x["next_len"] is not None and x["end_kind"] != "record_end"]
    b_az = ols_slope([x["log_gp"] for x in ann_s], [x["next_len"] for x in ann_s])
    print(f"  slope_dur_ann (n={len(ann_s)}): {b_az:+.4f}" if b_az is not None else "  slope_dur_ann: undefined")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("clall", type=pathlib.Path)
    ap.add_argument("--azores", type=pathlib.Path, default=None)
    args = ap.parse_args()

    verify_sha(args.clall, CLALL_SHA)
    raw, raw_rows = load_clall(args.clall)
    counts = Counter()
    events = []
    for tg in sorted(raw):
        sss, z = raw[tg]
        events.extend(extract_tag(tg, sss, z, counts))
    ek_a = Counter(e["end_kind"] for e in events if e["ann"])
    ek_b = Counter(e["end_kind"] for e in events if e["abr"])
    print(f"S429C: raw_rows={raw_rows}, tags={len(raw)}, dup_sss={counts['duplicate_sss']}, announced={sum(e['ann'] for e in events)}, abrupt={sum(e['abr'] for e in events)}")
    print(f"END_KIND counts: announced={dict(ek_a)}, abrupt={dict(ek_b)}")

    p1 = agg_unmatched(events, "next_is_buzz")
    p1_m = agg_matched(events, "next_is_buzz", [("run_pre", RUN_TOL)])
    p2 = agg_matched(events, "next_len", [("run_pre", RUN_TOL)], lambda e: e["end_kind"] == "pause")
    p2_d = agg_matched(events, "next_len", [("run_pre", RUN_TOL), ("g_pause", DUR_TOL)], lambda e: e["end_kind"] == "pause")
    nb_m = agg_matched(events, "next_len", [("run_pre", RUN_TOL)], lambda e: e["end_kind"] == "buzz")
    p3 = agg_slope(events, "ann", only_pause_end=False)
    s_abr = agg_slope(events, "abr", only_pause_end=False)
    s_ann_p = agg_slope(events, "ann", only_pause_end=True)
    s_abr_p = agg_slope(events, "abr", only_pause_end=True)
    npd = agg_unmatched(events, "next_pause_dur")
    pchain = agg_unmatched(events, "pause_chain_ann")

    print("\nPRIMARY TESTS (Bonferroni 98.33% block CIs):")
    print(" ", fmt_raw("P1 delta_p_buzz (unmatched)", p1))
    print(" ", fmt_pct("P2 next_len pause-end run-matched +/-25%", p2))
    print(" ", fmt_raw("P3 slope_dur_ann d log(next_run)/d log(g_pause)", p3))

    print("\nDIAGNOSTICS (no vote):")
    print(" ", fmt_raw("delta_p_buzz run-matched +/-25%", p1_m))
    print(" ", fmt_pct("next_len buzz-end run-matched +/-25%", nb_m))
    print(" ", fmt_pct("next_len pause-end run+dur matched +/-25%", p2_d))
    print(" ", fmt_raw("slope_dur_abr", s_abr))
    print(" ", fmt_raw("slope_dur_ann (pause-end only)", s_ann_p))
    print(" ", fmt_raw("slope_dur_abr (pause-end only)", s_abr_p))
    print(" ", fmt_pct("next_pause_dur log(g[end]) (ann - abr)", npd))
    print(" ", fmt_raw("pause_chain_ann P(next pause ann | ann - abr)", pchain))

    print("\nANNOUNCED next_run MEDIAN BY PAUSE DURATION BIN (pooled, descriptive):")
    for lo, hi, lbl in ((3, 5, "[3,5)"), (5, 10, "[5,10)"), (10, 20, "[10,20)"), (20, 60, "[20,60)"), (60, 1e9, "[60,inf)")):
        vals = [e["nr"] for e in events if e["ann"] and e["end_kind"] != "record_end" and e["nr"] >= 1 and lo <= e["g_pause"] < hi]
        bz = [e["next_is_buzz"] for e in events if e["ann"] and e["end_kind"] != "record_end" and lo <= e["g_pause"] < hi]
        if vals:
            print(f"  {lbl:8s} s: n={len(vals):4d}, median_next_run={np.median(vals):5.1f} clicks, p_buzz={sum(bz)/len(bz):.3f}")

    sup1 = p1["tags"] >= 20 and p1["blocks"] >= 6 and p1["defined"] >= 9500
    sup2 = p2["tags"] >= 20 and p2["blocks"] >= 6 and p2["defined"] >= 9500
    sup3 = p3["tags"] >= 20 and p3["blocks"] >= 6 and p3["defined"] >= 9500
    v1 = "undecided (sparse)" if not sup1 else ("buzz-interruption supported" if (p1["lo"] > 0 and p1["est"] >= 0.03) else ("no +3 pp buzz excess" if p1["hi"] < 0.03 else "undecided"))
    v2 = "undecided (sparse)" if not sup2 else ("shorter pause-terminated series" if (pct(p2["hi"]) < 0 and pct(p2["est"]) <= -5.0) else ("no -5% pause-terminated shortening" if pct(p2["lo"]) > -5.0 else "undecided"))
    v3 = "undecided (sparse)" if not sup3 else ("longer pause resets next series" if (p3["lo"] > 0 and p3["est"] >= 0.05) else ("no +0.05 reset slope" if p3["hi"] < 0.05 else "undecided"))
    print(f"\nVERDICTS: P1={v1} | P2={v2} | P3={v3}")

    print("\nBLOCK BREAKDOWN (P1 delta_p_buzz / P2 pause-end next_len / P3 slope_dur_ann):")
    for blk in sorted(set(p1["by_block"]) | set(p2["by_block"]) | set(p3["by_block"])):
        n1, m1 = p1["by_block"].get(blk, (0, math.nan))
        n2, m2 = p2["by_block"].get(blk, (0, math.nan))
        n3, m3 = p3["by_block"].get(blk, (0, math.nan))
        print(f"  {blk}: p1={m1:+.4f}({n1}) | p2={pct(m2):+.2f}%({n2}) | p3={m3:+.4f}({n3})")

    if args.azores is not None:
        run_azores(args.azores)


if __name__ == "__main__":
    main()