"""Post hoc diagnostics (run after the frozen verdict) for w01_previous_template.py.

Per-year gains, the dates that dominate, coda weighting, and where the gain
sits (rhythm-matched template opportunities vs all others; docstring
corrected after review). Not part of the verdict.

python3 -I experiments/w01_previous_template_diag.py --dominica S01/sperm-whale-dialogues.csv --pacific S02/pacific_coda_data.csv
"""
import argparse
from collections import defaultdict
from pathlib import Path
from runpy import run_path

import numpy as np

HERE = Path(__file__).resolve().parent
T = run_path(str(HERE / "w01_previous_template.py"))
H = T["H"]


def opp_losses(train, test, model):
    X, y, _ = T["matrix"](train, model)
    params = H["fit"](X, y)
    Xt, yt, own = T["matrix"](test, model)
    p = np.clip(H["predict"](params, Xt), 1e-12, 1 - 1e-12)
    return -(yt * np.log2(p) + (1 - yt) * np.log2(1 - p)), own, Xt


def split_opp(split, dom, pac, model):
    if split == "A":
        return opp_losses(dom, pac, model)
    L, O, X = [], [], []
    for yr in sorted({c["year"] for c in pac}):
        idx = [i for i, c in enumerate(pac) if c["year"] == yr]
        l, o, x = opp_losses([c for c in pac if c["year"] != yr], [pac[i] for i in idx], model)
        L.append(l); O.append(np.array(idx)[o]); X.append(x)
    return np.concatenate(L), np.concatenate(O), np.vstack(X)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dominica", type=Path, required=True)
    ap.add_argument("--pacific", type=Path, required=True)
    a = ap.parse_args()
    dom = H["load"]("dominica", a.dominica)
    pac = H["load"]("pacific", a.pacific)
    T["link_dominica"](dom, a.dominica)
    T["link_pacific"](pac, a.pacific)
    for split in ("A", "B"):
        lr, own, Xr = split_opp(split, dom, pac, "R2")
        lp, own2, Xp = split_opp(split, dom, pac, "P")
        # order of opportunities is identical for both models within a split
        assert (own == own2).all()
        cr = np.bincount(own, weights=lr, minlength=len(pac))
        cp = np.bincount(own, weights=lp, minlength=len(pac))
        st = T["gain_stats"](pac, cr, cp)
        print(f"\n== Split {split}: gain {st['gain']:+.5f}")
        byyear = defaultdict(list)
        for d, v in st["diff"].items():
            byyear[d[:4]].append(v)
        print("  per year (dates, sum of date gains / 56 = contribution to the mean):")
        for y, v in sorted(byyear.items()):
            print(f"    {y}: {len(v)} dates, mean {np.mean(v):+.4f}, contribution {sum(v)/len(st['diff']):+.4f}")
        top = sorted(st["diff"].items(), key=lambda kv: kv[1])
        print("  most negative dates:", ", ".join(f"{d} {v:+.3f}" for d, v in top[:4]))
        print("  most positive dates:", ", ".join(f"{d} {v:+.3f}" for d, v in top[-4:]))
        print(f"  coda-weighted gain {np.mean(cr - cp):+.5f}")
        # where: matched-template opportunities vs the rest (P's match column)
        match = Xp[:, -3] > 0.5
        per_date_n = defaultdict(int)
        for c in pac:
            per_date_n[c["day"]] += 1
        w = np.array([1.0 / per_date_n[pac[i]["day"]] / len(per_date_n) for i in own])
        d = (lr - lp) * w
        print(f"  gain from rhythm-matched opportunities {d[match].sum():+.5f} ({match.sum()} opps), "
              f"from the rest {d[~match].sum():+.5f} ({(~match).sum()} opps)")


if __name__ == "__main__":
    main()
