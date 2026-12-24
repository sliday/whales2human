"""Independent, standard-library recount of the T-1765 motif comparison.

Run from the repository root with:
    python -I experiments/gulf_motif_agreement_check.py
"""
import csv
import hashlib
import math
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXPECTED = {
    "gulf-codas.csv": "de93f4419e1d7869c4d737a918eca5664a5bd64fdb7a2aa0356ba2567db0679d",
    "gulf-codas-second.csv": "dc16eb1e0a4ace153f871089ce82a314d74aef3f6fcd2698db4f22abd546013e",
}


def load(name):
    path = HERE / name
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != EXPECTED[name]:
        raise SystemExit(f"input hash mismatch: {name} {digest}")
    with path.open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def main():
    call_rows = load("gulf-codas.csv")
    card_rows = load("gulf-codas-second.csv")
    index = {}
    for call in call_rows:
        key = (call["hour"], round(float(call["start"]), 4), int(call["clicks"]))
        if key in index:
            raise SystemExit(f"duplicate call key: {key}")
        index[key] = call

    relevant = [row for row in card_rows if row["what"] in ("loud", "run", "both")]
    judged = []
    for card in relevant:
        key = (card["hour"], round(float(card["start"]), 4), int(card["clicks"]))
        if key not in index:
            raise SystemExit(f"unlinked candidate card: {card['card']}")
        call = index[key]
        if call["kind"] != "coda" or int(call["clicks"]) != 4:
            continue
        gaps = tuple(float(x) for x in call["gaps_ms"].split())
        motif = len(gaps) == 3 and (36 <= gaps[0] <= 65) and (215 <= gaps[1] <= 300) and (170 <= gaps[2] <= 290)
        level = float(call["level_db"])
        votes = int(card["yes"])
        if votes not in (0, 1, 2):
            raise SystemExit(f"invalid vote count: {card['card']}")
        judged.append({"id": card["card"], "class": card["what"], "hour": card["hour"],
                       "day": card["hour"][:10], "band": math.floor(level / 3), "level": level,
                       "motif": motif, "votes": votes, "agree": votes != 1})

    buckets = {}
    for row in judged:
        k = (row["class"], row["hour"], row["band"])
        buckets.setdefault(k, [[], []])[0 if row["motif"] else 1].append(row)

    matched = []
    for k in sorted(buckets):
        motifs, controls = buckets[k]
        edges = []
        for a in motifs:
            for b in controls:
                edges.append((abs(a["level"] - b["level"]), a["id"], b["id"], a, b))
        edges.sort(key=lambda edge: edge[:3])
        spent_a, spent_b = set(), set()
        for _, ida, idb, a, b in edges:
            if ida not in spent_a and idb not in spent_b:
                matched.append((k, a, b))
                spent_a.add(ida)
                spent_b.add(idb)

    m = [r for r in judged if r["motif"]]
    c = [r for r in judged if not r["motif"]]
    assert len(relevant) == 660 and len(judged) == 142 and len(m) == 9 and len(c) == 133
    assert len(matched) == 7
    ma = sum(a["agree"] for _, a, _ in matched)
    ca = sum(b["agree"] for _, _, b in matched)
    assert (ma, ca) == (6, 6)
    print("independent recount: linked=660/660; eligible=142; motif=9; nonmotif=133")
    print(f"pairs={len(matched)} hours={len({a['hour'] for _, a, _ in matched})} dates={len({a['day'] for _, a, _ in matched})}")
    print(f"agreement motif={ma}/{len(matched)} control={ca}/{len(matched)} difference={(ma-ca)/len(matched):.3f}")
    remaining_motif = {r["id"] for r in m}.difference(a["id"] for _, a, _ in matched)
    remaining_control = {r["id"] for r in c}.difference(b["id"] for _, _, b in matched)
    assert (len(remaining_motif), len(remaining_control)) == (2, 126)
    print(f"UNMATCHED motif={len(remaining_motif)} nonmotif={len(remaining_control)}")
    print("UNMATCHED_IDS motif", *sorted(remaining_motif))
    print("UNMATCHED_IDS nonmotif", *sorted(remaining_control))

    hours = Counter(key[1] for key, _, _ in matched)
    largest_hour = min(hours, key=lambda hour: (-hours[hour], hour))
    remaining = [(a, b) for key, a, b in matched if key[1] != largest_hour]
    left = sum(a["agree"] for a, _ in remaining)
    right = sum(b["agree"] for _, b in remaining)
    assert (largest_hour, len(remaining), left, right) == ("2018-07-09T10:55:00", 3, 2, 2)
    print(f"largest-hour omission {largest_hour}: agreement {left}/{len(remaining)} vs {right}/{len(remaining)}")
    print("votes yes=0/1/2 motif=" + "/".join(str(sum(r["votes"] == x for r in m)) for x in (0, 1, 2)))
    print("votes yes=0/1/2 nonmotif=" + "/".join(str(sum(r["votes"] == x for r in c)) for x in (0, 1, 2)))
    print("verdict: inconclusive; below frozen minimum of 10 pairs across 5 hours and 3 dates")


if __name__ == "__main__":
    main()
