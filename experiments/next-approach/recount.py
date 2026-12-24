"""An independent count of the same rule, in plain Python without numpy.

Written by another model (GPT-6.2 in omp) from the text of plan.md alone, without opening next_approach.py or its
output. Only this note was added.

  python3 -I recount.py films.csv moves.csv codas.csv [blind.csv]
"""

import csv
import sys
from collections import defaultdict
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from math import floor
from random import Random
from statistics import quantiles

LABELS = ("no previous move", "3–15 s", "16–45 s", "over 45 s")


def rows(path):
    with open(path, newline="", encoding="utf-8-sig") as file:
        yield from csv.DictReader(file)


def checked_rows(path, films):
    for row in rows(path):
        film = row["film"]
        if film not in films:
            raise ValueError(f"Unknown film: {film}")
        start = second(films, film, row["start_s"])
        stop = second(films, film, row["stop_s"]) if row.get("stop_s") else None
        yield film, start, stop, row


def second(films, film, value):
    time = Decimal(value)
    if not time.is_finite() or not 0 <= time <= films[film][1]:
        raise ValueError(f"Time {value} outside film {film} (length {films[film][1]})")
    return floor(time)


def episodes(moves):
    merged = []
    for start, stop, approach in sorted(moves, key=lambda move: (move[0], not move[2])):
        if merged and start < merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], stop)
        else:
            merged.append([start, stop, approach])
    return merged


def film_counts(length, moves, codas, blind, shift, counts):
    timeline = iter(moves)
    move = next(timeline, None)
    last_stop = None
    for t in range(20, length):
        while move is not None and move[1] <= t:
            last_stop = move[1]
            move = next(timeline, None)
        if move is not None:
            start, _, approach = move
            if approach:
                start = max(last_stop or 0, start - shift)
            started = approach and start == t
            if start <= t and not started:
                continue
        else:
            started = False
        gap = t - last_stop if last_stop is not None else None
        if gap is not None and gap < 3:
            continue
        if any(s in blind for s in range(t - 20, t + 1)):
            continue
        fresh = any(s in codas for s in range(t - 10, t))
        older = any(s in codas for s in range(t - 20, t - 10))
        if fresh == older:
            continue
        group = 0 if gap is None else 1 if gap <= 15 else 2 if gap <= 45 else 3
        column = 0 if fresh else 2
        counts[4 * group + column] += 1
        counts[4 * group + column + 1] += started


def classes(counts):
    for i in range(0, 16, 4):
        yield counts[i : i + 4]


def sums(counts):
    numerator = denominator = 0.0
    for t1, a, t0, b in classes(counts):
        if t1 + t0:
            numerator += a * t0 / (t1 + t0)
            denominator += b * t1 / (t1 + t0)
    return numerator, denominator


def ratio(numerator, denominator):
    return (numerator + 0.25) / (denominator + 0.25)


def range_for(population):
    random = Random(0)
    results = []
    for _ in range(2000):
        sample = random.choices(population, k=len(population))
        results.append(ratio(*sums([sum(column) for column in zip(*sample)])))
    percentiles = quantiles(results, n=40, method="inclusive")
    return percentiles[0], percentiles[-1]


def report(label, days):
    population = [days[day] for day in sorted(days)]
    totals = [sum(column) for column in zip(*population)] if population else [0] * 16
    overall = [sum(totals[i::4]) for i in range(4)]
    fresh_share = Fraction(0)
    for t1, a, t0, b in classes(totals):
        if t1 + t0:
            fresh_share += Fraction((a + b) * t1, t1 + t0)
    older_share = overall[1] + overall[3] - fresh_share
    smaller = min(fresh_share, older_share)
    active_days = sum(any(counts[1::2]) for counts in population)
    numerator, denominator = sums(totals)

    print(f"{label}:")
    for name, (t1, a, t0, b) in zip((*LABELS, "All"), (*classes(totals), overall)):
        print(f"{name}: fresh {t1} seconds, {a} starts; older {t0} seconds, {b} starts")
    print(f"Sums: {numerator:.4f}, {denominator:.4f}; result: {ratio(numerator, denominator):.4f}")
    print(f"Smaller share: {float(smaller):.4f}; days with compared starts: {active_days}")
    if not any(t1 and t0 for t1, _, t0, _ in classes(totals)):
        print("Range: unavailable")
        return False, 0.0, 0.0
    low, high = range_for(population)
    print(f"Range: {low:.4f} to {high:.4f}")
    return smaller >= 15 and active_days >= 8, low, high


def main(films_path, moves_path, codas_path, blind_path=None):
    films = {}
    for row in rows(films_path):
        film = row["film"]
        if film in films:
            raise ValueError(f"Film listed twice: {film}")
        length = Decimal(row["length_s"])
        if not length.is_finite() or length < 0:
            raise ValueError(f"Invalid length for film {film}: {length}")
        films[film] = row["day"], length
    moves = defaultdict(list)
    for film, start, stop, row in checked_rows(moves_path, films):
        kind = row["kind"]
        if kind not in ("approach", "touch"):
            raise ValueError(f"Unknown move kind for film {film}: {kind}")
        moves[film].append((start, max(start + 1, stop) if stop is not None else start + 1, kind == "approach"))
    codas = defaultdict(set)
    for film, start, _, _ in checked_rows(codas_path, films):
        codas[film].add(start)
    blind = defaultdict(set)
    if blind_path is not None:
        for film, start, stop, _ in checked_rows(blind_path, films):
            if stop is None:
                raise ValueError(f"Missing blind stop for film {film}")
            blind[film].update(range(start, stop + 1))

    main_days = defaultdict(lambda: [0] * 16)
    noted_days = defaultdict(lambda: [0] * 16)
    for film, (day, length) in films.items():
        timeline = episodes(moves[film])
        film_counts(floor(length), timeline, codas[film], blind[film], 3, main_days[day])
        film_counts(floor(length), timeline, codas[film], blind[film], 0, noted_days[day])

    main_enough, main_low, main_high = report("Main count (3 s earlier)", main_days)
    noted_enough, _, noted_high = report("Second count (as noted)", noted_days)
    if main_enough and main_low > 1.3:
        verdict = "yes"
    elif main_enough and noted_enough and main_high < 1.5 and noted_high < 1.5:
        verdict = "no"
    else:
        verdict = "cannot tell"
    print(f"Verdict: {verdict}")


if __name__ == "__main__":
    if len(sys.argv) not in (4, 5):
        sys.exit("Usage: python3 -I recount.py films.csv moves.csv codas.csv [blind.csv]")
    try:
        main(*sys.argv[1:])
    except (csv.Error, InvalidOperation, KeyError, OSError, ValueError) as error:
        sys.exit(str(error))
