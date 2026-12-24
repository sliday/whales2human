"""Matched-rate listener test: Stage 1 on a known response, Stage 2 on partner calls. See matched-rate-plan.md.

    python -I experiments/matched_rate.py "$D/S23/spermwhale_sonar_state_series.csv" \
        "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$D/S06"

Needs NumPy and SciPy. Stage 2 reuses the cue and stroke definitions of partner_fluke.py (#76).
"""
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import partner_fluke as pf  # noqa: E402
from positive_control import CONTROLS, EXPOSURES, load  # noqa: E402

FS = pf.FS


def null_p(observed, refsets, draws, seed, sign=1):
    """One-sided p: share of null totals >= observed. refsets: per cue (expected, reference outcomes)."""
    rng = np.random.default_rng(seed) if isinstance(seed, int) else seed
    total = np.zeros(draws)
    for E, ref in refsets:
        ref = np.asarray(ref, float)
        pick = ref[rng.integers(0, len(ref), draws)]
        total += sign * (E - pick) if sign == 1 else (pick - E)
    return float(np.mean(total >= observed - 1e-12))


# ---------- Stage 1 ----------

def stage1_cues(tags):
    cues = []
    for tag, s in tags.items():
        cue_min = [m for m in s if s[m]["exp"] in EXPOSURES + CONTROLS and m - 1 in s and s[m - 1]["exp"] != s[m]["exp"]]
        for m in sorted(cue_min):
            cues.append((tag, m, s[m]["exp"], cue_min))
    return cues


def stage1(tags):
    def window_ok(s, m):
        return all(j in s for j in range(m - 5, m + 10))

    def y(s, m):
        return sum(s[j]["buzz"] for j in range(m, m + 10))

    def stratum(s, m, full=True):
        st = s[m]["state"]
        return (st, any(s[j]["buzz"] for j in range(m - 5, m))) if full else st

    recs, abst = [], defaultdict(Counter)
    for tag, m, lab, cue_min in stage1_cues(tags):
        s = tags[tag]
        if not window_ok(s, m):
            abst[lab]["window"] += 1
            continue
        refs = [j for j in s if s[j]["exp"] == "Baseline" and window_ok(s, j) and all(abs(j - c) > 10 for c in cue_min)]
        ref = [y(s, j) for j in refs if stratum(s, j) == stratum(s, m)]
        if len(ref) < 5:
            ref = [y(s, j) for j in refs if stratum(s, j, False) == stratum(s, m, False)]
        if len(ref) < 5:
            abst[lab]["reference<5"] += 1
            continue
        recs.append({"tag": tag, "m": m, "type": lab, "y": y(s, m), "E": float(np.mean(ref)), "ref": ref})
    return recs, abst


def deficit(recs, draws=10000, seed=0):
    D = sum(r["E"] - r["y"] for r in recs)
    p = null_p(D, [(r["E"], r["ref"]) for r in recs], draws, seed)
    return D, p


# ---------- Stage 2 ----------

def stage2(rows, tags_dir, seed=2):
    groups = pf.collect(rows, pf.PRIMARY, tags_dir)
    recs, abst = [], Counter()
    for g in groups:
        tag, ctag = g["tag"], g["ctag"]
        n = len(tag.p)
        all_cues = [int(round(FS * (c["row"]["t"] + c["row"]["dur"]))) for c in g["cues"]]

        def ok(i):
            return i - 100 >= 0 and i + 300 < tag.end and tag.usable[i - 100:i + 301].all()

        def stratum(i):
            d = tag.p[i]
            band = 0 if d <= 30 else 1 if d <= 100 else 2 if d <= 300 else 3
            dz = tag.p[i] - tag.p[i - 100]
            vert = "asc" if dz < -2 else "desc" if dz > 2 else "level"
            return band, bool(tag.stroking[i - 100:i + 1].any()), vert

        def y(i):
            return float(tag.stroking[i + 1:i + 301].mean())

        refs = defaultdict(list)
        cue_arr = np.array(all_cues) if all_cues else np.array([-10 ** 9])
        for j in range(100, n, 50):
            if ok(j) and np.min(np.abs(cue_arr - j)) > 300:
                refs[stratum(j)].append(y(j))
        for kind in ("partner", "third"):
            for c in pf.episodes([c for c in g["cues"] if c["kind"] == kind]):
                i = int(round(FS * (c["row"]["t"] + c["row"]["dur"])))
                if not ok(i):
                    abst[(kind, "coverage")] += 1
                    continue
                ref = refs[stratum(i)]
                if len(ref) < 20:
                    abst[(kind, "reference<20")] += 1
                    continue
                k = int(round(FS * (c["crow"]["t"] + c["crow"]["dur"])))
                moving = bool(ctag.stroking[max(k - 100, 0):k + 1].any()) if 0 <= k < len(ctag.stroking) else None
                recs.append({"kind": kind, "date": g["date"], "listener": g["listener"], "y": y(i),
                             "E": float(np.mean(ref)), "ref": ref, "moving": moving, "stratum": stratum(i)})
    return recs, abst


def excess(recs, draws=10000, seed=2):
    X = sum(r["y"] - r["E"] for r in recs)
    p = null_p(X, [(r["E"], r["ref"]) for r in recs], draws, seed, sign=-1)
    return X, p


def main(s23, s22, s06):
    tags = load(s23)
    recs, abst = stage1(tags)
    print("Stage 1 · known response (deficit of buzz minutes in the 10 minutes from the cue)")
    for lab in EXPOSURES + CONTROLS:
        sub = [r for r in recs if r["type"] == lab]
        n = sum(1 for c in stage1_cues(tags) if c[2] == lab)
        print(f"  {lab:22s} cues {n:2d}, scored {len(sub):2d}, abstained {dict(abst[lab])}, "
              f"y {sum(r['y'] for r in sub)}, E {sum(r['E'] for r in sub):.2f}")
    exp = [r for r in recs if r["type"] in EXPOSURES]
    ctl = [r for r in recs if r["type"] in CONTROLS]
    De, pe = deficit(exp)
    Dc, pc = deficit(ctl)
    print(f"  Exposures: {len(exp)} cues on {len({r['tag'] for r in exp})} whales, D {De:.2f}, p {pe:.4f}")
    print(f"  Controls:  {len(ctl)} cues, D {Dc:.2f}, p {pc:.4f}")
    verdict = "FAIL" if pe >= 0.05 else ("CONFOUNDED" if pc < 0.05 else "PASS")
    print(f"  Stage 1 verdict: {verdict}")
    if verdict != "PASS":
        print("Stage 2 not run, as planned.")
        return
    rng = random.Random(1)
    print("  Calibration: share of 1,000 subsets with p < 0.05")
    power = {}
    for n in (5, 10, 15, 20):
        if n > len(exp):
            continue
        hits = 0
        for k in range(1000):
            sub = rng.sample(exp, n)
            hits += deficit(sub, 1000, np.random.default_rng(10_000 + k))[1] < 0.05
        power[n] = hits / 1000
        print(f"    n = {n:2d}: {power[n]:.3f}")

    rows = pf.load_table(s22)
    recs2, abst2 = stage2(rows, s06)
    print("\nStage 2 · partner calls (excess fraction of stroking in the 30 s after the call)")
    print(f"  abstentions: {dict(abst2)}")
    part = [r for r in recs2 if r["kind"] == "partner"]
    third = [r for r in recs2 if r["kind"] == "third"]
    Xp, pp = excess(part)
    Xt, pt = excess(third, seed=3)
    mp = Xp / len(part) if part else float("nan")
    mt = Xt / len(third) if third else float("nan")
    print(f"  Partner: {len(part)} cues, mean y {np.mean([r['y'] for r in part]):.3f} vs E {np.mean([r['E'] for r in part]):.3f}, "
          f"X {Xp:.3f} (per cue {mp:+.3f}), p {pp:.4f}")
    print(f"  Third-whale: {len(third)} cues, X {Xt:.3f} (per cue {mt:+.3f}), p {pt:.4f}")
    days = Counter(r["date"] for r in part)
    pos = 0
    for d in sorted(days):
        sub = [r for r in part if r["date"] == d]
        x = sum(r["y"] - r["E"] for r in sub)
        pos += x > 0
        print(f"    {d}: {len(sub)} cues, X {x:+.3f}")
    for lst in sorted({r["listener"] for r in part}):
        sub = [r for r in part if r["listener"] == lst]
        print(f"    listener {lst}: {len(sub)} cues, X {sum(r['y'] - r['E'] for r in sub):+.3f}")
    for flag, name in ((False, "caller still"), (True, "caller stroking")):
        sub = [r for r in part if r["moving"] is flag]
        if sub:
            x, p = excess(sub, seed=4)
            print(f"    {name}: {len(sub)} cues, X {x:+.3f}, p {p:.4f}")
    if days:
        top = days.most_common(1)[0][0]
        x, p = excess([r for r in part if r["date"] != top], seed=5)
        print(f"    without {top}: {len(part) - days[top]} cues, X {x:+.3f}, p {p:.4f}")
    strata = Counter(r["stratum"] for r in part)
    print(f"  Partner strata (depth band, prior stroking, vertical): {dict(strata)}")
    powered = any(n <= len(part) and v >= 0.8 for n, v in power.items())
    if pp < 0.05 and mp > mt and pos >= 2:
        v = "SUPPORT"
    elif pp >= 0.05 and powered:
        v = "FAIL (design powered at this n in Stage 1)"
    else:
        v = "INCONCLUSIVE"
    print(f"  Stage 2 verdict: {v}")


if __name__ == "__main__":
    main(*sys.argv[1:4])
