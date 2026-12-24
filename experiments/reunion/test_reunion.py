"""Boundary regression tests, no external data."""

import runpy
from dataclasses import replace
from pathlib import Path

import numpy as np

src = Path(__file__).with_name("reunion.py")
m = runpy.run_path(str(src)) if src.exists() else {}
assert "issue" in m, "require decisions before either return"
C = m["Call"]
issue = m["issue"]
S = 10**6


# Initially the faster A has a former slow opening right at the ratio bound.
def call(i, t, r, g=100000):
    return C("sw091b_t", i, t, r, (g, g))


old = call(1, 0, 1, 220000)
a = call(2, S, 1)
b = call(3, 2 * S, 2, 200000)
seq = [old, a, b]
d = issue(seq, 1)
assert d.x and d.bits == (True, False) and d.z == 3200000
assert not issue([call(1, 0, 1, 220001), a, b], 1).x
assert issue(seq + [call(4, d.z, 2)], 1) is None
assert issue(seq + [call(4, d.z + 1, 2)], 1) == d
assert issue([replace(old, g=old.g + (d.z + 1 - 440000,)), a, b], 1) == d
assert issue([replace(old, g=old.g + (d.z - 440000,)), a, b], 1) is None
assert issue([call(1, 600000, 1, 200000), a, b], 1) is None
assert issue([a, replace(b, t=a.t + 20000)], 0) is None
assert issue([a, call(3, 2 * S, 2, 110000)], 0) is not None
assert issue([a, call(3, 2 * S, 2, 109999)], 0) is None
assert issue([a, call(3, 2 * S, 2, 600000)], 0) is not None
assert issue([a, call(3, 2 * S, 2, 600001)], 0) is None
assert issue([old, replace(old, i=7), a, b], 2).bits == (False, False)
h = (
    [old]
    + [call(10 + j, (j + 1) * S, 1) for j in range(3)]
    + [replace(a, t=5 * S), replace(b, t=6 * S)]
)
assert not issue(h, 4).x and issue(h, 4).older
print("OK no future veto, cutoffs, ties, memory slots and ratio boundaries")

assert "build" in m, "need independent outcome attachment after decision"
f = call(4, 4 * S, 1, 200000)
g = call(5, d.z + 8 * S, 2, 200000)
labels = {c.id: ("B" if c != a else "A") for c in seq + [f, g]}
row = m["attach"](seq + [f, g], d, labels, labels)
assert (
    row.y == 1
    and row.dest == "slow"
    and row.prior[0] == ("yes", "yes")
    and not row.clean
)
assert (
    m["attach"](seq + [f, replace(g, t=g.t + 1)], d, labels, labels).reason == "missing"
)
assert m["attach"](seq + [f, replace(f, i=42), g], d, labels, labels).reason == "tie"
assert (
    m["attach"](
        seq + [replace(f, g=(0, 1)), replace(f, i=44, t=5 * S), g], d, labels, labels
    ).reason
    == "invalid"
)
assert m["attach"](seq + [f, g], d, {}, {}).reason == "unlabelled"
assert not m["attach"](seq + [f, g], d, labels, {}).strict
assert m["memory"]((1, None, 2, 3), {1: "R", 2: "Q", 3: "P"}, "P") == ("unknown", "yes")
assert m["memory"]((), {}, "P") == ("empty", "empty")
assert m["memory"]((1,), {1: "R"}, "P") == ("no", "no")
anns = [(replace(u, rec="sw091b_renamed"), labels[u.id]) for u in seq]
strict, filled = m["link"]([seq], anns)
assert not strict and len(filled) == 3
assert old.id not in m["link"]([seq], anns + [anns[0]])[1]
assert old.id not in m["link"]([seq], [(replace(anns[0][0], g=(1, 2)), "B")])[1]
assert m["build"]([seq + [f, g]], labels, labels)[0].cue == d
print("OK source joins, one-to-one, post-cut outcomes, collision and censored history")

assert "rotation" in m, "need correct weighting and rotations including unscored marks"
rows = [
    replace(
        row,
        cue=replace(d, rec=rec, z=d.z + i, ids=(i * 2, i * 2 + 1), bits=(flag, False)),
        y=int(i == 0),
    )
    for i, (rec, flag) in enumerate(
        [("sw133b1", True), ("sw134a1", True), ("sw091b1", False)]
    )
]
np.testing.assert_allclose(m["weights"](rows), [0.25, 0.25, 0.5])
model = m["fit"](rows, "ctx")
np.testing.assert_allclose(m["prob"](model, rows), [0.25] * 3, atol=1e-10)
fore = m["predict"]([m["fit"](rows, "h"), model], rows)
np.testing.assert_allclose(fore[:, 2], [0.4, 0.4, 0.25], atol=1e-10)
np.testing.assert_allclose(
    m["gain"](fore[:, 1], fore[:, 2], rows)[0],
    0.25 * (0.75**2 - 0.6**2) + 0.25 * (0.25**2 - 0.4**2),
)
# An unscored row can move a flag, a different excerpt or reversed direction cannot.
missing = replace(
    rows[0],
    y=None,
    cue=replace(rows[0].cue, z=d.z + 10, ids=(20, 21), bits=(False, False)),
)
move, expect, tail = m["rotation"](rows + [missing], rows, fore[:, 1])
assert (
    move == 1
    and abs(expect - (0.125 * (0.75**2 - 0.6**2) + 0.25 * (0.25**2 - 0.4**2))) < 1e-10
    and 0.45 < tail < 0.55
)
assert m["rotation"](rows, rows, fore[:, 1])[0] == 0
print(
    "OK unequal groups, forecast probabilities and analytic rotation including missing outcomes"
)

assert "report" in m, "need an explicit result including unscored groups"
import io
from contextlib import redirect_stdout

with redirect_stdout(io.StringIO()) as report:
    m["report"]("sample", rows + [missing], [m["fit"](rows, "h"), model])
    m["report"]("absent", [missing], [model, model])
text = report.getvalue()
assert (
    "sample 3/4 Y 1" in text and "absent 0/1 Y 0" in text and "omit sw133+134" in text
)
print("OK reports empty panels and tests group omissions")

from tempfile import TemporaryDirectory

with TemporaryDirectory() as tmp:
    file = Path(tmp) / "short.csv"
    file.write_text(
        "REC,nClicks,Whale,TsTo,ICI1,ICI2,IPI1\nsw091b_,4,1,0,0.1,0.2,0.004\n"
    )
    mark = next(m["readmarks"](Path(tmp), file.name))[0]
    assert mark.g == (100000, 200000, 0)
    assert mark.good(300000) and not m["distinct"]([mark])
print("OK missing terminal field is invalid, never consume the neighbouring IPI column")

checkfile = src.with_name("check.py")
other = runpy.run_path(str(checkfile)) if checkfile.exists() else {}
assert "crop" in other, "require independent reconstruction and prefix truncation"
assert other["crop"]([replace(old, g=old.g + (1, 0, 10)), a, b], 440001) == [
    replace(old, g=old.g + (1,))
]
assert other["crop"]([old, a, b], a.t) == [old, replace(a, g=())]
assert other["similar"]((200000, 300000), (220000, 330000))
assert not other["similar"]((200000, 300000), (220000, 330001))
print("OK independent reader probe, inclusive boundaries and invalid suffix")

assert "refit" in other, "require a separate score and fit"
model2 = other["refit"](rows, "ctx")
np.testing.assert_allclose(model2(rows), [0.25] * 3, atol=1e-9)
assert abs(other["average"](rows, [0.1, 0.4, 0]) - 0.125) < 1e-10
print("OK second fitting path and grouping")

ds = src.with_name("destinations.py")
alt = runpy.run_path(str(ds)) if ds.exists() else {}
assert "bounds" in alt, "require sharp bounds with actual changes of source ID"
Side = alt["Side"]
bounds = alt["bounds"]


def pair(i, one, two):
    return Side("day001_clip", 1, (i, i + 1), 100000, "A", one), Side(
        "day001_clip", 2, (i + 2, i + 3), 110000, "B", two
    )


ex = [pair(1, "A", "A"), pair(5, "B", "B")]
assert bounds(ex, "typed", None)[0] == (2, 0, 2, 2, 0, 0, 0)
assert bounds(ex, "typed", "A")[0] == (1, 0, 1, 2, 0, 0, 0)
forced = [ex[0], pair(9, "A", "A"), ex[1]]
assert bounds(forced, "local", "A")[0] == (2, 1, 2, 3, 1, 1, 0)
assert bounds([ex[0], ex[0]], "local", None)[0] == (2, 2, 2, 0, 2, 2, 2)
limited = [ex[0], (ex[1][0], ex[1][1]._replace(before="C"))]
assert bounds(limited, "typed", None)[0][3] == 0
assert bounds(limited, "local", None)[0][3] == 2
for bad in [
    ex[1][1]._replace(span=109999),
    ex[1][1]._replace(before="A"),
    ex[1][1]._replace(ids=(1, 9)),
]:
    assert not alt["legal"](ex[0][0], bad, "local")
try:
    alt["certificate"](
        np.array([[0, 1], [1, 0]]), np.ones((2, 2), bool), np.array([1, 0])
    )
except AssertionError:
    pass
else:
    raise AssertionError("missed a cheaper assignment")
print(
    "OK forced vs avoidable, distinct locators, illegal edges and false optimum detection"
)

assert "floor_count" in alt, (
    "require a solver-free lower bound even if actual time order is dropped"
)
assert alt["floor_count"](forced, "A") == 1 and alt["floor_count"](ex, "A") == 0
assert alt["floor_count"]([ex[1]], None) == 1

assert "counting" in other, "cross-check label floors by complements"
assert other["counting"](
    [("group", "A", "A"), ("group", "A", "B"), ("second", "C", "C")]
) == {"A": 1, "C": 1}
assert other["counting"]([("group", "A", "A"), ("group", "B", "B")]) == {}
print("OK independent pigeonhole count")
