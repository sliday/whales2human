"""Separate arithmetic audit of the row ledger produced by run.py."""
import argparse
import csv
import hashlib
import math
from pathlib import Path


def average(x):
    return math.fsum(x) / len(x)


def rank(values):
    order = sorted(range(len(values)), key=lambda i: values[i])
    out = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i + 1
        while j < len(order) and values[order[j]] == values[order[i]]:
            j += 1
        r = (i + 1 + j) / 2
        for k in order[i:j]:
            out[k] = r
        i = j
    return out


def spearman(a, b):
    x, y = rank(a), rank(b)
    mx, my = average(x), average(y)
    xx = [v-mx for v in x]
    yy = [v-my for v in y]
    den = math.sqrt(math.fsum(v*v for v in xx) * math.fsum(v*v for v in yy))
    return math.fsum(u*v for u, v in zip(xx, yy)) / den if den else float("nan")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--s07", type=Path, required=True)
    p.add_argument("--s19a", type=Path, required=True)
    p.add_argument("--manifest", type=Path, default=Path(__file__).resolve().parents[1]/"stereo-caller-label.sha256")
    a = p.parse_args()
    manifest = [line.split() for line in a.manifest.read_text(encoding="utf-8").splitlines() if line.strip()]
    files = [(h, n) for h, n in manifest if n.startswith("S07/")]
    if len(files) != 219 or any(hashlib.sha256((a.s07/Path(n).name).read_bytes()).hexdigest() != h for h, n in files):
        raise SystemExit("S07 manifest verification failed")
    s19a = hashlib.sha256(a.s19a.read_bytes()).hexdigest()
    expected = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    if s19a != expected:
        raise SystemExit("S19A input hash mismatch")
    d = a.s07.parent / "stereo-band-details.csv"
    with d.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    if len(rows) != 60 or len({r["line"] for r in rows}) != len(rows):
        raise SystemExit(f"unexpected common target rows: {len(rows)}")
    for r in rows:
        if int(r["n_prior"]) < 2 or int(r["low_prior_line"]) == 0 or int(r["high_prior_line"]) == 0:
            raise SystemExit("invalid prior pool entry")
    groups = sorted({int(r["cluster"]) for r in rows})
    if len(groups) != 5:
        raise SystemExit(f"expected five clusters, got {groups}")
    def col(key, g=None):
        return [float(r[key]) for r in rows if g is None or int(r["cluster"]) == g]
    def eqmean(key, omit=None):
        gs = [g for g in groups if g != omit]
        return average([average(col(key, g)) for g in gs])
    low, high, single, level = (eqmean(k) for k in ("low_loss", "high_loss", "single", "level_loss"))
    gains = [100*(single-low)/single, 100*(single-high)/single, 100*(single-level)/single]
    gaps = {g: [float(r["shift_gap_us"]) for r in rows if int(r["cluster"]) == g] for g in groups}
    medians = [sorted(gaps[g])[len(gaps[g])//2] if len(gaps[g]) % 2 else average(sorted(gaps[g])[len(gaps[g])//2-1:len(gaps[g])//2+1]) for g in groups]
    within = average([average([float(v <= .59) for v in gaps[g]]) for g in groups])
    same = sum(int(r["same_sign_or_near"]) for r in rows)
    rho = spearman([float(r["shift_gap_us"]) for r in rows], [float(r["imbalance_change_db"]) for r in rows])
    print("CHECK PASS: 219 S07 WAV hashes and S19A hash verified; 60 unique target rows across five fixed clusters.")
    print("equal-cluster gains vs single (low, high, level) %", *(round(x, 3) for x in gains))
    print("cluster-median shift gaps us", *(round(x, 4) for x in medians), "equal-cluster median", round(sorted(medians)[2], 4))
    print("equal-cluster share gap <=0.59", round(within, 4), "same-sign-or-near", same, "of", len(rows))
    print("selected same prior", sum(r["low_prior_line"] == r["high_prior_line"] for r in rows), "of", len(rows))
    print("Spearman absolute imbalance change vs shift gap", round(rho, 4))
    for g in groups:
        print("cluster", g, "n", len(gaps[g]), "median gap", round(medians[groups.index(g)], 4),
              "gain low/high/level", *(round(100*(eqmean("single", g)-eqmean(k, g))/eqmean("single", g), 3)
                                         for k in ("low_loss", "high_loss", "level_loss")))


if __name__ == "__main__":
    main()
