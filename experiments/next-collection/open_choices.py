"""T-2551, after the score: two choices that the plan left open, and what each reading gives.

  python3 -I open_choices.py INPUTS

1. Which error of an Azores position must stay within 15 km: both axes together (as scored), or each axis.
2. Which whale of a pair sets the clock: the lower tag number (as scored), or the higher.
Everything else is nextsea.py, unchanged. INPUTS as there. Found by the reviewing agent, who tried one change at a time.
Here also both changes together, and both clocks at once, so that no whale has to come first.
"""
import collections, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nextsea as N


class EachAxis:
    """The module math, but hypot gives the larger of the two. nextsea.load uses hypot for this error only."""
    def __getattr__(self, k):
        return getattr(math, k)

    def hypot(self, a, b):
        return max(a, b)


def turn(data):
    """The same tracks under names that sort the other way round, and the way back to the old names."""
    new = {y: {a: "%04d" % (9999 - i) for i, a in enumerate(sorted(W))} for y, W in data.items()}
    old = {(y, n): a for y, W in new.items() for a, n in W.items()}
    return {y: {new[y][a]: A for a, A in W.items()} for y, W in data.items()}, old


def show(name, rows, base):
    col = N.collect(N.meetings(rows), base)
    v, P, _ = N.decide(col)
    R = [x for x in rows if x["y"] == "A2023"]
    r, _, _, k = N.estimate(R)
    print("%s\n   %s: %s" % (name, v, N.back(P)))
    print("   %d new seasons. Azores 2023: %+.2f on %d days, %s" % (
        sum(y[0] != "M" for y in col), r, k, "counts" if "A2023" in col else "too few days"))
    if "A2023" in col:
        c = col["A2023"]
        print("   its range %+.2f to %+.2f" % (math.tanh(c[1] - 1.96 * c[2]), math.tanh(c[1] + 1.96 * c[2])))
    v, P, _ = N.decide({y: c for y, c in col.items() if y[0] != "A"})
    print("   without the Azores: %s, a new season %+.2f to %+.2f" % (v, math.tanh(P[0] - P[3]), math.tanh(P[0] + P[3])))


for axis in (False, True):
    N.math = EachAxis() if axis else math
    data = N.load(sys.argv[1])
    N.math = math
    limit = "each axis within 15 km" if axis else "both axes together within 15 km"
    turned, old = turn(data)
    one, two = N.steps(data)[0], N.steps(turned)[0]
    base = N.comparison(data)[0]
    show("%s, lower tag number first%s" % (limit, "" if axis else " (AS SCORED)"), one, base)
    show("%s, higher tag number first" % limit, two, N.comparison(turned)[0])
    both = [dict(x) for x in one] + [dict(x, a=old[x["y"], x["b"]], b=old[x["y"], x["a"]], u=x["v"], v=x["u"]) for x in two]
    show("%s, both clocks at once, each day still counts one" % limit, both, base)
