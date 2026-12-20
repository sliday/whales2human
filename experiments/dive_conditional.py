"""Exploratory W02 caller benchmark. Keep the tag and prior descent fixed."""
import csv
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
from statistics import mean


def held_out(days, descending, away, fast=None):
    """Train on other dates. Give each test date equal weight in the Brier score."""
    trips = set().union(*days.values())
    misses, scores = [], []
    for test in days.values():
        train = trips - test
        errors = []
        for i in test:
            motion = train & descending if i in descending else train - descending
            peers = motion
            if fast is not None:
                peers = motion & fast if i in fast else motion - fast
            vote = len(peers & away) - len(peers - away)
            prediction = i in descending if vote == 0 else vote > 0
            if prediction != (i in away):
                misses.append(i)
            peers = peers or motion
            probability = (len(peers & away) + 1) / (len(peers) + 2)
            errors.append((probability - (i in away)) ** 2)
        scores.append(mean(errors))
    return sorted(misses), mean(scores)


def report(rows):
    trips = set(rows)
    fast, descending, away = [
        {i for i in trips if rows[i][k] == "1"} for k in ("fast", "descending", "away")
    ]
    days, groups = defaultdict(set), defaultdict(set)
    for i, row in rows.items():
        days[row["date"]].add(i)
        groups[row["tag"], row["descending"]].add(i)

    def ceiling(sample):
        # A binary rule must make the same choice throughout each of four cells.
        return sum(max(len(cell & away), len(cell - away))
                   for motion in (sample & descending, sample - descending)
                   for cell in (motion & fast, motion - fast))

    print(f"{len(trips)} trips. Sound misses {sorted(fast ^ away)}, "
          f"descent misses {sorted(descending ^ away)}")
    print(f"Best of 16 rules: {ceiling(trips)} vs descent {len(trips) - len(descending ^ away)}")
    for day, test in days.items():
        train = trips - test
        gain = ceiling(train) - len(train) + len(train & (descending ^ away))
        print(f"  Without {day}: gain {gain}")

    movement = held_out(days, descending, away)
    combined = held_out(days, descending, away, fast)
    for label, (misses, brier) in (("descent", movement), ("both", combined)):
        print(f"Held-out {label}: {len(trips) - len(misses)} correct, "
              f"misses {misses}, equal-date Brier {brier:.8f}")

    choices = []
    for (tag, flag), group in groups.items():
        count = len(group & fast)
        choices.append(combinations(group, count))
        if 0 < count < len(group) and group & away and group - away:
            print(f"Informative: {tag} descent={flag}, rows {sorted(group)}, "
                  f"fast {sorted(group & fast)}, away {sorted(group & away)}")
    hits = Counter()
    as_good = 0
    for assignment in product(*choices):
        shuffled = set().union(*assignment)
        hits[len(trips) - len(shuffled ^ away)] += 1
        _, score = held_out(days, descending, away, shuffled)
        as_good += score <= combined[1] + 1e-12
    observed = len(trips) - len(fast ^ away)
    tail = sum(n for k, n in hits.items() if k >= observed)
    print(f"Sound: {observed} vs {mean(hits.elements()):.2f} expected, "
          f"assignments by hit count {dict(sorted(hits.items()))}")
    print(f"At least as good: sound {tail}/{hits.total()}, both Brier {as_good}/{hits.total()}")


if __name__ == "__main__":
    with Path(__file__).with_name("dive-events.csv").open(newline="", encoding="utf-8") as src:
        events = {int(row["dialogue_row"]): row for row in csv.DictReader(src)}
    report(events)
    print("\nWithout disputed calls (PR #71):")
    report({i: row for i, row in events.items() if i not in (2100, 2152)})
