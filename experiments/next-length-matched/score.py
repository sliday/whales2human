"""Test whether next_length (-12.02%) and signed_pace_shift (+0.0428) survive
matching prior series length and removing denominator selection bias.

Usage:
  python3 -IB experiments/next-length-matched/score.py /path/to/clall.txt
"""
import argparse
import hashlib
import math
import pathlib
import random
from collections import Counter, defaultdict

import numpy as np

CLALL_SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
USUAL_MIN, USUAL_MAX = 0.2, 2.5
PAUSE_MIN = 3.0
MIN_RUN = 21
DIVE_GAP = 300.0
SHALLOW_Z = 50.0
BOTTOM_MIN = 300.0
BOTTOM_FRAC = 0.8
MAX_VSPEED = 0.5
TOL = math.log(1.20)
MIN_PER = 5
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


def match_1d(ann: list[tuple[float, float]], abr: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """Greedy 1-to-1 match on log key within +/-20%."""
    used = [False] * len(ann)
    pairs = []
    for k_b, v_b in sorted(abr, key=lambda x: x[0]):
        lk_b = math.log(k_b)
        best_j, best_d = -1, TOL + 1.0
        for j, (k_a, _) in enumerate(ann):
            if used[j]:
                continue
            d = abs(math.log(k_a) - lk_b)
            if d <= TOL and d < best_d:
                best_j, best_d = j, d
        if best_j >= 0:
            used[best_j] = True
            pairs.append((ann[best_j][1], v_b))
    return pairs


def match_2d(
    ann: list[tuple[float, float, float]], abr: list[tuple[float, float, float]]
) -> list[tuple[float, float]]:
    """Greedy 1-to-1 match on BOTH log(run) and log(g_pause) within +/-20%."""
    used = [False] * len(ann)
    pairs = []
    for r_b, g_b, v_b in sorted(abr, key=lambda x: x[0]):
        lr_b, lg_b = math.log(r_b), math.log(g_b)
        best_j, best_d = -1, 2.0 * TOL + 1.0
        for j, (r_a, g_a, _) in enumerate(ann):
            if used[j]:
                continue
            dr = abs(math.log(r_a) - lr_b)
            dg = abs(math.log(g_a) - lg_b)
            if dr <= TOL and dg <= TOL and (dr + dg) < best_d:
                best_j, best_d = j, dr + dg
        if best_j >= 0:
            used[best_j] = True
            pairs.append((ann[best_j][2], v_b))
    return pairs


def quantile_sorted(vals: list[float], p: float) -> float:
    pos = p * (len(vals) - 1)
    lo = int(math.floor(pos))
    hi = min(lo + 1, len(vals) - 1)
    return vals[lo] + (pos - lo) * (vals[hi] - vals[lo])


def load_clall(path: pathlib.Path) -> dict[str, tuple[list[float], list[float]]]:
    data: dict[str, tuple[list[float], list[float]]] = {}
    with path.open("r", encoding="utf-8") as f:
        hdr = f.readline()
        if '"sss"' not in hdr or '"tag"' not in hdr or '"z"' not in hdr:
            raise ValueError(f"Unexpected header: {hdr.strip()}")
        for line in f:
            parts = line.split()
            if len(parts) < 4:
                continue
            sv = math.nan if parts[1].strip('"') == "NA" else float(parts[1].strip('"'))
            tg = parts[2].strip('"')
            zv = math.nan if parts[3].strip('"') == "NA" else float(parts[3].strip('"'))
            if tg not in data:
                data[tg] = ([], [])
            data[tg][0].append(sv)
            data[tg][1].append(zv)
    return data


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
    for d, zv in zip(did, z_arr):
        if math.isfinite(zv):
            prev = dmax.get(int(d))
            if prev is None or zv > prev:
                dmax[int(d)] = float(zv)

    out = []
    for e in range(len(g)):
        if g[e] < PAUSE_MIN:
            continue
        if e <= 6 or runs[e - 1] < MIN_RUN or e + 1 >= len(t):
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
        next_len = math.log(nr) if nr >= 1 else None

        clean_shift = denom_bias = orig_shift = last_vs_early = None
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
            orig_shift = math.log(med_post / med_pre)
            last_vs_early = math.log(float(g[e - 1]) / med_early)

        out.append({
            "tag": tag,
            "block": tag[:4],
            "ann": ann,
            "abr": abr,
            "run_pre": int(runs[e - 1]),
            "g_pause": float(g[e]),
            "next_len": next_len,
            "clean_shift": clean_shift,
            "denom_bias": denom_bias,
            "orig_shift": orig_shift,
            "last_vs_early": last_vs_early,
        })
    return out


def boot_block(tag_diffs: list[tuple[str, str, float]], n_a: int, n_b: int) -> dict:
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
        sum(d for _, blk, d in tag_diffs if blk != drop_k) / sum(1 for _, blk, _ in tag_diffs if blk != drop_k)
        for drop_k in keys
        if any(blk != drop_k for _, blk, _ in tag_diffs)
    ]
    return {
        "tags": len(tag_diffs),
        "blocks": len(keys),
        "n_a": n_a,
        "n_b": n_b,
        "est": est,
        "lo": quantile_sorted(draws, 0.0125),
        "hi": quantile_sorted(draws, 0.9875),
        "lodo_lo": min(lodo),
        "lodo_hi": max(lodo),
        "neg": sum(1 for _, _, d in tag_diffs if d < 0),
        "pos": sum(1 for _, _, d in tag_diffs if d > 0),
        "defined": len(draws),
        "by_block": {k: (len(bmap[k]), sum(bmap[k]) / len(bmap[k])) for k in keys},
    }


def agg_unmatched(events: list[dict], field: str) -> dict:
    grp: dict[str, tuple[str, list[float], list[float]]] = {}
    for ev in events:
        v = ev[field]
        if v is None:
            continue
        tg = ev["tag"]
        if tg not in grp:
            grp[tg] = (ev["block"], [], [])
        if ev["ann"]:
            grp[tg][1].append(float(v))
        if ev["abr"]:
            grp[tg][2].append(float(v))
    td, na, nb = [], 0, 0
    for tg, (blk, a, b) in sorted(grp.items()):
        if len(a) >= MIN_PER and len(b) >= MIN_PER:
            td.append((tg, blk, sum(a) / len(a) - sum(b) / len(b)))
            na += len(a)
            nb += len(b)
    return boot_block(td, na, nb)


def agg_matched(events: list[dict], mode: str) -> dict:
    grp: dict[str, tuple[str, list, list]] = {}
    for ev in events:
        if ev["next_len"] is None:
            continue
        tg = ev["tag"]
        if tg not in grp:
            grp[tg] = (ev["block"], [], [])
        item = (float(ev["run_pre"]), float(ev["g_pause"]), float(ev["next_len"])) if mode == "2d" else (float(ev["run_pre"]), float(ev["next_len"]))
        if ev["ann"]:
            grp[tg][1].append(item)
        if ev["abr"]:
            grp[tg][2].append(item)
    td, npairs = [], 0
    for tg, (blk, a, b) in sorted(grp.items()):
        pairs = match_2d(a, b) if mode == "2d" else match_1d(a, b)
        if len(pairs) >= MIN_PER:
            td.append((tg, blk, sum(x - y for x, y in pairs) / len(pairs)))
            npairs += len(pairs)
    return boot_block(td, npairs, npairs)


def pct(x: float) -> float:
    return 100.0 * (math.exp(x) - 1.0)


def fmt_pct(label: str, r: dict) -> str:
    return (
        f"{label}: {pct(r['est']):+.2f}% (97.5% CI {pct(r['lo']):+.2f}% to {pct(r['hi']):+.2f}%, "
        f"LODO {pct(r['lodo_lo']):+.2f}% to {pct(r['lodo_hi']):+.2f}%, "
        f"{r['neg']}-/{r['pos']}+ of {r['tags']} tags, {r['blocks']} blocks, "
        f"n={r['n_a']}/{r['n_b']}, draws={r['defined']})"
    )


def fmt_raw(label: str, r: dict) -> str:
    return (
        f"{label}: {r['est']:+.4f} (97.5% CI {r['lo']:+.4f} to {r['hi']:+.4f}, "
        f"LODO {r['lodo_lo']:+.4f} to {r['lodo_hi']:+.4f}, "
        f"{r['neg']}-/{r['pos']}+ of {r['tags']} tags, {r['blocks']} blocks, "
        f"n={r['n_a']}/{r['n_b']}, draws={r['defined']})"
    )


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("clall", type=pathlib.Path)
    args = ap.parse_args()
    verify_sha(args.clall, CLALL_SHA)
    raw = load_clall(args.clall)
    counts = Counter()
    events = []
    for tg in sorted(raw):
        sss, z = raw[tg]
        events.extend(extract_tag(tg, sss, z, counts))
    print(f"CLASSIFIED: announced={sum(e['ann'] for e in events)}, abrupt={sum(e['abr'] for e in events)}, dup_sss={counts['duplicate_sss']}")

    nl_raw = agg_unmatched(events, "next_len")
    nl_1d = agg_matched(events, "1d")
    nl_2d = agg_matched(events, "2d")
    print("\nNEXT SERIES LENGTH (announced - abrupt):")
    print(" ", fmt_pct("unmatched (repro)", nl_raw))
    print(" ", fmt_pct("run-matched +/-20% (PRIMARY 1)", nl_1d))
    print(" ", fmt_pct("run+dur matched +/-20%", nl_2d))

    cs = agg_unmatched(events, "clean_shift")
    db = agg_unmatched(events, "denom_bias")
    os_ = agg_unmatched(events, "orig_shift")
    le = agg_unmatched(events, "last_vs_early")
    print("\nPACE SHIFT DECOMPOSITION (announced - abrupt, unselected baseline g[e-16:e-11]):")
    print(" ", fmt_raw("clean_pace_shift log(post/early) (PRIMARY 2)", cs))
    print(" ", fmt_raw("denom_bias log(pre/early)", db))
    print(" ", fmt_raw("orig_pace_shift log(post/pre)", os_))
    print(" ", fmt_raw("last_vs_early log(g[e-1]/early)", le))

    sup1 = nl_1d["tags"] >= 20 and nl_1d["blocks"] >= 6 and nl_1d["defined"] >= 9500
    sup2 = cs["tags"] >= 20 and cs["blocks"] >= 6 and cs["defined"] >= 9500
    v1 = (
        "undecided (sparse)" if not sup1
        else "survives matching" if (pct(nl_1d["hi"]) < 0 and pct(nl_1d["est"]) <= -5.0 and nl_2d["est"] < 0)
        else "explained by prior length" if pct(nl_1d["lo"]) > -5.0
        else "undecided"
    )
    v2 = (
        "undecided (sparse)" if not sup2
        else "survives denominator fix" if (cs["lo"] > 0 and cs["est"] >= 0.02)
        else "explained by denominator bias" if cs["hi"] < 0.02
        else "undecided"
    )
    print(f"\nVERDICTS: next_length_run_matched={v1}, clean_pace_shift={v2}")

    print("\nBLOCK BREAKDOWN (run-matched next_length / clean_pace_shift):")
    for blk in sorted(set(nl_1d["by_block"]) | set(cs["by_block"])):
        nt1, m1 = nl_1d["by_block"].get(blk, (0, math.nan))
        nt2, m2 = cs["by_block"].get(blk, (0, math.nan))
        s1 = f"{pct(m1):+.2f}%" if math.isfinite(m1) else "nan"
        s2 = f"{m2:+.4f}" if math.isfinite(m2) else "nan"
        print(f"  {blk}: next_len_matched={s1} ({nt1} tags) | clean_pace_shift={s2} ({nt2} tags)")


if __name__ == "__main__":
    main()
