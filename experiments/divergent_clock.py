"""T02. Does a delay from A beat B's own clock where the two disagree? Follows divergent-clock-plan.md."""
import argparse
from bisect import bisect_right
from collections import defaultdict
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from recipient_clock import Call, DEV, Q, S, TEST, compare, read_data

LO, HI = 10*Q, 14*Q  # the #359 delayed window after A's end
MARGIN = S//2


def classes(calls):
    """compare() rows for matched cases, each with B's own-clock class."""
    rows = iter(compare(calls))
    for b in sorted({c.b for c in calls}):
        times = [c.start for c in calls if c.b == b]
        for a in (c for c in calls if c.b != b):
            row = next(rows)
            assert row[0] == a.row and row[1] == b
            if "age" not in row[7]:
                continue
            j = bisect_right(times, a.end)-1
            if j < 1:
                yield "no interval", row, None
                continue
            p = 2*times[j]-times[j-1]-a.end
            yield ("agree" if LO < p <= HI else "early" if p <= LO-MARGIN
                   else "late" if p > HI+MARGIN else "near"), row, p
    assert next(rows, None) is None


def tally(groups):
    out = defaultdict(lambda: [0, 0, 0.0])
    for (day, _), calls in groups.items():
        for cls, row, p in classes(calls):
            keys = [(cls, day)]
            if cls in ("early", "late"):
                keys.append(("disagree", day))
            if cls == "early":
                # Post hoc, not in the plan.
                keys.append(("early-overdue" if p <= 0 else "early-ahead", day))
            if cls == "late" or cls == "early" and p > 0:
                keys.append(("disagree-not-overdue", day))
            for key in keys:
                t = out[key]
                t[0] += 1
                t[1] += row[5][0]
                t[2] += row[7]["age"][0]
    return out


def synthetic():
    starts = [0]
    for delta in range(4, 21, 2):
        starts.append(starts[-1]+delta*S)
    a = [Call(t, t+S, 0, 2*i+1) for i, t in enumerate(starts)]
    reply = [Q]+[c.end+13*Q for c in a[:-1]]
    calls = sorted(a+[Call(t, t+S, 1, 2*i+2) for i, t in enumerate(reply)])
    rows = [(cls, row) for cls, row, _ in classes(calls) if row[1] == 1]
    n = sum(cls in ("early", "late") for cls, _ in rows)
    obs = sum(row[5][0] for cls, row in rows if cls in ("early", "late"))
    ref = sum(row[7]["age"][0] for cls, row in rows if cls in ("early", "late"))
    assert n >= 5 and obs >= 1.25*ref + 1, (n, obs, ref)
    print(f"synthetic, B triggered after A while A slows: disagree {n} cases, {obs:.0f} observed vs {ref:.2f}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    synthetic()
    out = tally(read_data(p.parse_args().root))
    print("pool class date cases observed expected ratio")
    for title, dates in (("dev", tuple(DEV.values())), ("transfer", TEST)):
        for cls in ("agree", "disagree", "early", "late", "near", "no interval", "early-overdue", "early-ahead",
                    "disagree-not-overdue"):
            n, obs, ref = (sum(out[cls, d][i] for d in dates) for i in range(3))
            print(title, cls.replace(" ", "-"), "all", n, f"{obs:.0f} {ref:.3f} {obs/ref if ref else float('nan'):.3f}")
            if cls in ("disagree", "early-overdue"):
                for d in dates:
                    n, obs, ref = out[cls, d]
                    print(title, cls, d, n, f"{obs:.0f} {ref:.3f} {obs/ref if ref else float('nan'):.3f}")
