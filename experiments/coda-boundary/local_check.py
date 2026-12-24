"""Second count for the correction of T-1832. Uses check.py, never score.py or local.py.

Recounts what the published flag could not show: which cases have local history, how
surprising changes and repeats are inside their own recording, and whether B is next
more often after a change, inside a date, on the cases with local history.
"""

import csv
import sys
from collections import Counter
from math import log2
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check as k

EPS = k.EPS


def before(seq, c):
    """Latest earlier start of the same role within 10 s, else None."""
    mine = [d for d in seq if d["role"] == c["role"] and d["t0"] < c["t0"] - EPS]
    if not mine:
        return None
    q = max(mine, key=lambda d: (d["t0"], d["line"]))
    return q if c["t0"] - q["t0"] <= 10 + EPS else None


def bits(case):
    a, p, seq = case["a"], case["p"], case["seq"]
    old = [c for c in seq if c["role"] == a["role"] and c is not a and c["t1"] < a["t0"] - EPS]
    pairs = [(q["kind"], c["kind"]) for c in old if (q := before(seq, c)) is not None]
    if not pairs:
        return None
    m = (sum(c["kind"] == a["kind"] for c in old) + 0.5) / (len(old) + 11.5)
    n = sum(prev == p["kind"] for prev, _ in pairs)
    hit = sum(pair == (p["kind"], a["kind"]) for pair in pairs)
    return -log2((hit + 4 * m) / (n + 4))


def solo(case):
    a = case["a"]
    return all(c["role"] == a["role"] for c in case["seq"]
               if c["role"] > 1 and a["t0"] - 10 - EPS <= c["t0"] < a["t0"] - EPS)


def main():
    path = sys.argv[1]
    with open(path, encoding="utf-8-sig", newline="") as stream:
        table = list(csv.DictReader(stream))
    idn = {i: r["IDN"] for i, r in enumerate(table, 2)}
    print("type labels in the table:", len({r["guy_coda_type"] for r in table}))
    rows = k.cases(k.load(path))
    print("cases", len(rows), "A calls with IDN 0:", sum(idn[r["line"]] == "0" for r in rows))
    print("more than one non-wearer role in the 10 s before:", sum(not solo(r) for r in rows))
    for r in rows:
        r["bits"] = bits(r)
    kept = [r for r in rows if r["bits"] is not None]
    for title, tags in (("development", k.DEV), ("later", k.LATER)):
        part = [r for r in kept if r["tag"] in tags]
        ch = [r for r in part if r["change"]]
        rp = [r for r in part if not r["change"]]
        print(f"\n{title}: with local history {len(part)}, B next {sum(r['wearer'] for r in part)}")
        print("date n B_next changes change&B:",
              " · ".join(f"{t} {sum(r['tag'] == t for r in part)} "
                         f"{sum(r['wearer'] for r in part if r['tag'] == t)} "
                         f"{sum(r['change'] for r in part if r['tag'] == t)} "
                         f"{sum(r['change'] and r['wearer'] for r in part if r['tag'] == t)}"
                         for t in tags))
        print(f"B next after a change {sum(r['wearer'] for r in ch)}/{len(ch)}, "
              f"after a repeat {sum(r['wearer'] for r in rp)}/{len(rp)}")
        diff, dates = k.contrast(part)
        print(f"mean within-date difference {diff:+.3f} on {dates} dates, "
              f"two-sided permutation p {k.permute(part):.3f}")
        print(f"mean local bits: changes {sum(r['bits'] for r in ch) / len(ch):.2f}, "
              f"repeats {sum(r['bits'] for r in rp) / len(rp):.2f}")
        high = [r for r in part if r["bits"] >= 2]
        print(f"local bits of 2 or more: {len(high)} cases, {sum(r['change'] for r in high)} "
              f"changes; B next {sum(r['wearer'] for r in high)}/{len(high)} against "
              f"{sum(r['wearer'] for r in part) - sum(r['wearer'] for r in high)}"
              f"/{len(part) - len(high)}")
        print("repeats with 2 bits or more:",
              dict(Counter((r["tag"], r["a"]["kind"]) for r in high if not r["change"])))


if __name__ == "__main__":
    main()
