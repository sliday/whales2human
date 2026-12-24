"""Chosen after the score. The same comparison without the days on which two cameras had clocks apart.

T-2531 found the fault in these photographs: clocks about 53 s apart from 3 to 11 February 2010 and about
102 s apart on 18 March 2009. The plan here knew only of 2015. With a window of 60 s the fault can turn
"left together" into "one stayed" and the other way round. The frozen program and its output are unchanged.

  python3 -I clocks.py PHOTOS.xlsx GENETICS.xlsx
"""
import contextlib
import datetime
import importlib.util
import io
import pathlib
import sys

spec = importlib.util.spec_from_file_location("codes", pathlib.Path(__file__).with_name("codes.py"))
codes = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()):      # codes.py prints its own tables when loaded
    spec.loader.exec_module(codes)
cg = codes.cg


def date(day):
    return datetime.date(1899, 12, 30) + datetime.timedelta(days=day)


def bad(case):
    d = date(case["day"])
    return datetime.date(2010, 2, 3) <= d <= datetime.date(2010, 2, 11) or d == datetime.date(2009, 3, 18)


def wide(case):
    d = date(case["day"])
    return (d.year, d.month) in ((2010, 2), (2009, 3)) or d.year == 2015


for name, kinds in (("F only, the frozen rule", ("F",)), ("F, NNF, ESCF", codes.DEEP[:3]), ("nine codes", codes.DEEP)):
    small = cg.main_set(codes.load(sys.argv[1], sys.argv[2], kinds))
    out = [c for c in small if bad(c)]
    print("\n%s: %d cases on the bad days (%d with a calf), %d days" % (
        name, len(out), sum(c["calf"] for c in out), len({c["day"] for c in out})))
    for label, keep in (("all days", lambda c: True), ("without the bad days", lambda c: not bad(c)),
                        ("without Feb 2010, Mar 2009 and 2015", lambda c: not wide(c))):
        g = [c for c in small if keep(c)]
        r = cg.compare(g, "calf", "empty")
        cg.line("  " + label, r)
        print("     by the limit of the plan:", cg.verdict(r), "| two adults:", ", ".join("%s %d of %d = %.0f%%" % (
            t, sum(c["empty"] for c in s), len(s), 100 * sum(c["empty"] for c in s) / len(s)) for t, s in (
            ("calf", [c for c in g if c["n"] == 2 and c["calf"]]), ("no calf", [c for c in g if c["n"] == 2 and not c["calf"]]))))
