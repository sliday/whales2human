"""Second calculation for the one command whose published word is luck. No numpy, own generator, no shared code.

python3 -I experiments/random-start/recount.py AUDIT      AUDIT = the file w01_prefix_rise.py writes with --audit-output
Prints how often 9,999 date draws put the upper limit below +0.02, over 200 starts, and the limit for 2,000,000 draws.
The audit holds rounded floats that may differ in the last digits between machines, so its content is checked by the
published gain, dates and rows instead of a checksum.
"""
import csv
import hashlib
import sys

days = {}
rows = 0
for r in csv.DictReader(open(sys.argv[1], encoding="utf8")):
    days.setdefault(r["date"], []).append(float(r["baseline_bits"]) - float(r["expanded_bits"]))
    rows += 1
gain = [sum(v) / len(v) for v in days.values()]
n = len(gain)
if (rows, n, round(sum(gain) / n, 6)) != (354, 56, -0.025211):
    sys.exit(f"not the published predictions: {rows} rows, {n} dates, gain {sum(gain) / n:.6f}")


def means(start, draws):
    """Date indices from SHA-256 in counter mode. Values of 16 bits above a multiple of n are skipped."""
    top, pool, count = 65536 - 65536 % n, [], 0
    for _ in range(draws):
        while len(pool) < n:
            for _ in range(8):
                h = hashlib.sha512(f"{start}/{count}".encode()).digest()
                count += 1
                pool += [v % n for v in (h[i] * 256 + h[i + 1] for i in range(0, 64, 2)) if v < top]
        yield sum(gain[i] for i in pool[:n]) / n
        del pool[:n]


def upper(values):
    v = sorted(values)
    place = .975 * (len(v) - 1)
    low = int(place)
    return v[low] + (v[min(low + 1, len(v) - 1)] - v[low]) * (place - low)


limits = [upper(means(k, 9999)) for k in range(200)]
print(f"9,999 draws, 200 starts: upper limit {min(limits):+.6f} to {max(limits):+.6f}, below +0.02 in {sum(x < .02 for x in limits)}")
print(f"2,000,000 draws: upper limit {upper(means('long', 2000000)):+.6f}")
