"""W04, Dominica: what should happen to a call that two tags recorded? Three answers, counted on S19A.

    python3 -I experiments/from-words/two_views.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"

S19A is a later annotation of the same tags, not the dialogue table W04 was scored on. Small differences are expected.
Stops before counting unless the file has the SHA-256 pinned below, and prints what it found.
"""
import csv
import hashlib
import io
import math
import sys
from pathlib import Path

SHA256 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"  # S19A, as in experiments/w02_later.py
DAY = {"sw106a": 1, "sw106b": 1, "sw114a": 2, "sw114b": 2, "sw119a": 3, "sw119b": 3, "sw061b": 4,
       "sw078a": 5, "sw078b": 5, "sw078c": 5, "sw085a": 6, "sw090a": 7, "sw090b": 7}  # development dates


def checked(path):
    """The text of the input, from the same bytes whose SHA-256 was compared."""
    raw = Path(path).read_bytes()
    found = hashlib.sha256(raw).hexdigest()
    if found != SHA256:
        raise SystemExit(f"INPUT CHECK FAILED: SHA-256 is {found}, expected {SHA256}")
    print(f"input SHA-256 {found}")
    return io.StringIO(raw.decode("utf-8-sig"), newline="")


def read(path):
    """Calls of four or more clicks in file order: (day, tag, gaps). The table holds at most 40 gaps of a call."""
    for row in csv.DictReader(checked(path)):
        tag, clicks = row["Tag"][:6], int(float(row["nClicks"]))
        if tag in DAY and clicks >= 4:
            yield DAY[tag], tag, [float(row[f"ICI{i}"]) for i in range(1, min(clicks, 41))]


def same(a, b):
    """Two tags of one date, the same number of clicks, every gap within 2 ms."""
    return (a[0] == b[0] and a[1] != b[1] and len(a[2]) == len(b[2])
            and max(abs(x - y) for x, y in zip(a[2], b[2])) < .002)


def first_view(calls):
    kept = []
    for call in calls:
        if not any(same(call, other) for other in kept):
            kept.append(call)
    return kept


def score(name, calls):
    sharp, mild = [], []
    for day, _, g in calls:
        if min(g[:2]) >= .220 and .015 <= g[2] < .160:
            (sharp if g[2] / ((g[0] + g[1]) / 2) < 1 / 3 else mild).append((day, g, len(g) >= 6))
    matched = seven = expected = 0
    for day, g, hit in sharp:
        near = sorted((sum(math.log(g[i] / p[i]) ** 2 for i in (0, 1)), end) for d, p, end in mild
                      if d == day and all(max(g[i], p[i]) / min(g[i], p[i]) <= 1.15 for i in (0, 1)))[:3]
        if near:
            matched, seven = matched + 1, seven + hit
            expected += sum(end for _, end in near) / len(near)
    print(f"{name:16s} sharp {sum(x[2] for x in sharp)}/{len(sharp)}, mild {sum(x[2] for x in mild)}/{len(mild)}, "
          f"matched {seven}/{matched} vs {expected:.2f}")


if __name__ == "__main__":
    everything = list(read(sys.argv[1]))
    score("keep both views", everything)
    score("keep the first", first_view(everything))
    score("drop both", [c for c in everything if not any(same(c, o) for o in everything)])
    print("published        sharp 30/63, mild 18/368, matched 30/63 vs 7.67")
