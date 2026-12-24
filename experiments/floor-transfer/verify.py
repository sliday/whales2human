"""Cross-check the pinned files without trusting the forecast opportunity list."""

import csv
import sys
from collections import Counter, defaultdict
from dataclasses import replace
from fractions import Fraction as F
from itertools import pairwise
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import handoff as h
import waits as w


def number(limits, gaps):
    # Assign the shortest remaining donor first, not the most constrained recipient.
    total = 1
    for j, d in enumerate(sorted(gaps)):
        count = sum(t < d for t in limits) - j
        if count <= 0:
            return 0
        total *= count
    return total


def edge(t, g, i, j):
    if g[j] <= t[i]:
        return F(0)
    return F(number(t[:i] + t[i + 1 :], g[:j] + g[j + 1 :]), number(t, g))


S = 1000000
TAGS = {
    "106a",
    "114b",
    "119a",
    "061b",
    "078a",
    "085a",
    "090a",
    "091b",
    "097a",
    "100b",
    "115b",
    "133b",
    "134a",
}


def read(path):
    out = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as src:
        rr = csv.reader(src)
        idx = next(rr)
        for j, line in enumerate(rr, 2):
            rec, r, t, x, y = (
                line[idx.index(k)] for k in ("REC", "Whale", "TsTo", "ICI1", "ICI2")
            )
            if rec[2:6] in TAGS:
                out[rec].append(
                    h.Mark(j, int(r), *(round(F(v) * S) for v in (t, x, y)))
                )
    for seq in out.values():
        seq.sort(key=lambda x: (x.t, x.i))
    assert out == h.load(path)
    return out


def split(seq):
    part = []
    for m in seq:
        if part and part[-1].t < m.t - 8000000:
            yield part
            part = []
        part.append(m)
    if part:
        yield part


def good(m):
    return min(m.x, m.y) >= 20000 and max(m.x, m.y) <= 600000


def crop(m, t):
    if m.t + m.x > t:
        return replace(m, x=0, y=0)
    if m.t + m.x + m.y > t:
        return replace(m, y=0)
    return m


def rebuild(seq, j):
    a = seq[j]
    full = h.issue(seq, j)
    if not good(a):
        assert full == "opening"
        return None
    end = a.t + a.x + a.y
    visible = [crop(m, end) for m in seq if m.t <= end]
    assert h.issue(visible, j) == full
    if any(m.i != a.i and a.t <= m.t <= end for m in visible):
        assert full == "busy"
        return None
    history = [crop(m, a.t - 1) for m in visible[:j] if a.t - m.t <= 30 * S]
    if any(n > 1 for n in Counter(m.t for m in history).values()):
        assert full == "tie"
        return None
    if not history or history[-1].role == a.role:
        assert full == "no_B"
        return None
    b = history[-1]
    latest = {m.role: m for m in history}
    p = latest.pop(a.role, None)
    del latest[b.role]
    if not p or not latest:
        assert full == "short"
        return None
    c = max(latest.values(), key=lambda m: m.t)
    if not all(map(good, (b, c, p))):
        assert full == "reference"
        return None
    assert (a, b, c, p) == (full.a, full.b, full.c, full.p)
    after = [i for i in range(1, len(history)) if history[i - 1].role == a.role]
    activity = F(1 + sum(m.role == c.role for m in history), 3 + len(history))
    counts = Counter()
    for i, m in enumerate(history):
        counts[m.role] += (
            1 + (m.t >= a.t - 8000000) + (i in after) + 2 * (i in after[-1:])
        )
    history_p = F(counts[c.role] + 1, counts.total() + 3)
    assert (activity, history_p) == (full.activity, full.history)
    assert (seq[j - 2].role == a.role) == full.aba
    return full


def calc(q, donor):
    def s(d):
        return 1 if d > 0 else -1 if d < 0 else 0

    def position(m):
        return F(m.x, m.x + m.y)

    def contrast(v, b, c):
        # Project onto the interval spanned by B and C. Outside it D is flat.
        lo, hi = sorted((b, c))
        return s(c - b) * (2 * min(hi, max(lo, v)) - b - c)

    def span(m):
        return m.x + m.y

    x, b, c, p = map(position, (donor, q.b, q.c, q.p))
    now = contrast(x, b, c)
    old = contrast(p, b, c)
    rate = s(
        contrast(span(donor), span(q.b), span(q.c))
        - contrast(span(q.p), span(q.b), span(q.c))
    )
    return (
        s(now - old),
        s(old - now),
        s(now),
        s(-old),
        rate,
        s(contrast(1 - x, b, c) - old),
    )


def confirm(rec, seq, cases):
    issued = {}
    prev = None
    tags = rec[2:6]
    group = "133+134" if tags in {"133b", "134a"} else tags
    for i, m in enumerate(seq):
        q = rebuild(seq, i)
        if not q:
            assert m.i not in cases
            continue
        r = cases[m.i]
        case = r.case
        assert case.group == group and case.rec == rec and case.q == q
        spaced = prev is None or prev + 8 * S < m.t
        assert case.spaced == spaced
        if spaced:
            prev = m.t
        roles = (m.role, q.b.role, q.c.role)
        labels = dict(zip(roles, "ABC", strict=True))
        anchor = seq.index(q.c)
        assert r.key == (
            rec,
            seq[0].i,
            roles,
            len(seq[anchor + 1 : i]),
            (m.t + m.x + m.y - q.c.t) // S,
        )
        assert r.pattern == labels[seq[i - 2].role] + "BA"
        nxt = [x for x in seq if m.t < x.t <= m.t + 8 * S]
        assert case.target == (nxt[0].i if nxt else None)

        def label(j, nxt=nxt, m=m, labels=labels):
            if len(nxt) <= j:
                return "end"
            if sum(x.t == nxt[j].t for x in nxt) > 1:
                return "tie"
            if j == 0 and nxt[j].t < m.t + m.x + m.y + 100000:
                return "soon"
            return labels.get(nxt[j].role, "other")

        assert case.result == label(0)
        assert case.follow == (label(1) if label(0) == "C" else "-")
        issued[m.i] = (roles, q)
    for k, (roles, q) in issued.items():
        case = cases[k].case
        votes = calc(q, q.a)
        assert votes == q.votes()
        y = int(case.result == "C")
        odds = q.history / (1 - q.history)

        def prediction(v, odds=odds):
            return 1 - 1 / (1 + odds * F(2) ** v)

        changes = [calc(q, m.a)[0] for key, m in issued.values() if key == roles]
        rot = sum((prediction(v) - y) ** 2 for v in changes) / len(changes)
        assert case.movable == (min(changes) != max(changes))
        ps = (q.activity, q.history, *map(prediction, votes))
        assert case.loss == tuple((p - y) ** 2 for p in ps) + (rot,)
        gains = [
            (ps[1] - t) ** 2 - (ps[2] - t) ** 2
            for t in ((0, 1) if case.result in ("end", "tie", "soon") else (y,))
        ]
        assert case.bounds == (min(gains), max(gains))
    return list(issued)


def recheck(recs):
    windows = w.build(recs)
    cases = {r.case.q.a.i: r for r in windows}
    assert len(cases) == len(windows)
    seen = []
    for rec, rows in recs.items():
        for seq in split(rows):
            seen.extend(confirm(rec, seq, cases))
    assert len(seen) == len(cases) and sorted(seen) == sorted(cases)
    return (
        sum(map(len, recs.values())),
        len(seen),
        sum(r.case.q.aba for r in windows),
        sum(r.event for r in windows),
    )


def check_waits(recs):
    windows = w.build(recs)
    group = defaultdict(list)
    for row in windows:
        group[row.anchor].append(row)
    probabilities = {}
    for seq in recs.values():
        for part in split(seq):
            tracks = defaultdict(list)
            for m in part:
                tracks[m.role].append(m)
            for track in tracks.values():
                assert all(r.prob is None for r in group[track[-1].i])
                pairs = [(cur, nxt) for cur, nxt in pairwise(track) if group[cur.i]]
                t = [
                    max(a.case.q.a.end for a in group[cur.i]) - cur.t
                    for cur, _ in pairs
                ]
                g = [nxt.t - cur.t for cur, nxt in pairs]
                mat = w.margins(t, g)
                for i, (cur, _) in enumerate(pairs):
                    probs = [edge(t, g, i, j) for j in range(len(g))]
                    assert probs == mat[i]
                    for row in group[cur.i]:
                        a = row.case.q.a
                        last = a.t + 8 * S
                        for mark in part:
                            if mark.t > a.t and mark.role != cur.role:
                                last = min(last, mark.t - 1)
                        prob = sum(
                            p
                            for p, d in zip(probs, g, strict=True)
                            if a.end + 100000 <= cur.t + d <= last
                        )
                        assert row.prob == prob and a.i not in probabilities
                        probabilities[a.i] = prob
    assert set(probabilities) == {r.case.q.a.i for r in windows if r.prob is not None}
    values = list(probabilities.values())
    return len(values), sum(x not in (0, 1) for x in values), sum(values)


def check_scores(recs):
    rows = [x.case for x in w.build(recs)]
    for _, panel in h.subsets(rows):
        if not panel:
            continue
        counts = Counter(r.group for r in panel)

        def weight(r, counts=counts):
            return F(1, len(counts) * counts[r.group])

        stats = h.summary(panel)
        for j, val in enumerate(stats.loss):
            assert val == sum(weight(c) * c.loss[j] for c in panel)
        for j, val in enumerate(stats.bounds):
            assert val == sum(weight(c) * c.bounds[j] for c in panel)
        diff = []
        for c in panel:
            y = int(c.result == "C")
            d = (y - c.loss[2] ** F(1, 2) if y else c.loss[2] ** F(1, 2)) - float(
                c.q.history
            )
            diff.append((float(weight(c)), d, float(y - c.q.history)))
        quad = sum(wt * d * d for wt, d, _ in diff)
        t = (
            min(1, max(0, sum(wt * d * res for wt, d, res in diff) / quad))
            if quad
            else 0
        )
        best = sum(wt * (res**2 - (res - t * d) ** 2) for wt, d, res in diff)
        assert abs(float(stats.best) - best) < 1e-12


if __name__ == "__main__":
    for path in h.inputs(sys.argv[1]):
        recs = read(path)
        print(path.name, "rows, issues, ABA, C", *recheck(recs))
        print("retained, flexible, expected", *check_waits(recs))
        check_scores(recs)
        print(
            "prefix, clocks, votes, targets, weighted losses, mixture and assignment margins agree"
        )
