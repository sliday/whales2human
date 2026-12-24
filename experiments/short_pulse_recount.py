"""T-353 separate recount. Decimal clocks, indexed marks and scalar window medians."""
import csv
import sys
from bisect import bisect_left, bisect_right
from collections import Counter
from decimal import Decimal as D, ROUND_CEILING
from functools import lru_cache
from math import degrees, isclose, isfinite
from pathlib import Path
from statistics import mean, median

from scipy.io import loadmat


def load(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return dict(enumerate(csv.DictReader(f), 2))


def signature(row):
    return tuple(D(row[k] or "0").quantize(D(".0000001")) for k in ("TsTo", "ICI1", "ICI2"))


def screen(row):
    pulse = [D(row["IPI"+str(j)] or 0) for j in (1, 2, 3)]
    if all(1 <= v <= 5 for v in pulse) and all(abs(a-b) <= D(".2") for a in pulse for b in pulse):
        return all(v < 2 for v in pulse)


def recount(root, tag, roles, marks, strict=False):
    path, = root.glob(f"sw??_{tag}prh10.mat")
    m = loadmat(path, variable_names=["p", "pitch", "fs"], squeeze_me=True)
    assert m["fs"] == 10
    calls = {i: r for i, r in roles.items() if r["Tag"] == "sw"+tag}
    keys = Counter(map(signature, calls.values()))
    mark_counts, times, starts = Counter(), [], [[], []]
    for r in marks.values():
        if not r["REC"].startswith("sw"+tag):
            continue
        t = D(r["TsTo"])
        starts[int(r["Whale"] != "1")].append(t)
        mark_counts[signature(r), r["Whale"] == "1"] += 1
        key = signature(r)
        times.append((t, key))
        for j in range(1, int(r["nClicks"])):
            t += D(r[f"ICI{j}"])
            times.append((t, key))
    times.sort()
    stamps = [t for t, _ in times]
    for s in starts:
        s.sort()

    @lru_cache(16384)
    def depth(i):
        assert i >= 10
        return max(0., median(m["p"][i-9:i+1].tolist()))

    def travel(i, sign=1):
        return max(abs(depth(i+sign*j)-depth(i)) for j in range(10, 51, 10))

    def state(i):
        t = D(i)/10
        activity = [(bisect_right(s, t)-bisect_right(s, t-10))/3 for s in starts]
        return (depth(i)/5, (depth(i)-depth(i-50))/1.5, (depth(i-50)-depth(i-100))/1.5,
                degrees(median(m["pitch"][i-9:i+1].tolist()))/10, *activity)

    def history(i):
        features = state(i)
        options = []
        for j in range(i-100, max(i-3001, 109), -50):
            diff = sum((a-b)**2 for a, b in zip(features, state(j)))
            if isfinite(diff):
                options.append((diff, -j))
        assert len(options) >= 5
        return median(travel(-j) for _, j in sorted(options)[:5])

    candidates = []
    for num, r in calls.items():
        if r["Whale"] == "1" or r["IDN"] != "0" or float(r["Focal"]) or screen(r) is None:
            continue
        t, a, b = key = signature(r)
        if min(a,b) < D(".015") or a+b > 2 or keys[key] != 1:
            continue
        if mark_counts[key, False] != 1 or mark_counts[key, True]:
            continue
        k = int(((t+a+b+D(".02"))*10).to_integral_value(rounding=ROUND_CEILING))
        window = times[bisect_left(stamps, t-D(".002")):bisect_right(stamps, D(k)/10)]
        # The stricter version also counts the target click itself, so allow one.
        if any(sum(abs(z-u) <= D(".002") for z, owner in window if strict or owner != key)
               > int(strict) for u in (t, t+a, t+a+b)):
            continue
        overlap = any(owner != key for _, owner in window)
        candidates.append((k, num, int(screen(r)), int(overlap)))
    last = -50
    for k, num, flag, overlap in sorted(candidates):
        if k-last < 50:
            continue
        last = k
        h, y = history(k), travel(k)
        old, before = history(k-100), travel(k-100)
        yield (tag, num, k, flag, overlap), (h, travel(k, -1), depth(k)-depth(k-50), y,
            abs(h-y)-abs(.75*h-y), abs(old-before)-abs(.75*old-before))


def check(root, report, tags, roles, marks, strict):
    result = []
    for line in report.read_text(encoding="utf-8-sig").splitlines():
        if line.startswith("case ") and not line.startswith("case tag"):
            _, tag, n, k, flag, overlap, *values = line.split()
            result.append(((tag, int(n), int(k), int(flag), int(overlap)), tuple(map(float, values))))
    found = [pair for t in tags for pair in recount(root, t, roles, marks, strict)]
    if len(result) != len(found) or not found:
        raise ValueError((report.name, len(result), len(found)))
    dates = []
    for (key, vals), (observed, claimed) in zip(found, result, strict=True):
        if key != observed or any(not isclose(x, y, abs_tol=6e-10, rel_tol=0)
                                  for x, y in zip(vals, claimed, strict=True)):
            raise ValueError((key, vals, observed, claimed))
    for t in tags:
        hits = [v for key, v in found if key[0] == t and key[3]]
        if hits:
            dates.append([mean(abs(v[i]*w-v[3]) for v in hits) for i,w in [(0,1),(0,.75),(1,1)]])
    print("verified", len(found), "flags", sum(key[3] for key, _ in found),
          "MAEs", *(round(mean(x), 7) for x in zip(*dates)))
    return {k[1]: k[3] for k, v in found}


def check_links(roles, marks, decisions):
    # Re-find the three disputed calls and the juvenile by all four gaps
    # without fitting or restricting the tag clocks.
    def gaps(r):
        return [D(r[f"ICI{j}"]) for j in range(1, 5)]

    for a, b in [(3550, 3644), (3554, 3648), (2692, 2762), (1333, 1474)]:
        x, y = roles[a], roles[b]
        match = [i for i, r in roles.items() if r["Tag"] == y["Tag"] and int(r["nClicks"]) >= 5
                 and all(abs(u-v) <= D(".001") for u, v in zip(gaps(x), gaps(r)))]
        if match != [b]:
            raise ValueError((a, match))
        for r in (x, y):
            assignments = [m["Whale"] for m in marks.values()
                           if m["REC"][:6] == r["Tag"] and signature(m) == signature(r)]
            if assignments != [r["Whale"]]:
                raise ValueError((a, b, assignments))
        print(a, b, "unique four-gap match", max(abs(u-v)*1000 for u,v in zip(gaps(x), gaps(y))),
              "ms", screen(x), screen(y), "scored flags", decisions.get(a), decisions.get(b))


if __name__ == "__main__":
    folder, dev, later = map(Path, sys.argv[1:4])
    strict = sys.argv[4:] == ["--strict"]
    source = load(folder/"roles.csv")
    marks = load(folder/"dialogues.csv")
    issued = check(folder, dev, "114b 119b 061b 078a 085a 090b".split(), source, marks, strict)
    check(folder, later, ["103a"], source, source, strict)
    check_links(source, marks, issued)
