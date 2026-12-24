"""Replay the frozen T-1765 Gulf coda motif / two-judge agreement audit."""
import csv
import math
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CALLS, CARDS = ROOT / "gulf-codas.csv", ROOT / "gulf-codas-second.csv"


def rows(path):
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def main():
    calls, cards = rows(CALLS), rows(CARDS)
    bykey = defaultdict(list)
    for r in calls:
        key = (r["hour"], round(float(r["start"]), 4), int(r["clicks"]))
        bykey[key].append(r)
    candidate = [r for r in cards if r["what"] in {"loud", "run", "both"}]
    duplicates = sum(len(v) != 1 for v in bykey.values())
    linked, unlinked = [], 0
    for c in candidate:
        key = (c["hour"], round(float(c["start"]), 4), int(c["clicks"]))
        matches = bykey.get(key, [])
        if len(matches) != 1:
            unlinked += 1
        else:
            linked.append((c, matches[0]))
    print(f"candidate_cards={len(candidate)} linked={len(linked)} unlinked={unlinked} duplicate_call_keys={duplicates}")
    if unlinked or duplicates:
        raise SystemExit("linkage failure; abort")

    eligible = []
    for c, r in linked:
        if r["kind"] != "coda" or int(r["clicks"]) != 4:
            continue
        gaps = [float(x) for x in r["gaps_ms"].split()]
        motif = len(gaps) == 3 and 36 <= gaps[0] <= 65 and 215 <= gaps[1] <= 300 and 170 <= gaps[2] <= 290
        yes = int(c["yes"])
        if yes not in (0, 1, 2):
            raise SystemExit(f"invalid vote count {c['card']}")
        level = float(r["level_db"])
        eligible.append({"card": c["card"], "what": c["what"], "hour": c["hour"], "date": c["hour"][:10],
                         "level": level, "bin": math.floor(level / 3), "motif": motif,
                         "agree": int(yes in (0, 2)), "yes": yes})
    print(f"eligible_four_click_codas={len(eligible)} motif={sum(x['motif'] for x in eligible)} nonmotif={sum(not x['motif'] for x in eligible)}")
    strata = defaultdict(lambda: ([], []))
    for x in eligible:
        key = (x["what"], x["hour"], x["bin"])
        strata[key][0 if x["motif"] else 1].append(x)
    pairs = []
    for key, (a, b) in sorted(strata.items()):
        edges = sorted((abs(x["level"] - y["level"]), x["card"], y["card"], x, y) for x in a for y in b)
        used_a, used_b = set(), set()
        for _, _, _, x, y in edges:
            if x["card"] not in used_a and y["card"] not in used_b:
                used_a.add(x["card"]); used_b.add(y["card"]); pairs.append((key, x, y))
    print(f"pairs={len(pairs)} paired_hours={len({p[0][1] for p in pairs})} paired_dates={len({p[1]['date'] for p in pairs})}")
    for key, x, y in pairs:
        print(f"PAIR {key} motif={x['card']}:{x['agree']}:{x['yes']} control={y['card']}:{y['agree']}:{y['yes']} dlevel={x['level']-y['level']:.3f}")
    matched_ids = {x["card"] for _, a, b in pairs for x in (a, b)}
    unmatched = {
        name: sorted(x["card"] for x in eligible if x["motif"] == motif and x["card"] not in matched_ids)
        for name, motif in (("motif", True), ("nonmotif", False))
    }
    print(f"UNMATCHED motif={len(unmatched['motif'])} nonmotif={len(unmatched['nonmotif'])}")
    for name, cards in unmatched.items():
        print("UNMATCHED_IDS", name, *cards)

    def diff(ps):
        return sum(x["agree"] - y["agree"] for _, x, y in ps) / len(ps) if ps else float("nan")
    if pairs:
        dates = sorted({x["date"] for _, x, _ in pairs})
        print("overall_agree", sum(x["agree"] for _, x, _ in pairs), sum(y["agree"] for _, _, y in pairs), "difference", f"{diff(pairs):.6f}")
        for d in dates:
            p = [z for z in pairs if z[1]["date"] == d]
            print(f"DATE {d} pairs={len(p)} motif_agree={sum(x['agree'] for _,x,_ in p)} control_agree={sum(y['agree'] for _,_,y in p)} difference={diff(p):+.6f}")
        hours = Counter(x["hour"] for _, x, _ in pairs)
        largest = min((h for h, n in hours.items() if n == max(hours.values())))
        rem = [p for p in pairs if p[1]["hour"] != largest]
        print(f"largest_hour={largest} pairs={hours[largest]} omission_difference={diff(rem):.6f} remaining_pairs={len(rem)}")
    for m in (True, False):
        z = [x for x in eligible if x["motif"] == m]
        v = Counter(x["yes"] for x in z)
        print(f"VOTES motif={int(m)} n={len(z)} yes0={v[0]} yes1={v[1]} yes2={v[2]}")
    enough = len(pairs) >= 10 and len({p[0][1] for p in pairs}) >= 5 and len({p[1]["date"] for p in pairs}) >= 3
    date_diffs = [diff([p for p in pairs if p[1]["date"] == d]) for d in sorted({p[1]["date"] for p in pairs})]
    maxhour = min((h for h, n in Counter(x["hour"] for _, x, _ in pairs).items() if n == max(Counter(x["hour"] for _, x, _ in pairs).values())), default=None)
    omission = diff([p for p in pairs if p[1]["hour"] != maxhour]) if maxhour else float("nan")
    if not enough: verdict = "INCONCLUSIVE: minimum support not met"
    elif diff(pairs) <= 0: verdict = "RETIRED: agreement difference <= 0"
    elif diff(pairs) >= .20 and sum(d > 0 for d in date_diffs) >= math.ceil(2 * len(date_diffs) / 3) and omission >= .10: verdict = "CANDIDATE enrichment threshold met"
    else: verdict = "INCONCLUSIVE: support met, decision gates not all met"
    print(verdict)


if __name__ == "__main__":
    main()
