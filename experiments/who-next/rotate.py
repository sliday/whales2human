"""Expected counts with one uniform cyclic offset per role per segment."""

import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import choose as c


def donors(parts):
    out = {}
    for _, rows in parts:
        pools = defaultdict(Counter)
        for m in rows:
            if m.valid and m.sign:
                pools[m.role][m.sign] += 1
        for m in rows:
            if m.valid:
                out[m.i] = pools[m.role] if m.sign else Counter({0: 1})
    return out


def evaluate(data, pools):
    scored = [t for t in data if t.loss]
    by_id = {t.q.a.i: t for t in scored}
    assert len(by_id) == len(scored)
    stats = Counter()
    losses = defaultdict(list)
    for t in scored:
        q = t.q
        assert len(set(q.roles)) == 3
        nxt = by_id.get(t.target)
        eligible = nxt is not None and nxt.q.a.sign != 0
        if nxt:
            assert nxt.q.marks[1:] == (q.a, q.marks[2 if t.result == "B" else 1])
        # All signs on different roles, so product counts integrate a single triple.
        variants = Counter()
        for (a, na), (b, nb), (d, nd) in product(
            *(pools[m.i].items() for m in q.marks)
        ):
            v = c.vote((a, b, d))
            variants[v] += na * nb * nd
        stats["movable"] += len(variants) > 1
        right = 1 if t.result == "B" else -1
        if eligible:
            stats["changing"] += 0 < variants[right] < variants.total()
        err = F(0)
        for v, weight in variants.items():
            mass = F(weight, variants.total())
            stats["update"] += mass * (v != 0)
            stats["hit"] += mass * (v == right)
            stats["both"] += mass * (v == right and eligible)
            err += mass * (c.adjust(q.weights, v) - (right == 1)) ** 2
        losses[t.group].append((err,))
    return (
        stats["update"],
        stats["hit"],
        stats["both"],
        c.mean_groups(losses)[0],
        stats["movable"],
        stats["changing"],
    )


def report(name, data, pools):
    scored = [t for t in data if t.loss]
    if not scored:
        print(name, 0, "NA")
        return
    active = {t.q.a.i for t in scored if t.q.vote}
    hits = sum(t.hit for t in scored)
    both = sum(t.target in active for t in scored if t.q.vote)
    n, h, k, loss, mv, md = evaluate(scored, pools)
    history, real = c.metrics(scored)[3:5]
    print(
        name,
        len(scored),
        len(active),
        hits,
        both,
        *(f"{float(x):.4f}" for x in (n, h, k)),
        mv,
        md,
        *(f"{float(x):.7f}" for x in (history, real, loss)),
    )


if __name__ == "__main__":
    for path in c.inputs(sys.argv[1]):
        print(
            path.name,
            "n updates hits both E_updates E_hits E_both movableVotes movableBoth history real E_rotated",
        )
        cases, _ = c.panel(path)
        pools = donors(c.sections(path))
        report("all", cases, pools)
        report("earlier", [t for t in cases if t.tag in c.EARLY], pools)
        report("later", [t for t in cases if t.tag in c.LATE], pools)
        for g in sorted({t.group for t in cases}):
            report(g, [t for t in cases if t.group == g], pools)
            report("without-" + g, [t for t in cases if t.group != g], pools)
