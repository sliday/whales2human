"""T-1045. Standard-library recount. Positive saving means a better break forecast."""
import csv
from collections import Counter, defaultdict
from itertools import product
from math import prod
from pathlib import Path
from random import Random
from statistics import mean
import sys


def group(rows, field="date"):
    groups = defaultdict(list)
    for r in rows:
        groups[r[field]].append(r)
    return groups


def interval(values):
    if len(values) < 2:
        return "one date"
    rng = Random(1045)
    draws = sorted(sum(rng.choices(values, k=len(values)))/len(values) for _ in range(10000))
    omit = [(sum(values)-x)/(len(values)-1) for x in values]
    return (f"95% [{draws[249]:.6f},{draws[9749]:.6f}] "
            f"omit [{min(omit):.6f},{max(omit):.6f}]")


def correction(r, rule):
    if rule == "loose":
        return r["first"] or r["gap"]
    if rule != "raw" and r["repair"] == "restored" and (rule == "restored" or r[rule]):
        return r["first"]
    return r["gap"]


def event(r, rule):
    return int(10*abs(correction(r, rule)-r["m"]) > r["m"])


def loss(r, rule, cue):
    return (r["base"] + (r[cue] if cue else 0) - 10*event(r, rule))**2


def gain(r, rule):
    return loss(r, rule, "")-loss(r, rule, "flag")


def rotation(rows, rule):
    # Rotate A alarms over scored queries within each file. Compute with integer scores.
    # Multiplying by the product of date counts preserves exact ties.
    counts = Counter(r["date"] for r in rows)
    weight = prod(counts.values())
    gains = []
    for file in group(rows, "file").values():
        scale = weight//counts[file[0]["date"]]
        a = [r["flag"] for r in file]
        b = [20*event(r, rule)-2*r["base"]-1 for r in file]
        gains.append([scale*sum(x*y for x, y in zip(a[j:]+a[:j], b)) for j in range(len(a))])
    real = sum(x[0] for x in gains)
    n = prod(map(len, gains))
    if n <= 10000:
        return sum(sum(p) >= real for p in product(*gains)), n
    rng = Random(1045)
    return 1+sum(sum(rng.choice(g) for g in gains) >= real for _ in range(9999)), 10000


def forecast(pairs):
    rows = [r for r in pairs if r["status"] == "ok"]
    dates = group(rows)
    print("Forecasts", len(pairs), dict(Counter(r["status"] for r in pairs)),
          "scored dates", len(dates), ">=10", sum(len(v) >= 10 for v in dates.values()))
    if not rows:
        return
    print("Rule | breaks flagged, other | baseline A B level | saving | uncertainty | rotation tail")
    for rule in ["raw", "confirm", "restored", "loose", "tight", "physical"]:
        breaks = [f"{sum(event(r, rule) for r in rows if r['flag']==f)}/"
                  f"{sum(r['flag']==f for r in rows)}" for f in [1, 0]]
        scores = [mean(mean(loss(r, rule, key) for r in v) for v in dates.values())/100
                  for key in ["", "flag", "own", "loud"]]
        values = [mean(gain(r, rule) for r in v)/100 for v in dates.values()]
        print(rule, *breaks, *(f"{s:.6f}" for s in scores), f"{mean(values):+.6f}",
              interval(values), rotation(rows, rule))
    for rule in ["raw", "confirm"]:
        bounds = [mean(mean(gain(r, rule) if r["status"] == "ok" else
                            (20*y-2*r["base"]-1)*r["flag"] for r in v)
                       for v in group(pairs).values())/100 for y in (0, 1)]
        print(rule, "all-issued bounds", *[f"{s:+.6f}" for s in bounds])
    stable = [r for r in rows if r["stable"]]
    if stable:
        print("Steady and ordered", len(stable), "confirmed saving",
              mean(mean(gain(r, "confirm") for r in v) for v in group(stable).values())/100)
    delta = [mean(gain(r, "confirm")-gain(r, "raw") for r in v)/100 for v in dates.values()]
    print("Saving change", f"{mean(delta):+.6f}", interval(delta))


def frequency(pauses, n):
    if not pauses:
        print("No pauses among", n)
        return
    restored = [r for r in pauses if r["repair"] == "restored"]
    hits = [r for r in restored if r["confirm"]]
    days = group(pauses)
    print("Pauses", len(pauses), "/", n, dict(Counter(r["repair"] for r in pauses)),
          "on", len(days), "dates")
    print("Loose vs shifted", sum(bool(r["triples"]) for r in pauses), "/", len(pauses),
          sum(r["shifted"] for r in pauses), "/", 4*len(pauses))
    print("Restored / aligned / supported / dates / decoys / tight / physical / A suppressor",
          len(restored), sum(bool(r["align"]) for r in restored), len(hits),
          len(group(hits)), sum(r["false"] for r in restored), "/", 20*len(restored),
          sum(r["tight"] for r in hits), sum(r["physical"] for r in hits),
          sum(r["byA"] for r in restored), sum(r["byA"] for r in hits))
    for rule in ["restored", "confirm", "loose"]:
        print(rule, "back within 10%", sum(1-event(r, rule) for r in pauses),
              "below 1.6", sum(5*correction(r, rule) < 8*r["m"] for r in pauses))
    for key in ["restored", "confirm", "excess"]:
        def value(r):
            if key == "restored":
                return int(r["repair"] == "restored")
            return int(bool(r["confirm"])) - ((r["false"] or 0)/20 if key == "excess" else 0)
        values = [mean(value(r) for r in v) for v in days.values()]
        print(key, "per date", f"{mean(values):.6f}", interval(values))


def summary(files, trials, controls):
    print("Files, dates, minutes", len(files), len(group(files)),
          10*len(files)-5*sum(r["file"] == "2023-12-19--22-00-00" for r in files))
    print({k: sum(r[k] for r in files) for k in list(files[0])[3:-1]})
    pauses = [r for r in trials if r["repair"]]
    assert len(pauses) == sum(f["pauses"] for f in files)
    pairs = [r for r in trials if r["a"] != ""]
    frequency(pauses, sum(r["ok"] for r in files))
    print("Paired subset")
    frequency([r for r in pairs if r["repair"]], sum(r["status"] == "ok" for r in pairs))
    forecast(pairs)
    print("Hidden controls", len(controls),
          {k: sum(bool(r[k]) for r in controls) for k in
           ("skip", "exact", "wrong", "erased", "align", "confirm", "tight")},
          "decoys", sum(r["false"] for r in controls), "/", 20*len(controls))
    print("date files returns pauses restored supported pairs scored flagged "
          "breaks_before after saving_before after")
    for date, fs in group(files).items():
        cases = [r for r in pauses if r["date"] == date]
        all_pairs = [r for r in pairs if r["date"] == date]
        ok = [r for r in all_pairs if r["status"] == "ok"]
        print(date, len(fs), sum(f["ok"] for f in fs), len(cases),
              sum(r["repair"] == "restored" for r in cases), sum(bool(r["confirm"]) for r in cases),
              len(all_pairs), len(ok), sum(r["flag"] for r in ok),
              *(sum(event(r, k) for r in ok) for k in ("raw", "confirm")),
              *(f"{mean(gain(r,k) for r in ok)/100:+.6f}" if ok else "-"
                for k in ("raw", "confirm")))


def read(root, kind):
    with (root/("missed-"+kind+".csv")).open(newline="") as f:
        for r in csv.DictReader(f):
            yield {k: int(v) if v.isdecimal() else v for k, v in r.items()} | {"date": r["file"][:10]}


def audit(root, files, trials, controls):
    """Validate the denominators and reconstruct corroborations from individual probes."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from missed_inputs import DEV, OLD, manifest

    expected = {("dev" if n in DEV else "old" if n in OLD else "new", n[:-5], side)
                for n in manifest() for side in "AB"}

    def key(r):
        return r["sample"], r["file"], r["view"]

    assert len(files) == len(expected) and {key(f) for f in files} == expected
    for table in (trials, controls):
        assert all(key(r) in expected for r in table)
        assert len({(key(r), r["t"]) for r in table}) == len(table)
    paired = Counter(key(r) for r in trials if r["a"] != "")
    pauses = Counter(key(r) for r in trials if r["repair"])
    for f in files:
        assert f["extensions"] == f["short"]+f["edge"]+f["regular"]
        assert f["regular"] == f["missing"]+f["early"]+f["order"]+f["ok"]
        assert f["regular"] == paired[key(f)]+f["noA"]+f["reuse"]+f["overlap"]
        assert f["pauses"] == pauses[key(f)] <= f["ok"]
    probes = defaultdict(list)
    with (root/"missed-witnesses.csv").open(newline="") as f:
        for w in csv.DictReader(f):
            offsets = set(map(int, w["false_ms"].split()))
            assert len(offsets) == int(w["false"])
            assert all(60 <= abs(d) <= 150 and d % 10 == 0 for d in offsets)
            probes[key(w), int(w["t"])].append(w)
    for r in trials:
        assert bool(r["repair"]) == (r["status"] == "ok" and 5*r["gap"] >= 8*r["m"])
        if not r["triples"]:
            assert r["repair"] != "restored"
            continue
        ws = probes.pop((key(r), r["t"]))
        labels = ("C", "B1", "B2", "B3") if r["view"] == "A" else ("C", "A1", "A2", "A3")
        assert len(ws) == 4 and {w["mic"] for w in ws} == set(labels)
        assert all(int(w["tri"].split()[0]) == r["t"]+r["first"] for w in ws)
        if r["repair"] == "restored":
            assert r["triples"] == 1 and r["mic"] in (1, 2, 3)
            confirmed = [w for w in ws if w["hit"]]
            assert all(w["hit"] == w["near"] and not w["veto"] for w in confirmed)
            assert r["confirm"] == len(confirmed)
            assert r["align"] == sum(w["alignments"] == "1" for w in ws)
            assert r["false"] == len({d for w in ws for d in w["false_ms"].split()})
            assert r["physical"] == any(w["fits"] == "111111" for w in confirmed)
    assert not probes


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O to enable all checks")
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
    tables = [list(read(root, k)) for k in ("files", "trials", "controls")]
    audit(root, *tables)
    for sample, view in [("dev", "A"), ("old", "A"), ("new", "A"), ("new", "B")]:
        print("\n", sample, view)
        summary(*([r for r in table if r["sample"] == sample and r["view"] == view]
                  for table in tables))
    first = {n[:-5] for n in Path(__file__).with_name("missed-click-sample.txt").read_text().split()[:5]}
    shared = {r["file"] for r in tables[0] if r["sample"] == "new" and
              r["date"] >= "2023-12" and r["file"].endswith("--22-00-00")}
    other = {"2023-11-30--04-10-00", "2023-12-03--02-20-00", "2023-12-10--08-30-00",
             "2023-12-14--01-10-00", "2023-12-28--17-10-00", "2024-01-08--17-00-00"}
    assert len(shared) == 25 and len(shared | other) == 31
    for label, omit, by_date in [("#411", shared, False), ("#411", shared, True),
                                 ("early run", first, False), ("early run", first, True),
                                 ("#411 and #1064", shared | other, False)]:
        print("\nExclude", label, "dates" if by_date else "files")
        dates = {n[:10] for n in omit} if by_date else set()
        summary(*([r for r in table if r["sample"] == "new" and r["view"] == "A"
                   and r["file"] not in omit and r["date"] not in dates] for table in tables))
