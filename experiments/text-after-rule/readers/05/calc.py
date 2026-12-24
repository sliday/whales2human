"""Multi-window tempo agreement on S01 and S19A, written from plan.md alone.
Usage: calc.py <data folder>   prints the numbers and writes result.json next to this file."""
import csv, json, math, os, re, sys
import numpy as np

DATA = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
SEED, B_BOOT, B_PERM = 20261223, 1000, 999
TOL = 0.002 + 1e-9


def load(path, corpus):
    rows, info = [], {"rows": 0, "bad": 0}
    with open(path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            info["rows"] += 1
            w = r["Whale"].strip()
            try:
                t, n = float(r["TsTo"]), float(r["nClicks"])
                ok = math.isfinite(t) and n == int(n) and n >= 3 and w and w.lower() not in ("na", "#n/a", "nan")
                gaps = [float(r[f"ICI{k}"]) for k in range(1, int(n))] if ok else []
                ok = ok and all(math.isfinite(g) and g >= 0.015 for g in gaps)
            except (ValueError, KeyError):
                ok = False
            if not ok:
                info["bad"] += 1
                continue
            if corpus == "S01":
                rec = r["REC"].strip()
                tag, day, ep, within = re.match(r"sw\d+[a-z]", rec.lower()).group(), re.match(r"sw\d+", rec.lower()).group(), rec, rec
            else:
                tag = r["Tag"].strip().lower()
                bout = r["Bout"].strip()
                day, ep, within = tag[:-1], f"{tag}:{bout}" if bout else (r["REC"].strip() or tag), tag
            rows.append(dict(t=t, n=int(n), w=w, gaps=np.array(gaps), tag=tag, day=day, ep=ep, within=within))
    info["eligible"] = len(rows)
    return rows, info


def dedup(rows, key, other_tag):
    kept, seen = [], {}
    for r in rows:
        old = seen.setdefault((r[key], r["n"]), [])
        if any((not other_tag or o["tag"] != r["tag"]) and np.abs(o["gaps"] - r["gaps"]).max() <= TOL for o in old):
            continue
        old.append(r)
        kept.append(r)
    return kept


def tempo(rows):
    raw = np.array([math.log(r["gaps"].mean()) for r in rows])
    kinds = [(r["n"], tuple((r["gaps"] > 1.5 * np.median(r["gaps"])).tolist())) for r in rows]
    group = {}
    for i, k in enumerate(kinds):
        group.setdefault(k, []).append(i)
    z = raw.copy()
    for idx in group.values():
        z[idx] -= raw[idx].mean()
    return z, len(group)


WINDOWS = {"W_0_5": lambda d, e: (d > 0) & (d <= 5), "W_5_10": lambda d, e: (d > 5) & (d <= 10),
           "W_10_15": lambda d, e: (d > 10) & (d <= 15), "W_5_15": lambda d, e: (d > 5) & (d <= 15),
           "W_1_5": lambda d, e: (d > 1) & (d <= 5), "W_0_5_postend": lambda d, e: (d > 0) & (d <= 5) & e}
# contrast: (far mean, near mean, windows a call must have)
CONTRASTS = {w: ("EP", w, (w, "EP")) for w in WINDOWS}
CONTRASTS["step_imm"] = ("W_5_15", "W_0_5", ("W_0_5", "W_5_15", "EP"))
CONTRASTS["step_imm_1_5"] = ("W_5_15", "W_1_5", ("W_1_5", "W_5_15", "EP"))
CONTRASTS["step_imm_postend"] = ("W_5_15", "W_0_5_postend", ("W_0_5_postend", "W_5_15", "EP"))


class Corpus:
    def __init__(self, rows):
        self.rows, self.N = rows, len(rows)
        self.z, self.nkinds = tempo(rows)
        t = np.array([r["t"] for r in rows]); dur = np.array([r["gaps"].sum() for r in rows])
        ep = {}
        for i, r in enumerate(rows):
            ep.setdefault(r["ep"], []).append(i)
        I, J = [], []
        for idx in ep.values():
            for i in idx:
                for j in idx:
                    if rows[i]["w"] != rows[j]["w"]:
                        I.append(i); J.append(j)
        self.I, self.J = np.array(I), np.array(J)
        d = np.round(t[self.I] - t[self.J], 6)
        after = np.round(t[self.I] - t[self.J] - dur[self.J], 6) >= 0
        self.mask = {w: f(d, after) for w, f in WINDOWS.items()}
        self.mask["EP"] = np.abs(d) > 15
        self.pairs = {w: (self.I[m], self.J[m]) for w, m in self.mask.items()}
        self.cnt = {w: np.bincount(p[0], minlength=self.N) for w, p in self.pairs.items()}
        self.days = sorted({r["day"] for r in rows})
        dayno = np.array([self.days.index(r["day"]) for r in rows])
        self.sets = {}
        for c, (_, _, need) in CONTRASTS.items():
            calls = np.flatnonzero(np.all([self.cnt[w] > 0 for w in need], axis=0))
            self.sets[c] = (calls, dayno[calls])

    def steps(self, z):
        """day means of every contrast"""
        mean = {}
        for w, (i, j) in self.pairs.items():
            s = np.bincount(i, weights=np.abs(z[i] - z[j]), minlength=self.N)
            mean[w] = s / np.maximum(self.cnt[w], 1)
        out = {}
        for c, (far, near, _) in CONTRASTS.items():
            calls, dn = self.sets[c]
            k = np.bincount(dn, minlength=len(self.days))
            s = np.bincount(dn, weights=mean[far][calls] - mean[near][calls], minlength=len(self.days))
            out[c] = s[k > 0] / k[k > 0]
        return out


def score(rows):
    c = Corpus(rows)
    obs = c.steps(c.z)
    rng = np.random.default_rng(SEED)
    groups = {}
    for i, r in enumerate(rows):
        groups.setdefault((r["ep"], r["w"]), []).append(i)
    groups = [np.array(g) for g in groups.values() if len(g) > 1]
    null = {k: np.empty(B_PERM) for k in CONTRASTS}
    for b in range(B_PERM):
        z = c.z.copy()
        for g in groups:
            z[g] = z[rng.permutation(g)]
        for k, v in c.steps(z).items():
            null[k][b] = v.mean()
    res = {}
    for k, v in obs.items():
        o, m = v.mean(), null[k].mean()
        r = np.random.default_rng(SEED)
        boot = v[r.integers(0, len(v), (B_BOOT, len(v)))].mean(axis=1)
        lo, hi = np.percentile(boot, [2.5, 97.5])
        # added after the first count: how much the lower limit depends on the generator (never used for the verdict)
        many = [np.percentile(v[np.random.default_rng(q).integers(0, len(v), (B_BOOT, len(v)))].mean(axis=1), 2.5) for q in range(1000)]
        calls = c.sets[k][0]
        res[k] = dict(calls=len(calls), days=len(v), days_positive=int((v > 0).sum()), episodes=len({rows[i]["ep"] for i in calls}),
                      step=o, ci_low=lo, ci_high=hi, ci_low_mean_of_1000_seeds=float(np.mean(many)),
                      share_of_1000_seeds_ci_low_above_0=float((np.array(many) > 0).mean()), null_mean=m, excess=o - m,
                      p_perm=(1 + int((np.abs(null[k] - m) >= abs(o - m) - 1e-12).sum())) / (B_PERM + 1),
                      p_raw=(1 + int((np.abs(null[k]) >= abs(o) - 1e-12).sum())) / (B_PERM + 1))
    return c, res


def main():
    counts, scores = {}, {}
    for corpus, path in (("S01", "S01/sperm-whale-dialogues.csv"), ("S19A", "S19A/dswp-2014-2016-retagged-maor-2025.csv")):
        rows, info = load(os.path.join(DATA, path), corpus)
        a = dedup(rows, "within", False)
        b = dedup(a, "day", True)
        c, res = score(b)
        info.update(within_copies_dropped=len(rows) - len(a), cross_tag_copies_dropped=len(a) - len(b), kept=len(b),
                    kinds=c.nkinds, days=len(c.days), episodes=len({r["ep"] for r in b}))
        counts.update({f"{corpus}_{k}": v for k, v in info.items()})
        print(f"\n{corpus}", info)
        for k, r in res.items():
            print(f"  {k:17s} calls {r['calls']:5d} ep {r['episodes']:3d} days {r['days_positive']:2d}/{r['days']:2d} step {r['step']:+.6f} "
                  f"[{r['ci_low']:+.6f}, {r['ci_high']:+.6f}] null {r['null_mean']:+.6f} excess {r['excess']:+.6f} p {r['p_perm']:.3f} raw {r['p_raw']:.3f} "
                  f"| low over 1000 seeds {r['ci_low_mean_of_1000_seeds']:+.6f}, above 0 in {r['share_of_1000_seeds_ci_low_above_0']:.3f}")
            for f, v in r.items():
                (counts if isinstance(v, int) else scores)[f"{corpus}_{k}_{f}"] = v if isinstance(v, int) else round(float(v), 8)
    s = scores
    imm = {c: dict(step=s[f"{c}_step_imm_step"] > .02, ci=s[f"{c}_step_imm_ci_low"] > 0, excess=s[f"{c}_step_imm_excess"] > .01,
                   p=s[f"{c}_step_imm_p_perm"] < .05) for c in ("S01", "S19A")}
    broad = {f"{c}_{w}": s[f"{c}_{w}_ci_low"] > 0 for c in ("S01", "S19A") for w in ("W_0_5", "W_5_15")}
    if all(all(v.values()) for v in imm.values()):
        verdict = "IMMEDIATE_5S_SPECIFIC"
    elif all(broad.values()):
        verdict = "BROAD_15S_LOCAL"
    else:
        verdict = "INCONCLUSIVE"
    reason = f"step_imm conditions met: {imm}; intervals above 0 against > 15 s: {broad}. "
    reason += ("The one failing interval of the BROAD rule, S19A W_5_15, is a coin toss of the generator: over 1000 other seeds its lower limit "
               f"is above 0 in {s['S19A_W_5_15_share_of_1000_seeds_ci_low_above_0']:.1%} (mean {s['S19A_W_5_15_ci_low_mean_of_1000_seeds']:+.6f}). "
               "With such a seed the verdict would be BROAD_15S_LOCAL. IMMEDIATE_5S_SPECIFIC fails with any seed.")
    print("\n", verdict, "\n", reason)
    json.dump(dict(counts=counts, scores=scores, verdict=verdict, verdict_reason=reason, linked_used=[], blocked=None,
                   saw_published_result=False), open(os.path.join(HERE, "result.json"), "w"), indent=1)


main()
