"""T-2444. Can previous file histories support a repeat-versus-separate comparison?"""

import sys
from collections import Counter, defaultdict
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from faster_side import decisions, read, wrap


def history(files, t, a, b):
    left = right = joint = False
    for start, tracks in files.items():
        if not 720 < (t - start).total_seconds() < 10800:
            continue
        x, y = ([q for q in tracks if abs(q.peak - r.peak) < 100] for r in (a, b))
        left |= len(x) == 1
        right |= len(y) == 1
        if len(x) != 1 or len(y) != 1:
            continue
        joint = True
        u, v = x[0], y[0]
        if (
            abs(u.peak - v.peak) > 500
            and all(abs(k - v.peak) >= 120 for k in u.traces)
            and all(abs(k - u.peak) >= 120 for k in v.traces)
            and min(u.end, v.end) - max(u.start, v.start) >= 60
            and abs(wrap(u.bearing - v.bearing)) >= 15
        ):
            return "repeat"
    if joint:
        return "unresolved"
    return "separate" if left and right else "missing"


def report(root):
    totals = Counter()
    weeks = defaultdict(set)
    dates = defaultdict(set)
    pairs = defaultdict(set)
    for station, files in read(root, Counter()).items():
        counts = Counter()
        earlier = {}
        for t, tracks in sorted(files.items()):
            for a, b, *_ in decisions(tracks, Counter()):
                tag = history(earlier, t, a, b)
                counts[tag] += 1
                dates[tag].add(t.date())
                pairs[tag].add(
                    (a.file, min(a.number, b.number), max(a.number, b.number))
                )
                weeks[tag].add(t.date() - timedelta(days=t.weekday()))
                counts["decoy"] += int(
                    history(earlier, t - timedelta(days=1), a, b) == "repeat"
                )
            earlier[t] = tracks
        totals.update(counts)
        print(station, dict(counts))
    assert sum(totals.values()) - totals["decoy"] == 239
    support = (
        all(totals[k] >= 30 and len(weeks[k]) >= 10 for k in ("repeat", "separate"))
        and totals["repeat"] > 2 * totals["decoy"]
    )
    print("total", dict(totals))
    for tag in ("repeat", "separate", "unresolved", "missing"):
        print(tag, "dates", len(dates[tag]), "file pairs", len(pairs[tag]))
    print(
        "weeks", {k: len(weeks[k]) for k in ("repeat", "separate")}, "support", support
    )


if __name__ == "__main__":
    report(Path(sys.argv[1]))
