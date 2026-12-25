"""Independent checker for t1229-feasible-null (zero imports from score.py).

Fresh-seed verification (W_obs=W_ref=400/date, R_null=499, T=1000 trials) of:
  - N=20 and N=40 3_15m feasible-null FA (forecast_adj)
  - N=20 A_20% all feasible-null power (forecast_adj)

Usage:
  python3 -IB experiments/t1229-feasible-null/check.py /path/to/clall.txt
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
W_POOL = 800
W_PLANT = 400
R_NULL = 499
T = 1000


def fitted_c(start, length, free, rng):
    order = np.arange(len(start))
    room = np.diff(start)[free] - 480.0 + 1e-6
    vac = np.ones(len(free), bool)
    for d in free[np.argsort(-length[free], kind="stable")]:
        ok = vac & (room >= length[d])
        assert ok.any()
        j = int(np.argmax(np.where(ok, rng.random(len(free)), -1.0)))
        order[free[j]] = d
        vac[j] = False
    for s in free:
        if s + 1 < len(start):
            assert start[s] + length[order[s]] <= start[s + 1] - 480.0 + 1e-6
    return order


def eval_c(g_list, info, ords, pool, bias, near, far, invert=False, plant_share=0.0, rng_p=None):
    lens = {t: info[t]["len"][ords[t]].copy() for t in info}
    ends = {t: info[t]["start"] + lens[t] for t in info}

    def collect():
        out = []
        for gi, (tnames, offs) in enumerate(g_list):
            for i, j in permutations(range(len(tnames)), 2):
                lt, pt = tnames[i], tnames[j]
                li, pi, lo, po = info[lt], info[pt], ords[lt], ords[pt]
                mv = float(offs[j] - offs[i])
                p_ok = (
                    pi["stops"][po] & pi["deep"][po] & pi["sure"][po]
                    & (pi["start"] >= pi["low"][gi]) & (ends[pt] <= pi["high"][gi]) & (ends[pt] >= pi["quiet"][gi])
                    & (pi["seen"][po] | (near == 0 and math.isinf(far) and not invert))
                )
                for p_s in np.flatnonzero(p_ok):
                    wt = float(ends[pt][p_s] + mv)
                    d_s = int(np.searchsorted(li["start"], wt, "right") - 1)
                    if d_s < 0:
                        continue
                    c = int(math.floor(wt - li["start"][d_s])) - int(cs.AGE[0])
                    if c < 0 or c >= len(cs.AGE):
                        continue
                    gp = abs(float(li["start"][d_s] - pi["start"][p_s] - mv))
                    in_b = (gp >= near) and (gp < far)
                    if in_b if invert else not in_b:
                        continue
                    bl = int(lo[d_s])
                    if (
                        li["whole"][bl] and li["sure"][bl] and li["at_depth"][bl, c]
                        and lens[lt][d_s] > cs.AGE[c] + 10 and not li["blk"][gi][d_s, c]
                        and li["start"][d_s] >= li["low"][gi] and ends[lt][d_s] <= li["high"][gi]
                    ):
                        out.append((lt, d_s, c, wt))
        return out

    if plant_share > 0:
        cuts = {}
        for lt, d_s, _, wt in collect():
            if rng_p.random() < plant_share:
                ne = min(float(ends[lt][d_s]), wt + float(rng_p.uniform(15.0, 120.0)))
                cuts.setdefault(lt, {})[d_s] = min(cuts.get(lt, {}).get(d_s, np.inf), ne)
        for lt, cm in cuts.items():
            for d_s, ne in cm.items():
                ends[lt][d_s] = ne
                lens[lt][d_s] = ne - info[lt]["start"][d_s]
            for s in info[lt]["free"]:
                if s + 1 < len(info[lt]["start"]):
                    assert ends[lt][s] <= info[lt]["start"][s + 1] - 480.0 + 1e-6

    hits = collect()
    if not hits:
        return math.nan
    by_d = {}
    for lt, d_s, c, _ in hits:
        by_d.setdefault((lt, d_s), []).append(c)
    cache, r_sum, cases = {}, 0.0, 0
    for (lt, d_s), cols in by_d.items():
        li, lo, lng, en = info[lt], ords[lt], lens[lt], ends[lt]
        keep = []
        for c in cols:
            if (lt, c) not in cache:
                al = li["at_depth"][lo, c] & li["whole"][lo] & (lng > cs.AGE[c] + 10)
                af = al.astype(float)
                fm = (pool[c] + np.cumsum(af * lng) - af * lng) / (1.0 + np.cumsum(af) - af)
                el = np.zeros(len(lo), bool)
                for gi in li["blk"]:
                    el |= al & li["sure"][lo] & ~li["blk"][gi][:, c] & (li["start"] >= li["low"][gi]) & (en <= li["high"][gi])
                cache[(lt, c)] = np.where(el, (lng - fm - bias[c]) / 60.0, np.nan)
            if int(np.sum(np.isfinite(cache[(lt, c)]))) > 1:
                keep.append(c)
        if not keep:
            continue
        vs = sum(cache[(lt, c)] for c in keep)
        fin = np.isfinite(vs)
        cnt = int(fin.sum())
        if cnt > 1 and np.isfinite(vs[d_s]):
            r_sum += float((cnt * vs[d_s] - vs[fin].sum()) / (cnt - 1))
            cases += len(keep)
    return r_sum / cases if cases > 0 else math.nan


def run_fn(om, rm, nd, rng, loo=False):
    hits = valid = 0
    eff_sum = 0.0
    for _ in range(T):
        di = rng.integers(0, om.shape[0], nd)
        ow = rng.integers(0, om.shape[1], nd)
        ov = om[di, ow]
        if not np.any(np.isfinite(ov)):
            continue
        so = float(np.nanmean(ov))
        if loo:
            u = rng.integers(0, rm.shape[1] - 1, (R_NULL, nd))
            rw = u + (u >= ow[None, :])
        else:
            rw = rng.integers(0, rm.shape[1], (R_NULL, nd))
        rv = rm[di[None, :], rw]
        rc = np.sum(np.isfinite(rv), axis=1)
        ok = rc > 0
        rm_m = np.nansum(rv[ok], axis=1) / rc[ok]
        if (1.0 + float(np.sum(rm_m <= so))) / (1.0 + float(len(rm_m))) <= 0.05:
            hits += 1
        eff_sum += so - float(np.mean(rm_m))
        valid += 1
    return hits / valid, eff_sum / valid


def main():
    clicks = cs.read(sys.argv[1])
    with contextlib.redirect_stdout(io.StringIO()):
        pool, bias = cs.reference(clicks)
    dd = []
    for date in MEASURED:
        g_list, info = [], {}
        for gi, off in enumerate((cs.DEPTH | cs.SHARED_CLICKS)[date]):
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
        dd.append((g_list, info))

    r1, r3 = np.random.default_rng(8101), np.random.default_rng(8303)
    m = len(MEASURED)
    p315 = np.full((m, W_POOL), np.nan)
    pout = np.full((m, W_POOL), np.nan)
    pall_null = np.full((m, W_POOL), np.nan)
    pall_plant = np.full((m, W_PLANT), np.nan)
    for di, (gl, inf) in enumerate(dd):
        for wi in range(W_POOL):
            ords1 = {t: fitted_c(inf[t]["start"], inf[t]["len"], inf[t]["free"], r1) for t in inf}
            p315[di, wi] = eval_c(gl, inf, ords1, pool, bias, 180.0, 900.0, False)
            pout[di, wi] = eval_c(gl, inf, ords1, pool, bias, 180.0, 900.0, True)
            pall_null[di, wi] = eval_c(gl, inf, ords1, pool, bias, 0.0, np.inf, False)
        for wi in range(W_PLANT):
            ords3 = {t: fitted_c(inf[t]["start"], inf[t]["len"], inf[t]["free"], r3) for t in inf}
            pall_plant[di, wi] = eval_c(gl, inf, ords3, pool, bias, 0.0, np.inf, False, 0.20, r3)

    rt = np.random.default_rng(8404)
    fa20, ef20 = run_fn(p315, p315, 20, rt, loo=True)
    fa40, ef40 = run_fn(p315, p315, 40, rt, loo=True)
    pw20, ep20 = run_fn(pall_plant, pall_null, 20, rt, loo=False)
    print(f"CHECK (fresh seed, LOO W_pool={W_POOL}, W_plant={W_PLANT}, R_null={R_NULL}, T={T}):")
    print(f"  mean 3_15m={float(np.nanmean(p315)):+.3f} min | mean outside={float(np.nanmean(pout)):+.3f} min")
    print(f"  N=20 3_15m FA={fa20:.3f} (eff_feas={ef20:+.3f} min)")
    print(f"  N=40 3_15m FA={fa40:.3f} (eff_feas={ef40:+.3f} min)")
    print(f"  N=20 A_20% all power={pw20:.3f} (eff_feas={ep20:+.3f} min)")


if __name__ == "__main__":
    main()