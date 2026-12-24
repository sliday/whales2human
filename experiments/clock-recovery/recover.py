"""Can a new onset predict recovery beyond the recipient's own prefix?"""

import csv
import hashlib
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from decimal import Decimal
from heapq import nsmallest
from itertools import accumulate
from pathlib import Path
from statistics import mean, median

EARLY = ["106a", "114b", "119a", "061b", "078a", "085a", "090a"]
LATE = ["091b", "097a", "100b", "115b", "133b", "134a"]
LO, HI = 20000, 600000


@dataclass(frozen=True)
class Call:
    i: int
    rec: str
    role: int
    t: int
    gaps: tuple

    @property
    def tag(self):
        return self.rec[2:6]

    @property
    def group(self):
        if self.tag in ("078a", "085a"):
            return "078+085"
        if self.tag in ("133b", "134a"):
            return "133+134"
        return self.tag


def screen(c, scene):
    if len(c.gaps) < 3:
        return "missing4"
    if not all(LO <= v <= HI for v in c.gaps[:3]):
        return "invalid4"
    t3 = c.t + sum(c.gaps[:2])
    t4 = t3 + c.gaps[2]
    starts = []
    contact = False
    for other in scene:
        if other.i == c.i or other.t > t4:
            continue
        if other.role == c.role:
            if c.t <= other.t:
                return "same"
            continue
        if t3 <= other.t:
            starts.append(other.t)
        for tick in accumulate(other.gaps, initial=other.t):
            if tick > t4:
                break
            if tick >= t4 - 5000:
                contact = True
                break
    if not starts:
        return "control", contact
    if len(starts) == 1 and t3 + 5000 < starts[0] < t4 - 5000:
        return "entry", contact
    return "ambiguous"


def us(v):
    return round(Decimal(v) * 1000000)


def parse(i, row):
    gaps = []
    for k in range(1, int(row["nClicks"])):
        raw = row.get(f"ICI{k}")
        if not raw or (v := us(raw)) <= 0:
            break
        gaps.append(v)
    return Call(i, row["REC"], int(row["Whale"]), us(row["TsTo"]), tuple(gaps))


def sources(folder):
    paths = []
    for name, item in zip(
        ("dialogues.csv", "retag.csv"),
        Path(__file__).with_name("inputs.tsv").read_text().splitlines(),
        strict=True,
    ):
        h, n, _ = item.split("\t")
        p = Path(folder) / name
        if name != n or hashlib.sha256(p.read_bytes()).hexdigest() != h:
            raise ValueError(name)
        paths.append(p)
    return paths


def load(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = [
            parse(i, row)
            for i, row in enumerate(csv.DictReader(f), 2)
            if row["REC"][2:6] in EARLY + LATE
        ]
    if any(c.role <= 0 for c in rows):
        raise ValueError("unknown role")
    return rows


def bank(calls, group, earlier):
    return [
        (*m.gaps[:4], m.i)
        for m in calls
        if m.group != group
        and (not earlier or m.tag in EARLY)
        and len(m.gaps) >= 4
        and all(LO <= v <= HI for v in m.gaps[:4])
    ]


def predict(c, library):
    if len(library) < 21:
        return None
    a, b, x = c.gaps[:3]
    pool = [(abs(a - u) + abs(b - v), i, s, t) for u, v, s, t, i in library]
    before = nsmallest(21, pool)
    after = nsmallest(21, ((k + abs(x - s), i, t) for k, i, s, t in pool))
    return (
        median(z[2] for z in before),
        median(z[3] for z in before),
        median(z[2] for z in after),
    )


def template(c, calls, earlier=False, cache=None):
    if cache is None:
        cache = {}
    key = (c.group, earlier)
    if key not in cache:
        cache[key] = bank(calls, c.group, earlier)
    return predict(c, cache[key])


@dataclass(frozen=True)
class Issue:
    c: Call
    arm: str
    contact: bool
    X: int
    Y: int
    H: int

    @property
    def d(self):
        return self.c.gaps[2] - self.X

    def guesses(self, d=None):
        change = (self.d if d is None else d) / 2
        return tuple(
            min(HI, max(LO, v))
            for v in (
                self.H,
                self.H - change,
                self.H + change,
                self.Y,
                self.Y - self.d,
                self.c.gaps[2],
            )
        )


def follow(c):
    if len(c.gaps) < 4:
        return "absent"
    y = c.gaps[3]
    return y if LO <= y <= HI else "invalid"


def edges(issues):
    controls = defaultdict(list)
    for c in issues:
        if c.arm == "control" and abs(c.d) >= 5000:
            controls[c.c.rec, c.c.role].append(c)
    for a in issues:
        if a.arm != "entry" or abs(a.d) < 5000:
            continue
        for b in controls[a.c.rec, a.c.role]:
            if a.d * b.d <= 0 or abs(a.d - b.d) > 15000:
                continue
            gaps = [abs(u - v) for u, v in zip(a.c.gaps[:3], b.c.gaps[:3], strict=True)]
            if max(gaps) <= 30000:
                yield (
                    (sum(gaps) + abs(a.d - b.d), abs(a.c.t - b.c.t), a.c.i, b.c.i),
                    a,
                    b,
                )


def pair(issues):
    seen = set()
    pairs = []
    for _, a, b in sorted(edges(issues)):
        if a.c.i not in seen and b.c.i not in seen:
            seen.update([a.c.i, b.c.i])
            pairs.append((a, b))
    return pairs


def build(calls, earlier=False):
    scenes = defaultdict(list)
    cache = {}
    counts = Counter()
    issues = []
    for c in calls:
        if not earlier or c.tag in LATE:
            scenes[c.rec].append(c)
    for scene in scenes.values():
        for c in scene:
            prefix = replace(c, gaps=c.gaps[:3])
            kind = screen(prefix, scene)
            if isinstance(kind, str):
                counts[kind] += 1
                continue
            estimates = template(prefix, calls, earlier, cache)
            if estimates is None:
                counts["unsupported"] += 1
                continue
            counts[kind[0]] += 1
            issues.append(Issue(prefix, *kind, *estimates))
    return issues, counts


def mean_group(items):
    cells = defaultdict(list)
    for g, v in items:
        cells[g].append(v)
    return mean(mean(cell) for cell in cells.values())


def averages(rows, fn):
    return mean_group((q.c.group, fn(q)) for q in rows)


def errors(q, y, d=None):
    return tuple(abs(k - y) / 1000 for k in q.guesses(d))


def gain(q, y, d=None):
    e = errors(q, y, d)
    return e[0] - e[1]


def recovered(q, y):
    return abs(q.d + y - q.Y) < abs(q.d)


def losses(rows, ys):
    return tuple(
        averages(rows, lambda q, k=k: errors(q, ys[q.c.i])[k]) for k in range(6)
    )


def contrast(pairs, ys):
    if not pairs:
        return {}
    a, b = zip(*pairs)

    def delta(fn):
        return mean_group(
            (x.c.group, fn(x, ys[x.c.i]) - fn(y, ys[y.c.i])) for x, y in pairs
        )

    def shared(x, y):
        d = (x.d + y.d) / 2
        return gain(x, ys[x.c.i], d) - gain(y, ys[y.c.i], d)

    return {
        "n": len(pairs),
        "groups": len({q.c.group for q in a}),
        "delayed": len({q.c.group for q in a if q.d > 0}),
        "entry": losses(a, ys),
        "control": losses(b, ys),
        "interaction": delta(gain),
        "recovery": delta(recovered),
        "shared": mean_group((x.c.group, shared(x, y)) for x, y in pairs),
    }


def verdict(s, omissions, checks):
    if not s or s["n"] < 30 or s["groups"] < 4 or s["delayed"] < 2:
        return "inconclusive"
    h, f, r, _, _, x = s["entry"]
    if (
        s["interaction"] < 1
        or h - f < 1
        or f >= min(r, x)
        or s["recovery"] <= 0
        or s["shared"] <= 0
        or any(v["interaction"] <= 0 for v in omissions)
    ):
        return "fail"
    if len(checks) != 3 or any(not v or v["n"] < 10 or v["groups"] < 2 for v in checks):
        return "inconclusive"
    return "candidate" if all(v["interaction"] > 0 for v in checks) else "fail"


def complete(pairs, ys):
    result = []
    counts = Counter()
    for a, b in pairs:
        x = isinstance(ys[a.c.i], int)
        y = isinstance(ys[b.c.i], int)
        counts[("neither", "control-only", "entry-only", "both")[2 * x + y]] += 1
        if x and y:
            result.append((a, b))
    return result, counts


def deploy(rows, ys):
    return tuple(
        averages(
            rows, lambda q, k=k: errors(q, ys[q.c.i])[k if q.arm == "entry" else 0]
        )
        for k in range(3)
    )


def tally(rows, ys):
    wins = [gain(q, ys[q.c.i]) for q in rows]
    return (
        sum(x > 0 for x in wins),
        wins.count(0),
        sum(x < 0 for x in wins),
        sum(recovered(q, ys[q.c.i]) for q in rows),
    )


def fmt(v):
    return "/".join(f"{s:.5f}" for s in v)


def line(label, rows, ys):
    if not rows:
        print(label, 0)
        return
    print(
        label,
        len(rows),
        fmt(losses(rows, ys)),
        *tally(rows, ys),
        "prior",
        f"{averages(rows, lambda q: abs(q.c.gaps[0] - q.c.gaps[1]) / 1000):.5f}",
    )


def paired(label, pairs, ys):
    s = contrast(pairs, ys)
    if s:
        print(
            "pairs",
            label,
            s["n"],
            s["groups"],
            s["delayed"],
            fmt((s["interaction"], s["shared"], s["recovery"])),
        )
        for name, rows in zip(("entry", "control"), zip(*pairs)):
            line(" " + name, rows, ys)
    else:
        print("pairs", label, 0)
    return s


def report(calls, earlier=False):
    issues, counts = build(calls, earlier)
    pairs = pair(issues)
    ys = {m.i: follow(m) for m in calls}
    full, status = complete(pairs, ys)
    print("screen", sum(counts.values()), dict(sorted(counts.items())))
    print("matched before scoring", len(pairs), dict(sorted(status.items())))
    print("n MAE H/half/reverse/carry/restore/repeat_ms W T L recovered prior_abs_ms")
    scored = [q for q in issues if isinstance(ys[q.c.i], int)]
    for name in ("entry", "control"):
        rows = [q for q in issues if q.arm == name]
        good = [q for q in scored if q.arm == name]
        print(
            name,
            "issued",
            len(rows),
            "unmatched",
            len(rows) - len(pairs),
            "absent/invalid",
            *(
                sum(ys[q.c.i] == reason for q in rows)
                for reason in ("absent", "invalid")
            ),
        )
        line("all-" + name, good, ys)
        line("late-click-" + name, [q for q in good if q.d > 0], ys)
        line("early-click-" + name, [q for q in good if q.d < 0], ys)
    if scored:
        h, f, r = deploy(scored, ys)
        print(
            "deploy n H/entry-half/entry-reverse gain",
            len(scored),
            fmt((h, f, r, h - f)),
        )
    print(
        "pairs: subset n groups groups-with-delay entry-minus-control-gain_ms/shared_ms/recovery-rate-difference"
    )
    main = paired("all", full, ys)
    for label, positive in [("delayed", True), ("early-click", False)]:
        paired(label, [p for p in full if (p[0].d > 0) == positive], ys)
    for label, tags in [("early-dates", EARLY), ("late-dates", LATE)]:
        paired(label, [p for p in full if p[0].c.tag in tags], ys)
    safe = paired("no-contact", [p for p in full if not any(q.contact for q in p)], ys)
    omit = []
    for g in sorted({a.c.group for a, b in full}):
        paired(g, [p for p in full if p[0].c.group == g], ys)
        omit.append(paired("omit-" + g, [p for p in full if p[0].c.group != g], ys))
    misses = sorted(q.c.i for q, _ in full if gain(q, ys[q.c.i]) < 0)
    print("paired entry misses by file line", misses)
    if misses:
        q = next(x for x in issues if x.c.i == misses[0])
        print(
            "first miss line D H half actual (us)",
            q.c.i,
            q.d,
            q.H,
            q.guesses()[1],
            ys[q.c.i],
        )
    return main, omit, safe


if __name__ == "__main__":
    s01, s19 = map(load, sources(sys.argv[1]))
    print("S01 grouped")
    primary, omitted, guard = report(s01)
    print("S01 later using earlier only")
    late = report(s01, True)[0]
    print("S19A grouped")
    other = report(s19)[0]
    print("decision", verdict(primary, omitted, [guard, other, late]))
