"""Post hoc checks of the review of T-2367. No change to the frozen forecasts."""
import argparse
import csv
import runpy
from collections import Counter
from pathlib import Path
from statistics import fmean

# Reuse the checksum, library and decisions exactly as scored.
study = runpy.run_path(str(Path(__file__).with_name("score.py")))


def extra_pairs(groups, predict):
    """Sensitivity only. Require B unique but let the last tied A precede B."""
    for seq in groups.values():
        for j in range(2, len(seq)):
            a, b = seq[j-1:j+1]
            if seq[j-2].t[0] != a.t[0] or a.t[0] >= b.t[0] or len(b.t) < 5:
                continue
            # Earlier starts tied with A cannot enter the pre-A history.
            # Remove them just for this decision. Keep every B tie visible.
            earlier = [c for c in seq[:j-1] if c.t[0] < a.t[0]]
            choice = study["decide"](earlier + seq[j-1:], len(earlier)+1, predict, 50)
            if not isinstance(choice, str):
                center, h, flag = choice
                yield study["Pair"]("", a, b, b.gap()-center, h, flag, None)


def fitted_scale(rows):
    # Loss at scale s is sum(2*s*h + 10*max(0, |e|-s*h)).
    # The slope crosses zero at the h-weighted 80th percentile of |e|/h.
    cutoff = .8 * sum(r.h for r in rows)
    weight = 0
    for ratio, h in sorted((abs(r.error)/r.h, r.h) for r in rows if r.h > 0):
        weight += h
        if weight >= cutoff:
            return ratio
    return 1.


def panel(data, tags, constant, capped):
    days, tables, wider_sample = [], [], []
    print("tag warned_miss warned_hit other_miss other_hit coverage scale fitted_scale")
    for tag in tags:
        predict, _ = study["make_library"](data, tag)
        rows, _, _ = study["evaluate"](data[tag], predict, 50)
        counts = Counter((r.warn, abs(r.error) > r.h) for r in rows)
        a, b, c, d = (counts[key] for key in [(1, 1), (1, 0), (0, 1), (0, 0)])
        tables.append((a, b, c, d, len(rows)))
        total = sum(r.h for r in rows)
        scale = sum(r.width(r.warn) for r in rows) / total if total else 1.
        fit = fitted_scale(rows)
        print(tag, a, b, c, d, f"{(b+d)/len(rows):.4f} {scale:.6f} {fit:.6f}")

        def loss(k):
            return fmean(r.loss(k*r.h) for r in rows)

        days.append((scale, loss(1), fmean(r.update for r in rows), loss(scale),
                     loss(constant), loss(fit)))
        wider_sample.append(rows + list(extra_pairs(data[tag], predict)))

    a, b, c, d, n = map(sum, zip(*tables))
    mh = (sum(u*z/m for u, v, w, z, m in tables)
          / sum(v*w/m for u, v, w, z, m in tables))
    print(f"{n} pairs, miss odds ratio pooled {a*d/(b*c):.6f}, by date {mh:.6f}")
    scale, base, updated, flat, single, fitted = map(fmean, zip(*days))
    print(f"mean scale {scale:.6f}, baseline {base:.6f}, update {updated:.6f}, "
          f"flat {flat:.6f}, flat minus update {flat-updated:+.6f}")
    print(f"uniform x{constant:.2f} loss {single:.6f}, fitted loss {fitted:.6f}, "
          f"fitted saving {1-fitted/base:.2%}")
    largest = max(range(len(tags)), key=lambda i: tables[i][-1])
    delta = fmean(row[3]-row[2] for i, row in enumerate(days) if i != largest)
    print(f"without {tags[largest]}, flat minus update {delta:+.6f}")
    usable = sum(len(c.t) for tag in tags for seq in data[tag].values() for c in seq)
    print("valid prefix marks", usable, "count cap only", sum(capped[t] for t in tags))
    old = fmean(fmean(r.base for r in g) for g in wider_sample)
    new = fmean(fmean(r.update for r in g) for g in wider_sample)
    print(f"B unique only: {sum(map(len, wider_sample))} scored, saving {1-new/old:+.3%}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    path = parser.parse_args().csv
    data, _ = study["read"](path)
    capped = Counter()
    with path.open(newline="") as f:
        for row in csv.DictReader(f):
            capped[row["REC"][2:6]] += min(int(row["nClicks"]), 5)
    # These two multipliers came from the review after outcomes were known.
    panel(data, study["DEV"], 1.10, capped)
    panel(data, study["SPENT"], .95, capped)
