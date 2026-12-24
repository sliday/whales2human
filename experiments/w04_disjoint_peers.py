"""Audit the published W04 comparison on its existing top-three peer graph."""
import csv
import hashlib
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FILES = {
    "cases": "71aa89c761d3f69995dafb7bbffcacdb37212b0186289ee23790bb9ee556ac60",
    "by-date": "00b83d9c4c84136cede789a64ffd97f14317c1a65000dc792ab079351e32e195",
}


def read_rows(suffix):
    path = ROOT / f"w04-transfer-{suffix}.csv"
    if hashlib.sha256(path.read_bytes()).hexdigest() != FILES[suffix]:
        raise ValueError(f"unexpected input version: {path.name}")
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def exact_bounds(cases, outcomes):
    # Each state records the extreme sharp hit counts for one set of used peers.
    states = {frozenset(): (0, 0)}
    for _, _, seven, peers in cases:
        updated = states.copy()
        for used, (low, high) in states.items():
            for peer in peers:
                if peer in used:
                    continue
                chosen = used | {peer}
                candidate = (low + seven, high + seven)
                if chosen in updated:
                    old_low, old_high = updated[chosen]
                    candidate = (min(old_low, candidate[0]), max(old_high, candidate[1]))
                updated[chosen] = candidate
        states = updated
    size = max(map(len, states))
    excesses = []
    for used, (low, high) in states.items():
        if len(used) == size:
            mild_hits = sum(outcomes[peer] >= 7 for peer in used)
            excesses.append((low - mild_hits, high - mild_hits))
    return size, min(low for low, _ in excesses), max(high for _, high in excesses)


def build_graph(case_rows):
    groups = defaultdict(list)
    lengths = defaultdict(dict)
    for row in case_rows:
        key = row["date"], row["location"]
        case = row["coda"]
        peers = row["peer_codas"].split()
        counts = [int(x) for x in row["peer_clicks"].split()]
        seven = int(row["seven"])
        if (
            not case
            or len(peers) != len(counts)
            or len(peers) > 3
            or len(set(peers)) != len(peers)
            or seven != (int(row["clicks"]) >= 7)
            or any(count < 4 for count in counts)
        ):
            raise ValueError(f"invalid W04 row {key} / {case}")
        for peer, count in zip(peers, counts):
            if lengths[key].setdefault(peer, count) != count:
                raise ValueError(f"inconsistent peer length {key} / {peer}")
        expected = sum(count >= 7 for count in counts) / len(counts) if counts else None
        reported = row["peer_fraction_seven"]
        if (float(reported) if reported else None) != (
            round(expected, 4) if expected is not None else None
        ):
            raise ValueError(f"inconsistent peer fraction {key} / {case}")
        groups[key].append((case, row["rec"], seven, peers))
    for key, cases in groups.items():
        sharp = {case for case, _, _, _ in cases}
        if len(sharp) != len(cases) or sharp.intersection(lengths[key]):
            raise ValueError(f"ambiguous sharp or mild ID in {key}")
    return groups, lengths


def audit():
    groups, lengths = build_graph(read_rows("cases"))
    all_dates = read_rows("by-date")
    reference = {(row["date"], row["location"]): row for row in all_dates}
    if len(reference) != len(all_dates) or not groups.keys() <= reference.keys():
        raise ValueError("ambiguous date table")
    summaries = {}
    print("date location | sharp hits/n | original hits/n vs mild | slots/distinct | pairs [low, high]")
    for key, row in sorted(reference.items()):
        cases = groups.get(key, [])
        outcome = lengths[key]
        matched = [case for case in cases if case[3]]
        hits = sum(seven for _, _, seven, _ in matched)
        sharp_hits = sum(seven for _, _, seven, _ in cases)
        control = sum(
            (Fraction(sum(outcome[peer] >= 7 for peer in peers), len(peers))
             for _, _, _, peers in matched),
            Fraction(0),
        )
        observed = (len(cases), sharp_hits, len(matched), hits, control * 6)
        expected = tuple(int(row[field]) for field in (
            "sharp", "sharp_seven", "matched", "matched_seven", "expected_sixths"
        ))
        if observed != expected:
            raise ValueError(f"published counts disagree in {key}: {observed} vs {expected}")
        if not cases:
            continue
        slots = Counter(peer for _, _, _, peers in matched for peer in peers)
        size, low, high = exact_bounds(matched, outcome)
        summaries[key] = (len(matched), hits, control, sum(slots.values()), len(slots), size, low, high)
        label = " ".join(key).strip()
        print(f"{label} | {sharp_hits}/{len(cases)} | {hits}/{len(matched)} vs {control} | "
              f"{sum(slots.values())}/{len(slots)} | {size} [{low:+}, {high:+}]")
        for peer, n in sorted(slots.items()):
            if n > 1:
                print(f"  reused {peer}: {n} slots, {outcome[peer]} clicks")
        for case, rec, seven, peers in cases:
            if not peers or not seven:
                print(f"  {case} {rec}: {'seven' if seven else 'short'}"
                      f"{', no peer' if not peers else ''}")

    matched, hits, control, slots, distinct, size, low, high = map(
        sum, zip(*summaries.values())
    )
    print(f"overall: original {hits}/{matched} vs {control}; {slots} slots / {distinct} distinct peers")
    print(f"disjoint: {size} pairs, {matched - size} lost from original support; "
          f"excess [{low:+}, {high:+}]")
    dates = sorted({key[0] for key, summary in summaries.items() if summary[5]})
    omit_lows = []
    for date in dates:
        retained = [summary for key, summary in summaries.items() if key[0] != date]
        remaining_size, lo, hi = map(sum, zip(*(summary[5:] for summary in retained)))
        omit_lows.append(lo)
        print(f"without {date}: {remaining_size} pairs [{lo:+}, {hi:+}]")
    if size < 10 or len(dates) < 4:
        verdict = "inconclusive, insufficient support"
    elif low > 0 and all(value > 0 for value in omit_lows):
        verdict = "robust to disjoint assignment and single-date deletion"
    elif high <= 0:
        verdict = "contradicted on the published graph"
    else:
        verdict = "sensitive to pairing or date"
    print(f"verdict: {verdict}")


if __name__ == "__main__":
    audit()
