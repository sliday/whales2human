"""Second calculation of T-2367 from the CSV. No scorer imports or saved forecasts."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from math import log
from pathlib import Path
from statistics import mean

TRAIN = ("sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a")
LATER = ("sw091b", "sw097a", "sw100b", "sw115b", "sw133b", "sw134a")


def check(path, detail):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != (
                "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"):
            sys.exit("Wrong dialogue table")
    excerpts = defaultdict(list)
    prefix, actual, when, who, tag = {}, {}, {}, {}, {}
    with path.open() as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            tag[i] = row["REC"][:6]
            if tag[i] not in TRAIN + LATER:
                continue
            excerpts[row["REC"]].append(i)
            who[i] = row["Whale"]
            when[i] = [Fraction(row["TsTo"])]
            for k in range(1, 5):
                if int(row["nClicks"]) <= k:
                    break
                dt = Fraction(row["ICI"+str(k)] or "0")
                if dt < Fraction(3, 200):
                    break
                when[i].append(when[i][-1]+dt)
            if len(when[i]) >= 4:
                prefix[i] = [log(float(row[key])) for key in ("ICI1","ICI2","ICI3")]
            if len(when[i]) == 5:
                actual[i] = log(float(row["ICI4"]))

    for panel in (TRAIN, LATER):
        by_day = []
        for held in panel:
            pool = [i for i in actual if tag[i] in TRAIN and tag[i] != held]
            middle, radius, outside = {}, {}, {}
            for i in prefix:
                if tag[i] != held:
                    continue
                a, b, c = prefix[i]

                def distance(j):
                    x, y, z = prefix[j]
                    return (a-x)*(a-x) + (b-y)*(b-y) + (c-z)*(c-z)

                # Full sort is stable in original file order.
                values = sorted(actual[j] for j in sorted(pool, key=distance)[:24])
                middle[i] = (values[11]+values[12])/2
                radius[i] = sorted(abs(x-middle[i]) for x in values)[-5]
                if i in actual:
                    outside[i] = int(abs(actual[i]-middle[i]) > radius[i])

            scores = []
            controls = defaultdict(list)
            for name, ids in excerpts.items():
                if name[:6] != held:
                    continue
                seq = sorted(ids, key=lambda i: when[i][0])
                freq = Counter(when[i][0] for i in seq)
                for x, y in zip(seq, seq[1:]):
                    if x not in actual or y not in actual or who[x] == who[y]:
                        continue
                    start = when[x][0]
                    if freq[start] != 1 or freq[when[y][0]] != 1 or when[y][0]-start > 5:
                        continue
                    if when[y][3]-when[x][4] < Fraction(1,20):
                        continue
                    if min(abs(l-r) for l in when[x] for r in when[y][:-1]) <= Fraction(1,500):
                        continue
                    past = [j for j in ids if j in actual and
                            start-30 <= when[j][0] and when[j][-1] < start]
                    h = radius[y]
                    for own in (True, False):
                        history = [outside[j] for j in past if (who[j] == who[y]) == own]
                        if history:
                            h += radius[y] * (mean(history)-.2)/4
                    h1 = h * (9 + 5*outside[x])/10

                    def score(w):
                        lo, hi = middle[y]-w, middle[y]+w
                        return hi-lo + 10*(max(lo-actual[y], 0) + max(actual[y]-hi, 0))

                    def missed(w):
                        return int(not middle[y]-w <= actual[y] <= middle[y]+w)

                    scores.append((outside[x], missed(h), missed(h1), score(h), score(h1)))
                    # After scoring, also audit the two challenge controls.
                    controls[name, who[x], who[y]].append((h, outside[x], abs(actual[y]-middle[y])))
                    if detail:
                        print("case", held[2:], x, y, *scores[-1][:3],
                              f"{score(h):.10f}", f"{score(h1):.10f}")
            if scores:
                w, old, new, first, second = zip(*scores)
                print(held, len(scores), sum(w), sum(old), sum(new),
                      f"{mean(first):.10f}", f"{mean(second):.10f}")
                # Enumerate the rotations instead of using the flag rate.
                all_cases = [case for group in controls.values() for case in group]
                total = sum(h for h, _, _ in all_cases)
                ratio = sum(h*(9+5*w)/10 for h, w, _ in all_cases)/total if total else 1

                def cost(h, e):
                    return 2*h + 10*max(e-h, 0)

                flat = mean(cost(h*ratio, e) for h, _, e in all_cases)
                rotated = 0
                for group in controls.values():
                    for offset in range(len(group)):
                        shifted = group[offset:] + group[:offset]
                        rotated += mean(cost(h*(9+5*z)/10, e)
                                        for (h, _, e), (_, z, _) in zip(group, shifted))
                by_day.append((mean(first), mean(second), flat, rotated/len(scores)))
        left, right, flat, rotated = map(mean, zip(*by_day))
        print("dates", len(by_day), f"baseline {left:.10f} update {right:.10f}",
              f"gain {left-right:.10f} flat {flat:.10f} rotation {rotated:.10f}")


if __name__ == "__main__":
    check(Path(sys.argv[1]), "--cases" in sys.argv[2:])
