"""Recount the original and the shuffle distributions with a separate decoder."""
from collections import Counter
import itertools
from pathlib import Path
import random
import statistics
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from morse_independent import FILES, runs, candidates


def hit(a, b, c):
    for option in itertools.product(a, b, c):
        lo, hi, letters = zip(*option)
        if max(lo) <= min(hi) and len(set("".join(letters))) == 2:
            return 1
    return 0


def tally(tables, rng):
    scores = [0, 0]
    for ids, arrangements in tables:
        order = ids.copy()
        if rng is not None:
            rng.shuffle(order)
        for mode, matrix in enumerate(arrangements):
            a = b = None
            for row, index in zip(matrix, order):
                c = row[index]
                if a and b and c:
                    scores[mode] += hit(a, b, c)
                a, b = b, c
    return scores


def check(path):
    tables = []
    for _, seq in runs(path):
        matrix = [[[candidates((i[0], j[1]), mode, True, 2) for i in seq]
                   for j in seq] for mode in (True, False)]
        tables.append((list(range(len(seq))), matrix))
    observed = tally(tables, None)
    rng = random.Random(20261223)
    values = [tally(tables, rng) for _ in range(1999)]
    for mode, counts in enumerate(zip(*values)):
        print(path.name, ("onset", "gap")[mode], "observed", observed[mode],
              "mean", statistics.mean(counts), "median", statistics.median(counts),
              "at least", sum(x >= observed[mode] for x in counts), Counter(counts))


if __name__ == "__main__":
    for name in FILES:
        check(Path(sys.argv[1]) / name)
