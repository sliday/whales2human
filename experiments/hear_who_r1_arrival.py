"""POST HOC, after the maintainer's review on #1940 (not a gate; the frozen scorer is unchanged).

What stands behind "single Focal credits agree with arrival order in 149 of 153
held-out comparisons"? Standard library only, written separately from the scorer.

R1 calls a matched coda for A's wearer when only tag A's row has Focal = 1, for B's
wearer when only tag B's row has it (double and missing credits are not used).
A comparison pairs an A call i with a B call j in one excerpt pair, |tA,i - tA,j| <= 30 s
(plan, "Arrival check"). gap = offset_j - offset_i, with offset = TsTo on tag A minus
TsTo on tag B. Concordant if gap > 0.1 ms, discordant if gap < -0.1 ms, tie otherwise.
This is relative order only: with the clock zero unknown it says the A call reached
tag A earlier, relative to tag B, than the B call did, not which tag heard either first.

It prints the distinct matched codas the comparisons reuse and how many comparisons
clear the motion allowance of #81 (2 ms + 6 ms per s between the two calls, the larger
of the two tags' lags, as in hear_who_review.py).

Usage: python3 -I experiments/hear_who_r1_arrival.py RETAG_CSV MATCHES_CSV
Expected output: experiments/hear-who-r1-arrival-output.txt
"""
import csv
import sys
from collections import defaultdict

HELD = {("sw119a", "sw119b"), ("sw091a", "sw091b"), ("sw078a", "sw078c"), ("sw078b", "sw078c")}
WIN, TIE_MS = 30.0, 0.1
ALLOW_MS, ALLOW_PER_S = 2.0, 6.0


def credited(x):
    try:
        return float(x) == 1.0
    except ValueError:
        return False


def main(retag, matches):
    with open(retag, newline="", encoding="utf-8") as f:
        focal = {line: credited(r["Focal"]) for line, r in enumerate(csv.DictReader(f), start=2)}
    excerpts = defaultdict(list)
    with open(matches, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if (r["tagA"], r["tagB"]) not in HELD:
                continue
            a, b = focal[int(r["rowA"])], focal[int(r["rowB"])]
            if a == b:
                continue
            excerpts[(r["tagA"], r["tagB"], r["recA"], r["recB"])].append(dict(
                call="A" if a else "B", rowA=int(r["rowA"]), rowB=int(r["rowB"]),
                tA=float(r["tA"]), tB=float(r["tB"]), offset=float(r["offset"])))

    tot = defaultdict(int)
    codas = set()
    by_pair = defaultdict(lambda: defaultdict(int))
    codas_pair = defaultdict(set)
    clear = []
    for key, rows in sorted(excerpts.items()):
        for i in (x for x in rows if x["call"] == "A"):
            for j in (x for x in rows if x["call"] == "B"):
                if abs(i["tA"] - j["tA"]) > WIN:
                    continue
                gap = 1000 * (j["offset"] - i["offset"])
                kind = "conc" if gap > TIE_MS else "disc" if gap < -TIE_MS else "tie"
                lag = max(abs(i["tA"] - j["tA"]), abs(i["tB"] - j["tB"]))
                allow = ALLOW_MS + ALLOW_PER_S * lag
                tot[kind] += 1
                by_pair[key[:2]][kind] += 1
                codas |= {i["rowA"], j["rowA"]}
                codas_pair[key[:2]] |= {i["rowA"], j["rowA"]}
                if kind != "tie" and abs(gap) > allow:
                    tot[kind + "_clear"] += 1
                    clear.append((kind, i, j, lag, gap, allow))

    print("R1 held-out single credits, relative arrival order within excerpts (|dt| <= 30 s)")
    print(f"  concordant {tot['conc']}, discordant {tot['disc']}, ties {tot['tie']}; "
          f"distinct matched codas used {len(codas)}")
    for p in sorted(by_pair):
        c = by_pair[p]
        print(f"    {p[0]}/{p[1]}: concordant {c['conc']}, discordant {c['disc']}, ties {c['tie']}, "
              f"codas {len(codas_pair[p])}")
    print(f"  clearing the #81 allowance ({ALLOW_MS:.0f} ms + {ALLOW_PER_S:.0f} ms per s): "
          f"concordant {tot['conc_clear']} of {tot['conc']}, discordant {tot['disc_clear']} of {tot['disc']}")
    for kind, i, j, lag, gap, allow in clear:
        print(f"    {kind}: rows {i['rowA']}/{i['rowB']} (A call) and {j['rowA']}/{j['rowB']} (B call), "
              f"{lag:.2f} s apart, gap {gap:+.2f} ms, allowance {allow:.2f} ms")


if __name__ == "__main__":
    main(*sys.argv[1:])
