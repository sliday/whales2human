"""Recompute T-2121 from the small, pair-level audit ledger, without audio."""
import csv
import sys
from collections import Counter
from pathlib import Path

import numpy as np

TESTS = ("prior", "earlier", "no_veto", "outside")


def day(row):
    return row["recording"].split(".")[1][:8]


def pool(rows, test):
    k = TESTS.index(test)
    values = []
    for r in rows:
        flags = [int(s[k]) for s in r["rotated"].split() if s != "-"]
        if len(flags) != int(r["controls"]) or len(r["rotated"].split()) != 23:
            raise ValueError("incorrect number of controls")
        values.append((int(r[test]), sum(flags) / len(flags)))
    return np.array(values)


def estimate(rows, test):
    y = pool(rows, test)
    dates = np.array([day(r) for r in rows])
    dep = np.array([r["deployment"] for r in rows])
    gains = y[:, 0] - y[:, 1]
    groups = np.unique(dates)
    sums = np.array([[gains[dates == x].sum(), (dates == x).sum()] for x in groups])
    sample = np.random.default_rng(2069).integers(len(groups), size=(10000, len(groups)))
    boot = sums[sample].sum(axis=1)
    lo, hi = np.percentile(boot[:, 0] / boot[:, 1], [2.5, 97.5])
    print(f"{test}: {y[:, 0].sum():.0f}/{len(y)} vs {y[:, 1].sum():.5f} expected, "
          f"net {gains.mean():+.5f} [{lo:+.5f}, {hi:+.5f}], "
          f"equal date {np.mean(sums[:, 0] / sums[:, 1]):+.5f}")
    for label, key in (("date", dates), ("deployment", dep)):
        delete = [gains[key != x].mean() for x in np.unique(key)]
        print(f"  omit one {label} {min(delete):+.5f} to {max(delete):+.5f}")
    return gains.mean(), lo, hi, all(gains[dates != x].mean() > 0 for x in groups)


def report(path):
    with path.open(newline="") as f:
        rows = list(csv.DictReader(f))
    print("pairs, recordings, dates, deployments", len(rows),
          len({r["recording"] for r in rows}), len({day(r) for r in rows}),
          len({r["deployment"] for r in rows}))
    forward = [r for r in rows if int(r["lag"]) > 0]
    reverse = [r for r in rows if int(r["lag"]) < 0]
    if (len(forward), len(reverse)) != (57, 29):
        raise ValueError("different contrast from T-2069")
    for label, subset in (("after", forward), ("before", reverse)):
        print(label, len(subset), "audit", dict(sorted(Counter(r["audit"] for r in subset).items())))
        valid = [r for r in subset if r["audit"] == "ok"]
        matched = [r for r in valid if int(r["controls"]) >= 3]
        hits = sum(int(r["prior"]) for r in valid)
        print("  scored, prior, misses, vetoed quartets, noise >2 dB", len(valid), hits,
              len(valid) - hits, sum(int(r["vetoes"]) for r in valid),
              sum(float(r["noise_dB"]) > 2 for r in valid))
        print("  hits by rule", {k: sum(int(r[k]) for r in valid) for k in TESTS})
        print("  matched pairs, dates, rotated directions", len(matched), len({day(r) for r in matched}),
              sum(int(r["controls"]) for r in matched))
        if label == "after":
            main = matched
        else:
            recovery = hits
    if not main:
        print("inconclusive, no matches")
        return
    avg, lo, hi, stable = estimate(main, "prior")
    for test in TESTS[1:]:
        estimate(main, test)
    if len(main) < 45 or recovery < 20:
        print("inconclusive, support gate missed")
    elif avg >= 14 / 57 and lo > 0 and stable:
        print("material excess supported on reused recordings")
    elif hi < 14 / 57:
        print("retire a detectable excess of 14/57 with this rule")
    else:
        print("inconclusive")
    print("UTC_date forward reverse matched_forward prior rotated_expected")
    for d in sorted(set(map(day, rows))):
        m = [r for r in main if day(r) == d]
        nf, nb = (sum(day(r) == d for r in s) for s in (forward, reverse))
        hit, null = pool(m, "prior").sum(axis=0) if m else (0, 0)
        print(d, nf, nb, len(m), f"{hit:.0f}", f"{null:.5f}")


def implants(path):
    with path.open(newline="") as f:
        rows = list(csv.DictReader(f))
    print("level, placements, visible, flagged, recovered, clipped, still quiet, recovered while quiet")
    for level in ("10", "16"):
        g = [r for r in rows if r["level"] == level]
        q = [r for r in g if not int(r["visible"])]
        print(level, len(g), *(sum(int(r[k]) for r in g) for k in
                               ("visible", "flagged", "recovered", "clipped")),
              len(q), sum(int(r["recovered"]) for r in q))
        for start in sorted({float(r["placement"]) for r in g}):
            s = [r for r in g if float(r["placement"]) == start]
            print(" ", start, "recovered", sum(int(r["recovered"]) for r in s), "/", len(s))
        print("  largest added level error (dB)", max(float(r["error_dB"]) for r in g))
        for k in ("picked", "usable"):
            print(" ", k, sum(int(r[k]) for r in g), "peaks, all four in",
                  sum(r[k] == "4" for r in g), "placements")


def steering(root):
    with (root / "steered.csv").open(newline="") as f:
        results = list(csv.DictReader(f))
    with (root / "sensitivity.csv").open(newline="") as f:
        plants = list(csv.DictReader(f))
    if len(results) != 86 or len(plants) != 342:
        raise ValueError("incomplete checks")
    for level in ("10", "16"):
        g = [r for r in plants if r["level"] == level]
        quiet = [r for r in g if r["visible"] == "0"]
        print(level, "dB recovered", sum(int(r["steered"]) for r in g), "/", len(g),
              "still quiet", sum(int(r["steered"]) for r in quiet), "/", len(quiet))
        fits = [r for r in g if int(r["fits"])]
        print("  source angles qualify", len(fits), "original", sum(int(r["recovered"]) for r in fits),
              "steered", sum(int(r["steered"]) for r in fits))
    for sign in (1, -1):
        group = [r for r in results if int(r["lag"]) * sign > 0]
        print("after" if sign == 1 else "before", sum(int(r["prior"]) for r in group), "/", len(group))
        if sign == 1:
            print("forward hits at line/A/B",
                  *("/".join((r["line"], r["A"], r["B"])) for r in group if int(r["prior"])))
            matched = [r for r in group if int(r["controls"]) >= 3]
            print("matched rotated hits", sum(r["rotated"].count("1") for r in matched),
                  "/", sum(int(r["controls"]) for r in matched))
            estimate(matched, "prior")


if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    if sys.argv[1:] == ["--implants"]:
        implants(here / "sensitivity.csv")
    elif sys.argv[1:] == ["--steered"]:
        steering(here)
    else:
        report(Path(sys.argv[1]) if len(sys.argv) > 1 else here / "cases.csv")
