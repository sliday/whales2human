"""Independent checker for t1229-feasible-power (zero imports from score.py).

Rebuilds the 7 MEASURED templates via companion_stop, verifies 480 s feasibility
on a fresh seed of 500 feasible worlds per date, and independently checks:
  - matched-7 null false-alarm rate (all and 3-15 min band, forecast_adj)
  - Model A 20% planted power at N=20 (all band, forecast_adj)

Usage:
  python3 -IB experiments/t1229-feasible-power/check.py /path/to/clall.txt
"""
import contextlib
import io
import math
import pathlib
import sys
from itertools import permutations

import numpy as np

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "experiments" / "companion-stop"))
import companion_stop as cs  # noqa: E402

MEASURED = [d for d in (cs.DEPTH | cs.SHARED_CLICKS) if d != "sw15_090"]
W_CHECK = 500
R_INNER = 499
T_TRIALS = 2000


def fitted_check(start, length, free, rng):
    order = np.arange(len(start))
    room = np.diff(start)[free] - 480.0 + 1e-6
    vacant = np.ones(len(free), dtype=bool)
    for d in free[np.argsort(-length[free], kind="stable")]:
        ok = vacant & (room >= length[d])
        assert ok.any()
        j = int(np.argmax(np.where(ok, rng.random(len(free)), -1.0)))
        order[free[j]] = d
        vacant[j] = False
    for s in free:
        if s + 1 < len(start):
            assert start[s] + length[order[s]] <= start[s + 1] - 480.0 + 1e-6
    return order


def make_world_stats(g_list, info, orders, pool, bias, rng_n, near, far, plant_share=0.0, rng_p=None):
    lens = {t: info[t]["len"][orders[t]].copy() for t in info}
    ends = {t: info[t]["start"] + lens[t] for t in info}

    def collect():
        out = []
        for gi, (tnames, offs) in enumerate(g_list):
            for i, j in permutations(range(len(tnames)), 2):
                lt, pt = tnames[i], tnames[j]
                li, pi = info[lt], info[pt]
                lo, po = orders[lt], orders[pt]
                mv = float(offs[j] - offs[i])
                p_ok = (
                    pi["stops"][po] & pi["deep"][po] & pi["sure"][po]
                    & (pi["start"] >= pi["low"][gi]) & (ends[pt] <= pi["high"][gi]) & (ends[pt] >= pi["quiet"][gi])
                    & (pi["seen"][po] | (near == 0 and math.isinf(far)))
                )
                for p_s in np.flatnonzero(p_ok):
                    wt = float(ends[pt][p_s] + mv)
                    d_s = int(np.searchsorted(li["start"], wt, "right") - 1)
                    if d_s < 0:
                        continue
                    c = int(math.floor(wt - li["start"][d_s])) - int(cs.AGE[0])
                    if c < 0 or c >= len(cs.AGE):
                        continue
                    gap = abs(float(li["start"][d_s] - pi["start"][p_s] - mv))
                    if not (gap >= near and gap < far):
                        continue
                    bl = int(lo[d_s])
                    if (
                        li["whole"][bl] and li["sure"][bl] and li["at_depth"][bl, c]
                        and lens[lt][d_s] > cs.AGE[c] + 10 and not li["blk"][gi][d_s, c]
                        and li["start"][d_s] >= li["low"][gi] and ends[lt][d_s] <= li["high"][gi]
                    ):
                        out.append((lt, d_s, c, wt))
        return out

    if plant_share > 0.0:
        cuts = {}
        for lt, d_s, _, wt in collect():
            if rng_p.random() < plant_share:
                ne = min(float(ends[lt][d_s]), wt + float(rng_p.uniform(15.0, 120.0)))
                cuts.setdefault(lt, {})[d_s] = min(cuts.get(lt, {}).get(d_s, np.inf), ne)
        for lt, cmap in cuts.items():
            for d_s, ne in cmap.items():
                ends[lt][d_s] = ne
                lens[lt][d_s] = ne - info[lt]["start"][d_s]
            for s in info[lt]["free"]:
                if s + 1 < len(info[lt]["start"]):
                    assert ends[lt][s] <= info[lt]["start"][s + 1] - 480.0 + 1e-6

    hits = collect()
    if not hits:
        return None
    by_d = {}
    for lt, d_s, c, _ in hits:
        by_d.setdefault((lt, d_s), []).append(c)

    cache = {}
    r_sum, d_sum, cases = 0.0, np.zeros(R_INNER), 0
    for (lt, d_s), cols in by_d.items():
        li, lo, lng, en = info[lt], orders[lt], lens[lt], ends[lt]
        keep = []
        for c in cols:
            if (lt, c) not in cache:
                al = li["at_depth"][lo, c] & li["whole"][lo] & (lng > cs.AGE[c] + 10)
                af = al.astype(float)
                fm = (pool[c] + np.cumsum(af * lng) - af * lng) / (1.0 + np.cumsum(af) - af)
                val = (lng - fm - bias[c]) / 60.0
                el = np.zeros(len(lo), bool)
                for gi in li["blk"]:
                    el |= al & li["sure"][lo] & ~li["blk"][gi][:, c] & (li["start"] >= li["low"][gi]) & (en <= li["high"][gi])
                cache[(lt, c)] = np.where(el, val, np.nan)
            if int(np.sum(np.isfinite(cache[(lt, c)]))) > 1:
                keep.append(c)
        if not keep:
            continue
        vs = sum(cache[(lt, c)] for c in keep)
        fin = np.isfinite(vs)
        al_n = int(fin.sum())
        if al_n <= 1:
            continue
        gp = (al_n * vs - float(vs[fin].sum())) / (al_n - 1)
        if np.isfinite(gp[d_s]):
            r_sum += float(gp[d_s])
            d_sum += rng_n.choice(gp[fin], R_INNER, replace=True)
            cases += len(keep)
    return (r_sum / cases, d_sum / cases) if cases > 0 else None


def main():
    clicks = cs.read(sys.argv[1])
    with contextlib.redirect_stdout(io.StringIO()):
        pool, bias = cs.reference(clicks)

    dates_data = []
    for date in MEASURED:
        gs_raw = (cs.DEPTH | cs.SHARED_CLICKS)[date]
        g_list, info = [], {}
        for gi, off in enumerate(gs_raw):
            g = cs.Group(date, gi, off, clicks)
            g_list.append((list(g.tags), g.offset.copy()))
            for w, o, tag in zip(g.whale, g.offset, g.tags):
                twice = np.concatenate([cs.shared(w.t + o, v.t + q) - o for v, q in zip(g.whale, g.offset) if v is not w and date in cs.SHARED_CLICKS] or [[]])
                quiet = cs.QUIET[date] - o if date in cs.QUIET else -np.inf
                low, high = cs.SPAN.get((date, gi, tag), (0.0, np.inf))
                when = w.start[:, None] + cs.AGE
                if tag not in info:
                    info[tag] = {
                        "start": w.start.copy(), "len": (w.end - w.start).copy(), "at_depth": w.at_depth.copy(),
                        "stops": w.stops.copy(), "seen": w.seen_start.copy(), "whole": w.whole.copy(),
                        "deep": (w.last_depth >= 100).copy(), "free": np.flatnonzero(w.whole & (w.end >= quiet)),
                        "sure": ~cs.beside(w.end, twice), "blk": {}, "low": {}, "high": {}, "quiet": {},
                    }
                else:
                    info[tag]["sure"] &= ~cs.beside(w.end, twice)
                info[tag]["blk"][gi] = cs.beside(when, twice) | (when < quiet)
                info[tag]["low"][gi] = float(low); info[tag]["high"][gi] = float(high); info[tag]["quiet"][gi] = float(quiet)
        dates_data.append((g_list, info))

    rng = np.random.default_rng(7777)
    null_all = [[] for _ in MEASURED]
    null_315 = [[] for _ in MEASURED]
    plant_20 = [[] for _ in MEASURED]
    for di, (g_list, info) in enumerate(dates_data):
        for _ in range(W_CHECK):
            ords = {t: fitted_check(info[t]["start"], info[t]["len"], info[t]["free"], rng) for t in info}
            null_all[di].append(make_world_stats(g_list, info, ords, pool, bias, rng, 0.0, np.inf))
            null_315[di].append(make_world_stats(g_list, info, ords, pool, bias, rng, 180.0, 900.0))
            plant_20[di].append(make_world_stats(g_list, info, ords, pool, bias, rng, 0.0, np.inf, 0.20, rng))

    def eval_t(store, n_d, matched):
        fa = 0
        nv = 0
        for _ in range(T_TRIALS):
            di = np.arange(len(MEASURED)) if matched else rng.integers(0, len(MEASURED), n_d)
            wi = rng.integers(0, W_CHECK, len(di))
            sub = [store[d][w] for d, w in zip(di, wi) if store[d][w] is not None]
            if not sub:
                continue
            s = float(np.mean([x[0] for x in sub]))
            s0 = np.mean([x[1] for x in sub], axis=0)
            if (1.0 + float(np.sum(s0 <= s))) / (1.0 + R_INNER) <= 0.05:
                fa += 1
            nv += 1
        return fa / nv

    print(f"CHECK (fresh seed, W={W_CHECK}/date, T={T_TRIALS} trials):")
    print(f"  matched-7 null all   FA={eval_t(null_all, 7, True):.3f}")
    print(f"  matched-7 null 3_15m FA={eval_t(null_315, 7, True):.3f}")
    print(f"  N=20 Model A 20% all power={eval_t(plant_20, 20, False):.3f}")


if __name__ == "__main__":
    main()