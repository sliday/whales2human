"""Second reconstruction and independent arithmetic on verified inputs."""

import csv
import sys
from collections import Counter, defaultdict
from dataclasses import replace
from fractions import Fraction as F
from itertools import accumulate, groupby, pairwise, takewhile
from pathlib import Path

import xlrd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import carry
import rounds as r
import specificity as s


def require_unique(keys):
    if len(set(keys)) != len(keys):
        raise ValueError("duplicate key")


def valid(t, complete):
    gaps = [t[i] - t[i - 1] for i in range(1, len(t))]
    return complete and len(gaps) >= 2 and min(gaps) >= 20000 and max(gaps) <= 600000


def weight(rows):
    counts = Counter(c.group for c in rows)
    return [F(1, len(counts) * counts[c.group]) for c in rows]


def sweep(rows):
    slope = F(0)
    jumps = Counter()
    for w, c in zip(weight(rows), rows, strict=True):
        p = c.h.pb
        d = p - c.b.duration
        shift = c.h.shift
        if not shift:
            continue
        slope += w * (shift if d > 0 else -shift if d < 0 else -abs(shift))
        if d * shift > 0:
            jumps[F(d, shift)] -= 2 * abs(shift) * w
        if shift > 0:
            jumps[F(p, shift)] += w * shift
    prev = answer = saving = peak = F(0)
    for k in sorted({F(1), *(key for key in jumps if 0 < key < 1)}):
        saving += (k - prev) * slope
        if saving > peak:
            answer, peak = k, saving
        slope += jumps[k]
        prev = k
    return answer, peak


def tick(x):
    return round(F(str(x)) * 10**6)


def records(paths):
    tags = {
        "061b",
        "078a",
        "085a",
        "090a",
        "091b",
        "097a",
        "100b",
        "106a",
        "114b",
        "115b",
        "119a",
        "133b",
        "134a",
    }
    for label, path in zip(("S01", "S19A"), paths[:2], strict=True):
        out = []
        with path.open(encoding="utf-8-sig", newline="") as f:
            for i, d in enumerate(csv.DictReader(f), 2):
                if d["REC"][2:6] not in tags:
                    continue
                count = int(F(d["nClicks"]))
                gaps = (tick(d.get(f"ICI{j}") or "0") for j in range(1, count))
                t = tuple(
                    accumulate(
                        takewhile(lambda x: x > 0, gaps), initial=tick(d["TsTo"])
                    )
                )
                out.append((d["REC"], i, int(d["Whale"]), t, len(t) == count))
        yield label, out
    books = []
    for p in paths[2:]:
        tag = p.stem[2:6]
        num = int(p.stem.rsplit("_", 1)[1])
        if (
            tag == "140b"
            and num not in {11, 12, 13, 14, 25}
            or tag == "143a"
            and num == 8
        ):
            continue
        tab = xlrd.open_workbook(str(p)).sheet_by_index(0)
        assert tab.name == "Sheet1"
        for i in range(1, tab.nrows):
            cells = tab.row_values(i)
            if all(x == "" for x in cells):
                continue
            n = int(cells[0])
            t = tuple(tick(x) for x in cells[4 : n + 4] if x != "")
            assert all(a < b for a, b in pairwise(t))
            books.append((p.stem, i + 1, int(cells[1]), t, len(t) == n))
    yield "May", [b for b in books if not b[0].startswith("sw140a")]
    yield "May-alt", [b for b in books if not b[0].startswith("sw140b")]


def verify_issues(raw, marks):
    require_unique([(m.rec, m.row) for m in marks])
    require_unique([m[:2] for m in raw])
    assert raw == [(m.rec, m.row, m.role, m.t, m.complete) for m in marks]
    assert all(valid(m.t, m.complete) == m.usable for m in marks)
    candidates = []
    rejected = Counter()
    total = 0
    ordered = sorted(raw, key=lambda d: (d[0], d[3][0], d[1]))
    for rec, it in groupby(ordered, key=lambda d: d[0]):
        seq = list(it)
        times = [d[3][0] for d in seq]
        reserved = set()
        for start in range(len(seq) - 3):
            total += 1
            window = seq[start : start + 4]
            t, u, v, w = times[start : start + 4]
            keys = tuple(d[1] for d in window)
            i, j, a, b = [d[2] for d in window]
            visible = [tuple(z for z in d[3] if z <= w) for d in window]
            ties = {z for z in times[: start + 4] if times.count(z) > 1}
            original = tuple(r.Mark(*d) for d in window)
            cropped = tuple(
                replace(m, t=tt, complete=True)
                for m, tt in zip(original, visible, strict=True)
            )
            assert r.decide(original, ties) == r.decide(cropped, ties)
            if any(times.count(k) != 1 for k in (t, u, v, w)):
                reason = "tie"
            elif a == b or (i, j) not in ((a, b), (b, a)):
                reason = "roles"
            elif min(u - t, w - v) < 20000 or max(u - t, w - v) > 500000:
                reason = "lag"
            elif v - u < 1000000 or v - u > 8000000:
                reason = "between"
            elif any(not valid(z, True) or z[-1] > w - 600000 for z in visible[:2]):
                reason = "history"
            else:
                available = reserved.isdisjoint(keys)
                if available:
                    reserved.update(keys)
                ends = {i: visible[0][-1], j: visible[1][-1]}
                begins = {i: t, j: u}
                candidates.append(
                    (
                        (rec, keys),
                        ends[a] - begins[a],
                        ends[b] - begins[b],
                        w - v,
                        begins[b] - begins[a],
                        available,
                    )
                )
                continue
            rejected[reason] += 1
            assert r.decide(cropped, ties) == reason
    issued, dropped = r.issue(marks)
    assert (
        len(candidates) == len(issued) == total - sum(dropped.values())
        and dropped == rejected
    )
    require_unique([x[0] for x in candidates])
    require_unique([x.key for x in issued])
    assert candidates == [
        (c.key, c.h.pa, c.h.pb, c.h.lag, c.h.prior, c.disjoint) for c in issued
    ]
    assert all(
        c.group == {"085a": "078a", "134a": "133b"}.get(c.b.rec[2:6], c.b.rec[2:6])
        for c in issued
    )
    return issued, total


def contrasts(rows):
    losses = [F(0)] * 6
    for c, w in zip(rows, weight(rows), strict=True):
        lag = c.h.lag
        h = c.h.pb
        twice = (
            2 * h,
            2 * h + c.h.prior - lag,
            2 * (h + c.h.prior - lag),
            2 * h + lag - c.h.prior,
            2 * h - lag,
            2 * c.h.pa,
        )
        for i, value in enumerate(twice):
            loss = F(abs(2 * c.b.duration - max(0, value)), 2)
            assert loss == r.errors(c)[i]
            losses[i] += w * loss
    assert tuple(losses) == r.losses(rows)
    assert sweep(rows) == carry.best(rows)


def recount(rows):
    # Enumerate actual cyclic shifts for each block, not a rotation of individual signs.
    weights = dict(zip(rows, weight(rows), strict=True))
    local = defaultdict(list)
    correct = 0
    for c in rows:
        p, _, a, b = c.w
        local[b.rec, a.role, b.role, p.role].append(c)
        truth = abs(b.t[-1] - a.t[-1]) < c.h.lag
        assert truth == carry.current(c)[2]
        prior = abs((b.start + c.h.pb) - (a.start + c.h.pa)) < c.h.lag
        assert prior == s.votes(c)[0] == carry.old(c)[2]
        correct += prior == truth
    checks = {}
    drift = F(0)
    for block in local.values():
        hits = Counter()
        size = len(block)
        for k in range(size):
            for c, d in zip(block, block[k:] + block[:k], strict=True):
                actual = abs(c.b.t[-1] - c.a.t[-1]) < c.h.lag
                guess = abs(c.h.lag + d.h.pb - d.h.pa) < c.h.lag
                hits[c] += guess == actual
                difference = d.b.duration - d.a.duration
                hypothetical = c.h.lag + difference
                previous = c.h.prior + d.h.pb - d.h.pa
                drift += weights[c] * abs(hypothetical - previous) / size
        for x in block:
            checks[x.key] = (F(hits[x], size), 0 < hits[x] < size)
    assert checks == s.rotated(rows)
    assert drift == r.drift(rows)[3]
    for ordered in (True, False):
        pools = defaultdict(list)
        for c in rows:
            pair = (c.a.role, c.b.role)
            pools[c.a.rec, pair if ordered else frozenset(pair)].append(c)
        total = rate = F(0)
        for part in pools.values():
            for k in range(len(part)):
                for c, d in zip(part, part[k:] + part[:k], strict=True):
                    duration = {x.role: x.duration for x in d.w[2:]}
                    lead = duration[c.a.role] - duration[c.b.role]
                    mirror = 2 * ((lead > 0) - (lead < 0)) * min(abs(lead), c.h.lag)
                    total += weights[c] * mirror / len(part)
                    rate += weights[c] * int(0 < lead < 2 * c.h.lag) / len(part)
        assert carry.reference(rows, ordered)[:2] == (total, rate)
    return correct, sum(v for _, v in checks.values())


def main(folder):
    if not __debug__:
        raise RuntimeError("verification requires assertions")
    panels, _ = r.load(folder)
    for name, raw in records(r.verified(folder)):
        issues, n = verify_issues(raw, panels[name])
        scored = [x for x in issues if x.b.usable]
        dual = [x for x in scored if x.a.usable]
        contrasts(scored)
        result = recount(dual)
        print(
            name,
            "rows",
            len(raw),
            "cropped",
            n,
            "issued",
            len(issues),
            "scored",
            len(scored),
            "both",
            len(dual),
            "correct/movable",
            *result,
        )
        if name == "S01":
            for key in sorted({x.group for x in scored}):
                contrasts([c for c in scored if c.group != key])
                recount([c for c in dual if c.group != key])
            for filt in (
                lambda x: x.disjoint,
                lambda x: x.a.role == x.w[0].role,
                lambda x: x.a.role == x.w[1].role,
                s.distinct,
            ):
                recount(list(filter(filt, dual)))
    print(
        "OK: marks, windows, cutoffs, reasons, reservations, scores, slopes, cyclic averages"
    )


if __name__ == "__main__":
    main(sys.argv[1])
