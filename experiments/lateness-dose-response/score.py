"""Continuous lateness dose-response and final-gap specificity for next series length.

Usage:
  python3 -IB experiments/lateness-dose-response/score.py /path/to/clall.txt --azores /path/to/sw17_196a_dir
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
TRIM = math.log(2.0)
MIN_OLS_N = 20
MIN_BIN_EVEN = 5
N_BOOT = 10_000
SEED = 1767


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


def fit_ols(X: np.ndarray, y: np.ndarray) -> np.ndarray | None:
    if X.shape[0] < X.shape[1] + 2:
        return None
    if np.linalg.matrix_rank(X) < X.shape[1]:
        return None
    beta, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
    if not np.all(np.isfinite(beta)):
        return None
    return beta


def bin_label(r: float) -> str:
    if r < 0.98:
        return "early"
    if r <= 1.02:
        return "even"
    if r <= 1.05:
        return "mild_late"
    if r < 1.40:
        return "announced"
    if r <= 2.00:
        return "very_late"
    return "extreme_late"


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
    for d_raw, zv in zip(did, z_arr):
        if math.isfinite(zv):
            d = int(d_raw)
            if d not in dmax or zv > dmax[d]:
                dmax[d] = float(zv)

    out = []
    for e in range(len(g)):
        if g[e] < PAUSE_MIN or e <= 7 or runs[e - 1] < MIN_RUN or e + 1 >= len(t):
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
        nr = forward_usual_run(g, e + 1)
        if nr < 1:
            continue
        end_idx = e + 1 + nr
        end_kind = "record_end" if end_idx >= len(g) else ("buzz" if float(g[end_idx]) < USUAL_MIN else "pause")
        r_last = float(g[e - 1]) / float(np.median(g[e - 6 : e - 1]))
        r_prev = float(g[e - 2]) / float(np.median(g[e - 7 : e - 2]))
        out.append({
            "tag": tag,
            "block": tag[:4],
            "nr": nr,
            "next_len": math.log(nr),
            "log_run": math.log(float(runs[e - 1])),
            "log_gp": math.log(float(g[e])),
            "r_last": r_last,
            "ll_last": math.log(r_last),
            "ll_prev": math.log(r_prev),
            "bin": bin_label(r_last),
            "end_kind": end_kind,
        })
    return out


def boot_block(tag_vals: list[tuple[str, str, float]], n_ev: int) -> dict:
    if not tag_vals:
        return {"tags": 0, "blocks": 0, "n_ev": 0, "defined": 0}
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
        "n_ev": n_ev,
        "est": est,
        "lo": quantile_sorted(draws, 0.0125),
        "hi": quantile_sorted(draws, 0.9875),
        "lodo_lo": min(lodo) if lodo else est,
        "lodo_hi": max(lodo) if lodo else est,
        "neg": sum(1 for _, _, v in tag_vals if v < 0),
        "pos": sum(1 for _, _, v in tag_vals if v > 0),
        "defined": len(draws),
        "by_block": {k: (len(bmap[k]), sum(bmap[k]) / len(bmap[k])) for k in keys},
    }


def agg_ols(events: list[dict], cols: list[str], extract_fn, filter_fn) -> dict:
    by_tag: dict[str, tuple[str, list[dict]]] = {}
    for ev in events:
        if filter_fn(ev):
            by_tag.setdefault(ev["tag"], (ev["block"], []))[1].append(ev)
    tv, n_ev = [], 0
    for tg, (blk, rows) in sorted(by_tag.items()):
        if len(rows) < MIN_OLS_N:
            continue
        X = np.column_stack([np.ones(len(rows))] + [[float(r[c]) if c != "abs_ll" else abs(float(r["ll_last"])) for r in rows] for c in cols])
        y = np.asarray([float(r["next_len"]) for r in rows], dtype=float)
        beta = fit_ols(X, y)
        if beta is not None:
            tv.append((tg, blk, float(extract_fn(beta))))
            n_ev += len(rows)
    return boot_block(tv, n_ev)


def fmt(label: str, r: dict) -> str:
    if r["tags"] == 0:
        return f"{label}: no qualifying tags"
    return (
        f"{label}: {r['est']:+.4f} (97.5% CI {r['lo']:+.4f} to {r['hi']:+.4f}, "
        f"LODO {r['lodo_lo']:+.4f} to {r['lodo_hi']:+.4f}, "
        f"{r['neg']}-/{r['pos']}+ of {r['tags']} tags, {r['blocks']} blocks, n={r['n_ev']}, draws={r['defined']})"
    )


def pct(x: float) -> float:
    return 100.0 * (math.exp(x) - 1.0)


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
    evs = []
    for idx, wrow in enumerate(whale):
        drow = diving[idx]
        fs = float(drow["depth_fs"])
        dive_start = float(drow["dive_start"])
        max_depth = float(drow["max_depth"])
        depth_arr = np.asarray(drow["depth_data"], dtype=float)
        cl = np.sort(np.atleast_1d(np.asarray(wrow["CLclean"], dtype=float)))
        cl = cl[np.isfinite(cl)]
        if cl.size < 2 or max_depth < BOTTOM_MIN:
            continue
        uniq = np.ones(cl.size, dtype=bool)
        uniq[1:] = cl[1:] != cl[:-1]
        t = cl[uniq]
        g = np.diff(t)
        runs = consecutive_runs(g)
        for e in range(len(g)):
            if g[e] < PAUSE_MIN or e <= 7 or runs[e - 1] < MIN_RUN or e + 1 >= len(t):
                continue
            ze = interp_depth(depth_arr, dive_start, fs, float(t[e]))
            zn = interp_depth(depth_arr, dive_start, fs, float(t[e + 1]))
            if not (math.isfinite(ze) and math.isfinite(zn)) or ze < BOTTOM_FRAC * max_depth:
                continue
            zb = interp_depth(depth_arr, dive_start, fs, float(t[e]) - 20.0)
            if not math.isfinite(zb) or abs(ze - zb) / 20.0 >= MAX_VSPEED:
                continue
            nr = forward_usual_run(g, e + 1)
            if nr < 1:
                continue
            end_idx = e + 1 + nr
            ek = "record_end" if end_idx >= len(g) else ("buzz" if float(g[end_idx]) < USUAL_MIN else "pause")
            if ek != "pause":
                continue
            r_last = float(g[e - 1]) / float(np.median(g[e - 6 : e - 1]))
            r_prev = float(g[e - 2]) / float(np.median(g[e - 7 : e - 2]))
            evs.append({
                "nr": nr, "next_len": math.log(nr),
                "log_run": math.log(float(runs[e - 1])), "log_gp": math.log(float(g[e])),
                "ll_last": math.log(r_last), "ll_prev": math.log(r_prev), "bin": bin_label(r_last),
            })

    p1_rows = [r for r in evs if abs(r["ll_last"]) <= TRIM]
    X1 = np.column_stack([np.ones(len(p1_rows)), [r["ll_last"] for r in p1_rows], [r["log_run"] for r in p1_rows], [r["log_gp"] for r in p1_rows]])
    b1 = fit_ols(X1, np.asarray([r["next_len"] for r in p1_rows], dtype=float))
    p2_rows = [r for r in evs if abs(r["ll_last"]) <= TRIM and abs(r["ll_prev"]) <= TRIM]
    X2 = np.column_stack([np.ones(len(p2_rows)), [r["ll_last"] for r in p2_rows], [r["ll_prev"] for r in p2_rows], [r["log_run"] for r in p2_rows], [r["log_gp"] for r in p2_rows]])
    b2 = fit_ols(X2, np.asarray([r["next_len"] for r in p2_rows], dtype=float))
    print(f"\nAZORES sw17_196a (pause-end, OUT-OF-ARCHIVE, 1 whale, NO VOTE): n_all={len(evs)}, n_p1={len(p1_rows)}, n_p2={len(p2_rows)}")
    if b1 is not None:
        print(f"  beta_last_adj={b1[1]:+.4f} (beta_run={b1[2]:+.4f}, beta_gp={b1[3]:+.4f})")
    if b2 is not None:
        print(f"  beta_last={b2[1]:+.4f}, beta_prev={b2[2]:+.4f}, diff(last-prev)={b2[1]-b2[2]:+.4f}")
    for bname in ("early", "even", "mild_late", "announced", "very_late", "extreme_late"):
        vals = [r["nr"] for r in evs if r["bin"] == bname]
        if vals:
            print(f"  bin {bname:12s}: n={len(vals):4d}, median_nr={np.median(vals):5.1f}")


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
    pause_ev = [e for e in events if e["end_kind"] == "pause"]
    print(f"S429C: raw_rows={raw_rows}, tags={len(raw)}, dup_sss={counts['duplicate_sss']}, all_bottom_pauses={len(events)}, pause_end={len(pause_ev)}")

    f_p1 = lambda e: e["end_kind"] == "pause" and abs(e["ll_last"]) <= TRIM
    f_p2 = lambda e: e["end_kind"] == "pause" and abs(e["ll_last"]) <= TRIM and abs(e["ll_prev"]) <= TRIM
    f_p1_all = lambda e: e["end_kind"] != "record_end" and abs(e["ll_last"]) <= TRIM
    f_p2_all = lambda e: e["end_kind"] != "record_end" and abs(e["ll_last"]) <= TRIM and abs(e["ll_prev"]) <= TRIM
    f_p1_un = lambda e: e["end_kind"] == "pause"

    p1 = agg_ols(events, ["ll_last", "log_run", "log_gp"], lambda b: b[1], f_p1)
    p1_run = agg_ols(events, ["ll_last", "log_run", "log_gp"], lambda b: b[2], f_p1)
    p1_gp = agg_ols(events, ["ll_last", "log_run", "log_gp"], lambda b: b[3], f_p1)
    p2 = agg_ols(events, ["ll_last", "ll_prev", "log_run", "log_gp"], lambda b: b[1] - b[2], f_p2)
    p2_last = agg_ols(events, ["ll_last", "ll_prev", "log_run", "log_gp"], lambda b: b[1], f_p2)
    p2_prev = agg_ols(events, ["ll_last", "ll_prev", "log_run", "log_gp"], lambda b: b[2], f_p2)
    jit_ll = agg_ols(events, ["ll_last", "abs_ll", "log_run", "log_gp"], lambda b: b[1], f_p1)
    jit_ab = agg_ols(events, ["ll_last", "abs_ll", "log_run", "log_gp"], lambda b: b[2], f_p1)
    p1_all = agg_ols(events, ["ll_last", "log_run", "log_gp"], lambda b: b[1], f_p1_all)
    p2_all = agg_ols(events, ["ll_last", "ll_prev", "log_run", "log_gp"], lambda b: b[1] - b[2], f_p2_all)
    p1_un = agg_ols(events, ["ll_last", "log_run", "log_gp"], lambda b: b[1], f_p1_un)

    print("\nPRIMARY TESTS (Bonferroni 97.5% block CIs, pause-terminated):")
    print(" ", fmt("P1 beta_last_adj", p1))
    print(" ", fmt("P2 beta_last - beta_prev", p2))

    print("\nDIAGNOSTICS (no vote):")
    print(" ", fmt("P1 beta_log_run", p1_run))
    print(" ", fmt("P1 beta_log_gp", p1_gp))
    print(" ", fmt("P2 beta_last (joint)", p2_last))
    print(" ", fmt("P2 beta_prev (joint)", p2_prev))
    print(" ", fmt("jitter-model beta_ll_last (signed)", jit_ll))
    print(" ", fmt("jitter-model beta_|ll_last| (V-shape)", jit_ab))
    print(" ", fmt("all-endings beta_last_adj", p1_all))
    print(" ", fmt("all-endings beta_last - beta_prev", p2_all))
    print(" ", fmt("untrimmed pause-end beta_last_adj", p1_un))

    print("\n6-BIN DOSE-RESPONSE (pause-end, tag-averaged vs tag's even [0.98,1.02] mean):")
    by_tag_bin: dict[str, tuple[str, dict[str, list[float]]]] = {}
    for ev in pause_ev:
        tg = ev["tag"]
        by_tag_bin.setdefault(tg, (ev["block"], defaultdict(list)))[1][ev["bin"]].append(ev["next_len"])
    for bname in ("early", "even", "mild_late", "announced", "very_late", "extreme_late"):
        n_raw = sum(1 for ev in pause_ev if ev["bin"] == bname)
        if bname == "even":
            print(f"  {bname:12s}: ref (n_raw={n_raw})")
            continue
        tv = []
        n_used = 0
        for tg, (blk, bdict) in sorted(by_tag_bin.items()):
            evens = bdict.get("even", [])
            vals = bdict.get(bname, [])
            if len(evens) >= MIN_BIN_EVEN and len(vals) >= 1:
                m_even = sum(evens) / len(evens)
                tv.append((tg, blk, sum(vals) / len(vals) - m_even))
                n_used += len(vals)
        r = boot_block(tv, n_used)
        if r["tags"] > 0:
            print(
                f"  {bname:12s}: {pct(r['est']):+6.2f}% (97.5% CI {pct(r['lo']):+6.2f}% to {pct(r['hi']):+6.2f}%, "
                f"{r['neg']}-/{r['pos']}+ of {r['tags']} tags, n_bin={n_used}, n_raw={n_raw})"
            )

    sup1 = p1["tags"] >= 20 and p1["blocks"] >= 6 and p1["defined"] >= 9500
    sup2 = p2["tags"] >= 20 and p2["blocks"] >= 6 and p2["defined"] >= 9500
    v1 = "undecided (sparse)" if not sup1 else ("continuous negative dose-response" if (p1["hi"] < 0 and p1["est"] <= -0.10) else ("no -0.10 dose-response" if p1["lo"] > -0.10 else "undecided"))
    v2 = "undecided (sparse)" if not sup2 else ("final-gap specific" if (p2["hi"] < 0 and p2["est"] <= -0.10) else ("not final-gap specific" if p2["lo"] > -0.10 else "undecided"))
    print(f"\nVERDICTS: P1={v1} | P2={v2}")

    print("\nBLOCK BREAKDOWN (P1 beta_last_adj / P2 beta_last - beta_prev):")
    for blk in sorted(set(p1["by_block"]) | set(p2["by_block"])):
        n1, m1 = p1["by_block"].get(blk, (0, math.nan))
        n2, m2 = p2["by_block"].get(blk, (0, math.nan))
        print(f"  {blk}: p1={m1:+.4f}({n1}) | p2={m2:+.4f}({n2})")

    if args.azores is not None:
        run_azores(args.azores)


if __name__ == "__main__":
    main()