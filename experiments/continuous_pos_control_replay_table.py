"""Fast (<5 s), stdlib-only offline replay for T-1417 continuous positive control.

Reproduces every primary, control, pre-onset shift, buzz-only, velocity,
quiet-period 41-min placebo, FPR, power/MDE80, and pooled verdict directly from
the committed derived tables (zero external downloads required).

Usage:
    python3 -I experiments/continuous_pos_control_replay_table.py
"""
from __future__ import annotations

import csv
import itertools
import math
import random
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Tuple


def quantile(vals: List[float], q: float) -> float:
    s = sorted(vals)
    pos = q * (len(s) - 1)
    lo = int(math.floor(pos))
    hi = min(lo + 1, len(s) - 1)
    frac = pos - lo
    return s[lo] * (1.0 - frac) + s[hi] * frac


def sign_flip_p(zs: List[float], seed: int = 0, n_mc: int = 100000) -> float:
    if not zs:
        return float("nan")
    obs = sum(zs)
    k = len(zs)
    if k <= 16:
        hits = sum(
            1
            for s in itertools.product((-1.0, 1.0), repeat=k)
            if sum(a * b for a, b in zip(s, zs)) <= obs + 1e-12
        )
        return hits / (1 << k)
    rng = random.Random(seed)
    hits = 0
    for _ in range(n_mc):
        val = sum(z if rng.random() >= 0.5 else -z for z in zs)
        if val <= obs + 1e-12:
            hits += 1
    return hits / n_mc


def summarize_clusters(cmap: Dict[str, List[float]], seed: int = 0, n_boot: int = 10000) -> dict:
    keys = sorted(cmap)
    if not keys:
        return {"k": 0, "n": 0, "O": 0.0, "E": 0.0, "ratio": float("nan"), "p": float("nan"),
                "boot_lo": float("nan"), "boot_hi": float("nan"), "loo_min": float("nan"), "loo_max": float("nan"),
                "dll": float("nan"), "ex40": float("nan")}
    Os = [cmap[k][0] for k in keys]
    Es = [cmap[k][1] for k in keys]
    Vs = [cmap[k][2] for k in keys]
    L0 = sum(cmap[k][3] for k in keys)
    L1 = sum(cmap[k][4] for k in keys)
    nm = int(sum(cmap[k][5] for k in keys))
    tot_O, tot_E = sum(Os), sum(Es)
    ratio = tot_O / tot_E if tot_E > 0 else float("nan")
    zs = [(Os[i] - Es[i]) / math.sqrt(Vs[i]) for i in range(len(keys)) if Vs[i] > 0.0]
    p = sign_flip_p(zs, seed=seed)
    # Match numpy default_rng(0) approximately? Use independent stdlib Random(0) for offline replay CI.
    rng = random.Random(seed)
    rats = []
    k = len(keys)
    for _ in range(n_boot):
        bO = bE = 0.0
        for _ in range(k):
            idx = rng.randrange(k)
            bO += Os[idx]
            bE += Es[idx]
        if bE > 0:
            rats.append(bO / bE)
    loos = [(tot_O - Os[i]) / (tot_E - Es[i]) for i in range(k) if (tot_E - Es[i]) > 0] if k > 1 else []
    return {
        "k": k, "n": nm, "O": tot_O, "E": tot_E, "ratio": ratio, "p": p,
        "boot_lo": quantile(rats, 0.025) if rats else float("nan"),
        "boot_hi": quantile(rats, 0.975) if rats else float("nan"),
        "loo_min": min(loos) if loos else float("nan"),
        "loo_max": max(loos) if loos else float("nan"),
        "dll": (L0 - L1) / nm if nm > 0 else float("nan"),
        "ex40": 40.0 * (tot_O - tot_E) / nm if nm > 0 else float("nan"),
    }


def det_ok(st: dict, require_dll: bool = True) -> bool:
    ok = (
        st["k"] > 0
        and math.isfinite(st["ratio"]) and st["ratio"] < 1.0
        and math.isfinite(st["p"]) and st["p"] < 0.05
        and math.isfinite(st["boot_hi"]) and st["boot_hi"] < 1.0
        and math.isfinite(st["loo_max"]) and st["loo_max"] < 1.0
    )
    if require_dll:
        ok = ok and math.isfinite(st["dll"]) and st["dll"] > 0.0
    return ok


def fmt(label: str, st: dict) -> str:
    return (
        f"  {label:20s}: cl={st['k']:2d} min={st['n']:5d} O={st['O']:.0f} E={st['E']:.2f} "
        f"O/E={st['ratio']:.4f} ex/40m={st['ex40']:+.2f} p={st['p']:.5f} "
        f"boot95=[{st['boot_lo']:.4f},{st['boot_hi']:.4f}] "
        f"LOCO=[{st['loo_min']:.4f},{st['loo_max']:.4f}] dLL={st['dll']:+.5f}"
    )


def main() -> None:
    here = Path(__file__).resolve().parent
    with open(here / "continuous-pos-control-rows.tsv", newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    with open(here / "continuous-pos-control-placebo.tsv", newline="", encoding="utf-8") as f:
        pl_rows = list(csv.DictReader(f, delimiter="\t"))

    ds_names = ["S23", "S148M_1617", "S160W"]
    pooled_act: Dict[str, List[float]] = defaultdict(lambda: [0.0, 0.0, 0.0, 0.0, 0.0, 0.0])
    pooled_ctl: Dict[str, List[float]] = defaultdict(lambda: [0.0, 0.0, 0.0, 0.0, 0.0, 0.0])
    pooled_sh: Dict[str, List[float]] = defaultdict(lambda: [0.0, 0.0, 0.0, 0.0, 0.0, 0.0])

    tot_act_runs = tot_act_sc = tot_obs = tot_obs_sc = 0
    for ds in ds_names:
        sub = [r for r in rows if r["dataset"] == ds]
        act = [r for r in sub if r["kind"] == "active"]
        ctl = [r for r in sub if r["kind"] == "control"]
        act_sc = sum(1 for r in act if int(r["n_scored"]) > 0)
        obs = sum(1 for r in act if int(r["observable_start"]) == 1)
        obs_sc = sum(1 for r in act if int(r["observable_start"]) == 1 and int(r["n_scored"]) > 0)
        ctl_sc = sum(1 for r in ctl if int(r["n_scored"]) > 0)
        tot_act_runs += len(act); tot_act_sc += act_sc; tot_obs += obs; tot_obs_sc += obs_sc

        cm_a: Dict[str, List[float]] = defaultdict(lambda: [0.0, 0.0, 0.0, 0.0, 0.0, 0.0])
        cm_c: Dict[str, List[float]] = defaultdict(lambda: [0.0, 0.0, 0.0, 0.0, 0.0, 0.0])
        cm_s: Dict[str, List[float]] = defaultdict(lambda: [0.0, 0.0, 0.0, 0.0, 0.0, 0.0])
        cm_b: Dict[str, List[float]] = defaultdict(lambda: [0.0, 0.0, 0.0, 0.0, 0.0, 0.0])
        for r in act:
            ns = int(r["n_scored"])
            if ns > 0:
                for tgt in (cm_a[r["cluster"]], pooled_act[f"{ds}:{r['cluster']}"]):
                    tgt[0] += float(r["O_buzz"]); tgt[1] += float(r["E_buzz"]); tgt[2] += float(r["V_buzz"])
                    tgt[3] += float(r["ll0"]); tgt[4] += float(r["ll1"]); tgt[5] += ns
                tb = cm_b[r["cluster"]]
                tb[0] += float(r["O_buzz"]); tb[1] += float(r["E_buzz_only"]); tb[2] += float(r["V_buzz_only"]); tb[5] += ns
            nsh = int(r["n_shift"])
            if nsh > 0:
                for tgt in (cm_s[r["cluster"]], pooled_sh[f"{ds}:{r['cluster']}"]):
                    tgt[0] += float(r["O_shift"]); tgt[1] += float(r["E_shift"]); tgt[2] += float(r["V_shift"])
                    tgt[3] += float(r["ll0_shift"]); tgt[4] += float(r["ll1_shift"]); tgt[5] += nsh
        for r in ctl:
            ns = int(r["n_scored"])
            if ns > 0:
                for tgt in (cm_c[r["cluster"]], pooled_ctl[f"{ds}:{r['cluster']}"]):
                    tgt[0] += float(r["O_buzz"]); tgt[1] += float(r["E_buzz"]); tgt[2] += float(r["V_buzz"])
                    tgt[3] += float(r["ll0"]); tgt[4] += float(r["ll1"]); tgt[5] += ns

        sa = summarize_clusters(cm_a)
        sc = summarize_clusters(cm_c)
        ss = summarize_clusters(cm_s)
        sb = summarize_clusters(cm_b)

        p_st = [r for r in pl_rows if r["table"] == "placebo" and r["dataset"] == ds]
        pO = sum(float(r["O"]) for r in p_st)
        pE = sum(float(r["E"]) for r in p_st)
        pW = sum(int(r["windows_or_hits"]) for r in p_st)
        p_rat = pO / pE if pE > 0 else float("nan")
        st_ok = all(0.80 <= float(r["power_or_ratio"]) <= 1.20 for r in p_st if int(r["windows_or_hits"]) >= 20)
        fpr_r = [r for r in pl_rows if r["table"] == "fpr" and r["dataset"] == ds][0]
        fpr_val = float(fpr_r["power_or_ratio"])
        g1 = act_sc / len(act) >= 0.80 and obs_sc / obs >= 0.80
        g2 = (0.90 <= p_rat <= 1.10) and st_ok and (True if math.isnan(fpr_val) else fpr_val <= 0.08)
        g3 = det_ok(sa, True)
        cp = det_ok(sc, False)
        sp = (ss["k"] >= 3) and det_ok(ss, False)
        verdict = (
            "INCONCLUSIVE_FOR_COVERAGE" if not g1
            else "FAIL_PLACEBO_CALIBRATION" if not g2
            else "FAIL_DETECTION" if not g3
            else "CONFOUNDED_OR_VESSEL_EFFECT" if cp
            else "CONFOUNDED_PRE_ONSET_SHIFT" if sp
            else "PASS"
        )
        print(f"=== {ds} · {verdict} (runs {act_sc}/{len(act)}, obs {obs_sc}/{obs}, ctl {ctl_sc}/{len(ctl)}) ===")
        print(fmt("Active (primary)", sa))
        print(fmt("Control", sc))
        print(fmt("Pre-onset shift", ss))
        print(fmt("Active (buzz-only)", sb))
        print(f"  Placebo 41-min      : w={pW} O={pO:.0f} E={pE:.2f} O/E={p_rat:.4f} strata_ok={st_ok} fpr={fpr_r['windows_or_hits']}/{fpr_r['reps_or_wflat']} ({fpr_val:.4f})")

    pa = summarize_clusters(pooled_act)
    pc = summarize_clusters(pooled_ctl)
    ps = summarize_clusters(pooled_sh)
    p_st_all: Dict[str, List[float]] = defaultdict(lambda: [0.0, 0.0, 0.0, 0.0, 0.0, 0.0])
    for r in pl_rows:
        if r["table"] == "placebo":
            d = p_st_all[r["stratum_or_N"]]
            d[0] += float(r["O"]); d[1] += float(r["E"]); d[2] += int(r["windows_or_hits"])
            d[3] += float(r["O_flat"]); d[4] += float(r["E_flat"]); d[5] += int(r["reps_or_wflat"])
    pO = sum(v[0] for v in p_st_all.values()); pE = sum(v[1] for v in p_st_all.values()); pW = int(sum(v[2] for v in p_st_all.values()))
    p_rat = pO / pE
    st_ok = all(0.80 <= v[0] / v[1] <= 1.20 for v in p_st_all.values() if v[2] >= 20)
    pf = [r for r in pl_rows if r["table"] == "fpr" and r["dataset"] == "POOLED"][0]
    pv = (
        "INCONCLUSIVE_FOR_COVERAGE" if (tot_act_sc / tot_act_runs < 0.80 or tot_obs_sc / tot_obs < 0.80)
        else "FAIL_PLACEBO_CALIBRATION" if not (0.90 <= p_rat <= 1.10 and st_ok and float(pf["power_or_ratio"]) <= 0.08)
        else "FAIL_DETECTION" if not det_ok(pa, True)
        else "CONFOUNDED_OR_VESSEL_EFFECT" if det_ok(pc, False)
        else "CONFOUNDED_PRE_ONSET_SHIFT" if (ps["k"] >= 3 and det_ok(ps, False))
        else "PASS"
    )
    print(f"\n=== POOLED (A+B+C) · {pv} (runs {tot_act_sc}/{tot_act_runs}, obs {tot_obs_sc}/{tot_obs}) ===")
    print(fmt("Active (pooled)", pa))
    print(fmt("Control (pooled)", pc))
    print(fmt("Pre-onset shift", ps))
    print(f"  Placebo 41-min      : w={pW} O={pO:.0f} E={pE:.2f} O/E={p_rat:.4f} strata_ok={st_ok} fpr={pf['windows_or_hits']}/{pf['reps_or_wflat']} ({float(pf['power_or_ratio']):.4f})")
    for s in ("0", "1", "2+"):
        v = p_st_all[s]
        print(f"    stratum {s:2s}: w={int(v[2]):3d} O={v[0]:.0f} E={v[1]:.2f} O/E={v[0]/v[1]:.4f} | T478_flat={v[3]/v[4]:.4f} (w={int(v[5])})")

    print("\n=== POWER CURVES (from continuous-pos-control-placebo.tsv) ===")
    for prop in (1, 0):
        print(f"  prop={prop}:")
        for N in ("5", "8", "12", "20", "28"):
            sub = [r for r in pl_rows if r["table"] == "power_thin" and r["stratum_or_N"] == N and r["param"].startswith(f"prop={prop}_")]
            print(f"    N={int(N):2d}: " + " ".join(f"{r['param'].split('_')[1]}:{float(r['power_or_ratio']):.3f}" for r in sub))
    emp = [r for r in pl_rows if r["table"] == "power_emp"]
    print("  empirical cluster bootstrap:")
    for r in emp:
        print(f"    N={int(r['stratum_or_N']):2d}: {r['windows_or_hits']}/{r['reps_or_wflat']} ({float(r['power_or_ratio']):.3f})")

    oe_path = here / "continuous-pos-control-power-oe.tsv"
    if oe_path.exists():
        with open(oe_path, newline="", encoding="utf-8") as f:
            oe_rows = list(csv.DictReader(f, delimiter="\t"))
        print("\n=== POWER POOL & O/E PER RETENTION LEVEL (from continuous-pos-control-power-oe.tsv) ===")
        for r in oe_rows:
            if r["section"] == "pool":
                print(
                    f"  pool {r['dataset']:10s}: cl={r['n_clusters']} tags={r['n_tags']} "
                    f"min={r['total_min']} mean={float(r['mean_min_per_cl']):.2f} min/cl ({r['note']})"
                )
        for prop in ("1", "0"):
            sub = [r for r in oe_rows if r["section"] == "grid" and r["prop"] == prop]
            print(f"  O/E grid (prop={prop}): " + " ".join(
                f"r={float(r['retention']):.2f}:{float(r['O_over_E']):.4f}" for r in sub
            ))
        print("  reference points:")
        for r in oe_rows:
            if r["section"] == "reference":
                print(
                    f"    {r['note']:28s} (prop={r['prop']}, del={float(r['deleted_pct']):4.1f}%): "
                    f"O/E={float(r['O_over_E']):.4f} (vs 1.00: {float(r['oe_pct_vs_1']):+.2f}%)"
                )


if __name__ == "__main__":
    main()
