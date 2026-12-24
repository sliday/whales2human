"""Compare two first-click pulse intervals with a strictly earlier reference. See plan.md."""
import argparse
import csv
import hashlib
import importlib.util
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.dont_write_bytecode = True


def verify(path, expected):
    if hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != expected:
        raise ValueError(f"Changed method input: {path.name}")


def module(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    obj = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj


verify(ROOT / "wearer_join.py", "072d1df5098d46abe1b48eb6a8aeae44e987b2f42b6b4d8d6c8641ea5e41f804")
w = module(ROOT / "wearer_join.py")
U = w.U
GUARD, NEAR = U // 50, U // 100


def earlier(history, a):
    values = [r["ipi"] for r in history if r["end"] + GUARD <= a]
    return w.median(values) if len(values) >= 3 else None


def isolated(marks, t):
    return bisect_right(marks, t + NEAR) - bisect_left(marks, t - NEAR) == 1


def overlap(c, cues, v, t, on, off):
    """Post hoc only. Match T-2616 exactly, including its less strict off boundary."""
    def far(x, ref):
        return x is not None and ref is not None and abs(x-ref) > w.IPI_BAND

    original = [r for r in cues if far(r["ipi"], c["full"])]
    one = v["E"] - w.HORIZON >= on and t < off and any(
        r["start"]+GUARD < t and far(r["first"], earlier(c["history"], r["start"]))
        for r in original)
    return "one" if one else "whole" if original else "other"


def prepare(data):
    deploy = ROOT / "behaviour-labels" / "deployments.csv"
    verify(deploy, "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee")
    verify(ROOT / "wearer-join.sha256", "7b07bddcec0cfb7e74529e5b94ae4e814f022725503e0b8a3ee8a38aa284a4c4")
    with deploy.open(encoding="utf-8", newline="") as f:
        bounds = {"sw"+r["tag"][-4:]: (int(r["on_whale_s"])*U, int(r["off_whale_s"])*U)
                  for r in csv.DictReader(f)}
    rows = w.load(data, w.manifest())
    dates = w.tag_dates(rows)
    if None in dates.values() or any(r["date"] and dates[r["tag"]] != r["date"] for r in rows):
        raise ValueError("Unresolved date")
    flags = w.flag_duplicates(rows, dates)
    ivs, _, ctx, _ = w.build(rows, dates, flags)
    with (data / w.S19A).open(encoding="utf-8-sig", newline="") as f:
        for r, raw in zip(rows, csv.DictReader(f), strict=True):
            r["first"] = w.row_ipi([raw["IPI1"]])
    pool = defaultdict(list)
    for tag, c in ctx.items():
        on, off = bounds[tag]
        c["marks"] = sorted(x for r in c["group"] for x in r["clicks"])
        c["full"] = w.wearer_ipi_ref(c["group"], flags)
        c["other"] = [r for r in c["group"] if r["focal"] == 0]
        c["history"] = [r for r in c["group"] if r["focal"] == 1 and r["line"] not in flags
                        and r["complete"] and r["ipi"] is not None and r["start"] >= on]
        vals = [r["ipi"] for r in c["history"] if r["end"] + GUARD < off]
        if len(vals) >= 3:
            pool[dates[tag]].append(w.median(vals))
    donors = {day: w.median(values) for day, values in pool.items()}
    cases = []
    for v in ivs:
        if not v["event"]:
            continue
        tag = v["tag"]
        c = ctx[tag]
        on, off = bounds[tag]
        b = rows[v["target"] - 2]
        t = b["start"]
        cues = [r for r in c["other"] if t - U < r["start"] <= t]
        if not cues:
            continue
        pair = dict(day=dates[tag], tag=tag, b=b["line"], a=tuple(r["line"] for r in cues))
        pair["overlap"] = overlap(c, cues, v, t, on, off)
        cases.append(pair)
        if len(cues) != 1:
            pair["status"] = "multiple"
            continue
        a = cues[0]
        prior = earlier(c["history"], a["start"])
        if v["E"] - w.HORIZON < on or t + GUARD >= off:
            pair["status"] = "attachment"
        elif a["start"] + GUARD >= t:
            pair["status"] = "late"
        elif prior is None:
            pair["status"] = "history"
        elif a["first"] is None:
            pair["status"] = "missing_A"
        elif b["first"] is None:
            pair["status"] = "missing_B"
        else:
            pair.update(status="scored", x=a["first"], y=b["first"], ref=prior,
                        clean=all(isolated(c["marks"], r["start"]) for r in (a, b)))
    baseline = len(flags), len(ivs), sum(v["event"] for v in ivs), len(cases)
    if baseline != (457, 1002, 959, 262):
        raise ValueError(f"Check T-737 counts {baseline}")
    print("flags intervals starts cued", *baseline)
    print("exclusions and scored", dict(Counter(p["status"] for p in cases)))
    return cases, donors, sorted(set(dates.values())), ctx["sw061b"]


def rank(x, y):
    """Credit for the second label when higher wins. Doubled to keep ties exact."""
    return int(y > x) + int(y >= x)


def decision(x, y, reference):
    return rank(-abs(x-reference), -abs(y-reference))


def band(x, y, ref):
    a, b = abs(x-ref) <= w.IPI_BAND, abs(y-ref) <= w.IPI_BAND
    return "both" if a and b else "A" if a else "B" if b else "neither"


def choices(p, generic):
    x, y, ref = p["x"], p["y"], p["ref"]
    return decision(x, y, ref), decision(x, y, generic), rank(x, y)


def summarize(pairs, donors, omit=None, verbose=False):
    by_day = defaultdict(list)
    for p in pairs:
        if p["day"] != omit:
            by_day[p["day"]].append(p)
    daily = []
    scores = []
    for day, group in sorted(by_day.items()):
        generic = w.median([v for d, v in donors.items() if d != day and d != omit])
        local = [choices(p, generic) for p in group]
        scores.extend(local)
        totals = [Fraction(sum(c), 2) for c in zip(*local)]
        daily.append([z/len(group) for z in totals])
        if verbose:
            print(day, len(group), *(float(v) for v in totals))
            for p, s in zip(group, local):
                p["scores"] = s
    own, generic, larger = map(mean, zip(*daily))
    gain = own - max(Fraction(1, 2), generic, larger)
    if verbose:
        print("pooled", len(scores), *(sum(c)/2 for c in zip(*scores)))
        print("wins ties losses", [tuple(c.count(k) for k in (2, 1, 0)) for c in zip(*scores)])
        for i, name in enumerate(("generic", "larger"), 1):
            print("prior better / equal / worse vs", name,
                  *(sum(rank(s[i], s[0]) == j for s in scores) for j in (2, 1, 0)))
        print("inside band", dict(Counter(band(p["x"], p["y"], p["ref"]) for p in pairs)))
    print(omit or "all", len(scores), len(daily),
          *(f"{float(v):.6f}" for v in (own, generic, larger, gain)))
    return gain


def audit(cases, donors, dates, details):
    pairs = [p for p in cases if p["status"] == "scored"]
    print("day pairs prior generic larger (credits)")
    gain = summarize(pairs, donors, verbose=True)
    print("omit pairs days prior generic larger gain (date means)")
    drops = [summarize(pairs, donors, d) for d in dates]
    print("isolated openings")
    summarize([p for p in pairs if p["clean"]], donors)
    print("without skip tags")
    summarize([p for p in pairs if p["tag"] not in ("sw078c", "sw091a")], donors)
    rich = sum(n >= 5 for n in Counter(p["day"] for p in pairs).values())
    print("dates with >=5 pairs", rich)
    print("verdict", "unresolved" if len(pairs) < 60 or rich < 6 else
          "pass" if gain >= Fraction(1, 10) and min(drops) > 0 else "retire margin")
    lines = []
    for p in sorted(cases, key=lambda p: p["b"]):
        row = [p["day"], p["tag"], ",".join(map(str, p["a"])), p["b"], p["status"]]
        if "scores" in p:
            row.extend([*p["scores"], int(p["clean"]), band(p["x"], p["y"], p["ref"])])
        lines.append(" ".join(map(str, row)))
    if details:
        print("date tag cue(s) target status [doubled prior generic larger isolated band]")
        print(*lines, sep="\n")
    print("case ledger", hashlib.sha256("\n".join(lines).encode()).hexdigest())


def challenges(cases, donors, details):
    """Two descriptive checks added after the first result, see checks.md."""
    pairs = [p for p in cases if p["status"] == "scored"]
    sizes = Counter(p["day"] for p in pairs)
    mid = sorted({(p["x"]+p["y"])/2 for p in pairs})
    refs = [mid[0]-1, *mid, mid[-1]+1] + [(a+b)/2 for a, b in zip(mid, mid[1:])]
    best = max(sum(Fraction(decision(p["x"], p["y"], ref), 2*sizes[p["day"]])
                   for p in pairs) / len(sizes) for ref in refs)
    print("post hoc, references and best fixed score", len(refs), f"{float(best):.6f}")
    print("dates with >=5 pairs only")
    summarize([p for p in pairs if sizes[p["day"]] >= 5], donors)
    keep = [p for p in cases if p["overlap"] == "one"]
    n = sum(p["overlap"] != "other" for p in cases)
    if (n, len(keep)) != (159, 120):
        raise ValueError("Check T-2616 overlap")
    print("T-2616 whole, one, retention", n, len(keep), dict(Counter(p["status"] for p in keep)))
    print("inside band among retained",
          dict(Counter(band(p["x"], p["y"], p["ref"]) for p in keep if "scores" in p)))
    if details:
        print("T-2616 one-click target lines", *sorted(p["b"] for p in keep))


def test():
    x, y, ref = map(Fraction, ("2.8", "3.1", "3"))
    assert decision(x, y, ref) == 2 and decision(y, x, ref) == 0
    assert decision(x, 2*ref-x, ref) == 1 and rank(x, x) == 1
    assert band(x, y, ref) == "B" and band(y, x, ref) == "A"
    for a in (x, y, ref):
        for b in (x, y, ref):
            assert decision(a, b, ref) + decision(b, a, ref) == 2
    assert w.row_ipi([""]) is None and w.row_ipi(["0", "20"]) is None
    history = [dict(end=U-GUARD, ipi=z) for z in (x, y, ref)]
    assert earlier(history, U-1) is None and earlier(history, U) == ref
    history.extend(dict(end=t, ipi=x) for t in (U-GUARD+1, U, U+GUARD))
    assert earlier(history, U) == ref
    start = w.HORIZON + U
    cue = dict(ipi=x, first=x, start=start)
    c = dict(history=history[:3], full=ref)
    v = dict(E=w.HORIZON)
    assert overlap(c, [cue], v, start+GUARD, 0, start+U) == "whole"
    assert overlap(c, [cue], v, start+GUARD+1, 0, start+U) == "one"
    assert overlap(c, [cue], v, start+2*GUARD, 0, start+2*GUARD) == "whole"
    assert not isolated([-NEAR, 0], 0) and not isolated([0, NEAR], 0)
    assert not isolated([0, 0], 0) and isolated([0, NEAR+1], 0)
    print("table tests passed")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("data", type=Path, nargs="?")
    ap.add_argument("--details", action="store_true")
    ap.add_argument("--table-only", action="store_true")
    ap.add_argument("--test", action="store_true")
    args = ap.parse_args()
    if args.test:
        test()
    if args.data:
        cases, donors, dates, tag = prepare(args.data)
        audit(cases, donors, dates, args.details)
        challenges(cases, donors, args.details)
    elif not args.test:
        ap.error("supply the data directory or --test")
    if not args.table_only:
        stereo = module(HERE / "stereo.py")
        if args.test:
            stereo.test()
        if args.data:
            stereo.audit(args.data, cases, tag, isolated, rank, args.details)
