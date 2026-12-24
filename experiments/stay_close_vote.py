import csv
from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import product
from pathlib import Path
from statistics import mean

TABLE = Path(__file__).with_name("long-return.csv")
DIGEST = "41887958a15f4ad5d79db778eba1742366233108252aee821841726f5647532e"
DATES = {
    "106a": "2014-04-16",
    "114b": "2014-04-24",
    "119b": "2014-04-29",
    "061b": "2015-03-02",
    "078a": "2015-03-19",
    "085a": "2015-03-26",
    "090b": "2015-03-31",
}


def adjust(probability, increase):
    odds = probability / (1 - probability)
    odds *= 2 if increase else Fraction(1, 2)
    return odds / (1 + odds)


def summarize(rows):
    losses = defaultdict(list)
    for date, _, _, _, outcome, *forecasts in rows:
        losses[date].append([(p - outcome) ** 2 for p in forecasts])
    return {date: tuple(map(mean, zip(*values))) for date, values in losses.items()}


def gains(by_date):
    if not by_date:
        return "no scored dates"
    base, confidence, sound = map(mean, zip(*by_date.values()))
    return f"Brier {float(base):.6f} {float(confidence):.6f} {float(sound):.6f}; gains {float(base-sound):+.6f} {float(confidence-sound):+.6f}"


def run():
    if sha256(TABLE.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("unexpected #211 decision table")
    with TABLE.open(encoding="utf-8", newline="") as source:
        primary = [row for row in csv.DictReader(source) if row["sample"] == "primary"]

    rows = []
    for row in primary:
        if row["pre_votes"] not in ("2", "3"):
            continue
        vote = int(row["pre_votes"])
        fast = int(row["fast"])
        away = int(row["away"])
        base = Fraction(vote + 1, 7)
        confidence = adjust(base, vote == 3)
        sound = adjust(base, fast)
        rows.append((DATES[row["tag"]], row["source_row"], row["w02_row"], fast,
                     away, base, confidence, sound))
        misses = [name for name, p in zip(("motion", "confidence", "sound"),
                                         (base, confidence, sound)) if (p > Fraction(1, 2)) != away]
        print(f"{DATES[row['tag']]} row={row['source_row']} w02={row['w02_row'] or '-'} "
              f"votes={vote} fast={fast} away={away} p={base},{confidence},{sound} "
              f"miss={','.join(misses) or '-'}")

    by_date = summarize(rows)
    print(f"{len(rows)}/{len(primary)} scored on {len(by_date)} dates; "
          f"{len(primary)-len(rows)} abstentions")
    for date, losses in sorted(by_date.items()):
        print(date, gains({date: losses}))
    print("All close votes", gains(by_date))
    for date in sorted(by_date):
        print("Omit", date, gains({d: loss for d, loss in by_date.items() if d != date}))
    print("No W02 link", gains(summarize([row for row in rows if not row[2]])))

    for column, name in enumerate(("motion", "confidence")):
        effects = [loss[column] - loss[2] for loss in by_date.values()]
        flips = list(product((-1, 1), repeat=len(effects)))
        matched = sum(sum(e * sign for e, sign in zip(effects, signs)) >= sum(effects)
                      for signs in flips)
        print(name, f"date flips {matched}/{len(flips)}")

    tempo_support = [len({row[0] for row in rows if row[3] == value}) for value in (0, 1)]
    outcome_support = [len({row[0] for row in rows if row[4] == value}) for value in (0, 1)]
    print("Date support slow/fast", *tempo_support, "return/stay", *outcome_support)
    if len(by_date) < 3 or min(tempo_support + outcome_support) < 2:
        print("Insufficient support")


if __name__ == "__main__":
    run()
