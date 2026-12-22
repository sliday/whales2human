"""Descriptive eligibility only. Results never count forward starts."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
import json
import runpy
import sys

reader = runpy.run_path(str(Path(__file__).with_name("category_source.py")))


def age(times, t):
    ix = bisect_right(times, t)
    return bisect_left([2, 4, 8, 30], t - times[ix-1]) if ix else 4


def space(rows):
    # Work in each device clock independently. Reserve first, no backfilling.
    last = {}
    keep = set()
    for b, t, i in sorted(rows):
        if b not in last or t - last[b] > 34:
            last[b] = t
            keep.add(i)
    return keep


def frame(root):
    calls, marks, disputed, valid = reader["selection"](root, Decimal, history=True)
    by_row = {x.idx:x for v in marks.values() for x in v}
    stamps = {i:by_row[j].end + Decimal(".4") for i, j in calls}
    assert len(stamps) == len(calls) == 116
    reserved = space([(b, stamps[i], i) for (i, j), (a, b, _, _) in calls.items()])
    output = []
    for (i, j), (a, b, rhythm, c) in calls.items():
        t = stamps[i]
        assert by_row[j].tag == b and by_row[j].other
        starts = [x.start for x in valid[b]]
        recent = age(starts, t)
        dispute = any(x.idx in disputed and (t-30 <= x.start <= t or t-30 <= x.end <= t)
                      for x in marks[b])
        span = starts[0] <= t-30 and t+4 <= valid[b][-1].end
        output.append(dict(tags=(a,b), rhythm=rhythm, label=c, age=recent, t=t, row=i,
                           spaced=i in reserved, covered=span, conflict=dispute))
    return sorted(output, key=lambda x:(x["t"], x["row"]))


def design(rows, fields):
    totals = defaultdict(Counter)
    waiting = defaultdict(Counter)
    paired = Counter()
    for row in rows:
        key = tuple(row[k] for k in fields)
        label = row["label"]
        totals[key][label] += 1
        other = "a" if label == "i" else "i"
        if waiting[key][other]:
            waiting[key][other] -= 1
            paired[key] += 1
        else:
            waiting[key][label] += 1
    cells = []
    for key, block in sorted(totals.items()):
        a, i = block["a"], block["i"]
        assert paired[key] == min(a, i)
        if a and i:
            cells.append(dict(day=key[0][0][:3], a=a, i=i))
    return dict(n=len(rows), outside=sum(not r["covered"] for r in rows),
                disputed=sum(r["conflict"] for r in rows), blocks=len(totals),
                mixed=sum(v["a"]+v["i"] for v in cells), pairs=sum(paired.values()),
                cells=cells)


def run(root):
    all_rows = frame(root)
    for name in ("all", "spaced", "strict", "spaced_strict"):
        rows = [r for r in all_rows if ("spaced" not in name or r["spaced"])
                and ("strict" not in name or r["covered"] and not r["conflict"])]
        for fields in (["tags"], ["tags", "age"], ["tags", "rhythm"], ["tags", "rhythm", "age"]):
            answer = design(rows, fields)
            print(json.dumps(dict(rule=name, fields=fields, **answer), allow_nan=False))


def test():
    assert space([("A", 0, 1), ("B", 2, 2), ("A", 34, 3), ("A", 35, 4)]) == {1,2,4}
    times = [-1, 0, 50]
    assert [age(times,t) for t in (0,2,4,8,30,31,50)] == [0,0,1,2,3,4,0]
    assert age([], 10) == 4 and age(times,-2) == 4
    rows = [dict(tags=("abc", "def"), label=c, conflict=False, covered=True) for c in "aiiaaa"]
    assert design(rows, ["tags"])["pairs"] == 2
    print("Clock boundaries and disjoint pair count passed")


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit("Require assertions and --test or a data folder")
    if sys.argv[1] == "--test":
        test()
    else:
        run(Path(sys.argv[1]))
