"""T02 join order (experiments/join_order.py), the scheduled forecast ("What could be known before a return?"): grid().
The planned primary order test uses marks after the return by design and calls itself "not a live forecast" (join-order-plan.md:44-45).
One row = one wait at risk in one scored set; moment = the issue, a multiple of 250 ms after B's last mark; strict past.
FLAGS=given (default): the cross-tag credit flag of every call stays, as the page treats recorded labels as retrospective.
FLAGS=known: a call that is still going on at the issue has no flag yet (equal count and every gap are asked for)."""
import contextlib, copy, importlib.util, io, os, sys
from collections import Counter
from pathlib import Path

FLAGS = os.environ.get("FLAGS", "given")


def load(repo, data):
    s = importlib.util.spec_from_file_location("jo", Path(repo, "experiments/join_order.py"))
    m = importlib.util.module_from_spec(s); sys.modules["jo"] = m; s.loader.exec_module(m)
    with contextlib.redirect_stdout(io.StringIO()): days, rows = m.source(Path(data))
    by = {}
    for r in rows: by.setdefault(r.tag, []).append(r)
    return dict(m=m, days=days, by=by)


MEMO = []            # the last few tables, so that plant() does not rebuild what inputs() has just built


def waits(T, tag):
    rows = T["by"][tag]
    for r, w in MEMO:
        if r is rows: return w
    MEMO.append((rows, list(T["m"].intervals(rows, Counter(), False)))); del MEMO[:-4]
    return MEMO[-1][1]


def forecasts(T):
    m = T["m"]; out = []
    for tag in sorted(T["by"]):
        for _, calls, pool in waits(T, tag):
            for j in sorted({(v.age - 1) // m.STEP for v in pool if v.event and v.age > m.STEP}):          # join_order.py:423
                a = j * m.STEP
                for v in pool:
                    if v.age > a and (v.event or v.age >= a + m.STEP):                                        # join_order.py:426
                        out.append(dict(id=f"{v.b.line}@{j}", t=v.b.end + a, tag=tag, b=v.b.line, a=a))
    return out


def inputs(T, f):
    for _, calls, pool in waits(T, f["tag"]):
        for v in pool:
            if v.b.line == f["b"]:
                return dict(zip(("flat", "pace", "history", "recent", "old", "immediate"), T["m"].weights(calls, v, f["a"])))
    return None


def known(T, f, later, strict=False):
    out = []
    for c in T["by"][f["tag"]]:
        if c.start >= f["t"] or (strict and c is strict): c = later(c)
        elif c.end >= f["t"]:                       # still going on: only the marks before the issue
            c = copy.copy(c); k = sum(t < f["t"] for t in c.times)
            c.times, c.gaps, c.n = c.times[:k], c.gaps[:k-1], k
            if FLAGS == "known": c.disputed = False
        if c is not None: out.append(c)
    return dict(T, by={**T["by"], f["tag"]: out})


def cut(T, f):
    return known(T, f, lambda c: None)


def jolt(T, f):       # later calls start 50 ms later, their inner marks 50 ms more, so the wait still has a follow-up
    def move(c):
        c = copy.copy(c); d = T["m"].S // 20
        c.times = tuple(t + d * (i + 1) for i, t in enumerate(c.times)); return c
    return known(T, f, move)


def back(T, f):       # the last other-voice call that began before the issue goes as well
    J = jolt(T, f); L = J["by"][f["tag"]]; b = next(c for c in L if c.line == f["b"])
    p = [c for c in L if c.start < f["t"] and c is not b and c.role != b.role]
    if not p: return J
    last = max(p, key=lambda c: (c.start, c.line))
    return dict(J, by={**J["by"], f["tag"]: [c for c in L if c is not last]})


def plant(T, f):      # time from the issue to the next start in the same cluster, from the calls that weights() reads
    for _, calls, pool in waits(T, f["tag"]):
        if any(v.b.line == f["b"] for v in pool):
            return min((float(c.start - f["t"]) for c in calls if c.start >= f["t"]), default=float("nan"))
    return float("nan")
