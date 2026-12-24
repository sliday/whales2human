"""121 quorum_descent.py: one finding straight from the table, without the program.
Row 52 of sw061b: the wearer's median pulse interval over the whole tag and over its calls that had ended by then.
    python3 reference_121.py TABLE"""
import csv, sys
from statistics import median

R = list(csv.DictReader(open(sys.argv[1], encoding="utf-8-sig"))); TAG, LINE = "sw061b", 52


def role(r): return r["Focal"].strip() if r["Tag"].strip() == TAG else ""


def ipi(r):
    v = [float(r[f"IPI{k}"]) for k in range(1, 41) if (r[f"IPI{k}"] or "").strip()]; v = [x for x in v if 0 < x < 65535]
    return median(v) if v else None


def end(r): return float(r["TsTo"]) + sum(float(r[f"ICI{k}"] or 0) for k in range(1, min(41, int(float(r["nClicks"])))))


t = end(R[LINE - 2])
own = [(end(r), ipi(r)) for r in R if role(r) in ("1", "1.0") and ipi(r) is not None]
other = [r for r in R if role(r) in ("0", "0.0") and ipi(r) is not None and t - 300 <= end(r) <= t]
whole, past = median(x for _, x in own), median(x for e, x in own if e <= t)
count = lambda ref: sum(round(abs(ipi(r) - ref), 6) > .1 for r in other)
print(f"{TAG} row {LINE}, t {t:.1f} s: whole tag {whole:.4f} ms ({len(own)} calls), so far {past:.4f} ms ({sum(e <= t for e, _ in own)} calls); others counted {count(whole)} -> {count(past)}")
