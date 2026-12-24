"""Selection on further informative choices and whole-sequence ceilings."""

import sys
from collections import Counter
from itertools import pairwise, product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import choose as c


def loser(t):
    assert t.result in ("B", "C")
    return t.q.marks[2 if t.result == "B" else 1]


def linked(rows, require_score=False):
    """Link scored choices to the immediately following issue, never jump a mark."""
    index = {t.q.a.i: t for t in rows}
    assert len(index) == len(rows)
    total = 0
    cells = Counter()
    for t in rows:
        if not t.loss or t.target not in index:
            continue
        nxt = index[t.target]
        if require_score and not nxt.loss:
            continue
        assert nxt.rec == t.rec and nxt.q.marks[1:] == (t.q.a, loser(t))
        total += 1
        if t.q.vote and nxt.q.a.sign:
            cells[t.hit, bool(nxt.q.vote)] += 1
    return (
        total,
        sum(cells.values()),
        cells[True, True],
        cells[False, False],
        cells[True, False],
        cells[False, True],
    )


def four_bits():
    result = []
    for truth in (1, -1):
        updates = hits = both = correct = 0
        for a, b, d, n in product((-1, 1), repeat=4):
            v = c.vote((a, b, d))
            if v:
                updates += 1
                hits += v == truth
                unused = d if truth == 1 else b
                if c.vote((n, a, unused)):
                    both += 1
                    correct += v == truth
        result.append((updates, hits, both, correct))
    return tuple(result)


def edges(rows):
    return [t for t in rows if t.loss and all(t.q.signs)]


def paths(rows):
    """Only B->A arrows on scored rows with three unequal-gap openings."""
    child = {}
    focal = set()
    older = {}
    for t in edges(rows):
        a, b, d = t.q.marks
        assert b.i not in child and a.i not in focal
        child[b.i] = t
        focal.add(a.i)
        for m, r in ((b, d), (a, loser(t))):
            assert r.t < m.t and older.setdefault(m.i, r) == r
        tail = b.sign != d.sign
        tip = a.sign != loser(t).sign
        assert bool(t.q.vote) == tail and t.hit == (tail and tip)
    chains = []
    for first in child:
        if first in focal:
            continue
        chain = []
        i = first
        while i in child:
            chain.append(child[i])
            i = child[i].q.a.i
        chains.append(chain)
    assert sum(map(len, chains)) == len(child)
    return chains


def bounds(rows):
    """Maximize each rule separately. No use of the path formula here."""
    choices = edges(rows)
    last = {m.i: k for k, t in enumerate(choices) for m in t.q.marks}
    states = {(): (0, 0)}
    for k, t in enumerate(choices):
        ids = [m.i for m in t.q.marks]
        truth = 1 if t.result == "B" else -1
        after = {}
        for state, (same, opp) in states.items():
            fixed = dict(state)
            fresh = [i for i in ids if i not in fixed]
            for order in product((-1, 1), repeat=len(fresh)):
                bit = fixed | dict(zip(fresh, order, strict=True))
                v = c.vote(tuple(bit[i] for i in ids))
                key = tuple(sorted((i, s) for i, s in bit.items() if last[i] > k))
                u, w = after.get(key, (0, 0))
                after[key] = (max(u, same + (v == truth)), max(w, opp + (v == -truth)))
        states = after
    return states[()]


def distribution(lengths):
    """Count assignments of switch bits by number of adjacent updating pairs."""
    hist = Counter({0: 1})
    for length in lengths:
        assert length > 0
        # Last vertex is not an update indicator for any arrow on this path.
        states = {(0, n): ways for n, ways in hist.items()}
        for _ in range(length):
            nxt = Counter()
            for (prev, n), ways in states.items():
                nxt[0, n] += ways
                nxt[1, n + prev] += ways
            states = nxt
        hist = Counter()
        for (_, n), ways in states.items():
            hist[n] += 2 * ways
    assert sum(hist.values()) == 2 ** (sum(lengths) + len(lengths))
    return hist


def streaks(rows):
    active = {t.q.a.i: t for t in rows if t.loss and t.q.vote}
    interior = [t for t in active.values() if t.target in active]
    assert all(t.hit for t in interior)
    return (
        len(interior),
        sum(t.hit for t in active.values()) - len(interior),
        len(active) - len(interior),
    )


def run_counts(rows):
    active = {t.q.a.i: t.target for t in rows if t.loss and t.q.vote}
    runs = Counter()
    for i in active.keys() - set(active.values()):
        length = 0
        while i in active:
            length += 1
            i = active[i]
        runs[length] += 1
    assert sum(n * k for n, k in runs.items()) == len(active)
    return runs


def challenge(label, rows):
    chains = paths(rows)
    sizes = list(map(len, chains))
    n = sum(sizes)
    same, opposite = bounds(rows)
    assert same == n and opposite == sum((k + 1) // 2 for k in sizes)
    pairs = [(a, b) for chain in chains for a, b in pairwise(chain)]
    seen = sum(bool(a.q.vote and b.q.vote) for a, b in pairs)
    dist = distribution(sizes)
    mass = sum(dist.values())
    mu = sum(i * w for i, w in dist.items()) / mass
    tail = sum(w for i, w in dist.items() if i >= seen) / mass
    print(
        label,
        "scored",
        sum(bool(t.loss) for t in rows),
        "links",
        *linked(rows),
        "scored-links",
        *linked(rows, True),
        "interior/lastHits/lastN",
        *streaks(rows),
        "runs",
        sorted(run_counts(rows).items()),
    )
    print(
        "  independent/same/opposite",
        n,
        same,
        opposite,
        "length:count",
        sorted(Counter(sizes).items()),
        "adjacent/skipped",
        len(pairs),
        sum(t.target != u.q.a.i for t, u in pairs),
        "double/mean/tail",
        seen,
        f"{mu:.3f}",
        f"{tail:.7f}",
    )


def search():
    words = subsets = 0
    for n in range(1, 8):
        for word in product(range(4), repeat=n):
            rows = [
                c.Mark(i, role, i * c.S, 200000, 100000) for i, role in enumerate(word)
            ]
            cases = []
            for i, q in c.decisions(rows)[0]:
                result = c.outcome(q, rows, i)
                if result in ("B", "C"):
                    cases.append(c.Case("toy", q, i + 1, result, False, (0,)))
            words += 1
            for keep in product((False, True), repeat=len(cases)):
                selected = [t for t, b in zip(cases, keep, strict=True) if b]
                sizes = list(map(len, paths(selected)))
                if bounds(selected) != (
                    len(selected),
                    sum((k + 1) // 2 for k in sizes),
                ):
                    raise AssertionError((word, keep))
                subsets += 1
    return words, subsets


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Use standard Python, not optimized mode")
    print(
        "Artificial: 16 choices per truth (B then C); updates hits both hits-in-both",
        four_bits(),
    )
    print("Exhaustive: role strings, subsets", *search())
    for path in c.inputs(sys.argv[1]):
        print(
            path.name,
            "links = total currentUpdateWithNonzeroNext hitUpdate missNoUpdate hitNoUpdate missUpdate",
        )
        data, _ = c.panel(path)
        challenge("all", data)
        challenge("without061b", [t for t in data if t.tag != "061b"])
        for g in sorted({t.group for t in data}):
            challenge(g, [t for t in data if t.group == g])
        by_id = {t.q.a.i: t for t in data}
        misses = [t for t in data if t.loss and t.q.vote and not t.hit]
        for label, pool in [
            ("first miss", misses),
            (
                "first linked miss",
                [t for t in misses if t.target in by_id and by_id[t.target].q.a.sign],
            ),
        ]:
            if pool:
                t = min(pool, key=lambda t: t.q.a.i)
                print(
                    label,
                    t.rec,
                    "ABC",
                    *(m.i for m in t.q.marks),
                    "signs",
                    *t.q.signs,
                    "next",
                    t.target,
                    t.result,
                )
