#!/usr/bin/env python3
"""Checks added after the review of T-2547, so long after the score. None decides anything.
Run with -I: review.py IPI_dataset.xlsx PHOTOS.xlsx GeneticData_byInd.xlsx"""
import collections, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import openpyxl
import names as N

assert N.sha(sys.argv[1]) == N.SHA["ipi"] and N.sha(sys.argv[2]) == N.SHA["pix"], "different file version"
assert N.sha(sys.argv[3]) == "8311bd2328b095054605a8bc30f3512b4fb5318d2ebbfd34bb4b7859f1908fd1", "different file version"
clicks, photos = N.read_clicks(sys.argv[1]), N.read_photos(sys.argv[2])
named, _ = N.join(clicks, photos)
it = openpyxl.load_workbook(sys.argv[3], read_only=True, data_only=True)["IndividualData"].iter_rows(values_only=True)
next(it)
unit = {str(r[0]).split(".")[0]: str(r[2]).strip() for r in it if r[0] is not None}
rng = np.random.default_rng(12)


def test(lab, rows, drop=None, n=5000):
    """the planned score; `drop` leaves whales out as test cases, not as candidates"""
    d = N.Design(rows); v = np.array([r[3] for r in rows])

    def share(who=None):
        a = collections.defaultdict(list)
        for b, o in zip(d.block, d.outcome(v, who)):
            if not np.isnan(o[0]) and not (drop and drop(b)):
                a[b].append(o[0])
        return np.mean([np.mean(x) for x in a.values()])

    obs = share(); null = np.array([share(d.shuffled(rng)) for _ in range(n)])
    use = [o for b, o in zip(d.block, d.outcome(v)) if not np.isnan(o[0]) and not (drop and drop(b))]
    print(f"{lab:46s} dives {len(use):2d} right {obs:.3f} shuffled {np.nanmean(null):.3f} p {(1 + np.sum(null >= obs - 1e-9)) / (n + 1):.4f}",
          dict(sorted(collections.Counter(o[3] for o in use).items())), flush=True)


print("1. Family of each named whale (Social Unit column), by sheet of the interval table")
sheet = collections.defaultdict(set)
for k, (w, _, _) in named.items():
    sheet[k[0]].add(w)
for s in sorted(sheet):
    print(s, {w: unit.get(w, "not listed") for w in sorted(sheet[s])})
print("2. The planned score and its gates: candidates of the whole sheet, then of the whale's own family only")
for lab, c in (("as planned, gate 0.4", .4), ("gate 0.3", .3), ("gate 0.5", .5), ("no gate", 0)):
    rows = N.cases(clicks, named, conc=c)
    test(lab + ", sheet", rows, n=20000 if c == .3 else 5000)
    test(lab + ", own family", [(unit.get(r[1], r[0]),) + tuple(r[1:]) for r in rows], n=20000 if c == .3 else 5000)
print("3. One sheet left out as test cases")
for c in (.4, .3):
    rows = N.cases(clicks, named, conc=c)
    for s in ("A", "F&U", "J", "R"):
        test(f"gate {c}, without sheet {s}", rows, lambda b: b[0] == s, 20000 if s == "J" and c == .4 else 5000)

print("4. How the name is joined to the recording (asked for by @siriusfreak in #2547)")
wb = openpyxl.load_workbook(sys.argv[2], read_only=True, data_only=True).active.iter_rows(values_only=True)
h = list(next(wb))
kinds = collections.Counter()
raw = [dict(zip(h, r)) for r in wb]
for r in raw:
    kinds[str(r["Part"])] += "F" in str(r["Part"]).upper()
print("values of Part that hold an F:", dict(kinds.most_common(12)))
base = {k: v[0] for k, v in named.items()}


def variant(lab, ph, shift=-180):
    keep = N.SHIFT_MIN[2015]; N.SHIFT_MIN[2015] = shift
    nm, _ = N.join(clicks, ph); N.SHIFT_MIN[2015] = keep
    rows = N.cases(clicks, nm); d = N.Design(rows)
    e = [abs(o[2]) for o in d.outcome(np.array([r[3] for r in rows])) if not np.isnan(o[0])]
    print(f"named {len(nm)}, other whale than planned {sum(k in base and base[k] != v[0] for k, v in nm.items())}, middle error {np.median(e):.3f} |", end=" ")
    test(lab, rows, n=20000 if "exactly" in lab else 5000)


def moved(sec):
    out = collections.defaultdict(list)
    for d, x in photos.items():
        for t, w, a in x:
            t2 = t + N.dt.timedelta(seconds=sec if t.year == 2015 and t.month in (2, 3) else 0)
            out[t2.date()].append((t2, w, a))
    return out


variant("as planned", photos)
for m in (-178, -179, -181, -182, -183):
    variant(f"2015 recorder {m} min", photos, m)
for s in (-150, 150):
    variant(f"photographs of Feb and March 2015 {s:+d} s", moved(s))
only = collections.defaultdict(list)
for r in raw:
    if str(r["Part"]).strip().upper() == "F":
        only[r["DateTime"].date()].append((r["DateTime"], str(r["IDN"]), str(r["Adults"])))
variant("only photographs marked exactly F", only)
